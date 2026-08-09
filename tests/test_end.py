"""Cửa gác đóng phiên.

Nguyên tắc được kiểm chứng ở đây: **hỏng thì chặn, không cho qua.**
Một cửa gác lặng lẽ mở khi gặp sự cố còn tệ hơn là không có cửa gác nào.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

from baton import end
from baton.cli import EXIT_FAIL, EXIT_OK, main
from baton.workspace import HANDOFF, STATE, Workspace

JOURNAL_HOM_NAY = f"docs/journal/{date.today().isoformat()}-s01.md"

NHAT_KY_DA_DIEN = """# Phiên s01

## Đã làm
- Viết lệnh end

## Hỏng ở đâu
- Quên dùng sys.executable

## Học được
- Cửa gác hỏng thì phải chặn
"""


@pytest.fixture
def gia_lap_git(monkeypatch):
    """Giả lập git. Mặc định mọi file đều đã bị sửa trong phiên."""

    def dat(sach: tuple[str, ...] = ()) -> None:
        def _status(_workspace, relative: str) -> str:
            return "" if relative in sach else f" M {relative}"

        monkeypatch.setattr(end, "_git_status", _status)

    dat()
    return dat


@pytest.fixture
def test_luon_xanh(monkeypatch):
    monkeypatch.setattr(end, "run_tests", lambda _workspace: True)


# ── phát hiện nhật ký chưa điền ──────────────────────────────────────────────


def test_nhan_ra_muc_con_nguyen_khuon_mau():
    khuon_mau = end.JOURNAL_TEMPLATE.read_text(encoding="utf-8")
    assert end.unfilled_sections(khuon_mau) == [
        "Đã làm",
        "Hỏng ở đâu",
        "Học được",
        "Quyết định trong phiên",
    ]


def test_nhat_ky_da_dien_thi_khong_con_muc_trong():
    assert end.unfilled_sections(NHAT_KY_DA_DIEN) == []


# ── cửa gác ──────────────────────────────────────────────────────────────────


def test_chan_khi_nhat_ky_van_la_khuon_mau_rong(project: Path, gia_lap_git, test_luon_xanh):
    """Lỗi cũ: chạy lần hai là cho qua dù nhật ký chưa điền chữ nào."""
    workspace = Workspace.discover(project)

    lan_dau = end.run_end_checks(workspace)
    assert lan_dau.journal_just_created
    assert not lan_dau.passed

    lan_hai = end.run_end_checks(workspace)
    assert not lan_hai.journal_just_created
    assert not lan_hai.passed, "nhật ký rỗng vẫn phải bị chặn ở lần chạy thứ hai"


def test_cho_qua_khi_da_lam_du(project: Path, gia_lap_git, test_luon_xanh):
    (project / JOURNAL_HOM_NAY).write_text(NHAT_KY_DA_DIEN, encoding="utf-8")
    report = end.run_end_checks(Workspace.discover(project))
    assert report.passed
    assert report.session_number == 1


def test_chan_khi_chua_cap_nhat_state(project: Path, gia_lap_git, test_luon_xanh):
    (project / JOURNAL_HOM_NAY).write_text(NHAT_KY_DA_DIEN, encoding="utf-8")
    gia_lap_git(sach=(STATE,))

    report = end.run_end_checks(Workspace.discover(project))

    assert not report.passed
    hong = [check.name for check in report.checks if not check.passed]
    assert hong == [f"Đã cập nhật {STATE}"]


def test_chan_khi_chua_viet_de_handoff(project: Path, gia_lap_git, test_luon_xanh):
    (project / JOURNAL_HOM_NAY).write_text(NHAT_KY_DA_DIEN, encoding="utf-8")
    gia_lap_git(sach=(HANDOFF,))

    report = end.run_end_checks(Workspace.discover(project))

    assert not report.passed
    assert any(HANDOFF in check.name for check in report.checks if not check.passed)


def test_chan_khi_test_do(project: Path, gia_lap_git, monkeypatch):
    (project / JOURNAL_HOM_NAY).write_text(NHAT_KY_DA_DIEN, encoding="utf-8")
    monkeypatch.setattr(end, "run_tests", lambda _workspace: False)

    report = end.run_end_checks(Workspace.discover(project))

    assert not report.passed
    assert report.checks[0].name == "Test xanh"


def test_khong_hoi_duoc_git_thi_chan_chu_khong_cho_qua(
    project: Path, monkeypatch, test_luon_xanh
):
    """Lỗi cũ: git lỗi -> coi như 'đã sửa rồi' -> tắt lặng lẽ cả hai cửa gác."""

    def _no_git(_workspace, _relative):
        raise end.GitUnavailable("không tìm thấy git")

    monkeypatch.setattr(end, "_git_status", _no_git)

    report = end.run_end_checks(Workspace.discover(project))

    assert not report.passed
    assert "git" in report.checks[0].detail.lower()


def test_thieu_khuon_mau_thi_chan_chu_khong_roi_xuong_thanh_cong(
    project: Path, gia_lap_git, test_luon_xanh, monkeypatch
):
    """Lỗi cũ: thiếu file mẫu -> luồng rơi thẳng xuống 'đã đủ điều kiện đóng'."""
    monkeypatch.setattr(end, "JOURNAL_TEMPLATE", project / "không-tồn-tại.md")

    report = end.run_end_checks(Workspace.discover(project))

    assert not report.passed


# ── chạy đúng trình Python, đúng thư mục ─────────────────────────────────────


def test_chay_pytest_bang_python_dang_chay_tai_goc_du_an(project: Path, monkeypatch):
    """Lỗi cũ: gọi chuỗi "python" -> trúng bản Python khác trên máy."""
    da_goi = {}

    def fake_run(cmd, **kwargs):
        da_goi["cmd"] = cmd
        da_goi["cwd"] = kwargs.get("cwd")

        class Result:
            returncode = 0

        return Result()

    monkeypatch.setattr(end.subprocess, "run", fake_run)
    workspace = Workspace.discover(project)

    assert end.run_tests(workspace) is True
    assert da_goi["cmd"][0] == sys.executable
    assert da_goi["cwd"] == workspace.root


def test_khong_co_test_nao_van_dong_duoc_phien(project: Path, monkeypatch):
    """Dự án vừa `baton init` chưa có test nào — đừng chặn vĩnh viễn."""

    def fake_run(_cmd, **_kwargs):
        class Result:
            returncode = end.PYTEST_NO_TESTS

        return Result()

    monkeypatch.setattr(end.subprocess, "run", fake_run)
    assert end.run_tests(Workspace.discover(project)) is True


# ── nhìn từ phía người dùng ──────────────────────────────────────────────────


def test_lenh_end_bao_ro_con_thieu_gi(
    project: Path, gia_lap_git, test_luon_xanh, monkeypatch, capsys
):
    monkeypatch.chdir(project)

    assert main(["end"]) == EXIT_FAIL

    output = capsys.readouterr().out
    assert "ĐÓNG PHIÊN s01" in output
    assert "Đã làm" in output  # nêu đích danh mục còn trống
    assert "chưa xong" in output


def test_lenh_end_thanh_cong_thi_goi_y_commit(
    project: Path, gia_lap_git, test_luon_xanh, monkeypatch, capsys
):
    (project / JOURNAL_HOM_NAY).write_text(NHAT_KY_DA_DIEN, encoding="utf-8")
    monkeypatch.chdir(project)

    assert main(["end"]) == EXIT_OK

    output = capsys.readouterr().out
    assert "đã đủ điều kiện đóng" in output
    assert "[s01][vùng]" in output
