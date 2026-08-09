"""Tạo mới tài liệu quyết định (ADR)."""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from .workspace import DECISIONS_DIR, Workspace


@dataclass(frozen=True)
class AdrResult:
    """Kết quả tạo ADR mới."""
    success: bool
    path: str = ""
    error: str = ""


def slugify(text: str) -> str:
    """Biến 'Thêm tính năng end' thành 'them-tinh-nang-end'."""
    text = text.lower()
    text = re.sub(r"[àáạảãâầấậẩẫăằắặẳẵ]", "a", text)
    text = re.sub(r"[èéẹẻẽêềếệểễ]", "e", text)
    text = re.sub(r"[ìíịỉĩ]", "i", text)
    text = re.sub(r"[òóọỏõôồốộổỗơờớợởỡ]", "o", text)
    text = re.sub(r"[ùúụủũưừứựửữ]", "u", text)
    text = re.sub(r"[ỳýỵỷỹ]", "y", text)
    text = re.sub(r"đ", "d", text)
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text).strip("-")
    return text


def create_adr(workspace: Workspace, title: str) -> AdrResult:
    """Tạo file ADR mới, không in ra màn hình."""
    
    decision_files = workspace.decision_files()
    if decision_files:
        last_file = decision_files[-1].name
        match = re.search(r"ADR-(\d+)", last_file)
        next_number = int(match.group(1)) + 1 if match else 1
    else:
        next_number = 1
        
    slug = slugify(title)
    filename = f"ADR-{next_number:04d}-{slug}.md"
    rel_path = f"{DECISIONS_DIR}/{filename}"
    
    template_path = Path(__file__).parent / "templates" / "adr.md"
    if not template_path.exists():
        return AdrResult(success=False, error=f"Thiếu file mẫu: {template_path}")
        
    template = template_path.read_text(encoding="utf-8")
    content = template.replace("{title}", title).replace("{date}", datetime.date.today().isoformat())
    
    workspace.write(rel_path, content)
    
    return AdrResult(success=True, path=rel_path)
