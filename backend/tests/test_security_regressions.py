"""Regression tests for the open-source readiness security fixes."""
from __future__ import annotations

import base64
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.api.auth import _safe_return_to
from app.channels.email_channel import EmailAdapter
from app.channels.telegram import TelegramAdapter
from app.middleware.auth import create_token
from app.models.api_key import ApiKey
from app.models.contact import Contact
from app.models.ticket import TicketPortalToken
from app.services.api_keys import create_api_key_secret, hash_key
from app.services.saml_service import parse_acs_response
from app.services.ssrf import validate_public_url


@pytest.mark.asyncio
async def test_portal_request_never_returns_token(client, db, org):
    contact = Contact(organization_id=org.id, email="cust@example.com", full_name="Cust")
    db.add(contact)
    await db.commit()
    resp = await client.post(
        "/api/v1/public/tickets/portal/request",
        json={"org_slug": org.slug, "email": "cust@example.com"},
    )
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    rows = (await db.execute(select(TicketPortalToken))).scalars().all()
    assert len(rows) == 1
    # Stored value is a sha256 hash, not a usable bearer token.
    assert len(rows[0].token) == 64
    bad = await client.post(
        "/api/v1/public/tickets/portal/consume", json={"token": rows[0].token}
    )
    assert bad.status_code == 404


@pytest.mark.asyncio
async def test_api_key_denied_on_bare_route_allowed_with_scope(client, db, org, admin_user):
    raw, prefix = create_api_key_secret()
    db.add(
        ApiKey(
            organization_id=org.id,
            created_by_user_id=admin_user.id,
            name="regression",
            key_prefix=prefix,
            key_hash=hash_key(raw),
            scopes={"items": ["integrations.read"]},
            is_active=True,
        )
    )
    await db.commit()
    denied = await client.get("/api/v1/auth/me", headers={"X-Api-Key": raw})
    assert denied.status_code == 403
    allowed = await client.get("/api/v1/integrations", headers={"X-Api-Key": raw})
    assert allowed.status_code == 200


@pytest.mark.asyncio
async def test_logout_revokes_access_token(client, admin_user):
    token = create_token(admin_user, "access", timedelta(minutes=30))
    headers = {"Authorization": f"Bearer {token}"}
    assert (await client.get("/api/v1/auth/me", headers=headers)).status_code == 200
    out = await client.post("/api/v1/auth/logout", json={"token": token}, headers=headers)
    assert out.status_code == 200
    assert (await client.get("/api/v1/auth/me", headers=headers)).status_code == 401


def test_return_to_validation():
    assert _safe_return_to("https://evil.example/phish").endswith("/auth/callback")
    assert _safe_return_to("//evil.example").endswith("/auth/callback")
    assert _safe_return_to("/inbox").endswith("/inbox")


def test_webhooks_fail_closed_without_secret():
    assert EmailAdapter({}).verify_signature(b"{}", {}) is False
    assert TelegramAdapter({}).verify_signature(b"{}", {}) is False


def test_saml_requires_configured_cert():
    class Cfg:
        idp_cert = None
        idp_entity_id = "https://idp.example"
        idp_sso_url = "https://idp.example/sso"

    unsigned = base64.b64encode(b"<Response/>").decode()
    with pytest.raises(ValueError):
        parse_acs_response(unsigned, Cfg(), org_slug="test-org")


@pytest.mark.asyncio
async def test_ssrf_blocks_private_targets():
    with pytest.raises(ValueError):
        await validate_public_url("http://127.0.0.1/admin")
    with pytest.raises(ValueError):
        await validate_public_url("file:///etc/passwd")


@pytest.mark.asyncio
async def test_supervisor_cannot_grant_admin_or_change_plan(client, db, org):
    from app.middleware.auth import hash_password
    from app.models.user import User

    sup = User(
        organization_id=org.id,
        email="sup@test.com",
        password_hash=hash_password("Test@12345"),
        full_name="Sup",
        role="supervisor",
        is_active=True,
    )
    db.add(sup)
    await db.commit()
    await db.refresh(sup)
    headers = {"Authorization": f"Bearer {create_token(sup, 'access', timedelta(minutes=30))}"}
    resp = await client.post(
        "/api/v1/agents/",
        json={"email": "new@test.com", "full_name": "New", "role": "admin"},
        headers=headers,
    )
    assert resp.status_code == 403
    resp = await client.patch("/api/v1/admin/org", json={"plan": "enterprise"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["plan"] == org.plan
