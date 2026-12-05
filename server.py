"""Compatibility entry point for MCP Inspector and simple local launches."""
from nexus_mcp.server import mcp

if __name__ == "__main__":
    mcp.run(transport="stdio")
