"""Kiểm thử tính năng phát hiện phiên bị cắt ngang đột ngột."""

from __future__ import annotations

from pathlib import Path

import baton.interrupted
from baton.cli import EXIT_OK, main
from baton.interrupted import check_interrupted


def test_interrupted_normal_workspace(project: Path, monkeypatch):
    """Repo bình thường, không có file sửa dở -> không bị cắt ngang."""
    monkeypatch.chdir(project)
    
    # Giả lập git porcelain trả về rỗng
    monkeypatch.setattr(baton.interrupted, "_get_git_porcelain", lambda ws: [])
    
    info = check_interrupted(baton.workspace.Workspace(root=project))
    assert not info.is_interrupted


def test_interrupted_detects_uncommitted_changes(project: Path, monkeypatch, capsys):
    """Có file sửa dở nhưng không sửa HANDOFF và không ghi journal -> báo cắt ngang."""
    monkeypatch.chdir(project)
    
    # Mock git porcelain trả về file sửa dở
    monkeypatch.setattr(
        baton.interrupted,
        "_get_git_porcelain",
        lambda ws: ["M  baton/foo.py", "?? tests/test_foo.py"]
    )
    monkeypatch.setattr(
        baton.interrupted,
        "_get_last_commit",
        lambda ws: "abc1234 Commit trước đó"
    )
    monkeypatch.setattr(
        baton.interrupted,
        "_get_test_summary",
        lambda ws: "Test xanh"
    )
    
    info = check_interrupted(baton.workspace.Workspace(root=project))
    assert info.is_interrupted
    assert "baton/foo.py" in info.dirty_files
    assert "tests/test_foo.py" in info.dirty_files
    assert info.last_commit == "abc1234 Commit trước đó"
    
    # Test qua CLI (baton start)
    rc = main(["start"])
    assert rc == EXIT_OK
    out = capsys.readouterr().out
    assert "PHIÊN TRƯỚC BỊ CẮT NGANG ĐỘT NGỘT" in out
    assert "baton/foo.py" in out


def test_interrupted_ignored_if_handoff_modified(project: Path, monkeypatch):
    """Có file sửa dở nhưng HANDOFF.md cũng được sửa -> không báo cắt ngang (vì đã làm bàn giao)."""
    monkeypatch.chdir(project)
    
    monkeypatch.setattr(
        baton.interrupted,
        "_get_git_porcelain",
        lambda ws: ["M  baton/foo.py", "M  docs/HANDOFF.md"]
    )
    
    info = check_interrupted(baton.workspace.Workspace(root=project))
    assert not info.is_interrupted


def test_interrupted_ignored_if_journal_modified(project: Path, monkeypatch):
    """Có file sửa dở nhưng đã có nhật ký mới trong docs/journal/ -> không báo cắt ngang."""
    monkeypatch.chdir(project)
    
    monkeypatch.setattr(
        baton.interrupted,
        "_get_git_porcelain",
        lambda ws: ["M  baton/foo.py", "A  docs/journal/2026-08-09-s05.md"]
    )
    
    info = check_interrupted(baton.workspace.Workspace(root=project))
    assert not info.is_interrupted
