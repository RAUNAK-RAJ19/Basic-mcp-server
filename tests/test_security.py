from pathlib import Path

import pytest

from nexus_mcp.security import WorkspaceViolation, resolve_workspace_path


def test_resolve_path_stays_inside_workspace(tmp_path, monkeypatch):
    from nexus_mcp.config import get_settings
    get_settings.cache_clear()
    monkeypatch.setenv("NEXUS_WORKSPACE", str(tmp_path))
    get_settings.cache_clear()
    result = resolve_workspace_path("notes/readme.txt")
    assert result == (Path(tmp_path) / "notes" / "readme.txt").resolve()


def test_reject_parent_traversal(tmp_path, monkeypatch):
    from nexus_mcp.config import get_settings
    monkeypatch.setenv("NEXUS_WORKSPACE", str(tmp_path))
    get_settings.cache_clear()
    with pytest.raises(WorkspaceViolation):
        resolve_workspace_path("../outside.txt")
    get_settings.cache_clear()
