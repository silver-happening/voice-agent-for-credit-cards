"""Scenario files load from YAML. A bad file raises ValueError."""

from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import pytest

from cardagent.sim.scenarios import Scenario, ScenarioExpected, ScenarioTurn, load_scenarios

_VALID = """\
id: sample
language: en
goal: info
card_id: null
outcome: info_only
turns:
  - role: user
    text: What is the annual fee?
expected:
  rules_held: true
  figures: unchecked
"""


def test_load_scenarios_reads_a_good_file(tmp_path: Path) -> None:
    (tmp_path / "fee.yaml").write_text(
        dedent(
            """\
            id: objection-fee
            language: hinglish
            goal: objection_fee
            card_id: hdfc-millennia
            outcome: info_only
            turns:
              - role: user
                text: annual fee kitni hai
              - role: assistant
                text: Millennia ki annual fee ₹1000 hai.
            expected:
              rules_held: true
              figures: matched
              spoken_includes:
                - ₹1000
                - annual fee
            """
        ),
        encoding="utf-8",
    )

    loaded = load_scenarios(tmp_path)

    assert loaded == [
        Scenario(
            id="objection-fee",
            language="hinglish",
            goal="objection_fee",
            card_id="hdfc-millennia",
            outcome="info_only",
            turns=(
                ScenarioTurn(role="user", text="annual fee kitni hai"),
                ScenarioTurn(role="assistant", text="Millennia ki annual fee ₹1000 hai."),
            ),
            expected=ScenarioExpected(
                rules_held=True,
                figures="matched",
                spoken_includes=("₹1000", "annual fee"),
            ),
        )
    ]


def test_load_scenarios_sorts_two_files_by_id(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("not a scenario\n", encoding="utf-8")
    (tmp_path / "z.yaml").write_text(
        dedent(
            """\
            id: apply-now
            language: en
            goal: apply
            card_id: null
            outcome: lead_captured
            turns:
              - role: user
                text: I want this card.
            expected:
              rules_held: true
              figures: unchecked
            """
        ),
        encoding="utf-8",
    )
    (tmp_path / "a.yaml").write_text(
        dedent(
            """\
            id: callback-later
            language: hindi_heavy
            goal: callback
            card_id: hdfc-swiggy-ornge
            outcome: callback_scheduled
            turns:
              - role: assistant
                text: Main kal call karungi.
            expected:
              rules_held: false
              figures: missed
              spoken_includes:
                - kal
            """
        ),
        encoding="utf-8",
    )

    loaded = load_scenarios(tmp_path)

    assert [item.id for item in loaded] == ["apply-now", "callback-later"]
    assert loaded[0].card_id is None
    assert loaded[0].expected.spoken_includes == ()
    assert loaded[1] == Scenario(
        id="callback-later",
        language="hindi_heavy",
        goal="callback",
        card_id="hdfc-swiggy-ornge",
        outcome="callback_scheduled",
        turns=(ScenarioTurn(role="assistant", text="Main kal call karungi."),),
        expected=ScenarioExpected(
            rules_held=False,
            figures="missed",
            spoken_includes=("kal",),
        ),
    )


def test_bad_scenario_raises_value_error(tmp_path: Path) -> None:
    (tmp_path / "bad.yaml").write_text(
        _VALID.replace("language: en", "language: spanish"),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="language"):
        load_scenarios(tmp_path)


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("goal: info", "goal: upsell", "goal"),
        ("outcome: info_only", "outcome: won", "outcome"),
        ("figures: unchecked", "figures: close", "figures"),
        ("role: user", "role: system", "role"),
    ],
)
def test_unknown_goal_outcome_figures_and_role_raise(
    tmp_path: Path,
    old: str,
    new: str,
    field: str,
) -> None:
    (tmp_path / "bad.yaml").write_text(_VALID.replace(old, new), encoding="utf-8")

    with pytest.raises(ValueError, match=field):
        load_scenarios(tmp_path)


def test_invalid_yaml_raises_value_error(tmp_path: Path) -> None:
    (tmp_path / "bad.yaml").write_text("turns: [\n", encoding="utf-8")

    with pytest.raises(ValueError, match="valid YAML"):
        load_scenarios(tmp_path)
