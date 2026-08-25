"""Environment-driven configuration for the Gosar MCP server."""

from __future__ import annotations

import os
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _optional(name: str, default: str) -> str:
    return os.environ.get(name, default).strip() or default


class Settings:
    """Loaded once at import time; re-import the module to pick up .env changes."""

    gosar_api_base_url: str = _require("GOSAR_API_BASE_URL")
    gosar_client_id: str = _require("GOSAR_CLIENT_ID")
    gosar_scopes: list[str] = _optional(
        "GOSAR_SCOPES", "applications.read applications.write"
    ).split()

    mcp_public_base_url: str = _require("MCP_PUBLIC_BASE_URL")
    gosar_redirect_path: str = _optional("GOSAR_REDIRECT_PATH", "/gosar/callback")

    mcp_host: str = _optional("MCP_HOST", "0.0.0.0")
    mcp_port: int = int(_optional("MCP_PORT", "8100"))

    jwt_signing_key: str = _require("JWT_SIGNING_KEY")

    @property
    def public_host(self) -> str | None:
        """Hostname requests actually arrive on, for FastMCP's Host-header guard."""
        return urlparse(self.mcp_public_base_url).hostname


settings = Settings()
