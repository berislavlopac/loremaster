"""Test doubles for the application's ports."""

from collections.abc import Sequence
from dataclasses import dataclass

from loremaster.application.chat import (
    ChatModelError,
    Message,
    Reply,
    StopReason,
    Usage,
)


def a_reply(text: str, stop_reason: StopReason = StopReason.END_TURN) -> Reply:
    """A reply with plausible values for everything the test does not care about."""
    return Reply(
        text=text,
        stop_reason=stop_reason,
        usage=Usage(input_tokens=10, output_tokens=5),
        model="scripted",
    )


@dataclass(frozen=True)
class Call:
    system: str
    messages: list[Message]


class ScriptedChatModel:
    """A chat model that answers with outcomes written in advance, in order.

    An outcome is a reply to return or an error to raise. Every call is remembered,
    so a test can check what the model was sent.
    """

    def __init__(self, *outcomes: Reply | ChatModelError) -> None:
        self._outcomes = list(outcomes)
        self.calls: list[Call] = []

    async def complete(self, system: str, messages: Sequence[Message]) -> Reply:
        self.calls.append(Call(system, list(messages)))
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, ChatModelError):
            raise outcome
        return outcome
