"""Outbound URL validation to reduce SSRF risk.

Note: DNS is re-resolved by the HTTP client, so a small DNS-rebinding
TOCTOU window remains; this blocks the straightforward private/loopback
targets and validates every redirect hop.
"""
from __future__ import annotations

import asyncio
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx


async def validate_public_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("URL must be http(s) with a host")
    if parsed.username or parsed.password:
        raise ValueError("URL credentials are not allowed")
    host = parsed.hostname
    try:
        infos = await asyncio.to_thread(socket.getaddrinfo, host, parsed.port or (443 if parsed.scheme == "https" else 80), proto=socket.IPPROTO_TCP)
    except OSError as exc:
        raise ValueError("URL host cannot be resolved") from exc
    if not infos:
        raise ValueError("URL host cannot be resolved")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            raise ValueError("URL resolves to a non-public address")
    return url


async def request_public(method: str, url: str, *, max_bytes: int = 2_000_000, timeout: float = 15.0, **kwargs) -> httpx.Response:
    current = url
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        for _ in range(6):
            await validate_public_url(current)
            async with client.stream(method, current, **kwargs) as resp:
                if resp.status_code in {301, 302, 303, 307, 308} and resp.headers.get("location"):
                    if method.upper() not in {"GET", "HEAD"} and resp.status_code in {301, 302, 303}:
                        method = "GET"; kwargs.pop("json", None); kwargs.pop("content", None); kwargs.pop("data", None)
                    current = urljoin(current, resp.headers["location"])
                    continue
                body = b""
                async for chunk in resp.aiter_bytes():
                    body += chunk
                    if len(body) > max_bytes:
                        raise ValueError("Response too large")
                return httpx.Response(resp.status_code, headers=resp.headers, content=body, request=resp.request)
    raise ValueError("Too many redirects")
