"""Nghi thức đóng phiên: kiểm tra điều kiện, sinh nhật ký, chốt phiên.

Module này chỉ kiểm tra và trả về kết quả — việc in ra màn hình là của `render.py`
(xem `docs/ARCHITECTURE.md`, mục "Ranh giới quan trọng").

Nguyên tắc xuyên suốt: **cửa gác hỏng thì CHẶN, không được cho qua.** Một cửa gác
lặng lẽ mở khi gặp sự cố còn tệ hơn là không có cửa gác nào.
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .session import last_session
from .workspace import HANDOFF, JOURNAL_DIR, STATE, Workspace

TEMPLATES_DIR = Path(__file__).parent / "templates"
JOURNAL_TEMPLATE = TEMPLATES_DIR / "journal.md"

# Dòng còn nguyên trong khuôn mẫu ⇒ mục đó chưa được điền.
EMPTY_BULLET = "- ..."

# pytest trả 5 khi không thu được test nào — dự án mới tinh thì đó là bình thường.
PYTEST_NO_TESTS = 5


class GitUnavailable(Exception):
    """Không hỏi được git. Không suy ra được gì ⇒ phải chặn."""


def _git_status(workspace: Workspace, relative: str) -> str:
    """Trạng thái git của một file, hỏi từ gốc dự án chứ không phải thư mục hiện tại."""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain", "--", relative],
            cwd=workspace.root,
            capture_output=True,
            text=True,
            check=False,
        )
    except (FileNotFoundError, OSError) as error:
        raise GitUnavailable(str(error)) from error
    if result.returncode != 0:
        raise GitUnavailable(result.stderr.strip() or "git trả về mã lỗi")
    return result.stdout.strip()


def is_modified(workspace: Workspace, relative: str) -> bool:
    """File có thay đổi chưa commit không."""
    return bool(_git_status(workspace, relative))


def run_tests(workspace: Workspace) -> bool:
    """Chạy pytest bằng ĐÚNG trình Python đang chạy Baton, tại gốc dự án.

    Dùng `sys.executable` chứ không phải chuỗi "python": máy chủ dự án có nhiều
    bản Python cài song song, gọi "python" có thể trúng bản khác.
    """
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=workspace.root,
        check=False,
    )
    return result.returncode in (0, PYTEST_NO_TESTS)


def unfilled_sections(text: str) -> list[str]:
    """Các mục trong nhật ký còn nguyên dấu '...' của khuôn mẫu."""
    sections: list[str] = []
    heading: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            heading = line[3:].strip()
        elif line == EMPTY_BULLET and heading is not None:
            sections.append(heading)
            heading = None  # mỗi mục chỉ báo một lần
    return sections


def session_number(workspace: Workspace) -> int:
    """Số hiệu phiên đang đóng.

    Nếu nhật ký gần nhất còn chưa commit thì ta vẫn đang ở trong chính phiên đó —
    đừng nhảy sang số mới.
    """
    last = last_session(workspace)
    if last is None:
        return 1
    relative = last.path.relative_to(workspace.root).as_posix()
    if is_modified(workspace, relative):
        return last.number
    return last.number + 1


def journal_relative_path(number: int, today: date | None = None) -> str:
    stamp = (today or date.today()).isoformat()
    return f"{JOURNAL_DIR}/{stamp}-s{number:02d}.md"


@dataclass(frozen=True)
class Check:
    """Một điều kiện đóng phiên."""

    name: str
    passed: bool
    detail: str = ""


@dataclass(frozen=True)
class EndReport:
    session_number: int | None
    journal_path: str | None
    journal_just_created: bool
    checks: list[Check]

    @property
    def passed(self) -> bool:
        return bool(self.checks) and all(check.passed for check in self.checks)


def _blocked(reason: str, detail: str) -> EndReport:
    """Không kiểm tra tiếp được ⇒ báo hỏng, tuyệt đối không trả về 'đạt'."""
    return EndReport(
        session_number=None,
        journal_path=None,
        journal_just_created=False,
        checks=[Check(reason, passed=False, detail=detail)],
    )


def run_end_checks(workspace: Workspace) -> EndReport:
    """Chạy toàn bộ điều kiện đóng phiên. Sinh nhật ký nếu chưa có."""
    checks = [
        Check(
            "Test xanh",
            passed=run_tests(workspace),
            detail="Sửa cho test xanh rồi đóng phiên. Đừng bàn giao một dự án đang hỏng.",
        )
    ]

    try:
        number = session_number(workspace)
        state_modified = is_modified(workspace, STATE)
        handoff_modified = is_modified(workspace, HANDOFF)
    except GitUnavailable as error:
        return _blocked(
            "Hỏi được git",
            f"Không chạy được git ({error}). Không có git thì không biết bạn đã sửa "
            f"những gì trong phiên này, nên Baton chặn để an toàn.",
        )

    checks.append(
        Check(
            f"Đã cập nhật {STATE}",
            passed=state_modified,
            detail="Ghi lại dự án đang ở đâu, tối đa 1 trang. Phiên sau đọc file này đầu tiên.",
        )
    )
    checks.append(
        Check(
            f"Đã viết đè {HANDOFF}",
            passed=handoff_modified,
            detail="Giao việc cụ thể cho phiên sau, kèm tiêu chí nghiệm thu và bẫy đã gặp.",
        )
    )

    relative = journal_relative_path(number)
    just_created = False

    if not workspace.exists(relative):
        if not JOURNAL_TEMPLATE.exists():
            return _blocked(
                "Có khuôn mẫu nhật ký",
                f"Thiếu file mẫu {JOURNAL_TEMPLATE}. Không sinh được nhật ký, "
                f"nên không thể xác nhận phiên đã được ghi lại.",
            )
        content = (
            JOURNAL_TEMPLATE.read_text(encoding="utf-8")
            .replace("{session_label}", f"s{number:02d}")
            .replace("{date}", date.today().isoformat())
        )
        workspace.write(relative, content)
        just_created = True

    empty = unfilled_sections(workspace.read(relative))
    checks.append(
        Check(
            f"Đã ghi nhật ký {relative}",
            passed=not empty,
            detail=(
                "Các mục còn trống: " + ", ".join(empty) + ". "
                "Nhật ký để nguyên khuôn mẫu thì phiên sau không học được gì."
                if empty
                else ""
            ),
        )
    )

    return EndReport(
        session_number=number,
        journal_path=relative,
        journal_just_created=just_created,
        checks=checks,
    )
