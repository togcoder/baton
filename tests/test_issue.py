"""Tests cho module baton/issue.py và các lệnh baton issue."""

from pathlib import Path
from unittest.mock import patch

from baton.cli import main
from baton.issue import (
    IssueItem,
    IssueSyncResult,
    fetch_github_issues,
    format_issues_markdown,
    get_repo_nwo,
    parse_git_remote_url,
    read_local_issues,
    sync_issues,
)
from baton.render import render_issue_list, render_issue_sync_result
from baton.workspace import Workspace


def test_parse_git_remote_url():
    assert parse_git_remote_url("https://github.com/togcoder/baton.git") == "togcoder/baton"
    assert parse_git_remote_url("https://github.com/togcoder/baton") == "togcoder/baton"
    assert parse_git_remote_url("git@github.com:togcoder/baton.git") == "togcoder/baton"
    assert parse_git_remote_url("git@github.com:togcoder/baton") == "togcoder/baton"
    assert parse_git_remote_url("invalid-url") is None


def test_format_issues_markdown():
    issues = [
        IssueItem(
            number=1,
            title="Sửa lỗi hiển thị | dấu gạch đứng",
            state="open",
            author="testuser",
            html_url="https://github.com/owner/repo/issues/1",
            created_at="2026-08-09",
        )
    ]
    md = format_issues_markdown(issues, "owner/repo")
    assert "# GitHub Issues — owner/repo" in md
    assert "| #1 | Sửa lỗi hiển thị \\| dấu gạch đứng | @testuser | 2026-08-09 |" in md


def test_sync_and_read_issues(tmp_path: Path):
    # Khởi tạo workspace rỗng trong tmp_path
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "CHARTER.md").write_text("charter", encoding="utf-8")
    ws = Workspace(tmp_path)

    sample_issues = [
        IssueItem(
            number=42,
            title="Issue thử nghiệm",
            state="open",
            author="dev",
            html_url="https://github.com/owner/repo/issues/42",
            created_at="2026-08-09",
        )
    ]

    with patch("baton.issue.get_repo_nwo", return_value="owner/repo"):
        with patch("baton.issue.fetch_github_issues", return_value=sample_issues):
            res = sync_issues(ws)
            assert res.success is True
            assert res.issue_count == 1
            assert res.nwo == "owner/repo"

    assert (tmp_path / "docs" / "ISSUES.md").exists()

    nwo, loaded = read_local_issues(ws)
    assert nwo == "owner/repo"
    assert len(loaded) == 1
    assert loaded[0].number == 42
    assert loaded[0].title == "Issue thử nghiệm"
    assert loaded[0].author == "dev"


def test_render_issue_helpers():
    result_ok = IssueSyncResult(success=True, nwo="owner/repo", issue_count=5)
    rendered_ok = render_issue_sync_result(result_ok)
    assert "Đã đồng bộ 5 issue" in rendered_ok

    result_fail = IssueSyncResult(success=False, nwo="", issue_count=0, error_message="Lỗi mạng")
    rendered_fail = render_issue_sync_result(result_fail)
    assert "Lỗi mạng" in rendered_fail

    issues = [
        IssueItem(
            number=10,
            title="Cập nhật tài liệu",
            state="open",
            author="writer",
            html_url="https://github.com/owner/repo/issues/10",
            created_at="2026-08-09",
        )
    ]
    rendered_list = render_issue_list("owner/repo", issues)
    assert "GITHUB ISSUES · owner/repo" in rendered_list
    assert "#10" in rendered_list
    assert "Cập nhật tài liệu" in rendered_list


def test_cli_issue_sync_and_list(tmp_path: Path, monkeypatch, capsys):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "CHARTER.md").write_text("charter", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    sample_issues = [
        IssueItem(
            number=7,
            title="Lỗi CLI",
            state="open",
            author="tester",
            html_url="https://github.com/owner/repo/issues/7",
            created_at="2026-08-09",
        )
    ]

    with patch("baton.issue.get_repo_nwo", return_value="owner/repo"):
        with patch("baton.issue.fetch_github_issues", return_value=sample_issues):
            code = main(["issue", "sync"])
            assert code == 0

    captured = capsys.readouterr()
    assert "Đã đồng bộ 1 issue" in captured.out

    code_list = main(["issue", "list"])
    assert code_list == 0
    captured_list = capsys.readouterr()
    assert "Lỗi CLI" in captured_list.out
