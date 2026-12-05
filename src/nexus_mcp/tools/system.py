import platform
import shutil
import sys
from pathlib import Path

from nexus_mcp.config import get_settings


def register_system_tools(mcp) -> None:
    @mcp.tool()
    def system_information() -> dict[str, str | int | bool]:
        """Return basic runtime and platform information; does not expose environment secrets."""
        disk = shutil.disk_usage(get_settings().workspace)
        return {
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "architecture": platform.machine(),
            "cpu_count": __import__("os").cpu_count() or 1,
            "workspace": str(get_settings().workspace),
            "disk_free_bytes": disk.free,
        }

    @mcp.tool()
    def workspace_summary() -> dict[str, int]:
        """Count files and directories in the configured workspace."""
        root = get_settings().workspace
        files = directories = total_bytes = 0
        for item in root.rglob("*"):
            if item.is_symlink():
                continue
            if item.is_dir():
                directories += 1
            elif item.is_file():
                files += 1
                total_bytes += item.stat().st_size
        return {"files": files, "directories": directories, "total_bytes": total_bytes}
