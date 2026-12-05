import argparse

from nexus_mcp.config import get_settings
from nexus_mcp.server import mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Nexus MCP server")
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        settings = get_settings()
        mcp.run(
            transport="streamable-http",
            host=settings.http_host,
            port=settings.http_port,
            streamable_http_path="/mcp",
        )


if __name__ == "__main__":
    main()
