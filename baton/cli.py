"""Điểm vào dòng lệnh.

Chỉ điều phối: phân tích tham số, gọi module nghiệp vụ, in kết quả.
Không chứa logic — xem `docs/ARCHITECTURE.md`.
"""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .adr import create_adr
from .doctor import run_doctor
from .end import run_end_checks
from .hook import check_hook_status, install_hook
from .init import run_init
from .interrupted import check_interrupted
from .pause import clear_pause, read_pause, run_pause
from .render import (
    render_briefing,
    render_doctor_report,
    render_end_report,
    render_missing_docs,
    render_overview,
    render_workspace_not_found,
    render_init_result,
    render_adr_result,
    render_pause_result,
    render_pause_warning,
    render_interrupted_warning,
    render_hook_install_result,
    render_hook_status_result,
    render_issue_sync_result,
    render_issue_list,
)
from .issue import sync_issues, read_local_issues
from .session import briefing, next_session_number, overview
from .workspace import Workspace, WorkspaceNotFound

EXIT_OK = 0
EXIT_FAIL = 1


def _force_utf8_output() -> None:
    """Windows không mặc định UTF-8 khi output bị chuyển hướng, làm hỏng dấu tiếng Việt."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):  # luồng đã bị thay thế (ví dụ khi chạy test)
            pass


def cmd_status(_args: argparse.Namespace) -> int:
    """Dự án đang ở đâu."""
    workspace = Workspace.discover()
    snapshot = overview(workspace)
    print(render_overview(snapshot))
    if not snapshot.is_healthy:
        return EXIT_FAIL
    print()
    print("Chạy `python -m baton start` để mở phiên mới.")
    return EXIT_OK


def cmd_start(_args: argparse.Namespace) -> int:
    """In toàn bộ bối cảnh cần thiết để mở một phiên làm việc mới."""
    workspace = Workspace.discover()
    snapshot = overview(workspace)
    if not snapshot.is_healthy:
        print(render_missing_docs(snapshot), file=sys.stderr)
        return EXIT_FAIL
    # Phát hiện phiên trước bị tạm dừng (chủ động)
    pause_info = read_pause(workspace)
    warning = render_pause_warning(pause_info)
    if warning:
        print(warning)
    else:
        # Phát hiện phiên trước bị cắt ngang đột ngột (cạn token)
        interrupted_info = check_interrupted(workspace)
        if interrupted_info.is_interrupted:
            print(render_interrupted_warning(interrupted_info))
    print(render_briefing(briefing(workspace)))
    return EXIT_OK


def cmd_end(_args: argparse.Namespace) -> int:
    """Nghi thức đóng phiên: chặn nếu chưa để lại đủ dấu vết cho phiên sau."""
    workspace = Workspace.discover()
    print("Đang chạy test...")
    report = run_end_checks(workspace)
    print()
    print(render_end_report(report))
    if report.passed:
        clear_pause(workspace)
    return EXIT_OK if report.passed else EXIT_FAIL


def cmd_init(_args: argparse.Namespace) -> int:
    """Khởi tạo dự án mới."""
    from pathlib import Path
    result = run_init(Path.cwd())
    print(render_init_result(result))
    return EXIT_OK if result.success else EXIT_FAIL


def cmd_adr_new(args: argparse.Namespace) -> int:
    """Tạo ADR mới."""
    workspace = Workspace.discover()
    result = create_adr(workspace, args.title)
    print(render_adr_result(result))
    return EXIT_OK if result.success else EXIT_FAIL


def cmd_pause(args: argparse.Namespace) -> int:
    """Tạm dừng phiên khi cạn token hoặc cần ngắt."""
    workspace = Workspace.discover()
    number = next_session_number(workspace)
    result = run_pause(
        workspace,
        session_number=number,
        current_step=args.step,
        dirty_files=args.dirty or "",
        tried_and_failed=args.tried or "",
        next_step=args.next,
    )
    print(render_pause_result(result))
    return EXIT_OK if result.success else EXIT_FAIL


def cmd_doctor(_args: argparse.Namespace) -> int:
    """Soi tính nhất quán của sổ sách. Chỉ báo, không chặn ai cả.

    Cảnh báo không làm lệnh thất bại — chỉ lỗi thật (thiếu tài liệu bắt buộc) mới
    trả mã lỗi, để `doctor` bỏ vào CI được mà không kêu ầm ĩ.
    """
    workspace = Workspace.discover()
    report = run_doctor(workspace)
    print(render_doctor_report(report))
    return EXIT_FAIL if report.failures else EXIT_OK


def cmd_hook_install(_args: argparse.Namespace) -> int:
    """Cài đặt hook SessionStart cho Claude Code."""
    workspace = Workspace.discover()
    result = install_hook(workspace)
    print(render_hook_install_result(result))
    return EXIT_OK if result.success else EXIT_FAIL


def cmd_hook_status(_args: argparse.Namespace) -> int:
    """Kiểm tra trạng thái hook SessionStart."""
    workspace = Workspace.discover()
    result = check_hook_status(workspace)
    print(render_hook_status_result(result))
    return EXIT_OK


def cmd_issue_sync(_args: argparse.Namespace) -> int:
    """Đồng bộ GitHub issues về file docs/ISSUES.md."""
    workspace = Workspace.discover()
    result = sync_issues(workspace)
    print(render_issue_sync_result(result))
    return EXIT_OK if result.success else EXIT_FAIL


def cmd_issue_list(_args: argparse.Namespace) -> int:
    """Xem danh sách GitHub issues đã đồng bộ."""
    workspace = Workspace.discover()
    nwo, issues = read_local_issues(workspace)
    print(render_issue_list(nwo, issues))
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="baton",
        description="Giữ trí nhớ chung cho một dự án được xây bởi nhiều model AI luân phiên.",
    )
    parser.add_argument("--version", action="version", version=f"baton {__version__}")
    # Không có lệnh nào thì coi như `status` — người mới gõ `baton` là thấy ngay tình hình.
    parser.set_defaults(handler=cmd_status)

    commands = parser.add_subparsers(title="lệnh", metavar="")
    commands.add_parser("status", help="dự án đang ở đâu").set_defaults(handler=cmd_status)
    commands.add_parser("start", help="in bối cảnh mở phiên mới").set_defaults(handler=cmd_start)
    commands.add_parser("end", help="đóng phiên làm việc").set_defaults(handler=cmd_end)
    commands.add_parser("init", help="khởi tạo dự án Baton mới").set_defaults(handler=cmd_init)
    commands.add_parser("doctor", help="soi tính nhất quán của sổ sách").set_defaults(
        handler=cmd_doctor
    )

    pause_parser = commands.add_parser("pause", help="tạm dừng phiên (khi cạn token)")
    pause_parser.add_argument("--step", required=True, help="đang ở bước nào")
    pause_parser.add_argument("--dirty", default="", help="file nào sửa dở")
    pause_parser.add_argument("--tried", default="", help="đã thử gì và thất bại")
    pause_parser.add_argument("--next", required=True, help="bước kế tiếp cụ thể")
    pause_parser.set_defaults(handler=cmd_pause)

    adr_parser = commands.add_parser("adr", help="quản lý quyết định (ADR)")
    adr_subs = adr_parser.add_subparsers(title="lệnh con", metavar="")
    adr_new = adr_subs.add_parser("new", help="tạo quyết định mới")
    adr_new.add_argument("title", help="tiêu đề quyết định")
    adr_new.set_defaults(handler=cmd_adr_new)

    hook_parser = commands.add_parser("hook", help="quản lý hook nạp bối cảnh tự động")
    hook_subs = hook_parser.add_subparsers(title="lệnh con", metavar="")
    hook_install = hook_subs.add_parser("install", help="cài đặt hook SessionStart")
    hook_install.set_defaults(handler=cmd_hook_install)
    hook_status = hook_subs.add_parser("status", help="kiểm tra trạng thái hook")
    hook_status.set_defaults(handler=cmd_hook_status)

    issue_parser = commands.add_parser("issue", help="quản lý GitHub Issues")
    issue_subs = issue_parser.add_subparsers(title="lệnh con", metavar="")
    issue_sync = issue_subs.add_parser("sync", help="đồng bộ issues từ GitHub về docs/ISSUES.md")
    issue_sync.set_defaults(handler=cmd_issue_sync)
    issue_list = issue_subs.add_parser("list", help="xem danh sách issues đã đồng bộ")
    issue_list.set_defaults(handler=cmd_issue_list)
    issue_parser.set_defaults(handler=cmd_issue_list)

    return parser


def main(argv: list[str] | None = None) -> int:
    _force_utf8_output()
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except WorkspaceNotFound as error:
        print(render_workspace_not_found(error.searched_from), file=sys.stderr)
        return EXIT_FAIL
