"""Đồng bộ và quản lý GitHub Issues cho dự án Baton.

Tuân thủ ADR-0001 (File là gốc: lưu danh sách issue vào docs/ISSUES.md)
và ADR-0002 (Không dùng thư viện ngoài: dùng urllib.request của Python stdlib).
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from baton.workspace import ISSUES, Workspace


@dataclass(frozen=True)
class IssueItem:
    number: int
    title: str
    state: str
    author: str
    html_url: str
    created_at: str
    body: str = ""


@dataclass(frozen=True)
class IssueSyncResult:
    success: bool
    nwo: str
    issue_count: int
    error_message: str | None = None


def parse_git_remote_url(url: str) -> str | None:
    """Trích xuất 'owner/repo' từ các dạng Git remote URL."""
    clean_url = url.strip()
    # Match HTTPS: https://github.com/owner/repo(.git)
    https_match = re.search(r"github\.com[:/]([^/]+)/([^/\s\.]+)(?:\.git)?$", clean_url)
    if https_match:
        owner, repo = https_match.group(1), https_match.group(2)
        return f"{owner}/{repo}"
    return None


def get_repo_nwo(root: Path) -> str | None:
    """Lấy 'owner/repo' từ remote origin của repository."""
    try:
        proc = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        url = proc.stdout.strip()
        return parse_git_remote_url(url)
    except (subprocess.SubprocessError, FileNotFoundError):
        return None


def fetch_github_issues(nwo: str, timeout: int = 10) -> list[IssueItem]:
    """Tải danh sách open issues từ GitHub API public bằng urllib.request."""
    url = f"https://api.github.com/repos/{nwo}/issues?state=open&per_page=100"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Baton-CLI",
            "Accept": "application/vnd.github.v3+json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            if response.status != 200:
                raise RuntimeError(f"GitHub API trả về mã lỗi HTTP {response.status}")
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Lỗi HTTP từ GitHub API: {e.code} {e.reason}") from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise RuntimeError(f"Không thể kết nối tới GitHub: {e}") from e

    issues: list[IssueItem] = []
    for item in data:
        # GitHub API trả về cả PR trong endpoint issues, loại bỏ PR bằng trường 'pull_request'
        if "pull_request" in item:
            continue
        created_at_raw = item.get("created_at", "")
        # Đơn giản hoá ISO format YYYY-MM-DD
        created_date = created_at_raw.split("T")[0] if "T" in created_at_raw else created_at_raw

        issues.append(
            IssueItem(
                number=item.get("number", 0),
                title=item.get("title", ""),
                state=item.get("state", "open"),
                author=item.get("user", {}).get("login", "unknown"),
                html_url=item.get("html_url", ""),
                created_at=created_date,
                body=item.get("body") or "",
            )
        )
    return issues


def format_issues_markdown(issues: list[IssueItem], nwo: str) -> str:
    """Tạo nội dung Markdown cho docs/ISSUES.md."""
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        f"# GitHub Issues — {nwo}",
        "",
        f"> **Đồng bộ lúc:** {now_str}",
        f"> **Tổng số issue đang mở:** {len(issues)}",
        "",
    ]

    if not issues:
        lines.append("Hiện tại không có issue nào đang mở.")
        lines.append("")
        return "\n".join(lines)

    lines.extend([
        "| # | Tiêu đề | Tác giả | Ngày tạo | Liên kết |",
        "|---|---|---|---|---|",
    ])

    for issue in issues:
        # Thay thế ký tự | trong tiêu đề để tránh vỡ bảng
        clean_title = issue.title.replace("|", "\\|")
        lines.append(
            f"| #{issue.number} | {clean_title} | @{issue.author} | {issue.created_at} | [Xem trên GitHub]({issue.html_url}) |"
        )

    lines.append("")
    return "\n".join(lines)


def sync_issues(ws: Workspace) -> IssueSyncResult:
    """Thực hiện đồng bộ issues từ GitHub về file docs/ISSUES.md trong workspace."""
    nwo = get_repo_nwo(ws.root)
    if not nwo:
        return IssueSyncResult(
            success=False,
            nwo="",
            issue_count=0,
            error_message="Không thể xác định remote origin từ git. Hãy kiểm tra cấu hình `git remote`.",
        )

    try:
        issues = fetch_github_issues(nwo)
    except Exception as e:
        return IssueSyncResult(
            success=False,
            nwo=nwo,
            issue_count=0,
            error_message=str(e),
        )

    content = format_issues_markdown(issues, nwo)
    ws.write(ISSUES, content)

    return IssueSyncResult(
        success=True,
        nwo=nwo,
        issue_count=len(issues),
    )


def read_local_issues(ws: Workspace) -> tuple[str, list[IssueItem]]:
    """Đọc thông tin repository và danh sách issue từ file docs/ISSUES.md local.
    
    Trả về (nwo, issues). Nếu chưa từng sync, trả về ("", []).
    """
    if not ws.exists(ISSUES):
        return ("", [])

    content = ws.read(ISSUES)
    nwo = ""
    # Lấy NWO từ dòng tiêu đề "# GitHub Issues — owner/repo"
    title_match = re.search(r"# GitHub Issues — ([^\s\n]+)", content)
    if title_match:
        nwo = title_match.group(1)

    issues: list[IssueItem] = []
    # Trích xuất từng dòng trong bảng markdown: | #1 | Tiêu đề | @author | date | [Xem trên GitHub](url) |
    row_pattern = re.compile(
        r"\|\s*#(\d+)\s*\|\s*(.*?)\s*\|\s*@([^\s|]+)\s*\|\s*([^\s|]+)\s*\|\s*\[.*?\]\((.*?)\)\s*\|"
    )

    for line in content.splitlines():
        match = row_pattern.search(line)
        if match:
            issues.append(
                IssueItem(
                    number=int(match.group(1)),
                    title=match.group(2).replace("\\|", "|"),
                    state="open",
                    author=match.group(3),
                    created_at=match.group(4),
                    html_url=match.group(5),
                )
            )

    return (nwo, issues)
