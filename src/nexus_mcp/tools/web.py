import ipaddress
import socket
from urllib.parse import urlparse

import httpx

from nexus_mcp.config import get_settings


def _validate_public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS URLs are accepted.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials in URLs are not allowed.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ValueError("Hostname could not be resolved.") from exc
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if not ip.is_global:
            raise ValueError("Requests to private, loopback, link-local or reserved IPs are blocked.")


def register_web_tools(mcp) -> None:
    @mcp.tool()
    def fetch_public_text(url: str, max_chars: int = 12000) -> dict[str, str | int]:
        """Fetch text from a public HTTPS URL. Disabled by default; redirects are not followed."""
        if not get_settings().allow_http_fetch:
            raise PermissionError("Web fetching is disabled. Set NEXUS_ALLOW_HTTP_FETCH=true to enable.")
        if not 100 <= max_chars <= 30000:
            raise ValueError("max_chars must be between 100 and 30000.")
        _validate_public_url(url)
        timeout = httpx.Timeout(10.0, connect=5.0)
        with httpx.Client(timeout=timeout, follow_redirects=False, headers={"User-Agent": "NexusMCP/0.1"}) as client:
            response = client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if not any(kind in content_type.lower() for kind in ("text/", "json", "xml")):
                raise ValueError(f"Unsupported content type: {content_type}")
            body = response.text
            return {"url": url, "status_code": response.status_code, "content_type": content_type, "text": body[:max_chars]}
