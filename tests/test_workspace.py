"""Tìm gốc dự án và kiểm tra tài liệu bắt buộc."""

from __future__ import annotations

from pathlib import Path

import pytest

from baton.workspace import CHARTER, STATE, Workspace, WorkspaceNotFound


def test_tim_thay_goc_du_an_tu_chinh_no(project: Path):
    assert Workspace.discover(project).root == project.resolve()


def test_tim_thay_goc_du_an_tu_thu_muc_con_sau(project: Path):
    nested = project / "src" / "baton" / "sâu" / "hơn"
    nested.mkdir(parents=True)
    assert Workspace.discover(nested).root == project.resolve()


def test_bao_loi_khi_khong_co_du_an(tmp_path: Path):
    trong = tmp_path / "thư-mục-trống"
    trong.mkdir()
    with pytest.raises(WorkspaceNotFound):
        Workspace.discover(trong)


def test_du_tai_lieu_thi_khong_bao_thieu(project: Path):
    assert Workspace.discover(project).missing_docs() == []


def test_bao_dung_tai_lieu_bi_thieu(project: Path):
    (project / STATE).unlink()
    missing = Workspace.discover(project).missing_docs()
    assert [relative for relative, _ in missing] == [STATE]
    # Kèm mô tả tiếng Việt để người không đọc code vẫn hiểu thiếu gì.
    assert missing[0][1]


def test_doc_ghi_giu_nguyen_dau_tieng_viet(project: Path):
    workspace = Workspace.discover(project)
    workspace.write("docs/thử.md", "Bàn giao — phiên trước đã thử và thất bại")
    assert "thất bại" in workspace.read("docs/thử.md")


def test_file_danh_dau_la_charter(project: Path):
    (project / CHARTER).unlink()
    with pytest.raises(WorkspaceNotFound):
        Workspace.discover(project)
