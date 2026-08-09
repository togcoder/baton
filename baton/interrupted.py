"""Phát hiện phiên bị cắt ngang đột ngột (lưới an toàn cho cạn token).

Module này chỉ tính toán và trả về dữ liệu — không in ra màn hình
(xem `docs/ARCHITECTURE.md`, mục "Ranh giới quan trọng").
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .pause import PAUSE_FILE
from .workspace import HANDOFF, JOURNAL_DIR, Workspace


@dataclass(frozen=True)
class InterruptedInfo:
    """Thông tin về phiên bị cắt ngang đột ngột."""

    is_interrupted: bool
    last_commit: str = ""
    dirty_files: list[str] = field(default_factory=list)
    test_summary: str = ""


def _get_git_porcelain(workspace: Workspace) -> list[str]:
    """Lấy danh sách các dòng thay đổi từ `git status --porcelain`."""
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=workspace.root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            return []
        return [line.strip() for line in res.stdout.splitlines() if line.strip()]
    except (FileNotFoundError, OSError):
        return []


def _get_last_commit(workspace: Workspace) -> str:
    """Lấy thông tin commit gần nhất."""
    try:
        res = subprocess.run(
            ["git", "log", "-1", "--oneline"],
            cwd=workspace.root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            return "Không lấy được lịch sử commit"
        return res.stdout.strip()
    except (FileNotFoundError, OSError):
        return "Không có git"


def _get_test_summary(workspace: Workspace) -> str:
    """Chạy pytest xem có test đỏ không."""
    try:
        res = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=workspace.root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 or res.returncode == 5:
            return "Test xanh"
        # Lấy dòng cuối cùng của output để báo lỗi ngắn gọn
        lines = [line.strip() for line in res.stdout.splitlines() + res.stderr.splitlines() if line.strip()]
        last_lines = [l for l in lines if "FAILED" in l or "ERROR" in l or "failed" in l]
        if last_lines:
            return last_lines[0]
        return lines[-1] if lines else "Test đang đỏ"
    except (FileNotFoundError, OSError):
        return "Không chạy được pytest"


def check_interrupted(workspace: Workspace) -> InterruptedInfo:
    """Kiểm tra 3 dấu hiệu xem phiên trước có bị cắt ngang đột ngột không.

    Dấu hiệu:
    1. Có thay đổi chưa commit (`git status --porcelain` không rỗng).
    2. HANDOFF không đổi (file HANDOFF không nằm trong porcelain).
    3. Không có nhật ký mới (thư mục journal/ không có file nào đang sửa/chưa commit).
    4. Không có file pause (nếu có pause.json thì đó là tạm dừng chủ động).
    """
    if workspace.exists(PAUSE_FILE):
        return InterruptedInfo(is_interrupted=False)

    porcelain_lines = _get_git_porcelain(workspace)
    if not porcelain_lines:
        return InterruptedInfo(is_interrupted=False)

    dirty_files: list[str] = []
    handoff_modified = False
    journal_modified = False

    for line in porcelain_lines:
        # porcelain line format: XY path/to/file or XY path -> path2
        parts = line.split(maxsplit=1)
        if len(parts) < 2:
            continue
        rel_path = parts[1].strip()
        # Chuẩn hoá đường dẫn
        norm_path = rel_path.replace("\\", "/")
        dirty_files.append(norm_path)

        if norm_path == HANDOFF or norm_path.endswith("HANDOFF.md"):
            handoff_modified = True

        if norm_path.startswith(JOURNAL_DIR + "/") or norm_path.startswith("docs/journal/"):
            journal_modified = True

    # Nếu HANDOFF đã sửa hoặc nhật ký đã ghi => không coi là bị cắt ngang
    if handoff_modified or journal_modified:
        return InterruptedInfo(is_interrupted=False)

    last_commit = _get_last_commit(workspace)
    test_summary = _get_test_summary(workspace)

    return InterruptedInfo(
        is_interrupted=True,
        last_commit=last_commit,
        dirty_files=dirty_files,
        test_summary=test_summary,
    )
