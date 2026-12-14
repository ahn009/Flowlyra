"""SAML 2.0 SP — IdP-initiated and SP-initiated.

ACS responses are validated with python3-saml in strict mode; a configured
IdP certificate is mandatory and unsigned assertions are rejected.
"""

from __future__ import annotations

import base64
import logging
import re
import uuid
import zlib
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlencode, urlparse


from app.config import get_settings
from app.models.security import SsoConfig


logger = logging.getLogger(__name__)


NS = {
    "samlp": "urn:oasis:names:tc:SAML:2.0:protocol",
    "saml": "urn:oasis:names:tc:SAML:2.0:assertion",
    "ds": "http://www.w3.org/2000/09/xmldsig#",
}


def acs_url(org_slug: str) -> str:
    settings = get_settings()
    base = (settings.saml_sp_acs_base_url or settings.api_base_url).rstrip("/")
    return f"{base}/api/v1/auth/saml/{org_slug}/acs"


def metadata_xml(org_slug: str) -> str:
    settings = get_settings()
    entity_id = f"{settings.saml_sp_entity_id.rstrip('/')}/{org_slug}"
    return f"""<?xml version="1.0"?>
<md:EntityDescriptor xmlns:md="urn:oasis:names:tc:SAML:2.0:metadata"
                     entityID="{entity_id}">
  <md:SPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol"
                      AuthnRequestsSigned="false" WantAssertionsSigned="true">
    <md:NameIDFormat>urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress</md:NameIDFormat>
    <md:AssertionConsumerService
        Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"
        Location="{acs_url(org_slug)}" index="0" isDefault="true"/>
  </md:SPSSODescriptor>
</md:EntityDescriptor>"""


def build_authn_request_redirect(sso_config: SsoConfig, org_slug: str, relay_state: str | None = None) -> str:
    settings = get_settings()
    entity_id = f"{settings.saml_sp_entity_id.rstrip('/')}/{org_slug}"
    req_id = "_" + uuid.uuid4().hex
    issue_instant = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    request_xml = (
        f'<samlp:AuthnRequest xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol" '
        f'xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" '
        f'ID="{req_id}" Version="2.0" IssueInstant="{issue_instant}" '
        f'Destination="{sso_config.idp_sso_url}" '
        f'ProtocolBinding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST" '
        f'AssertionConsumerServiceURL="{acs_url(org_slug)}">'
        f'<saml:Issuer>{entity_id}</saml:Issuer>'
        f'</samlp:AuthnRequest>'
    )
    # HTTP-Redirect binding: DEFLATE then base64 then urlencode
    compressed = zlib.compress(request_xml.encode("utf-8"))[2:-4]
    encoded = base64.b64encode(compressed).decode("ascii")
    params = {"SAMLRequest": encoded}
    if relay_state:
        params["RelayState"] = relay_state
    return f"{sso_config.idp_sso_url}?{urlencode(params)}"


def _normalize_cert(cert_pem_or_raw: str) -> bytes:
    cert = cert_pem_or_raw.strip()
    if "BEGIN CERTIFICATE" not in cert:
        # raw base64 → wrap in PEM headers
        body = re.sub(r"\s+", "", cert)
        wrapped = "\n".join(body[i : i + 64] for i in range(0, len(body), 64))
        cert = f"-----BEGIN CERTIFICATE-----\n{wrapped}\n-----END CERTIFICATE-----"
    return cert.encode("utf-8")


def _cert_body(cert_pem_or_raw: str) -> str:
    return re.sub(r"-----BEGIN CERTIFICATE-----|-----END CERTIFICATE-----|\s+", "", cert_pem_or_raw)


def parse_acs_response(
    saml_response_b64: str,
    sso_config: SsoConfig,
    *,
    org_slug: str,
    relay_state: str = "",
) -> dict[str, Any]:
    """Validate an ACS POST with python3-saml in strict mode.

    A configured IdP certificate, entity ID and SSO URL are mandatory:
    unsigned or unverifiable assertions are never accepted. Strict mode
    checks signature/digest, conditions, audience, issuer and destination.
    """
    if not sso_config.idp_cert or not sso_config.idp_entity_id or not sso_config.idp_sso_url:
        raise ValueError("SAML IdP certificate, entity ID and SSO URL must be configured")
    try:
        from onelogin.saml2.auth import OneLogin_Saml2_Auth
    except Exception as exc:  # noqa: BLE001
        raise ValueError("python3-saml is required for SAML login") from exc
    settings = get_settings()
    acs = acs_url(org_slug)
    parsed_acs = urlparse(acs)
    saml_settings = {
        "strict": True,
        "debug": False,
        "sp": {
            "entityId": f"{settings.saml_sp_entity_id.rstrip('/')}/{org_slug}",
            "assertionConsumerService": {
                "url": acs,
                "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST",
            },
            "NameIDFormat": "urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress",
        },
        "idp": {
            "entityId": sso_config.idp_entity_id,
            "singleSignOnService": {
                "url": sso_config.idp_sso_url,
                "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect",
            },
            "x509cert": _cert_body(sso_config.idp_cert),
        },
        "security": {
            "wantAssertionsSigned": True,
            "wantMessagesSigned": False,
            "rejectUnsolicitedResponsesWithInResponseTo": False,
            "signatureAlgorithm": "http://www.w3.org/2001/04/xmldsig-more#rsa-sha256",
            "digestAlgorithm": "http://www.w3.org/2001/04/xmlenc#sha256",
        },
    }
    request_data = {
        "https": "on" if parsed_acs.scheme == "https" else "off",
        "http_host": parsed_acs.netloc,
        "script_name": parsed_acs.path,
        "post_data": {"SAMLResponse": saml_response_b64, "RelayState": relay_state},
    }
    try:
        auth = OneLogin_Saml2_Auth(request_data, saml_settings)
        auth.process_response()
    except Exception as exc:  # noqa: BLE001
        raise ValueError("Invalid SAML response") from exc
    errors = auth.get_errors()
    if errors or not auth.is_authenticated():
        raise ValueError("Invalid SAML response")
    attrs: dict[str, str] = {}
    for key, values in (auth.get_attributes() or {}).items():
        if values:
            attrs[key] = str(values[0]).strip()
    return {"name_id": auth.get_nameid(), "attributes": attrs}


def extract_user_fields(parsed: dict[str, Any], attribute_map: dict[str, str]) -> dict[str, str | None]:
    attrs = parsed.get("attributes") or {}
    email = attrs.get(attribute_map.get("email", "email")) or parsed.get("name_id")
    full_name = (
        attrs.get(attribute_map.get("full_name", "displayName"))
        or " ".join(
            x
            for x in (
                attrs.get(attribute_map.get("first_name", "givenName")),
                attrs.get(attribute_map.get("last_name", "surname")),
            )
            if x
        ).strip()
        or None
    )
    return {"email": (email or "").lower().strip() or None, "full_name": full_name}
