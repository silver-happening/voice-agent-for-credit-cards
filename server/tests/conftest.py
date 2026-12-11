"""Keep provider tests off the process environment."""

from __future__ import annotations

import pytest

from cardagent.config import Settings


@pytest.fixture(autouse=True)
def _isolated_settings_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for field_name in Settings.model_fields:
        monkeypatch.delenv(field_name.upper(), raising=False)
