"""Khởi tạo một dự án Baton mới."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from .workspace import MARKER


@dataclass(frozen=True)
class InitResult:
    """Kết quả của lệnh khởi tạo dự án."""
    success: bool
    path: Path | None = None
    error: str = ""


def run_init(current: Path) -> InitResult:
    """Khởi tạo dự án Baton tại thư mục current. Không in ra màn hình."""
    
    if (current / MARKER).exists():
        return InitResult(success=False, error="Dự án Baton đã được khởi tạo ở đây rồi.")
        
    # Danh sách các file cần copy
    files_to_copy = [
        "docs/CHARTER.md",
        "docs/ARCHITECTURE.md",
        "docs/STATE.md",
        "docs/HANDOFF.md",
        "docs/BACKLOG.md",
        "CLAUDE.md",
        "AGENTS.md",
    ]
    
    template_dir = Path(__file__).parent / "templates"
    
    # Kiểm tra xem có đủ file mẫu chưa
    missing = [f for f in files_to_copy if not (template_dir / Path(f).name).exists()]
    if missing:
        names = ", ".join(Path(m).name for m in missing)
        return InitResult(success=False, error=f"Thiếu file mẫu trong bộ cài: {names}")
    
    # Tạo thư mục con
    decisions_dir = current / "docs" / "decisions"
    journal_dir = current / "docs" / "journal"
    decisions_dir.mkdir(parents=True, exist_ok=True)
    journal_dir.mkdir(parents=True, exist_ok=True)
    
    # Tạo .gitkeep để dự án mới có thể commit thư mục rỗng
    (decisions_dir / ".gitkeep").write_text("", encoding="utf-8")
    (journal_dir / ".gitkeep").write_text("", encoding="utf-8")
    
    # Copy file
    for rel_path in files_to_copy:
        filename = Path(rel_path).name
        src = template_dir / filename
        dest = current / rel_path
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            
    return InitResult(success=True, path=current)


