"""Kiểm thử tính năng quản lý hook tự động."""

from __future__ import annotations

import json
from pathlib import Path

from baton.cli import EXIT_FAIL, EXIT_OK, main
from baton.hook import SETTINGS_FILE, check_hook_status, install_hook
from baton.workspace import Workspace


def test_hook_install_create_file(tmp_path: Path, monkeypatch, capsys):
    """Cài đặt hook khi chưa có file .claude/settings.json."""
    monkeypatch.chdir(tmp_path)

    # Đặt CHARTER.md để thành workspace hợp lệ
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "CHARTER.md").write_text("# Charter")

    ws = Workspace(root=tmp_path)

    # Chưa cài
    status = check_hook_status(ws)
    assert not status.is_installed

    # Chạy CLI install
    assert main(["hook", "install"]) == EXIT_OK
    out = capsys.readouterr().out
    assert "Đã cài đặt Hook" in out

    # Đã cài
    settings_file = tmp_path / SETTINGS_FILE
    assert settings_file.exists()

    data = json.loads(settings_file.read_text(encoding="utf-8"))
    assert "hooks" in data
    assert "SessionStart" in data["hooks"]
    assert len(data["hooks"]["SessionStart"]) == 1
    assert data["hooks"]["SessionStart"][0]["command"] == "python -m baton start"

    # Kiểm tra status bằng CLI
    assert main(["hook", "status"]) == EXIT_OK
    status_out = capsys.readouterr().out
    assert "ĐÃ CÀI ĐẶT" in status_out


def test_hook_install_preserves_existing_settings(tmp_path: Path, monkeypatch):
    """Cài đặt hook phải giữ nguyên các thiết lập khác có sẵn trong .claude/settings.json."""
    monkeypatch.chdir(tmp_path)

    claude_dir = tmp_path / ".claude"
    claude_dir.mkdir()
    settings_file = claude_dir / "settings.json"
    settings_file.write_text(
        json.dumps({"customKey": "customValue", "hooks": {"ExistingHook": []}}, indent=2),
        encoding="utf-8",
    )

    ws = Workspace(root=tmp_path)
    res = install_hook(ws)
    assert res.success
    assert not res.already_installed

    data = json.loads(settings_file.read_text(encoding="utf-8"))
    assert data["customKey"] == "customValue"
    assert "ExistingHook" in data["hooks"]
    assert "SessionStart" in data["hooks"]


def test_hook_install_twice_no_duplicate(tmp_path: Path, monkeypatch, capsys):
    """Chạy install 2 lần không được làm nhân đôi danh sách command."""
    monkeypatch.chdir(tmp_path)

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "CHARTER.md").write_text("# Charter")

    ws = Workspace(root=tmp_path)

    res1 = install_hook(ws)
    assert res1.success
    assert not res1.already_installed

    res2 = install_hook(ws)
    assert res2.success
    assert res2.already_installed

    data = json.loads((tmp_path / SETTINGS_FILE).read_text(encoding="utf-8"))
    assert len(data["hooks"]["SessionStart"]) == 1


def test_hook_install_handles_invalid_json(tmp_path: Path, monkeypatch, capsys):
    """Báo lỗi sạch sẽ khi file settings.json bị hỏng định dạng."""
    monkeypatch.chdir(tmp_path)

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "CHARTER.md").write_text("# Charter")

    claude_dir = tmp_path / ".claude"
    claude_dir.mkdir()
    (claude_dir / "settings.json").write_text("{ invalid json ...", encoding="utf-8")

    assert main(["hook", "install"]) == EXIT_FAIL
    err = capsys.readouterr().out
    assert "lỗi định dạng JSON" in err
