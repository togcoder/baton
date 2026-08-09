"""Kiểm thử tính năng khởi tạo dự án."""

from __future__ import annotations

from pathlib import Path

from baton.cli import EXIT_FAIL, EXIT_OK, main


def test_init_tao_du_cau_truc(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    
    assert main(["init"]) == EXIT_OK
    
    out = capsys.readouterr().out
    assert "Đã khởi tạo xong" in out
    
    assert (tmp_path / "docs" / "CHARTER.md").exists()
    assert (tmp_path / "docs" / "STATE.md").exists()
    assert (tmp_path / "docs" / "decisions").is_dir()
    assert (tmp_path / "docs" / "journal").is_dir()


def test_init_tu_choi_neu_da_khoi_tao(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "CHARTER.md").write_text("Hello")
    
    assert main(["init"]) == EXIT_FAIL
    
    err = capsys.readouterr().out
    assert "đã được khởi tạo ở đây rồi" in err
