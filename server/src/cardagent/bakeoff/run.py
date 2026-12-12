"""Call Sarvam for the bake-off and write the measured table.

The command refuses to invent scores when ``SARVAM_API_KEY`` is missing.
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import sys
import time
import wave
from pathlib import Path
from typing import Any

import httpx

from cardagent.bakeoff.corpus import (
    LLM_SYSTEM,
    LLM_TURNS,
    TTFB_REPEATS,
    TTS_SAMPLE,
    TTS_VOICES,
    UTTERANCES,
    validate_corpus,
)
from cardagent.bakeoff.findings import tts_module_mentions_timestamps
from cardagent.bakeoff.report import render_section, write_section
from cardagent.bakeoff.score import corpus_number_recall, corpus_wer, median, meets_stt_gate

STT_URL = "https://api.sarvam.ai/speech-to-text"
TTS_URL = "https://api.sarvam.ai/text-to-speech"
TTS_WS = "wss://api.sarvam.ai/text-to-speech/ws?model=bulbul:v4-flash&send_completion_event=true"
LLM_URL = "https://api.sarvam.ai/v1/chat/completions"
TTS_MODEL = "bulbul:v4-flash"
STT_MODEL = "saaras:v4"
LLM_MODEL = "sarvam-105b-conversations"
SAMPLE_RATE = 24000

_TOOL = {
    "type": "function",
    "function": {
        "name": "recommend_card",
        "description": "Recommend one HDFC credit card.",
        "parameters": {
            "type": "object",
            "properties": {
                "card_id": {
                    "type": "string",
                    "enum": [
                        "hdfc-moneyback-plus",
                        "hdfc-millennia",
                        "hdfc-regalia-gold",
                        "hdfc-swiggy",
                        "hdfc-fd",
                    ],
                }
            },
            "required": ["card_id"],
        },
    },
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def as_wav(audio: bytes, sample_rate: int = SAMPLE_RATE) -> bytes:
    """Return a WAV file. Sarvam usually already sends one."""
    if audio.startswith(b"RIFF"):
        return audio
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(audio)
    return buffer.getvalue()


def _card_id_from_arguments(raw: str) -> str | None:
    if not raw.strip():
        return None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, dict):
        value = parsed.get("card_id")
        if isinstance(value, str):
            return value
    return None


async def _request(
    client: httpx.AsyncClient, method: str, url: str, **kwargs: Any
) -> httpx.Response:
    response = await client.request(method, url, **kwargs)
    if response.status_code == 429:
        await asyncio.sleep(2)
        response = await client.request(method, url, **kwargs)
    return response


def _tts_payload(text: str, speaker: str, *, language_field: str) -> dict[str, Any]:
    return {
        "text": text,
        language_field: "hi-IN",
        "speaker": speaker,
        "model": TTS_MODEL,
        "pace": 1.0,
        "speech_sample_rate": SAMPLE_RATE,
        "enable_preprocessing": True,
    }


async def synthesize(client: httpx.AsyncClient, text: str, speaker: str) -> bytes:
    response = await _request(
        client,
        "POST",
        TTS_URL,
        json=_tts_payload(text, speaker, language_field="language_code"),
    )
    if response.status_code == 400:
        response = await _request(
            client,
            "POST",
            TTS_URL,
            json=_tts_payload(text, speaker, language_field="target_language_code"),
        )
    response.raise_for_status()
    body = response.json()
    audios = body.get("audios")
    if not isinstance(audios, list) or not audios or not isinstance(audios[0], str):
        raise RuntimeError("Sarvam text-to-speech returned no audio")
    return as_wav(base64.b64decode(audios[0]))


async def transcribe(
    client: httpx.AsyncClient,
    wav: bytes,
    *,
    word_timestamps: bool,
) -> tuple[str, bool]:
    data = {
        "model": STT_MODEL,
        "mode": "codemix",
        "language_code": "hi-IN",
    }
    if word_timestamps:
        data["timestamp_granularity"] = "word"
    response = await _request(
        client,
        "POST",
        STT_URL,
        data=data,
        files={"file": ("clip.wav", wav, "audio/wav")},
    )
    response.raise_for_status()
    body = response.json()
    transcript = body.get("transcript")
    if not isinstance(transcript, str):
        raise RuntimeError("Sarvam speech-to-text returned no transcript")
    words = body.get("words")
    return transcript, isinstance(words, list) and len(words) > 0


async def tts_ttfb(api_key: str, speaker: str) -> float:
    """Seconds from the text message to the first audio frame."""
    import websockets

    headers = {"api-subscription-key": api_key}
    async with websockets.connect(TTS_WS, additional_headers=headers, open_timeout=20) as socket:
        config = {
            "type": "config",
            "data": {
                "target_language_code": "hi-IN",
                "speaker": speaker,
                "speech_sample_rate": str(SAMPLE_RATE),
                "enable_preprocessing": True,
                "min_buffer_size": 30,
                "output_audio_codec": "linear16",
                "pace": 1.0,
                "model": TTS_MODEL,
            },
        }
        await socket.send(json.dumps(config))
        started = time.perf_counter()
        await socket.send(json.dumps({"type": "text", "data": {"text": TTS_SAMPLE}}))
        await socket.send(json.dumps({"type": "flush"}))
        while True:
            raw = await asyncio.wait_for(socket.recv(), timeout=30)
            if not isinstance(raw, str):
                continue
            message = json.loads(raw)
            if message.get("type") == "audio":
                return time.perf_counter() - started
            if message.get("type") == "error":
                detail = message.get("data", {})
                text = detail.get("message") if isinstance(detail, dict) else "tts error"
                raise RuntimeError(str(text))


async def llm_turn(client: httpx.AsyncClient, user: str) -> tuple[float | None, str | None]:
    payload = {
        "model": LLM_MODEL,
        "temperature": 0.3,
        "max_tokens": 160,
        "stream": True,
        "tools": [_TOOL],
        "messages": [
            {"role": "system", "content": LLM_SYSTEM},
            {"role": "user", "content": user},
        ],
    }
    started = time.perf_counter()
    ttft: float | None = None
    arguments = ""
    async with client.stream("POST", LLM_URL, json=payload) as response:
        response.raise_for_status()
        async for line in response.aiter_lines():
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]" or not data:
                continue
            event = json.loads(data)
            choices = event.get("choices")
            if not isinstance(choices, list) or not choices:
                continue
            delta = choices[0].get("delta", {})
            if not isinstance(delta, dict):
                continue
            content = delta.get("content")
            tool_calls = delta.get("tool_calls")
            if ttft is None and (content or tool_calls):
                ttft = time.perf_counter() - started
            if isinstance(tool_calls, list):
                for call in tool_calls:
                    if not isinstance(call, dict):
                        continue
                    function = call.get("function")
                    if isinstance(function, dict) and isinstance(function.get("arguments"), str):
                        arguments += function["arguments"]
    return ttft, _card_id_from_arguments(arguments)


def _note(label: str) -> None:
    print(label, file=sys.stderr, flush=True)


async def run(api_key: str) -> int:
    validate_corpus()
    root = repo_root()
    headers = {"api-subscription-key": api_key, "Authorization": f"Bearer {api_key}"}
    timeout = httpx.Timeout(60.0, connect=20.0)
    transcripts: dict[str, str] = {}
    stt_words = False
    asked_words = False
    async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
        for item in UTTERANCES:
            _note(f"speech {item.id}")
            wav = await synthesize(client, item.reference, "simran_enhi_customer")
            want_words = item.language == "hinglish" and not asked_words
            transcript, found_words = await transcribe(client, wav, word_timestamps=want_words)
            if want_words:
                asked_words = True
                stt_words = found_words
            transcripts[item.id] = transcript
            await asyncio.sleep(0.15)
        samples = root / "data" / "bakeoff" / "samples"
        samples.mkdir(parents=True, exist_ok=True)
        for voice in TTS_VOICES:
            wav = await synthesize(client, TTS_SAMPLE, voice)
            (samples / f"{voice}.wav").write_bytes(wav)
        ttfts: list[float] = []
        tool_hits = 0
        for turn in LLM_TURNS:
            _note(f"model {turn.id}")
            ttft, card_id = await llm_turn(client, turn.user)
            if ttft is not None:
                ttfts.append(ttft)
            if card_id == turn.card_id:
                tool_hits += 1
            await asyncio.sleep(0.15)
    ttfb: dict[str, float | None] = {}
    for voice in TTS_VOICES:
        samples_s: list[float] = []
        for _repeat in range(TTFB_REPEATS):
            _note(f"first audio {voice}")
            try:
                samples_s.append(await tts_ttfb(api_key, voice))
            except Exception as exc:
                _note(f"first audio failed for {voice}: {type(exc).__name__}")
                break
        ttfb[voice] = median(samples_s)
    hinglish_pairs = [
        (item.reference, transcripts[item.id]) for item in UTTERANCES if item.language == "hinglish"
    ]
    english_pairs = [
        (item.reference, transcripts[item.id]) for item in UTTERANCES if item.language == "english"
    ]
    number_rows = [(item.numbers, transcripts[item.id]) for item in UTTERANCES if item.numbers]
    hinglish_wer = corpus_wer(hinglish_pairs)
    english_wer = corpus_wer(english_pairs)
    number_recall = corpus_number_recall(number_rows)
    number_count = sum(len(item.numbers) for item in UTTERANCES)
    results: dict[str, Any] = {
        "hinglish_count": sum(1 for item in UTTERANCES if item.language == "hinglish"),
        "english_count": sum(1 for item in UTTERANCES if item.language == "english"),
        "hinglish_wer": hinglish_wer,
        "english_wer": english_wer,
        "number_count": number_count,
        "number_recall": number_recall,
        "synthetic_gate": meets_stt_gate(hinglish_wer, number_recall),
        "tts_ttfb_s": ttfb,
        "llm_count": len(LLM_TURNS),
        "llm_ttft_s": median(ttfts),
        "tool_accuracy": tool_hits / len(LLM_TURNS),
        "stt_word_timestamps": stt_words,
        "tts_word_timestamps": tts_module_mentions_timestamps(),
        "transcripts": transcripts,
    }
    out = root / "docs" / "bakeoff-results.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_section(root / "docs" / "provider-bakeoff.md", render_section(results))
    _note(
        "Hinglish synthetic word error "
        f"{_format_ratio(hinglish_wer)}; number recall {_format_ratio(number_recall)}; "
        f"synthetic gate {'pass' if results['synthetic_gate'] else 'miss'}"
    )
    _note(f"Voice samples: {samples}")
    return 0 if results["synthetic_gate"] else 1


def _format_ratio(value: float | None) -> str:
    if value is None:
        return "not measured"
    return f"{value * 100:.1f}%"


def _public_error(exc: BaseException) -> str:
    text = f"{type(exc).__name__}: {exc}"
    secret = os.environ.get("SARVAM_API_KEY", "").strip()
    if secret:
        text = text.replace(secret, "[redacted]")
    return text[:300]


def main() -> int:
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        print(
            "SARVAM_API_KEY is not set in this terminal. No scores were written.",
            file=sys.stderr,
        )
        return 2
    try:
        return asyncio.run(run(key))
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text[:180].replace("\n", " ")
        print(
            f"Sarvam returned HTTP {exc.response.status_code}: {_public_error(exc)}. {detail}",
            file=sys.stderr,
        )
        print("No gate was claimed.", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Bake-off stopped: {_public_error(exc)}", file=sys.stderr)
        print("No gate was claimed.", file=sys.stderr)
        return 1
