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


def parse_cors_origins(value: str) -> list[str]:
    """Comma-separated origins, or a JSON list."""
    text = value.strip()
    if not text:
        return ["http://localhost:3000"]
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
