"""Write the measured bake-off table into the docs page."""

from __future__ import annotations

from pathlib import Path
from typing import Any

START = "<!-- bakeoff:start -->"
END = "<!-- bakeoff:end -->"


def _pct(value: float | None) -> str:
    if value is None:
        return "not measured"
    return f"{value * 100:.1f}%"


def _seconds(value: float | None) -> str:
    if value is None:
        return "not measured"
    return f"{value:.3f}s"


def render_section(results: dict[str, Any]) -> str:
    """Markdown table for one completed run. Synthetic scores stay labeled."""
    voices = results.get("tts_ttfb_s", {})
    voice_lines = []
    if isinstance(voices, dict):
        for name, value in voices.items():
            shown = _seconds(value if isinstance(value, float) else None)
            voice_lines.append(f"| TTS websocket TTFB, {name} | 3 | {shown} | lower is better |")
    if not voice_lines:
        voice_lines.append("| TTS websocket TTFB | 0 | not measured | lower is better |")
    if results.get("synthetic_gate"):
        gate = "inside the synthetic bar"
    else:
        gate = "outside the synthetic bar"
    stt_words = "yes" if results.get("stt_word_timestamps") else "no"
    tts_words = "yes" if results.get("tts_word_timestamps") else "no"
    lines = [
        START,
        "",
        "These rows are from one `make bakeoff` run. Speech-to-text word error is a",
        "synthetic round trip: Bulbul reads the script and Saaras transcribes it.",
        "That is not word error on a human voice. A pass here does not close the",
        "human-speech gate. A miss is a reason to listen again before changing a default.",
        "",
        "| Check | Sample | Result | Bar |",
        "| --- | --- | --- | --- |",
        f"| Hinglish word error, synthetic | {results.get('hinglish_count', 0)} lines "
        f"| {_pct(results.get('hinglish_wer'))} | 15% or lower |",
        f"| English word error, synthetic | {results.get('english_count', 0)} lines "
        f"| {_pct(results.get('english_wer'))} | informational |",
        f"| Number recall, synthetic | {results.get('number_count', 0)} numbers "
        f"| {_pct(results.get('number_recall'))} | 95% or higher |",
        f"| Synthetic speech gate | | {gate} | both bars |",
        *voice_lines,
        f"| Language-model time to first token, median | {results.get('llm_count', 0)} turns "
        f"| {_seconds(results.get('llm_ttft_s'))} | informational |",
        f"| Language-model tool card, exact | {results.get('llm_count', 0)} turns "
        f"| {_pct(results.get('tool_accuracy'))} | informational |",
        f"| Saaras REST word timestamps | 1 clip | {stt_words} | does not drive barge-in |",
        f"| Bulbul word timestamps in Pipecat | code | {tts_words} | sentence timing stays |",
        "| Deepgram Nova-3 multi | | not measured | left as a benchmark |",
        "| Cartesia | | not measured | left as a benchmark |",
        "| Smart-Turn on Hinglish | live call | caller said it felt fine | keep smart_turn |",
        "",
        END,
        "",
    ]
    return "\n".join(lines)


def pending_section() -> str:
    return "\n".join(
        [
            START,
            "",
            "No Sarvam run is recorded yet. `make bakeoff` fills this table when",
            "`SARVAM_API_KEY` is set in the terminal. Empty cells are not a pass.",
            "",
            "| Check | Sample | Result | Bar |",
            "| --- | --- | --- | --- |",
            "| Hinglish word error, synthetic | 40 lines | not measured | 15% or lower |",
            "| English word error, synthetic | 20 lines | not measured | informational |",
            "| Number recall, synthetic | scripted digits | not measured | 95% or higher |",
            "| TTS websocket time to first audio | 4 voices | not measured | lower is better |",
            "| Language-model time to first token | 20 turns | not measured | informational |",
            "| Language-model tool card, exact | 20 turns | not measured | informational |",
            "| Bulbul word timestamps in Pipecat | code | no | sentence timing stays |",
            "| Deepgram Nova-3 multi | | not measured | left as a benchmark |",
            "| Cartesia | | not measured | left as a benchmark |",
            "| Smart-Turn on Hinglish | live call | caller said it felt fine | keep smart_turn |",
            "",
            END,
            "",
        ]
    )


def replace_section(document: str, section: str) -> str:
    start = document.find(START)
    end = document.find(END)
    if start < 0 or end < 0 or end < start:
        raise ValueError("docs/provider-bakeoff.md is missing the bake-off markers")
    end = end + len(END)
    if document[end : end + 1] == "\n":
        end += 1
    return document[:start] + section + document[end:]


def write_section(path: Path, section: str) -> None:
    path.write_text(replace_section(path.read_text(encoding="utf-8"), section), encoding="utf-8")
