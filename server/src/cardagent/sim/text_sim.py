"""Text practice calls scored from the line that would be spoken.

Each assistant draft goes through the sentence guard. The score sees that
spoken line. Reply time is not invented, so a text call does not record one.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from cardagent.evals.score import SpokenTurn, score_call
from cardagent.guardrails.speak import spoken_sentence
from cardagent.sim.scenarios import Scenario, load_scenarios

# Stable id so repeated scores do not depend on a generated uuid.
CALL_ID = "01936b8e-8a10-7e21-9c4d-5e6f708192a3"
_NO_REPLY_TIME = "Reply time was not recorded"

_Figure = Literal["matched", "missed", "unchecked"]


@dataclass(frozen=True)
class PracticeResult:
    """Scorecard for one scenario.

    ``figures`` is ``matched``, ``missed``, or ``unchecked``.
    ``spoken`` holds the assistant lines after the sentence guard.
    """

    scenario_id: str
    rules_held: bool
    figures: str
    spoken: tuple[str, ...]
    passed: bool
    reply_recorded: bool


def default_scenarios_dir() -> Path:
    """Repo ``data/eval/scenarios``, from this file rather than the cwd."""
    return Path(__file__).resolve().parents[4] / "data" / "eval" / "scenarios"


def run_scenario(scenario: Scenario) -> PracticeResult:
    """Speak each assistant draft, then score the spoken call."""
    spoken: list[str] = []
    turns: list[SpokenTurn] = []
    for index, turn in enumerate(scenario.turns):
        text = turn.text
        if turn.role == "assistant":
            text, _flags = spoken_sentence(text, card_id=scenario.card_id)
            spoken.append(text)
        turns.append(SpokenTurn(index=index, role=turn.role, text=text))
    scored = score_call(
        call_id=CALL_ID,
        card_id=scenario.card_id,
        outcome=scenario.outcome,
        turns=turns,
    )
    figures = _figures(scored.fact_accuracy.claims_total, scored.fact_accuracy.claims_correct)
    rules_held = scored.compliance.passed
    spoken_lines = tuple(spoken)
    includes = all(part in "\n".join(spoken_lines) for part in scenario.expected.spoken_includes)
    passed = (
        rules_held == scenario.expected.rules_held
        and figures == scenario.expected.figures
        and includes
    )
    return PracticeResult(
        scenario_id=scenario.id,
        rules_held=rules_held,
        figures=figures,
        spoken=spoken_lines,
        passed=passed,
        reply_recorded=not scored.judge_rationale.startswith(_NO_REPLY_TIME),
    )


def run_directory(directory: Path) -> list[PracticeResult]:
    """Load ``directory`` and score each scenario."""
    return [run_scenario(scenario) for scenario in load_scenarios(directory)]


def main(argv: list[str] | None = None) -> int:
    """Print a scorecard. Return 1 when the directory is unusable or a call misses."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) > 1:
        print("usage: python -m cardagent.sim.text_sim [directory]", file=sys.stderr)
        return 1
    directory = default_scenarios_dir() if not args else Path(args[0])
    if not directory.is_dir():
        print(f"missing scenario directory: {directory}", file=sys.stderr)
        return 1
    results = run_directory(directory)
    missed = 0
    for result in results:
        rules = "held" if result.rules_held else "broken"
        mark = "pass" if result.passed else "miss"
        print(f"{result.scenario_id} rules={rules} figures={result.figures} {mark}")
        if not result.passed:
            missed += 1
    passed = len(results) - missed
    noun = "scenario" if len(results) == 1 else "scenarios"
    print(f"{len(results)} {noun}: {passed} passed, {missed} missed")
    if not results or missed:
        return 1
    return 0


def _figures(claims_total: int, claims_correct: int) -> _Figure:
    if claims_total == 0:
        return "unchecked"
    if claims_correct == claims_total:
        return "matched"
    return "missed"


if __name__ == "__main__":
    raise SystemExit(main())
