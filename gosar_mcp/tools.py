"""MCP tools exposed to Claude.

NOTE: the integration guide only specifies the OAuth layer (§1-7), not the
Gosar Applications REST API's exact paths/payload shape. The endpoints below
(`/applications`, `/applications/{id}`) are placeholders following the
obvious REST shape implied by the `applications.read` / `applications.write`
scope names -- confirm the real paths/schemas with the Gosar team and adjust
`gosar_mcp/gosar_client.py` call sites here accordingly.
"""

from __future__ import annotations

from typing import Any

from fastmcp.server.dependencies import get_access_token
from fastmcp.utilities.logging import get_logger

from gosar_mcp.gosar_client import gosar_request
from gosar_mcp.server import mcp

logger = get_logger(__name__)


@mcp.tool
async def whoami() -> dict[str, Any]:
    """Show which Gosar account this connector is currently authenticated as."""
    access_token = get_access_token()
    return {
        **(access_token.claims or {}),
        "scopes": access_token.scopes,
    }


@mcp.tool
async def list_countries() -> dict[str, Any]:
    """List the countries Gosar supports (for country_id in create_application)."""
    logger.info("list_countries: calling Gosar...")
    result = await gosar_request("GET", "/api/utility/countries")
    logger.info("list_countries: got %r", result)
    return result


@mcp.tool
async def list_service_types(country_id: str) -> dict[str, Any]:
    """List the service types Gosar offers for a given country (for service_type_id in create_application)."""
    result = await gosar_request(
        "GET", "/api/users/service-types", params={"country_id": country_id}
    )
    return result


@mcp.tool
async def list_applications() -> dict[str, Any]:
    """List the connected user's company applications (KYB filings) on Gosar."""
    result = await gosar_request("GET", "/api/users/applications", required_scope="applications.read")
    return result


@mcp.tool
async def get_application(application_id: str) -> dict[str, Any]:
    """Fetch a single company application (KYB filing) by ID."""
    return await gosar_request(
        "GET", f"/api/users/applications/{application_id}", required_scope="applications.read"
    )


@mcp.tool
async def create_application(
    service_type_id: str,
    country_id: str,
    company_name_1: str,
    company_type: str,
    nature_of_business: str,
    business_description: str,
    registered_address: str,
    town_or_city: str,
    state: str,
    head_office_address: str,
    head_office_town_or_city: str,
    head_office_state: str,
    company_email: str,
    company_phone_number: str,
    total_share_capital: float,
    share_capital_currency: str,
    company_name_2: str | None = None,
    company_name_3: str | None = None,
    registered_address_line_2: str | None = None,
    head_office_address_line_2: str | None = None,
) -> dict[str, Any]:
    """Start a new company application (KYB filing) with its company information.

    This is step one of the Gosar application flow (POST
    /api/users/applications/company-information) -- it creates the
    application and records its company-information section.
    """
    body: dict[str, Any] = {
        "service_type_id": service_type_id,
        "country_id": country_id,
        "company_name_1": company_name_1,
        "company_name_2": company_name_2,
        "company_name_3": company_name_3,
        "company_type": company_type,
        "nature_of_business": nature_of_business,
        "business_description": business_description,
        "registered_address": registered_address,
        "registered_address_line_2": registered_address_line_2,
        "town_or_city": town_or_city,
        "state": state,
        "head_office_address": head_office_address,
        "head_office_address_line_2": head_office_address_line_2,
        "head_office_town_or_city": head_office_town_or_city,
        "head_office_state": head_office_state,
        "company_email": company_email,
        "company_phone_number": company_phone_number,
        "total_share_capital": total_share_capital,
        "share_capital_currency": share_capital_currency,
    }
    body = {k: v for k, v in body.items() if v is not None}
    return await gosar_request(
        "POST",
        "/api/users/applications/company-information",
        required_scope="applications.write",
        json=body,
    )


@mcp.tool
async def update_application(application_id: str, data: dict[str, Any]) -> dict[str, Any]:
    """Update fields on an existing company application (KYB filing).

    NOTE: placeholder endpoint -- the confirmed Gosar API docs so far only
    cover creation (POST .../company-information) and a later corrections
    submission step; confirm the real update path/schema before relying on
    this tool.
    """
    return await gosar_request(
        "PATCH",
        f"/api/users/applications/{application_id}",
        required_scope="applications.write",
        json=data,
    )
