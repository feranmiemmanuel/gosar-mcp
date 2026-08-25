from gosar_mcp.config import settings
from gosar_mcp.server import mcp

if __name__ == "__main__":
    print(
        f"[gosar-mcp] MCP_PUBLIC_BASE_URL={settings.mcp_public_base_url!r} "
        f"-> allowing Host header {settings.public_host!r} (plus localhost)"
    )
    mcp.run(
        transport="http",
        host=settings.mcp_host,
        port=settings.mcp_port,
        allowed_hosts=[settings.public_host] if settings.public_host else None,
    )
