"""Tạo mới tài liệu quyết định (ADR)."""

from __future__ import annotations

import argparse
import datetime
import re
from pathlib import Path

from .render import render_error, render_success
from .workspace import DECISIONS_DIR, Workspace


def slugify(text: str) -> str:
    """Biến 'Thêm tính năng end' thành 'them-tinh-nang-end'."""
    text = text.lower()
    # Chuyển tiếng Việt không dấu
    text = re.sub(r"[àáạảãâầấậẩẫăằắặẳẵ]", "a", text)
    text = re.sub(r"[èéẹẻẽêềếệểễ]", "e", text)
    text = re.sub(r"[ìíịỉĩ]", "i", text)
    text = re.sub(r"[òóọỏõôồốộổỗơờớợởỡ]", "o", text)
    text = re.sub(r"[ùúụủũưừứựửữ]", "u", text)
    text = re.sub(r"[ỳýỵỷỹ]", "y", text)
    text = re.sub(r"đ", "d", text)
    # Xoá ký tự đặc biệt, thay khoảng trắng bằng gạch ngang
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text).strip("-")
    return text


def cmd_adr_new(args: argparse.Namespace) -> int:
    workspace = Workspace.discover()
    
    # Tìm số thứ tự tiếp theo
    decision_files = workspace.decision_files()
    if decision_files:
        last_file = decision_files[-1].name
        match = re.search(r"ADR-(\d+)", last_file)
        next_number = int(match.group(1)) + 1 if match else 1
    else:
        next_number = 1
        
    slug = slugify(args.title)
    filename = f"ADR-{next_number:04d}-{slug}.md"
    rel_path = f"{DECISIONS_DIR}/{filename}"
    
    # Đọc template
    template_path = Path(__file__).parent / "templates" / "adr.md"
    if not template_path.exists():
        print(render_error(f"Thiếu file mẫu: {template_path}"))
        return 1
        
    template = template_path.read_text(encoding="utf-8")
    content = template.replace("{title}", args.title).replace("{date}", datetime.date.today().isoformat())
    
    # Ghi file
    workspace.write(rel_path, content)
    
    print(render_success(f"Đã tạo {rel_path}"))
    return 0
