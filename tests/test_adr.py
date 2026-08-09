"""Kiểm thử tính năng quản lý quyết định (ADR)."""

from __future__ import annotations

from pathlib import Path

from baton.cli import EXIT_OK
from baton.cli import main
from baton.workspace import DECISIONS_DIR


def test_adr_new_tao_file_dung_khuon_mau(project: Path, monkeypatch, capsys):
    monkeypatch.chdir(project)
    
    # Chưa có ADR nào
    assert main(["adr", "new", "Thêm tính năng đăng nhập"]) == EXIT_OK
    
    output = capsys.readouterr().out
    assert "ADR-0001-them-tinh-nang-dang-nhap.md" in output
    
    # File đã được tạo
    adr_path = project / DECISIONS_DIR / "ADR-0001-them-tinh-nang-dang-nhap.md"
    assert adr_path.exists()
    
    content = adr_path.read_text(encoding="utf-8")
    assert "Thêm tính năng đăng nhập" in content
    assert "Trạng thái:" in content
    
    # Thêm ADR thứ hai
    assert main(["adr", "new", "Đổi qua dùng PostgreSQL"]) == EXIT_OK
    adr_path2 = project / DECISIONS_DIR / "ADR-0002-doi-qua-dung-postgresql.md"
    assert adr_path2.exists()
