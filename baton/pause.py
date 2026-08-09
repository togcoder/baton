"""Nghi thức tạm dừng phiên khi agent cạn token hoặc cần ngắt giữa chừng.

Khác với `end`: lệnh `end` bàn giao *việc mới*, còn `pause` bàn giao
*chính việc đang dở*. Không đòi test xanh, nhưng bắt ghi rõ trạng thái.

Module này chỉ đọc/ghi file và trả về dữ liệu — không in ra màn hình.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from .workspace import Workspace

PAUSE_FILE = ".baton/paused.json"


@dataclass(frozen=True)
class PauseState:
    """Trạng thái tạm dừng được ghi vào .baton/paused.json."""
    session_number: int
    timestamp: str
    current_step: str
    dirty_files: str
    tried_and_failed: str
    next_step: str


@dataclass(frozen=True)
class PauseResult:
    """Kết quả lệnh pause."""
    success: bool
    path: str = ""
    error: str = ""


@dataclass(frozen=True)
class PauseInfo:
    """Thông tin về phiên bị tạm dừng, dùng khi start phát hiện."""
    exists: bool
    state: PauseState | None = None


def read_pause(workspace: Workspace) -> PauseInfo:
    """Đọc trạng thái tạm dừng nếu có."""
    if not workspace.exists(PAUSE_FILE):
        return PauseInfo(exists=False)
    try:
        raw = json.loads(workspace.read(PAUSE_FILE))
        state = PauseState(**raw)
        return PauseInfo(exists=True, state=state)
    except (json.JSONDecodeError, TypeError, KeyError):
        return PauseInfo(exists=True, state=None)


def clear_pause(workspace: Workspace) -> None:
    """Xoá file tạm dừng — gọi khi end thành công."""
    path = workspace.path(PAUSE_FILE)
    if path.exists():
        path.unlink()
    # Dọn thư mục .baton nếu rỗng
    parent = path.parent
    if parent.exists() and not any(parent.iterdir()):
        parent.rmdir()


def run_pause(
    workspace: Workspace,
    session_number: int,
    current_step: str,
    dirty_files: str,
    tried_and_failed: str,
    next_step: str,
) -> PauseResult:
    """Ghi trạng thái tạm dừng. Không đòi test xanh."""
    if not current_step.strip():
        return PauseResult(success=False, error="Phải ghi rõ đang ở bước nào (--step).")
    if not next_step.strip():
        return PauseResult(success=False, error="Phải ghi rõ bước kế tiếp (--next).")

    state = PauseState(
        session_number=session_number,
        timestamp=datetime.now().isoformat(timespec="seconds"),
        current_step=current_step.strip(),
        dirty_files=dirty_files.strip(),
        tried_and_failed=tried_and_failed.strip(),
        next_step=next_step.strip(),
    )

    workspace.write(PAUSE_FILE, json.dumps(asdict(state), ensure_ascii=False, indent=2))
    return PauseResult(success=True, path=PAUSE_FILE)
