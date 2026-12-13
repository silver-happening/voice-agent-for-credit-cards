"""Audio practice call that does not invent a reply time.

A live phone call was not run. This module measures nothing: no voice-to-voice
time, no barge-in time, and no other millisecond figure.
"""

from __future__ import annotations

from dataclasses import dataclass

REASON = "Reply time was not measured on a live call."


@dataclass(frozen=True)
class AudioPractice:
    """Skip result. ``measured`` stays false because no call was timed."""

    measured: bool
    reason: str


def run_audio_practice() -> AudioPractice:
    """Report that reply time was not measured. No call is placed."""
    return AudioPractice(measured=False, reason=REASON)


def main(argv: list[str] | None = None) -> int:
    """Print the skip reason and return success. This command is not a failure."""
    del argv
    print(run_audio_practice().reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
