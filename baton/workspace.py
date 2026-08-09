"""Tìm và đọc không gian làm việc của một dự án Baton.

Đây là nơi *duy nhất* biết dự án nằm ở đâu trên đĩa và các tài liệu tên là gì.
Module này không in ra màn hình và không chứa logic nghiệp vụ — xem
`docs/ARCHITECTURE.md`, mục "Ranh giới quan trọng".
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

RULES = "CLAUDE.md"
CHARTER = "docs/CHARTER.md"
ARCHITECTURE = "docs/ARCHITECTURE.md"
STATE = "docs/STATE.md"
HANDOFF = "docs/HANDOFF.md"
BACKLOG = "docs/BACKLOG.md"
ISSUES = "docs/ISSUES.md"

DECISIONS_DIR = "docs/decisions"
JOURNAL_DIR = "docs/journal"

# Sự hiện diện của file này đánh dấu gốc dự án.
MARKER = CHARTER

# Tài liệu bắt buộc, kèm mô tả dùng khi báo thiếu.
REQUIRED_DOCS: dict[str, str] = {
    RULES: "luật chơi cho mọi phiên",
    CHARTER: "hiến pháp dự án",
    ARCHITECTURE: "bản đồ hệ thống",
    STATE: "trạng thái hiện tại",
    HANDOFF: "bàn giao cho phiên sau",
}


class WorkspaceNotFound(Exception):
    """Không tìm thấy dự án Baton nào từ thư mục đang đứng trở lên."""

    def __init__(self, searched_from: Path) -> None:
        super().__init__(str(searched_from))
        self.searched_from = searched_from


@dataclass(frozen=True)
class Workspace:
    """Một dự án Baton trên đĩa."""

    root: Path

    @classmethod
    def discover(cls, start: Path | None = None) -> "Workspace":
        """Đi ngược lên cây thư mục cho tới khi gặp file đánh dấu."""
        current = (start or Path.cwd()).resolve()
        for candidate in (current, *current.parents):
            if (candidate / MARKER).is_file():
                return cls(root=candidate)
        raise WorkspaceNotFound(current)

    def path(self, relative: str) -> Path:
        return self.root / relative

    def exists(self, relative: str) -> bool:
        return self.path(relative).exists()

    def read(self, relative: str) -> str:
        """Đọc một tài liệu. Luôn UTF-8 — Windows mặc định khác và sẽ hỏng dấu."""
        return self.path(relative).read_text(encoding="utf-8")

    def write(self, relative: str, content: str) -> None:
        target = self.path(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def missing_docs(self) -> list[tuple[str, str]]:
        """Các tài liệu bắt buộc còn thiếu, dạng (đường dẫn, mô tả)."""
        return [(rel, desc) for rel, desc in REQUIRED_DOCS.items() if not self.exists(rel)]

    def decision_files(self) -> list[Path]:
        directory = self.path(DECISIONS_DIR)
        if not directory.is_dir():
            return []
        return sorted(directory.glob("ADR-*.md"))

    def journal_files(self) -> list[Path]:
        directory = self.path(JOURNAL_DIR)
        if not directory.is_dir():
            return []
        return sorted(directory.glob("*.md"))
