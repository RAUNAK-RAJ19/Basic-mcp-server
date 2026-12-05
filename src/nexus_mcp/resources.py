import json

from nexus_mcp import __version__
from nexus_mcp.config import get_settings


def register_resources(mcp) -> None:
    @mcp.resource("nexus://server/info")
    def server_info() -> str:
        """Describe this Nexus MCP server and its configured workspace."""
        settings = get_settings()
        return json.dumps({
            "name": settings.name,
            "version": __version__,
            "workspace": str(settings.workspace),
            "capabilities": ["tools", "resources", "prompts", "stdio", "streamable-http"],
        }, indent=2)

    @mcp.resource("nexus://workspace/guide")
    def workspace_guide() -> str:
        """Explain the workspace boundary and file-operation safety rules."""
        return (
            "Nexus workspace guide\\n"
            "All file tools are restricted to NEXUS_WORKSPACE. Absolute paths and "
            "path traversal outside that directory are rejected. File writes and "
            "web fetching are disabled by default and require explicit environment "
            "configuration. Terminal command execution is intentionally not exposed."
        )
