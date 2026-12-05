import subprocess

from nexus_mcp.config import get_settings


def _git_readonly(*args: str) -> str:
    root = get_settings().workspace
    command = ["git", "-C", str(root), *args]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=15, check=False,
            shell=False, encoding="utf-8", errors="replace",
        )
    except FileNotFoundError as exc:
        raise RuntimeError("Git is not installed or is not on PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError("Git command timed out.") from exc
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed.")
    return result.stdout.strip()


def register_git_tools(mcp) -> None:
    @mcp.tool()
    def git_status() -> str:
        """Show concise Git status for the workspace. Read-only."""
        return _git_readonly("status", "--short", "--branch")

    @mcp.tool()
    def git_recent_commits(limit: int = 10) -> str:
        """Show recent commit history for the workspace. Read-only."""
        if not 1 <= limit <= 50:
            raise ValueError("limit must be between 1 and 50.")
        return _git_readonly("log", f"-{limit}", "--oneline", "--decorate")

    @mcp.tool()
    def git_diff(staged: bool = False) -> str:
        """Show unstaged or staged diff for the workspace. Read-only."""
        args = ["diff", "--no-ext-diff"]
        if staged:
            args.append("--cached")
        return _git_readonly(*args)
