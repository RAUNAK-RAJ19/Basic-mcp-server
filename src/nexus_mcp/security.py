from pathlib import Path

from nexus_mcp.config import get_settings


class WorkspaceViolation(ValueError):
    """Raised when a path escapes the configured workspace."""


def resolve_workspace_path(relative_path: str) -> Path:
    """Resolve a user-supplied relative path strictly inside the workspace."""
    if not relative_path or "\x00" in relative_path:
        raise WorkspaceViolation("A valid relative path is required.")

    candidate = Path(relative_path)
    if candidate.is_absolute():
        raise WorkspaceViolation("Absolute paths are not allowed.")

    root = get_settings().workspace.resolve()
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise WorkspaceViolation("Path escapes the configured workspace.") from exc
    return resolved
