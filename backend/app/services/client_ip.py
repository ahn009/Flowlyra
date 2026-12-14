"""Client-IP resolution that only trusts forwarded headers from known proxies.

Forwarded headers (X-Forwarded-For, X-Real-IP, CF-Connecting-IP) are
attacker-controlled unless the immediate peer is a proxy we operate.
They are therefore honoured only when the direct peer address falls in
``settings.trusted_proxies`` (comma-separated IPs/CIDRs). With the default
empty setting, the direct peer address is always used.
"""

from __future__ import annotations

import ipaddress

from fastapi import Request

from app.config import get_settings


def _is_trusted_proxy(peer: str | None) -> bool:
    if not peer:
        return False
    raw = (get_settings().trusted_proxies or "").strip()
    if not raw:
        return False
    try:
        peer_ip = ipaddress.ip_address(peer)
    except ValueError:
        return False
    for candidate in raw.split(","):
        candidate = candidate.strip()
        if not candidate:
            continue
        try:
            network = ipaddress.ip_network(candidate, strict=False)
        except ValueError:
            continue
        if peer_ip in network:
            return True
    return False


def client_ip(request: Request) -> str | None:
    peer = request.client.host if request.client else None
    if _is_trusted_proxy(peer):
        for header_name in ("cf-connecting-ip", "x-real-ip", "x-forwarded-for"):
            value = request.headers.get(header_name)
            if not value:
                continue
            ip = value.split(",", 1)[0].strip()
            if ip:
                return ip
    return peer
