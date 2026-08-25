"""Thin async client for calling the Gosar API as the current MCP caller.

Every tool call runs inside a request already authenticated by GosarProvider
(see gosar_mcp/auth.py). `get_access_token()` returns the AccessToken that
GosarTokenVerifier.verify_token() produced -- its `.token` is the *real*
Gosar bearer token (not the FastMCP-issued JWT Claude holds), so we can pass
it straight through as `Authorization: Bearer <token>` on Gosar API calls.
"""

from __future__ import annotations

from typing import Any

import httpx
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token

from gosar_mcp.config import settings


class GosarScopeError(ToolError):
    pass


def _current_gosar_token(required_scope: str | None) -> str:
    access_token = get_access_token()
    if required_scope is not None and required_scope not in (access_token.scopes or []):
        raise GosarScopeError(
            f"This action requires the '{required_scope}' scope, which the "
            "connected Gosar account did not grant. Reconnect and approve it "
            "on the Gosar consent screen."
        )
    return access_token.token


async def gosar_request(
    method: str,
    path: str,
    *,
    required_scope: str | None = None,
    json: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Call `{GOSAR_API_BASE_URL}{path}` as the current authenticated user."""
    token = _current_gosar_token(required_scope)

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.request(
            method,
            f"{settings.gosar_api_base_url}{path}",
            headers={"Authorization": f"Bearer {token}"},
            json=json,
            params=params,
        )

    if response.status_code == 401:
        raise ToolError(
            "Gosar rejected the request as unauthorized. Please reconnect "
            "this connector to Gosar and try again."
        )
    response.raise_for_status()
    if not response.content:
        return {}
    return response.json()
