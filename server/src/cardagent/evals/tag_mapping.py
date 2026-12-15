"""Check that the live model maps what a caller says onto the right benefit tags.

The ranking is fixed in code. What can still vary is the model turning "petrol ka
kharcha" into tags. This sends each golden case to the model with the real
``recommend_cards`` tool, repeats it, and reports how often the tags and the top card
come out right and how stable they are.

    uv run python -m cardagent.evals.tag_mapping --runs 5

Needs SARVAM_API_KEY (or JUDGE_API_KEY). Makes ``cases x runs`` model calls.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import yaml

from cardagent.contracts.call_schema import StageReached
from cardagent.conversation.flow import initial_state, transition
from cardagent.knowledge.catalog import Catalog, load_catalog, repo_root
from cardagent.memory.prompts import DEFAULT_GREETING, render_greeting
from cardagent.pipeline.builder import system_prompt
from cardagent.pipeline.live import LiveCall
from cardagent.tools.recommend import match_cards

URL = "https://api.sarvam.ai/v1/chat/completions"
MODEL = "sarvam-105b-conversations"


@dataclass(frozen=True)
class Outcome:
    case_id: str
    tags: frozenset[str]
    top: str | None
    called_tool: bool


def load_cases() -> list[dict[str, Any]]:
    path = repo_root() / "data" / "eval" / "recommendation_golden.yaml"
    return list(yaml.safe_load(path.read_text(encoding="utf-8"))["cases"])


def tool_spec() -> dict[str, Any]:
    path = repo_root() / "contracts" / "tools.json"
    for item in json.loads(path.read_text(encoding="utf-8"))["tools"]:
        if item["function"]["name"] == "recommend_cards":
            return dict(item)
    raise RuntimeError("recommend_cards is missing from contracts/tools.json")


def build_payload(case: dict[str, Any], model: str = MODEL) -> dict[str, Any]:
    """The request a live call would send in discovery: real prompt, stage text and tools."""
    catalog = load_catalog()
    call = LiveCall(catalog, use_database=False)
    call.state = transition(initial_state(), StageReached.discovery)
    tools = [{"type": "function", "function": s.to_default_dict()} for s in call.tool_schemas()]
    return {
        "model": model,
        "temperature": 0.7,  # the live call's own setting is not read here: vary on purpose
        "max_tokens": 400,
        "tools": tools,
        "messages": [
            {"role": "system", "content": system_prompt(catalog) + call.prompt_suffix()},
            {"role": "assistant", "content": render_greeting(DEFAULT_GREETING)},
            {"role": "user", "content": case["says"]},
        ],
    }


def read_tags(body: dict[str, Any]) -> frozenset[str] | None:
    """Tags from the first recommend_cards call in a chat reply, or None."""
    try:
        calls = body["choices"][0]["message"].get("tool_calls") or []
        for call in calls:
            if call["function"]["name"] == "recommend_cards":
                needs = json.loads(call["function"]["arguments"]).get("needs")
                if isinstance(needs, list):
                    return frozenset(str(tag) for tag in needs)
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return None


def grade(case: dict[str, Any], tags: frozenset[str] | None, catalog: Catalog) -> Outcome:
    if tags is None:
        return Outcome(case["id"], frozenset(), None, False)
    result = match_cards(catalog, sorted(tags), income_band=case.get("income_band"))
    cards = result["data"]["cards"] if result["ok"] else []
    return Outcome(case["id"], tags, cards[0]["card_id"] if cards else None, True)


async def ask(
    client: httpx.AsyncClient, key: str, case: dict[str, Any], url: str, model: str
) -> frozenset[str] | None:
    headers = {"Authorization": f"Bearer {key}", "api-subscription-key": key}
    payload = build_payload(case, model)
    for wait in (2, 5, 10, 20):
        response = await client.post(url, json=payload, headers=headers)
        if response.status_code != 429:
            break
        await asyncio.sleep(wait)
    if response.status_code >= 400:
        raise RuntimeError(f"model request failed with HTTP {response.status_code}")
    return read_tags(response.json())


def summarise(case: dict[str, Any], outcomes: list[Outcome]) -> dict[str, Any]:
    wanted = frozenset(case["tags"])
    expected_top = None if case.get("empty") else case["top"]
    tops = Counter(o.top for o in outcomes)
    return {
        "id": case["id"],
        "runs": len(outcomes),
        "no_tool_call": sum(not o.called_tool for o in outcomes),
        "exact_tags": sum(o.tags == wanted for o in outcomes),
        "right_top": sum(o.called_tool and o.top == expected_top for o in outcomes),
        "distinct_tops": len(tops),
        "tops": dict(tops),
    }


async def _run(args: argparse.Namespace) -> int:
    key = (os.environ.get("JUDGE_API_KEY") or os.environ.get("SARVAM_API_KEY") or "").strip()
    if not key:
        print("set SARVAM_API_KEY (or JUDGE_API_KEY)", file=sys.stderr)
        return 2
    catalog = load_catalog()
    cases = [c for c in load_cases() if not args.only or c["id"] in args.only]
    gate = asyncio.Semaphore(args.concurrency)
    timeout = httpx.Timeout(60.0, connect=20.0)
    async with httpx.AsyncClient(timeout=timeout) as client:

        async def one(case: dict[str, Any]) -> Outcome:
            async with gate:
                tags = await ask(client, key, case, args.url, args.model)
            return grade(case, tags, catalog)

        rows: list[dict[str, Any]] = []
        for case in cases:
            outcomes = await asyncio.gather(*(one(case) for _ in range(args.runs)))
            rows.append(summarise(case, list(outcomes)))
    for row in rows:
        print(
            f"{row['id']:<36} top {row['right_top']}/{row['runs']}  "
            f"exact tags {row['exact_tags']}/{row['runs']}  "
            f"no tool call {row['no_tool_call']}  distinct tops {row['distinct_tops']}"
        )
    total = sum(r["runs"] for r in rows)
    good = sum(r["right_top"] for r in rows)
    print(f"\nright top card in {good}/{total} runs")
    if args.json:
        await asyncio.to_thread(_write, args.json, rows)
    return 0 if good == total else 1


def _write(path: str, rows: list[dict[str, Any]]) -> None:
    Path(path).write_text(json.dumps(rows, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m cardagent.evals.tag_mapping")
    parser.add_argument("--runs", type=int, default=5, help="model calls per case")
    parser.add_argument("--only", action="append", help="case id, repeatable")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--url", default=URL)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--json", help="write the per-case rows to this file")
    return asyncio.run(_run(parser.parse_args(argv)))


if __name__ == "__main__":
    raise SystemExit(main())
