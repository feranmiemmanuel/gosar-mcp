from __future__ import annotations

from fastmcp import FastMCP

from gosar_mcp.auth import build_gosar_auth_provider

mcp: FastMCP = FastMCP(
    name="Gosar",
    auth=build_gosar_auth_provider(),
)

from gosar_mcp import tools
