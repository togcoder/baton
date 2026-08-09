"""Quản lý cài đặt Hook cho các công cụ AI (ví dụ Claude Code).

Module này chỉ tính toán và đọc/ghi file — không in ra màn hình
(xem `docs/ARCHITECTURE.md`, mục "Ranh giới quan trọng").
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .workspace import Workspace

SETTINGS_FILE = ".claude/settings.json"
BATON_COMMAND = "python -m baton start"


@dataclass(frozen=True)
class HookInstallResult:
    """Kết quả lệnh install hook."""

    success: bool
    already_installed: bool
    path: Path
    message: str = ""
    error: str = ""


@dataclass(frozen=True)
class HookStatusResult:
    """Kết quả kiểm tra trạng thái hook."""

    is_installed: bool
    target_path: Path
    commands: list[str] = field(default_factory=list)


def install_hook(workspace: Workspace) -> HookInstallResult:
    """Ghi cấu hình hook SessionStart cho Claude Code vào .claude/settings.json."""
    rel_path = SETTINGS_FILE
    target = workspace.path(rel_path)

    data: dict = {}
    if target.exists():
        try:
            content = workspace.read(rel_path)
            if content.strip():
                data = json.loads(content)
                if not isinstance(data, dict):
                    return HookInstallResult(
                        success=False,
                        already_installed=False,
                        path=target,
                        error=f"File {rel_path} không phải là một đối tượng JSON hợp lệ.",
                    )
        except json.JSONDecodeError as err:
            return HookInstallResult(
                success=False,
                already_installed=False,
                path=target,
                error=f"File {rel_path} bị lỗi định dạng JSON ({err}).",
            )

    hooks = data.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        return HookInstallResult(
            success=False,
            already_installed=False,
            path=target,
            error=f"Thuộc tính 'hooks' trong {rel_path} không phải là đối tượng.",
        )

    session_start_list = hooks.setdefault("SessionStart", [])
    if not isinstance(session_start_list, list):
        return HookInstallResult(
            success=False,
            already_installed=False,
            path=target,
            error=f"Thuộc tính 'SessionStart' trong {rel_path} không phải là danh sách.",
        )

    # Kiểm tra xem đã có command "python -m baton start" chưa
    for item in session_start_list:
        if isinstance(item, dict) and item.get("command") == BATON_COMMAND:
            return HookInstallResult(
                success=True,
                already_installed=True,
                path=target,
                message=f"Hook đã được cài đặt sẵn tại {rel_path}",
            )
        elif isinstance(item, str) and item == BATON_COMMAND:
            return HookInstallResult(
                success=True,
                already_installed=True,
                path=target,
                message=f"Hook đã được cài đặt sẵn tại {rel_path}",
            )

    # Chưa có -> thêm vào
    new_entry = {"type": "command", "command": BATON_COMMAND}
    session_start_list.append(new_entry)

    new_content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    workspace.write(rel_path, new_content)

    return HookInstallResult(
        success=True,
        already_installed=False,
        path=target,
        message=f"Đã cài đặt Hook vào {rel_path}",
    )


def check_hook_status(workspace: Workspace) -> HookStatusResult:
    """Kiểm tra xem hook SessionStart đã được cài đặt trong .claude/settings.json chưa."""
    rel_path = SETTINGS_FILE
    target = workspace.path(rel_path)

    if not target.exists():
        return HookStatusResult(is_installed=False, target_path=target)

    try:
        content = workspace.read(rel_path)
        if not content.strip():
            return HookStatusResult(is_installed=False, target_path=target)
        data = json.loads(content)
        if not isinstance(data, dict):
            return HookStatusResult(is_installed=False, target_path=target)

        hooks = data.get("hooks")
        if not isinstance(hooks, dict):
            return HookStatusResult(is_installed=False, target_path=target)

        session_start_list = hooks.get("SessionStart")
        if not isinstance(session_start_list, list):
            return HookStatusResult(is_installed=False, target_path=target)

        cmds: list[str] = []
        is_installed = False
        for item in session_start_list:
            if isinstance(item, dict) and "command" in item:
                cmd = str(item["command"])
                cmds.append(cmd)
                if cmd == BATON_COMMAND:
                    is_installed = True
            elif isinstance(item, str):
                cmds.append(item)
                if item == BATON_COMMAND:
                    is_installed = True

        return HookStatusResult(
            is_installed=is_installed,
            target_path=target,
            commands=cmds,
        )
    except (json.JSONDecodeError, OSError):
        return HookStatusResult(is_installed=False, target_path=target)
