"""Send one line to the narrator's model and print its reply.

A way to see a real model call on its own, outside the game: it uses the same
settings and wiring as the game, so the call is also recorded in the model-call log.

Usage: `just try-model "I reach the gates of Bree at dusk."`
"""

import asyncio
import sys

from loremaster.application.chat import ChatModelError, Message, Role
from loremaster.wiring.config import ConfigurationError, Settings
from loremaster.wiring.factories import build_narrator_model

SYSTEM = "You are the narrator of a solo game set in Middle-earth."
DEFAULT_LINE = "I reach the gates of Bree at dusk."


async def main(line: str) -> int:
    """Make the call and print the outcome.

    Args:
        line: What the player says.

    Returns:
        The process exit status: 0 on a reply, 1 when there was none.
    """
    settings = Settings()
    try:
        model = build_narrator_model(settings)
        reply = await model.complete(SYSTEM, [Message(role=Role.USER, text=line)])
    except ConfigurationError as error:
        print(f"Not configured: {error}", file=sys.stderr)
        return 1
    except ChatModelError as error:
        print(f"The call failed: {error}", file=sys.stderr)
        return 1
    print(reply.text)
    print()
    print(f"model:       {reply.model}")
    print(f"stopped:     {reply.stop_reason}")
    print(f"usage:       {reply.usage}")
    if settings.model_call_logging_enabled:
        print(f"logged to:   {settings.model_call_log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(" ".join(sys.argv[1:]) or DEFAULT_LINE)))
