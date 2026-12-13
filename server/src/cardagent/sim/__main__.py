"""Play the practice calls, then say that reply time was not measured."""

from cardagent.sim.audio_sim import main as audio_main
from cardagent.sim.text_sim import main as text_main


def main() -> int:
    """Score every text practice call. Audio timing stays unmeasured."""
    code = text_main()
    audio_main()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
