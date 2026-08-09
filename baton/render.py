"""Biến dữ liệu phiên thành chữ tiếng Việt cho người và model đọc.

Module này không đọc file và không quyết định gì — nó chỉ định dạng.
Nhờ vậy test không cần giả lập màn hình.
"""

from __future__ import annotations

from .doctor import FAIL as doctor_fail
from .doctor import OK as doctor_ok
from .doctor import WARN as doctor_warn
from .doctor import DoctorReport
from .end import EndReport
from .session import Briefing, Overview
from .workspace import HANDOFF, STATE

try:
    from .init import InitResult
    from .adr import AdrResult
except ImportError:
    pass

WIDTH = 68

# Ký hiệu mức độ trong báo cáo của `baton doctor`.
DOCTOR_SYMBOLS = {doctor_ok: "✓", doctor_warn: "!", doctor_fail: "✗"}

# Việc bắt buộc khi mở phiên — phải khớp với "Nghi thức MỞ phiên" trong CLAUDE.md.
OPENING_CHECKLIST = (
    "Chạy `python -m pytest -q` — phải xanh trước khi làm việc mới",
    "Tóm tắt trong 3 câu: dự án là gì / đang ở đâu / phiên này làm gì",
    "Chờ chủ dự án xác nhận rồi mới bắt đầu",
)


def _rule(title: str = "") -> str:
    if not title:
        return "─" * WIDTH
    padding = WIDTH - len(title) - 6
    return f"──── {title} " + "─" * max(padding, 0)


def _field(label: str, value: str) -> str:
    return f"  {label:<16} {value}"


def render_overview(overview: Overview) -> str:
    lines = [f"Baton · {overview.root}", ""]

    if overview.last is not None:
        lines.append(_field("Phiên gần nhất", f"{overview.last.label} ({overview.last.date})"))
    else:
        lines.append(_field("Phiên gần nhất", "chưa có phiên nào"))

    lines.append(_field("Phiên tiếp theo", f"s{overview.next_number:02d}"))
    lines.append(_field("Nhật ký", f"{overview.session_count} phiên đã ghi"))
    lines.append(_field("Quyết định", f"{overview.decision_count} ADR"))
    lines.append("")

    if overview.is_healthy:
        lines.append(_field("Tài liệu", "đủ"))
    else:
        lines.append(_field("Tài liệu", f"THIẾU {len(overview.missing)} file"))
        for relative, description in overview.missing:
            lines.append(f"    ✗ {relative} — {description}")

    return "\n".join(lines)


def render_briefing(briefing: Briefing) -> str:
    number = briefing.overview.next_number
    lines = [
        _rule(f"MỞ PHIÊN s{number:02d}"),
        "",
        "Đọc hết phần dưới đây trước khi làm bất cứ việc gì.",
        "",
        _rule(f"TRẠNG THÁI HIỆN TẠI · {STATE}"),
        "",
        briefing.state,
        "",
        _rule(f"BÀN GIAO TỪ PHIÊN TRƯỚC · {HANDOFF}"),
        "",
        briefing.handoff,
        "",
        _rule("VIỆC BẮT BUỘC TRƯỚC KHI BẮT ĐẦU"),
        "",
    ]
    lines.extend(f"  [ ] {item}" for item in OPENING_CHECKLIST)
    lines.append("")
    lines.append(_rule())
    return "\n".join(lines)


def render_workspace_not_found(searched_from) -> str:
    return (
        f"Không tìm thấy dự án Baton nào từ '{searched_from}' trở lên.\n"
        f"Dấu hiệu nhận biết một dự án Baton là file 'docs/CHARTER.md'.\n"
        f"Hãy chuyển vào thư mục dự án rồi chạy lại."
    )


def render_missing_docs(overview: Overview) -> str:
    lines = ["Thiếu tài liệu bắt buộc, chưa mở phiên được:", ""]
    lines.extend(f"  ✗ {relative} — {description}" for relative, description in overview.missing)
    lines.append("")
    lines.append("Tạo đủ các file trên rồi chạy lại.")
    return "\n".join(lines)


def render_error(msg: str) -> str:
    return f"✗ LỖI: {msg}"


def render_success(msg: str) -> str:
    return f"✓ {msg}"


def render_end_report(report: EndReport) -> str:
    label = f"s{report.session_number:02d}" if report.session_number else "?"
    lines = [_rule(f"ĐÓNG PHIÊN {label}"), ""]

    for check in report.checks:
        lines.append(f"  {'✓' if check.passed else '✗'} {check.name}")
        if not check.passed and check.detail:
            lines.append(f"      {check.detail}")

    lines.append("")

    if report.journal_just_created:
        lines.append(f"  Đã tạo sẵn {report.journal_path} — hãy điền vào.")
        lines.append("")

    if report.passed:
        lines.append(f"Phiên {label} đã đủ điều kiện đóng. Chốt lại bằng:")
        lines.append("")
        lines.append("  git add -A")
        lines.append(f'  git commit -m "[{label}][vùng] tóm tắt thay đổi"')
    else:
        remaining = sum(1 for check in report.checks if not check.passed)
        lines.append(f"Còn {remaining} việc chưa xong. Làm xong rồi chạy lại lệnh này.")

    return "\n".join(lines)


def render_init_result(result: 'InitResult') -> str:
    if not result.success:
        return render_error(result.error)
    lines = [
        render_success(f"Đã khởi tạo xong tại {result.path}"),
        "Bạn có thể sửa lại docs/CHARTER.md cho phù hợp với dự án của mình.",
        "Chạy `python -m baton status` để xem trạng thái hiện tại."
    ]
    return "\n".join(lines)


