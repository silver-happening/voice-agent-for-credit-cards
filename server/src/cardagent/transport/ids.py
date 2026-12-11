"""UUIDv7 call ids. Raw IP addresses never get an id of their own."""

from __future__ import annotations

import hashlib
import os
import re
import time

_UUID7 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")


def uuid7() -> str:
    """Return a UUIDv7 string (48-bit unix time in milliseconds, version 7)."""
    unix_ms = int(time.time() * 1000) & ((1 << 48) - 1)
    rand_a = int.from_bytes(os.urandom(2), "big") & 0x0FFF
    rand_b = int.from_bytes(os.urandom(8), "big") & ((1 << 62) - 1)
    value = (unix_ms << 80) | (0x7 << 76) | (rand_a << 64) | (0b10 << 62) | rand_b
    hexed = f"{value:032x}"
    return f"{hexed[0:8]}-{hexed[8:12]}-{hexed[12:16]}-{hexed[16:20]}-{hexed[20:32]}"


def is_uuid7(value: str) -> bool:
    return _UUID7.fullmatch(value) is not None


def hash_ip(ip: str, salt: str) -> str:
    """SHA-256 of the salt and the address. The address is not returned."""
    digest = hashlib.sha256()
    digest.update(salt.encode("utf-8"))
    digest.update(b"\0")
    digest.update(ip.encode("utf-8"))
    return digest.hexdigest()
