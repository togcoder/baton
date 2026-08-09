"""Hành vi của lệnh `baton` nhìn từ phía người dùng."""

from __future__ import annotations

from pathlib import Path

from baton.cli import EXIT_FAIL, EXIT_OK, main
from baton.workspace import HANDOFF, STATE


def test_status_bao_cao_tinh_hinh(project: Path, add_journal, monkeypatch, capsys):
    add_journal("2026-08-09", 1)
    monkeypatch.chdir(project)

    assert main(["status"]) == EXIT_OK

    output = capsys.readouterr().out
    assert "s01" in output
    assert "s02" in output  # phiên tiếp theo
    assert "đủ" in output


def test_khong_co_lenh_thi_coi_nhu_status(project: Path, monkeypatch, capsys):
    monkeypatch.chdir(project)
    assert main([]) == EXIT_OK
    assert "Phiên tiếp theo" in capsys.readouterr().out


def test_status_that_bai_khi_thieu_tai_lieu(project: Path, monkeypatch, capsys):
    (project / STATE).unlink()
    monkeypatch.chdir(project)

    assert main(["status"]) == EXIT_FAIL
    assert STATE in capsys.readouterr().out


def test_start_in_du_boi_canh_cho_phien_moi(project: Path, monkeypatch, capsys):
    (project / STATE).write_text("Đang làm dở lệnh end", encoding="utf-8")
    (project / HANDOFF).write_text("Nhiệm vụ: viết test cho lệnh end", encoding="utf-8")
    monkeypatch.chdir(project)

    assert main(["start"]) == EXIT_OK

    output = capsys.readouterr().out
    assert "Đang làm dở lệnh end" in output
    assert "Nhiệm vụ: viết test cho lệnh end" in output
    assert "MỞ PHIÊN s01" in output
    assert "pytest" in output  # việc bắt buộc trước khi bắt đầu


def test_start_bi_chan_khi_thieu_tai_lieu(project: Path, monkeypatch, capsys):
    (project / HANDOFF).unlink()
    monkeypatch.chdir(project)

    assert main(["start"]) == EXIT_FAIL

    captured = capsys.readouterr()
    assert HANDOFF in captured.err
    assert captured.out == ""


def test_bao_loi_de_hieu_khi_dung_ngoai_du_an(tmp_path: Path, monkeypatch, capsys):
    ngoai = tmp_path / "ngoài-dự-án"
    ngoai.mkdir()
    monkeypatch.chdir(ngoai)

    assert main(["status"]) == EXIT_FAIL
    assert "Không tìm thấy dự án Baton" in capsys.readouterr().err