def render_adr_result(result: 'AdrResult') -> str:
    if not result.success:
        return render_error(result.error)
    return render_success(f"Đã tạo {result.path}")


def render_pause_result(result) -> str:
    if not result.success:
        return render_error(result.error)
    return render_success(
        f"Đã tạm dừng phiên. Trạng thái ghi tại {result.path}\n"
        f"Phiên sau sẽ thấy cảnh báo khi chạy `baton start`."
    )


def render_pause_warning(info) -> str:
    """Cảnh báo hiển thị khi baton start phát hiện phiên trước bị tạm dừng."""
    if not info.exists:
        return ""
    lines = [
        _rule("⚠ PHIÊN TRƯỚC BỊ TẠM DỪNG"),
        "",
    ]
    if info.state is not None:
        s = info.state
        lines.append(_field("Phiên", f"s{s.session_number:02d}"))
        lines.append(_field("Thời điểm", s.timestamp))
        lines.append(_field("Đang ở bước", s.current_step))
        if s.dirty_files:
            lines.append(_field("File sửa dở", s.dirty_files))
        if s.tried_and_failed:
            lines.append(_field("Đã thử/thất bại", s.tried_and_failed))
        lines.append(_field("Bước kế tiếp", s.next_step))
    else:
        lines.append("  (File trạng thái tạm dừng bị hỏng, không đọc được chi tiết.)")
    lines.append("")
    lines.append("Hãy tiếp tục từ chỗ phiên trước dừng lại, hoặc chạy `baton end` để đóng hẳn.")
    lines.append("")
    return "\n".join(lines)


def render_doctor_report(report: DoctorReport) -> str:
    """Báo cáo sức khoẻ: một dòng mỗi mục, kèm cách khắc phục khi có vấn đề."""
    lines = [_rule("KHÁM SỔ SÁCH"), ""]

    for finding in report.findings:
        lines.append(f"  [{DOCTOR_SYMBOLS[finding.level]}] {finding.name}")
        if finding.level != doctor_ok and finding.detail:
            lines.append(f"      {finding.detail}")

    lines.append("")

    if report.is_clean:
        lines.append("Sổ sách nhất quán, không có gì phải sửa.")
    else:
        phan = []
        if report.failures:
            phan.append(f"{len(report.failures)} lỗi")
        if report.warnings:
            phan.append(f"{len(report.warnings)} cảnh báo")
        lines.append(f"Phát hiện {' và '.join(phan)}.")
        if not report.failures:
            lines.append("Cảnh báo không chặn việc gì, nhưng để lâu thì sổ sách sẽ lệch hẳn.")

    return "\n".join(lines)


def render_interrupted_warning(info) -> str:
    """Cảnh báo hiển thị khi baton start phát hiện phiên trước bị cắt ngang đột ngột."""
    if not info.is_interrupted:
        return ""
    lines = [
        _rule("⚠ PHIÊN TRƯỚC BỊ CẮT NGANG ĐỘT NGỘT"),
        "",
        "Phát hiện có thay đổi chưa commit nhưng chưa có HANDOFF hay nhật ký mới.",
        "Có thể phiên trước đã cạn token giữa chừng.",
        "",
        _field("Commit cuối", info.last_commit),
        _field("Trạng thái test", info.test_summary),
        "",
        "File đang sửa dở:",
    ]
    lines.extend(f"    - {f}" for f in info.dirty_files)
    lines.append("")
    lines.append("Hãy kiểm tra lại mã nguồn và tiếp tục phiên làm việc.")
    lines.append("")
    return "\n".join(lines)


def render_hook_install_result(result) -> str:
    if not result.success:
        return render_error(result.error)
    if result.already_installed:
        return render_success(f"{result.message} (không thay đổi)")
    return render_success(result.message)


def render_hook_status_result(result) -> str:
    lines = [_rule("TRẠNG THÁI HOOK CLAUDE CODE"), ""]
    lines.append(_field("Cấu hình", str(result.target_path)))
    if result.is_installed:
        lines.append(_field("Trạng thái", "ĐÃ CÀI ĐẶT ✓"))
    else:
        lines.append(_field("Trạng thái", "CHƯA CÀI ĐẶT ✗"))

    if result.commands:
        lines.append("")
        lines.append("Các lệnh SessionStart đang có:")
        for cmd in result.commands:
            lines.append(f"    - {cmd}")
    lines.append("")
    if not result.is_installed:
        lines.append("Chạy `python -m baton hook install` để cài đặt tự động.")
    return "\n".join(lines)


def render_issue_sync_result(result) -> str:
    if not result.success:
        return render_error(f"Đồng bộ GitHub Issues thất bại: {result.error_message}")
    return render_success(
        f"Đã đồng bộ {result.issue_count} issue từ repository '{result.nwo}' vào docs/ISSUES.md."
    )


def render_issue_list(nwo: str, issues: list) -> str:
    if not nwo and not issues:
        return (
            "Chưa có dữ liệu issue local nào.\n"
            "Chạy `python -m baton issue sync` để đồng bộ issue từ GitHub về."
        )

    lines = [_rule(f"GITHUB ISSUES · {nwo or 'Local'}"), ""]
    if not issues:
        lines.append("Hiện không có open issue nào.")
        return "\n".join(lines)

    lines.append(f"Tổng số open issues: {len(issues)}")
    lines.append("")
    for issue in issues:
        lines.append(f"  #{issue.number:<5} {issue.title}")
        lines.append(f"          bởi @{issue.author} ({issue.created_at}) — {issue.html_url}")
    lines.append("")
    return "\n".join(lines)



