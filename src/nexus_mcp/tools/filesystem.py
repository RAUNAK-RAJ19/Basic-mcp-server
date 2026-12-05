from pathlib import Path

from nexus_mcp.config import get_settings
from nexus_mcp.security import WorkspaceViolation, resolve_workspace_path


def register_filesystem_tools(mcp) -> None:
    @mcp.tool()
    def workspace_list(path: str = ".") -> list[dict[str, str | bool]]:
        """List files and directories inside the configured workspace."""
        target = resolve_workspace_path(path)
        if not target.exists():
            raise FileNotFoundError(f"Path does not exist: {path}")
        if not target.is_dir():
            raise ValueError("The requested path is not a directory.")
        entries = []
        for item in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            entries.append({
                "name": item.name,
                "path": item.relative_to(get_settings().workspace).as_posix(),
                "is_directory": item.is_dir(),
            })
        return entries

    @mcp.tool()
    def workspace_read_file(path: str) -> str:
        """Read a UTF-8 text file from the configured workspace."""
        target = resolve_workspace_path(path)
        if not target.is_file():
            raise FileNotFoundError(f"File not found: {path}")
        if target.stat().st_size > get_settings().max_file_bytes:
            raise ValueError("File exceeds the configured read-size limit.")
        return target.read_text(encoding="utf-8")

    @mcp.tool()
    def workspace_write_file(path: str, content: str) -> dict[str, str | int]:
        """Create or overwrite a UTF-8 text file. Disabled unless NEXUS_ALLOW_FILE_WRITES=true."""
        settings = get_settings()
        if not settings.allow_file_writes:
            raise PermissionError("File writes are disabled. Set NEXUS_ALLOW_FILE_WRITES=true to enable.")
        target = resolve_workspace_path(path)
        if len(content.encode("utf-8")) > settings.max_file_bytes:
            raise ValueError("Content exceeds the configured write-size limit.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"path": target.relative_to(settings.workspace).as_posix(), "bytes_written": target.stat().st_size}

    @mcp.tool()
    def workspace_search(query: str, path: str = ".", max_results: int = 50) -> list[dict[str, str | int]]:
        """Search UTF-8 text files for a literal, case-insensitive string."""
        if not query:
            raise ValueError("Search query cannot be empty.")
        if not 1 <= max_results <= 200:
            raise ValueError("max_results must be between 1 and 200.")
        base = resolve_workspace_path(path)
        if not base.exists():
            raise FileNotFoundError(path)
        candidates = [base] if base.is_file() else base.rglob("*")
        matches = []
        for file_path in candidates:
            if len(matches) >= max_results:
                break
            if not file_path.is_file() or file_path.stat().st_size > get_settings().max_file_bytes:
                continue
            try:
                for line_no, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), 1):
                    if query.casefold() in line.casefold():
                        matches.append({
                            "path": file_path.relative_to(get_settings().workspace).as_posix(),
                            "line": line_no,
                            "text": line[:500],
                        })
                        if len(matches) >= max_results:
                            break
            except (UnicodeDecodeError, OSError):
                continue
        return matches
