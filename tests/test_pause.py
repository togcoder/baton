"""Kiểm thử lệnh pause và tích hợp pause/start/end."""

from __future__ import annotations

import json
from pathlib import Path

from baton.cli import EXIT_FAIL, EXIT_OK, main
from baton.pause import PAUSE_FILE


def test_pause_ghi_trang_thai(project: Path, monkeypatch, capsys):
    """pause ghi được file trạng thái .baton/paused.json."""
    monkeypatch.chdir(project)

    rc = main([
        "pause",
        "--step", "Đang refactor module X",
        "--dirty", "baton/x.py",
        "--tried", "Thử cách A nhưng test đỏ",
        "--next", "Thử cách B, sửa hàm foo()",
    ])
    assert rc == EXIT_OK

    out = capsys.readouterr().out
    assert "Đã tạm dừng" in out

    pause_path = project / PAUSE_FILE
    assert pause_path.exists()

    data = json.loads(pause_path.read_text(encoding="utf-8"))
    assert data["current_step"] == "Đang refactor module X"
    assert data["next_step"] == "Thử cách B, sửa hàm foo()"


def test_pause_bat_buoc_step_va_next(project: Path, monkeypatch, capsys):
    """pause từ chối nếu thiếu --step hoặc --next."""
    monkeypatch.chdir(project)
    # argparse sẽ raise SystemExit khi thiếu required arg
    import pytest
    with pytest.raises(SystemExit):
        main(["pause", "--step", "abc"])  # thiếu --next


def test_pause_tu_choi_step_rong(project: Path, monkeypatch, capsys):
    """pause từ chối nếu --step rỗng."""
    monkeypatch.chdir(project)
    rc = main([
        "pause",
        "--step", "   ",
        "--next", "Làm gì đó",
    ])
    assert rc == EXIT_FAIL
    assert "bước nào" in capsys.readouterr().out


def test_start_canh_bao_khi_co_pause(project: Path, monkeypatch, capsys):
    """start hiển thị cảnh báo nếu có file pause."""
    monkeypatch.chdir(project)

    # Tạo file pause
    main([
        "pause",
        "--step", "Viết test cho module Y",
        "--next", "Chạy lại pytest",
    ])
    capsys.readouterr()  # xoá buffer

    rc = main(["start"])
    assert rc == EXIT_OK
    out = capsys.readouterr().out
    assert "TẠM DỪNG" in out
    assert "Viết test cho module Y" in out


def test_end_don_dep_pause(project: Path, monkeypatch, capsys):
    """end xoá file pause khi đóng phiên thành công."""
    monkeypatch.chdir(project)

    import subprocess, sys
    # Tạo pause
    main([
        "pause",
        "--step", "Step X",
        "--next", "Step Y",
    ])
    assert (project / PAUSE_FILE).exists()

    # Mock end checks thành công (để không phải commit thật)
    import baton.end
    from baton.end import EndReport, Check

    def fake_end(workspace):
        return EndReport(
            session_number=4,
            journal_path="docs/journal/2026-08-09-s04.md",
            journal_just_created=False,
            checks=[Check("Test xanh", passed=True)],
        )

    monkeypatch.setattr(baton.end, "run_end_checks", fake_end)
    # Cần re-import trong cli vì cli đã import trước
    import baton.cli
    monkeypatch.setattr(baton.cli, "run_end_checks", fake_end)

    capsys.readouterr()  # xoá buffer
    rc = main(["end"])
    assert rc == EXIT_OK
    assert not (project / PAUSE_FILE).exists()
