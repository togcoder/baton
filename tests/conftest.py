"""Dụng cụ chung cho test.

Mọi test chạy trên thư mục tạm, không bao giờ đụng vào dự án thật.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from baton.workspace import DECISIONS_DIR, JOURNAL_DIR, REQUIRED_DOCS


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Một dự án Baton tối thiểu nhưng hợp lệ."""
    for relative, description in REQUIRED_DOCS.items():
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"# {description}\n\nnội dung mẫu của {relative}\n", encoding="utf-8")
    (tmp_path / JOURNAL_DIR).mkdir(parents=True, exist_ok=True)
    (tmp_path / DECISIONS_DIR).mkdir(parents=True, exist_ok=True)
    return tmp_path


@pytest.fixture
def add_journal(project: Path):
    """Thêm một file nhật ký phiên vào dự án tạm."""

    def _add(date: str, number: int) -> Path:
        path = project / JOURNAL_DIR / f"{date}-s{number:02d}.md"
        path.write_text(f"# Phiên s{number:02d}\n", encoding="utf-8")
        return path

    return _add
