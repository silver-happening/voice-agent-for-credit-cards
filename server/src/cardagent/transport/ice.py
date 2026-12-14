"""ICE and TURN server list for the browser.

TURN credentials are minted with coturn's REST scheme when a URL and a shared
secret are set and no static username is configured. The secret is never logged.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any

from cardagent.config import DEFAULT_ICE_SERVERS_JSON, CallSettings

TURN_TTL_SECS = 3600


LOCAL_CALL_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://[::1]:3000",
]


def parse_cors_origins(value: str) -> list[str]:
    """Comma-separated origins, or a JSON list."""
    text = value.strip()
    if not text:
        return list(LOCAL_CALL_ORIGINS)
    if text.startswith("["):
        parsed = json.loads(text)
        if not isinstance(parsed, list) or not all(isinstance(item, str) for item in parsed):
            raise ValueError("CORS_ORIGINS JSON must be a list of strings")
        return parsed
    return [part.strip() for part in text.split(",") if part.strip()]


def _server_dict(
    urls: Any,
    username: str | None = None,
    credential: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {"urls": urls}
    if username:
        payload["username"] = username
    if credential:
        payload["credential"] = credential
    return payload


def _static_servers(raw_json: str) -> list[dict[str, Any]]:
    try:
        parsed = json.loads(raw_json or DEFAULT_ICE_SERVERS_JSON)
    except json.JSONDecodeError as exc:
        raise ValueError("ICE_SERVERS_JSON is not valid JSON") from exc
    if not isinstance(parsed, list):
        raise ValueError("ICE_SERVERS_JSON must be a list")
    servers: list[dict[str, Any]] = []
    for item in parsed:
        if isinstance(item, str):
            servers.append(_server_dict(item))
            continue
        if isinstance(item, dict) and "urls" in item:
            username = item.get("username")
            credential = item.get("credential")
            servers.append(
                _server_dict(
                    item["urls"],
                    username if isinstance(username, str) else None,
                    credential if isinstance(credential, str) else None,
                )
            )
            continue
        raise ValueError("ICE_SERVERS_JSON entries must be URL strings or {urls} objects")
    return servers


def mint_turn_rest_credentials(secret: str, *, now: float | None = None) -> tuple[str, str]:
    """coturn REST username (expiry) and base64 HMAC-SHA1 password."""
    expiry = int((now if now is not None else time.time()) + TURN_TTL_SECS)
    username = str(expiry)
    digest = hmac.new(secret.encode("utf-8"), username.encode("utf-8"), hashlib.sha1).digest()
    password = base64.b64encode(digest).decode("ascii")
    return username, password


def ice_servers(settings: CallSettings, *, now: float | None = None) -> list[dict[str, Any]]:
    """Browser ``RTCIceServer`` objects, including TURN when it is configured."""
    servers = _static_servers(settings.ice_servers_json)
    if not settings.turn_url:
        return servers
    username = settings.turn_username
    credential = settings.turn_credential
    if credential and not username:
        username, credential = mint_turn_rest_credentials(credential, now=now)
    servers.append(_server_dict(settings.turn_url, username, credential))
    return servers


def install_loopback_host_candidates() -> None:
    """Offer 127.0.0.1 and ::1 to a browser on this machine.

    The ICE library skips loopback on purpose. Every host socket is then bound
    to some other interface, and the answer never contains an address the
    browser can reach. Chrome hides its own host address behind an mDNS name,
    so the check stays on "checking", the page leaves Connecting, and the call
    never opens. A browser on another machine ignores these two candidates.
    """
    import aioice.ice as ice

    current = ice.get_host_addresses
    if getattr(current, "_includes_loopback", False):
        return

    def get_host_addresses(use_ipv4: bool, use_ipv6: bool) -> list[str]:
        addresses = list(current(use_ipv4, use_ipv6))
        if use_ipv4 and "127.0.0.1" not in addresses:
            addresses.insert(0, "127.0.0.1")
        if use_ipv6 and "::1" not in addresses:
            addresses.insert(0, "::1")
        return addresses

    get_host_addresses._includes_loopback = True  # type: ignore[attr-defined]
    ice.get_host_addresses = get_host_addresses

    # A public STUN server never answers a query sent from a loopback socket, so the
    # library would wait out its 5 second limit before the call could start.
    query = ice.server_reflexive_candidate

    async def server_reflexive_candidate(protocol: Any, stun_server: tuple[str, int]) -> Any:
        if protocol.local_candidate.host in ("127.0.0.1", "::1"):
            raise OSError("no STUN query from loopback")
        return await query(protocol, stun_server)

    ice.server_reflexive_candidate = server_reflexive_candidate


def rtc_ice_servers(settings: CallSettings) -> list[Any]:
    """aiortc ``RTCIceServer`` objects for ``SmallWebRTCConnection``."""
    from aiortc import RTCIceServer

    built: list[Any] = []
    for item in ice_servers(settings):
        kwargs: dict[str, Any] = {"urls": item["urls"]}
        if "username" in item:
            kwargs["username"] = item["username"]
        if "credential" in item:
            kwargs["credential"] = item["credential"]
        built.append(RTCIceServer(**kwargs))
    return built
