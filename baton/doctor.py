"""Kiểm tra tính nhất quán của không gian làm việc Baton.

Module này chỉ kiểm tra và trả về kết quả — việc in ra màn hình là của `render.py`
(xem `docs/ARCHITECTURE.md`, mục "Ranh giới quan trọng").

Khác với `baton end` — vốn là **cửa gác** và có quyền chặn — `doctor` chỉ soi rồi
báo. Nó không cản ai làm gì cả. Mục đích là để chủ dự án và model mới nhìn ra chỗ
sổ sách đang lệch trước khi lệch thêm.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .session import journal_entries
from .workspace import HANDOFF, JOURNAL_DIR, REQUIRED_DOCS, STATE, Workspace

# Mức độ của một phát hiện.
OK = "ok"
WARN = "warn"
FAIL = "fail"

# Hiến pháp đặt trần "tối đa 1 trang" cho STATE. Quá dài thì model sẽ đọc lướt.
STATE_MAX_LINES = 100

# Dòng đầu HANDOFF ghi phiên nào viết ra nó: "**Từ:** phiên s05 · 2026-08-09".
HANDOFF_SESSION = re.compile(r"phiên\s+s(\d+)", re.IGNORECASE)

# Chỉ dò phần đầu file để không trúng chữ "phiên sNN" nằm trong phần thân.
HANDOFF_HEADER_LINES = 10


@dataclass(frozen=True)
class Finding:
    """Một mục trong báo cáo sức khoẻ."""

    name: str
    level: str
    detail: str = ""


@dataclass(frozen=True)
class DoctorReport:
    findings: list[Finding]

    @property
    def failures(self) -> list[Finding]:
        return [f for f in self.findings if f.level == FAIL]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.level == WARN]

    @property
    def is_clean(self) -> bool:
        return not self.failures and not self.warnings


def check_required_docs(workspace: Workspace) -> Finding:
    """Thiếu tài liệu bắt buộc thì cả nghi thức phiên sụp đổ ⇒ mức nặng nhất."""
    missing = workspace.missing_docs()
    if not missing:
        return Finding(f"Đủ {len(REQUIRED_DOCS)} tài liệu bắt buộc", OK)
    danh_sach = ", ".join(relative for relative, _ in missing)
    return Finding(
        f"Thiếu {len(missing)} tài liệu bắt buộc",
        FAIL,
        f"{danh_sach}. Tạo đủ rồi chạy lại — model mở phiên sẽ không có gì để đọc.",
    )


def check_state_length(workspace: Workspace) -> Finding:
    """Hiến pháp đặt trần 1 trang cho STATE. Dài quá thì không ai đọc, kể cả model."""
    if not workspace.exists(STATE):
        return Finding(f"Độ dài {STATE}", FAIL, "Không có file để đo.")

    lines = len(workspace.read(STATE).splitlines())
    if lines <= STATE_MAX_LINES:
        return Finding(f"{STATE} gọn ({lines} dòng)", OK)
    return Finding(
        f"{STATE} quá dài ({lines} dòng)",
        WARN,
        f"Trần là {STATE_MAX_LINES} dòng. Xoá phần đã cũ thay vì cộng dồn — "
        f"trạng thái là ảnh chụp hiện tại, không phải nhật ký.",
    )


def handoff_session_number(workspace: Workspace) -> int | None:
    """Phiên nào đã viết HANDOFF hiện tại. None nếu không đọc ra."""
    if not workspace.exists(HANDOFF):
        return None
    header = workspace.read(HANDOFF).splitlines()[:HANDOFF_HEADER_LINES]
    match = HANDOFF_SESSION.search("\n".join(header))
    return int(match.group(1)) if match else None


def check_handoff_freshness(workspace: Workspace) -> Finding:
    """HANDOFF phải do phiên gần nhất viết. Cũ hơn nghĩa là có phiên quên viết đè."""
    entries = journal_entries(workspace)
    if not entries:
        return Finding(f"{HANDOFF} chưa có gì để so (chưa có phiên nào)", OK)

    latest = entries[-1].number
    written_by = handoff_session_number(workspace)

    if written_by is None:
        return Finding(
            f"Không đọc được phiên nào viết {HANDOFF}",
            WARN,
            'Dòng đầu file phải ghi dạng "**Từ:** phiên sNN". Thiếu nó thì không '
            "biết bàn giao còn dùng được hay đã cũ.",
        )
    if written_by < latest:
        return Finding(
            f"{HANDOFF} đã cũ (của phiên s{written_by:02d})",
            WARN,
            f"Nhật ký đã tới s{latest:02d}. Có phiên kết thúc mà quên viết đè bàn giao — "
            f"phiên sau sẽ nhận nhầm việc đã làm rồi.",
        )
    return Finding(f"{HANDOFF} là của phiên s{written_by:02d}", OK)


def missing_session_numbers(numbers: list[int]) -> list[int]:
    """Các số hiệu phiên bị thiếu trong dãy, tính từ 1 tới số lớn nhất."""
    if not numbers:
        return []
    return sorted(set(range(1, max(numbers) + 1)) - set(numbers))


def check_journal_gaps(workspace: Workspace) -> Finding:
    """Nhật ký nhảy số nghĩa là có phiên làm việc mà không để lại dấu vết nào."""
    entries = journal_entries(workspace)
    if not entries:
        return Finding(f"{JOURNAL_DIR}/ chưa có phiên nào", OK)

    numbers = [entry.number for entry in entries]
    missing = missing_session_numbers(numbers)
    if not missing:
        return Finding(f"{JOURNAL_DIR}/ liền mạch ({len(numbers)} phiên)", OK)

    danh_sach = ", ".join(f"s{number:02d}" for number in missing)
    return Finding(
        f"{JOURNAL_DIR}/ nhảy số, thiếu {danh_sach}",
        WARN,
        "Phiên không có nhật ký là phiên biến mất khỏi trí nhớ dự án. "
        "Viết bù, hoặc ghi một dòng nói rõ vì sao không có.",
    )


def run_doctor(workspace: Workspace) -> DoctorReport:
    """Chạy toàn bộ mục kiểm tra.

    Mỗi vấn đề chỉ được báo một lần: STATE thiếu thì mục "tài liệu bắt buộc" đã nói
    rồi, không cần mục độ dài nhắc lại là không đo được.
    """
    findings = [check_required_docs(workspace)]
    if workspace.exists(STATE):
        findings.append(check_state_length(workspace))
    findings.append(check_handoff_freshness(workspace))
    findings.append(check_journal_gaps(workspace))
    return DoctorReport(findings=findings)
