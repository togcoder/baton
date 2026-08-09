"""Đánh số phiên và ảnh chụp tổng quan dự án."""

from __future__ import annotations

from pathlib import Path

from baton.session import journal_entries, last_session, next_session_number, overview
from baton.workspace import JOURNAL_DIR, STATE, Workspace


def test_du_an_moi_bat_dau_tu_phien_1(project: Path):
    assert next_session_number(Workspace.discover(project)) == 1


def test_danh_so_tiep_theo_phien_lon_nhat(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    add_journal("2026-08-10", 2)
    assert next_session_number(Workspace.discover(project)) == 3


def test_danh_so_dua_tren_so_lon_nhat_khong_phai_so_luong_file(project: Path, add_journal):
    """Nếu một file nhật ký bị xoá, phiên sau vẫn không được trùng số cũ."""
    add_journal("2026-08-09", 1)
    add_journal("2026-08-11", 3)
    assert next_session_number(Workspace.discover(project)) == 4


def test_bo_qua_file_sai_khuon_ten(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    (project / JOURNAL_DIR / "ghi-chú-linh-tinh.md").write_text("bỏ qua", encoding="utf-8")
    entries = journal_entries(Workspace.discover(project))
    assert [e.number for e in entries] == [1]


def test_phien_gan_nhat_va_nhan_hien_thi(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    add_journal("2026-08-12", 7)
    entry = last_session(Workspace.discover(project))
    assert entry is not None
    assert entry.label == "s07"
    assert entry.date == "2026-08-12"


def test_tong_quan_du_an_khoe_manh(project: Path, add_journal):
    add_journal("2026-08-09", 1)
    snapshot = overview(Workspace.discover(project))
    assert snapshot.is_healthy
    assert snapshot.session_count == 1
    assert snapshot.next_number == 2


def test_tong_quan_phat_hien_tai_lieu_thieu(project: Path):
    (project / STATE).unlink()
    snapshot = overview(Workspace.discover(project))
    assert not snapshot.is_healthy
    assert [relative for relative, _ in snapshot.missing] == [STATE]
