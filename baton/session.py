"""Vòng đời một phiên làm việc: đánh số, tổng quan, bối cảnh mở phiên.

Module này chỉ tính toán và trả về dữ liệu — nó không in ra màn hình.
Việc biến dữ liệu thành chữ là của `baton/render.py`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .workspace import HANDOFF, STATE, Workspace

# Tên file nhật ký: 2026-08-09-s01.md
JOURNAL_NAME = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})-s(?P<number>\d+)\.md$")


@dataclass(frozen=True)
class JournalEntry:
    """Một phiên đã kết thúc, suy ra từ tên file nhật ký."""

    path: Path
    date: str
    number: int

    @property
    def label(self) -> str:
        return f"s{self.number:02d}"


def parse_journal_name(path: Path) -> JournalEntry | None:
    """Trả về None nếu tên file không đúng khuôn — file lạ thì bỏ qua, không nổ."""
    match = JOURNAL_NAME.match(path.name)
    if match is None:
        return None
    return JournalEntry(
        path=path,
        date=match.group("date"),
        number=int(match.group("number")),
    )


def journal_entries(workspace: Workspace) -> list[JournalEntry]:
    entries = (parse_journal_name(p) for p in workspace.journal_files())
    return sorted((e for e in entries if e is not None), key=lambda e: e.number)


def last_session(workspace: Workspace) -> JournalEntry | None:
    entries = journal_entries(workspace)
    return entries[-1] if entries else None


def next_session_number(workspace: Workspace) -> int:
    """Số hiệu phiên kế tiếp. Dựa trên số lớn nhất đã có, không phải số lượng file."""
    last = last_session(workspace)
    return last.number + 1 if last else 1


@dataclass(frozen=True)
class Overview:
    """Ảnh chụp nhanh tình trạng dự án."""

    root: Path
    missing: list[tuple[str, str]]
    decision_count: int
    session_count: int
    last: JournalEntry | None
    next_number: int

    @property
    def is_healthy(self) -> bool:
        return not self.missing


def overview(workspace: Workspace) -> Overview:
    entries = journal_entries(workspace)
    return Overview(
        root=workspace.root,
        missing=workspace.missing_docs(),
        decision_count=len(workspace.decision_files()),
        session_count=len(entries),
        last=entries[-1] if entries else None,
        next_number=entries[-1].number + 1 if entries else 1,
    )


@dataclass(frozen=True)
class Briefing:
    """Toàn bộ bối cảnh một model cần để mở phiên mà không phải hỏi lại gì."""

    overview: Overview
    state: str
    handoff: str


def briefing(workspace: Workspace) -> Briefing:
    return Briefing(
        overview=overview(workspace),
        state=workspace.read(STATE).strip(),
        handoff=workspace.read(HANDOFF).strip(),
    )
