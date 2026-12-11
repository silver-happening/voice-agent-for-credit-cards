"""Voice pipeline: builder, bot runner, barge-in, and call lifecycle."""

from cardagent.pipeline.bot import run_bot
from cardagent.pipeline.deps import BotDeps, stub_deps

__all__ = ["BotDeps", "run_bot", "stub_deps"]
