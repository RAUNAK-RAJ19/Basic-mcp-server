from pathlib import Path

import pandas as pd

from nexus_mcp.config import get_settings
from nexus_mcp.security import resolve_workspace_path


def load_csv_from_workspace(relative_path: str) -> tuple[pd.DataFrame, Path]:
    """Load a size-limited CSV from the configured workspace."""
    target = resolve_workspace_path(relative_path)
    if not target.is_file() or target.suffix.lower() != ".csv":
        raise ValueError("Provide an existing .csv file inside the configured workspace.")
    if target.stat().st_size > get_settings().max_file_bytes:
        raise ValueError("CSV exceeds NEXUS_MAX_FILE_BYTES.")
    try:
        frame = pd.read_csv(target)
    except Exception as exc:
        raise ValueError(f"Could not parse CSV: {exc}") from exc
    if frame.empty and len(frame.columns) == 0:
        raise ValueError("CSV contains no columns.")
    return frame, target
