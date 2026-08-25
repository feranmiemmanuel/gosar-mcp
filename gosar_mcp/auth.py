"""Gosar OAuth 2.0 + PKCE integration.

Gosar issues opaque bearer tokens (no JWT/JWKS) and does not support Dynamic
Client Registration, so this server sits between Claude (an MCP client) and
Gosar as an OAuth *proxy*:

- Toward Claude, this server IS an OAuth authorization server: it handles
  DCR-style client registration and issues its own short-lived JWTs.
- Toward Gosar, this server IS the single, pre-registered OAuth client
  (public, PKCE-only, per §7.1 of the integration guide) and performs the
  real Authorization Code + PKCE exchange described in the guide.

`fastmcp.server.auth.oauth_proxy.OAuthProxy` implements exactly this bridge
pattern (see also its GitHubProvider/GoogleProvider). It stores the real
Gosar tokens encrypted at rest, maps them to the JWT it hands Claude, and
transparently refreshes them. Tool code never sees the FastMCP JWT — it gets
the real Gosar access token back via `verify_token()`'s returned `AccessToken`
(see gosar_mcp/gosar_client.py).
"""

from __future__ import annotations

import httpx
from fastmcp.server.auth import TokenVerifier
from fastmcp.server.auth.auth import AccessToken
from fastmcp.server.auth.oauth_proxy import OAuthProxy

from gosar_mcp.config import settings

USERINFO_PATH = "/oauth/userinfo"


class GosarTokenVerifier(TokenVerifier):
    """Verifies a Gosar access token by calling GET /oauth/userinfo (§4.4).

    Gosar's tokens are opaque, so "verification" means asking Gosar whether
    the token is still live and what it's scoped to -- there's no local
    signature check to perform.
    """

    def __init__(self, *, required_scopes: list[str] | None = None, timeout_seconds: int = 10):
        super().__init__(required_scopes=required_scopes)
        self.timeout_seconds = timeout_seconds

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.get(
                    f"{settings.gosar_api_base_url}{USERINFO_PATH}",
                    headers={"Authorization": f"Bearer {token}"},
                )
        except httpx.RequestError:
            return None

        if response.status_code != 200:
            return None

        data = response.json()
        scopes = data.get("scopes", [])

        if self.required_scopes:
            if not set(self.required_scopes).issubset(set(scopes)):
                return None

        return AccessToken(
            token=token,
            client_id=data.get("client_id", settings.gosar_client_id),
            scopes=scopes,
            expires_at=None,
            claims={
                "sub": data.get("sub"),
                "email": data.get("email"),
                "name": data.get("name"),
                "email_verified": data.get("email_verified"),
            },
        )


def build_gosar_auth_provider() -> OAuthProxy:
    token_verifier = GosarTokenVerifier(required_scopes=None)

    return OAuthProxy(
        upstream_authorization_endpoint=f"{settings.gosar_api_base_url}/oauth/authorize",
        upstream_token_endpoint=f"{settings.gosar_api_base_url}/oauth/token",
        upstream_revocation_endpoint=f"{settings.gosar_api_base_url}/oauth/revoke",
        upstream_client_id=settings.gosar_client_id,
        upstream_client_secret=None,
        token_verifier=token_verifier,
        base_url=settings.mcp_public_base_url,
        redirect_path=settings.gosar_redirect_path,
        valid_scopes=settings.gosar_scopes,
        forward_pkce=True,
        jwt_signing_key=settings.jwt_signing_key,
    )
