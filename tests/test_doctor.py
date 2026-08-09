"""Lệnh `baton doctor` — soi tính nhất quán của sổ sách.

Khác `end`: doctor chỉ báo, không chặn. Cảnh báo không được làm lệnh thất bại,
nếu không thì chẳng ai dám bỏ nó vào CI.
"""

from __future__ import annotations

from pathlib import Path

from baton import doctor
from baton.cli import EXIT_FAIL, EXIT_OK, main
from baton.workspace import HANDOFF, STATE, Workspace

HANDOFF_MAU = "# Bàn giao cho phiên sau\n\n**Từ:** phiên s{number:02d} · 2026-08-09\n"


def muc(report: doctor.DoctorReport, chua: str) -> doctor.Finding:
    """Lấy mục kiểm tra có tên chứa chuỗi cho trước."""
    khop = [f for f in report.findings if chua in f.name]
    assert len(khop) == 1, f"không tìm thấy đúng một mục chứa {chua!r}: {report.findings}"
    return khop[0]


# ── tài liệu bắt buộc ────────────────────────────────────────────────────────


def test_du_tai_lieu_thi_dat(project: Path):
    report = doctor.run_doctor(Workspace.discover(project))
    assert muc(report, "tài liệu bắt buộc").level == doctor.OK


def test_thieu_tai_lieu_la_loi_nang_khong_phai_canh_bao(project: Path):
    (project / STATE).unlink()
    report = doctor.run_doctor(Workspace.discover(project))

    finding = muc(report, "Thiếu")
    assert finding.level == doctor.FAIL
    assert STATE in finding.detail


def test_moi_van_de_chi_bao_mot_lan(project: Path):
    """STATE thiếu: mục 'tài liệu bắt buộc' đã nói rồi, đừng để mục độ dài nhắc lại."""
    (project / STATE).unlink()
    report = doctor.run_doctor(Workspace.discover(project))

    assert len(report.failures) == 1


# ── độ dài STATE ─────────────────────────────────────────────────────────────


def test_state_gon_thi_dat(project: Path):
    report = doctor.run_doctor(Workspace.discover(project))
    assert muc(report, "gọn").level == doctor.OK


def test_state_qua_dai_thi_canh_bao(project: Path):
    dai = "\n".join(f"dòng {i}" for i in range(doctor.STATE_MAX_LINES + 1))
    (project / STATE).write_text(dai, encoding="utf-8")

    report = doctor.run_doctor(Workspace.discover(project))

    finding = muc(report, "quá dài")
    assert finding.level == doctor.WARN
    assert str(doctor.STATE_MAX_LINES) in finding.detail


def test_dung_tran_thi_chua_canh_bao(project: Path):
    vua_du = "\n".join(f"dòng {i}" for i in range(doctor.STATE_MAX_LINES))
    (project / STATE).write_text(vua_du, encoding="utf-8")

    report = doctor.run_doctor(Workspace.discover(project))

    assert muc(report, "gọn").level == doctor.OK


# ── độ mới của HANDOFF ───────────────────────────────────────────────────────


def test_handoff_do_phien_gan_nhat_viet_thi_dat(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    add_journal("2026-08-10", 2)
    (project / HANDOFF).write_text(HANDOFF_MAU.format(number=2), encoding="utf-8")

    report = doctor.run_doctor(Workspace.discover(project))

    assert muc(report, "là của phiên s02").level == doctor.OK


def test_handoff_cu_hon_nhat_ky_thi_canh_bao(project: Path, add_journal):
    """Có phiên kết thúc mà quên viết đè bàn giao — phiên sau sẽ nhận nhầm việc."""
    add_journal("2026-08-09", 1)
    add_journal("2026-08-10", 2)
    add_journal("2026-08-11", 3)
    (project / HANDOFF).write_text(HANDOFF_MAU.format(number=1), encoding="utf-8")

    report = doctor.run_doctor(Workspace.discover(project))

    finding = muc(report, "đã cũ")
    assert finding.level == doctor.WARN
    assert "s03" in finding.detail


def test_khong_doc_duoc_phien_viet_handoff_thi_canh_bao(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    (project / HANDOFF).write_text("# Bàn giao\n\nquên ghi phiên nào viết\n", encoding="utf-8")

    report = doctor.run_doctor(Workspace.discover(project))

    assert muc(report, "Không đọc được").level == doctor.WARN


def test_chua_co_phien_nao_thi_khong_soi_do_moi_handoff(project: Path):
    """Dự án vừa `baton init` chưa có nhật ký — không có gì để so, đừng kêu."""
    report = doctor.run_doctor(Workspace.discover(project))
    assert muc(report, "chưa có gì để so").level == doctor.OK


def test_chi_doc_phan_dau_handoff(project: Path, add_journal):
    """Chữ 'phiên sNN' nằm trong phần thân không được làm nhiễu kết quả."""
    add_journal("2026-08-09", 2)
    noi_dung = HANDOFF_MAU.format(number=2) + "\n" * 20 + "nhắc lại phiên s99 đã làm gì\n"
    (project / HANDOFF).write_text(noi_dung, encoding="utf-8")

    assert doctor.handoff_session_number(Workspace.discover(project)) == 2


# ── nhật ký nhảy số ──────────────────────────────────────────────────────────


def test_nhat_ky_lien_mach_thi_dat(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    add_journal("2026-08-10", 2)

    report = doctor.run_doctor(Workspace.discover(project))

    assert muc(report, "liền mạch").level == doctor.OK


def test_nhat_ky_nhay_so_thi_canh_bao_va_neu_dich_danh(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    add_journal("2026-08-11", 3)
    add_journal("2026-08-13", 5)

    report = doctor.run_doctor(Workspace.discover(project))

    finding = muc(report, "nhảy số")
    assert finding.level == doctor.WARN
    assert "s02" in finding.name and "s04" in finding.name


def test_tim_so_phien_bi_thieu():
    assert doctor.missing_session_numbers([1, 2, 3]) == []
    assert doctor.missing_session_numbers([1, 3]) == [2]
    assert doctor.missing_session_numbers([2, 5]) == [1, 3, 4]
    assert doctor.missing_session_numbers([]) == []


# ── nhìn từ phía người dùng ──────────────────────────────────────────────────


def test_lenh_doctor_bao_sach_khi_moi_thu_on(project: Path, add_journal, monkeypatch, capsys):
    add_journal("2026-08-09", 1)
    (project / HANDOFF).write_text(HANDOFF_MAU.format(number=1), encoding="utf-8")
    monkeypatch.chdir(project)

    assert main(["doctor"]) == EXIT_OK

    output = capsys.readouterr().out
    assert "KHÁM SỔ SÁCH" in output
    assert "[✓]" in output
    assert "không có gì phải sửa" in output


def test_canh_bao_khong_lam_lenh_that_bai(project: Path, add_journal, monkeypatch, capsys):
    """Doctor phải bỏ vào CI được mà không kêu ầm ĩ vì mấy cảnh báo nhỏ."""
    add_journal("2026-08-09", 1)
    add_journal("2026-08-11", 3)
    monkeypatch.chdir(project)

    assert main(["doctor"]) == EXIT_OK

    output = capsys.readouterr().out
    assert "[!]" in output
    assert "cảnh báo" in output


def test_loi_that_thi_lenh_that_bai(project: Path, monkeypatch, capsys):
    (project / STATE).unlink()
    monkeypatch.chdir(project)

    assert main(["doctor"]) == EXIT_FAIL

    output = capsys.readouterr().out
    assert "[✗]" in output
    assert "lỗi" in output
