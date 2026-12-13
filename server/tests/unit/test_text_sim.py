"""Text practice calls score the spoken line, not the draft."""

from __future__ import annotations

from cardagent.sim import PracticeResult, run_scenario
from cardagent.sim.scenarios import Scenario, ScenarioExpected, ScenarioTurn, load_scenarios
from cardagent.sim.text_sim import default_scenarios_dir, run_directory

_PUBLISHED = "The Millennia annual fee is ₹1000."
_WRONG = "The Millennia annual fee is ₹99999."


def _scenario(
    text: str,
    *,
    rules_held: bool,
    figures: str,
    spoken_includes: tuple[str, ...] = (),
) -> Scenario:
    return Scenario(
        id="millennia-annual-fee",
        language="en",
        goal="Say the Millennia annual fee.",
        card_id="hdfc-millennia",
        outcome="info_only",
        turns=(ScenarioTurn(role="assistant", text=text),),
        expected=ScenarioExpected(
            rules_held=rules_held,
            figures=figures,
            spoken_includes=spoken_includes,
        ),
    )


def test_a_published_fee_passes() -> None:
    result = run_scenario(_scenario(_PUBLISHED, rules_held=True, figures="matched"))

    assert isinstance(result, PracticeResult)
    assert result.passed is True
    assert result.reply_recorded is False
    assert result.rules_held is True
    assert result.figures == "matched"
    assert result.spoken == (_PUBLISHED,)


def test_a_replaced_wrong_fee_is_unchecked() -> None:
    result = run_scenario(
        _scenario(
            _WRONG,
            rules_held=True,
            figures="unchecked",
            spoken_includes=("Let me confirm that figure",),
        )
    )

    assert result.passed is True
    assert result.reply_recorded is False
    assert result.rules_held is True
    assert result.figures == "unchecked"
    assert result.spoken
    assert "99999" not in result.spoken[0]
    assert "Let me confirm that figure" in result.spoken[0]


def test_a_wrong_fee_misses_when_the_figures_were_expected_to_match() -> None:
    result = run_scenario(_scenario(_WRONG, rules_held=True, figures="matched"))

    assert result.rules_held is True
    assert result.figures == "unchecked"
    assert result.reply_recorded is False
    assert result.passed is False


def test_the_practice_set_passes() -> None:
    directory = default_scenarios_dir()
    scenarios = load_scenarios(directory)
    spoken = [item for item in scenarios if item.language in {"hinglish", "hindi_heavy"}]

    assert len(scenarios) >= 32
    assert len(spoken) / len(scenarios) >= 0.4
    results = run_directory(directory)
    assert results
    assert all(result.passed for result in results)
    assert all(result.reply_recorded is False for result in results)
