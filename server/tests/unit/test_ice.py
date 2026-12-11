"""ICE list and short-lived TURN credentials."""

from __future__ import annotations

from cardagent.config import CallSettings
from cardagent.transport.ice import ice_servers, mint_turn_rest_credentials, parse_cors_origins


def test_default_ice_list_includes_stun() -> None:
    servers = ice_servers(CallSettings())
    assert servers[0]["urls"] == "stun:stun.l.google.com:19302"
    assert "credential" not in servers[0]


def test_turn_rest_secret_is_not_the_password() -> None:
    secret = "coturn-shared-secret"
    username, password = mint_turn_rest_credentials(secret, now=1_700_000_000)
    assert username == str(1_700_000_000 + 3600)
    assert password != secret
    assert secret not in password

    servers = ice_servers(
        CallSettings(turn_url="turn:turn.example.com:3478", turn_credential=secret),
        now=1_700_000_000,
    )
    turn = servers[-1]
    assert turn["urls"] == "turn:turn.example.com:3478"
    assert turn["username"] == username
    assert turn["credential"] == password
    assert secret not in turn["credential"]


def test_static_turn_username_is_kept() -> None:
    servers = ice_servers(
        CallSettings(
            turn_url="turn:turn.example.com:3478",
            turn_username="static-user",
            turn_credential="static-pass",
        )
    )
    assert servers[-1]["username"] == "static-user"
    assert servers[-1]["credential"] == "static-pass"


def test_cors_accepts_commas_and_json() -> None:
    assert parse_cors_origins("http://localhost:3000, http://127.0.0.1:3000") == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    assert parse_cors_origins('["https://demo.example"]') == ["https://demo.example"]
