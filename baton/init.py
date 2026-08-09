"""Khởi tạo một dự án Baton mới."""

from __future__ import annotations

import argparse
from pathlib import Path

from .render import render_error, render_success
from .workspace import MARKER

def cmd_init(args: argparse.Namespace) -> int:
    current = Path.cwd()
    
    if (current / MARKER).exists():
        print(render_error("Dự án Baton đã được khởi tạo ở đây rồi."))
        return 1

    print("Đang khởi tạo dự án Baton...")
    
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
    
    # Tạo thư mục con
    (current / "docs" / "decisions").mkdir(parents=True, exist_ok=True)
    (current / "docs" / "journal").mkdir(parents=True, exist_ok=True)
    
    # Copy file
    for rel_path in files_to_copy:
        filename = Path(rel_path).name
        src = template_dir / filename
        dest = current / rel_path
        
        if src.exists():
            dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            print(f"Cảnh báo: Không tìm thấy file mẫu {filename}")
            
    print(render_success(f"Đã khởi tạo xong tại {current}"))
    print("Bạn có thể sửa lại docs/CHARTER.md cho phù hợp với dự án của mình.")
    print("Chạy `python -m baton status` để xem trạng thái hiện tại.")
    
    return 0
