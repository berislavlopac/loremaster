"""The `ChatModel` port: how the application talks to a language model.

A chat model is stateless. Every call carries the system prompt and the whole
conversation so far, and returns one reply; anything that looks like memory is the
caller sending the history again. These types are ours, so that no provider's SDK
types reach the application or the domain.
"""

from collections.abc import Sequence
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict


class Role(StrEnum):
    """Who wrote a message in the conversation."""

    USER = "user"
    ASSISTANT = "assistant"


class Message(BaseModel):
    """One turn of the conversation sent to a model."""

    model_config = ConfigDict(frozen=True)

    role: Role
    text: str


class StopReason(StrEnum):
    """Why the model stopped writing its reply."""

    END_TURN = "end_turn"
    """The model finished what it had to say."""
    MAX_TOKENS = "max_tokens"
    """The reply hit the output limit and is cut off."""
    REFUSAL = "refusal"
    """The provider declined to answer; the reply may be empty or partial."""
    CONTEXT_WINDOW_EXCEEDED = "context_window_exceeded"
    """The conversation no longer fits in what the model can read at once."""


class Usage(BaseModel):
    """Tokens consumed by one call, which is what providers bill by."""

    model_config = ConfigDict(frozen=True)

    input_tokens: int
    """Input read at full price."""
    output_tokens: int
    """Tokens the model wrote, including any thinking."""
    cache_read_tokens: int = 0
    """Input served from the provider's prompt cache, at a fraction of the price."""
    cache_write_tokens: int = 0
    """Input stored in the prompt cache for later calls, at a small premium."""


class Reply(BaseModel):
    """What a model returned for one call."""

    model_config = ConfigDict(frozen=True)

    text: str
    stop_reason: StopReason
    usage: Usage
    model: str
    """The model that actually answered, as the provider names it."""
    request_id: str | None = None
    """The provider's identifier for the call, for matching it with their records."""


class ChatModelError(Exception):
    """A model could not be reached, or answered in a way the port cannot express."""


class ChatModel(Protocol):
    """A language model that answers a conversation."""

    async def complete(self, system: str, messages: Sequence[Message]) -> Reply:
        """Send the conversation and return the model's reply.

        Args:
            system: Instructions that frame the whole conversation.
            messages: The conversation so far, oldest first, starting with the user.

        Returns:
            The model's reply, with why it stopped and what it cost.

        Raises:
            ChatModelError: When the provider fails or cannot be reached, or returns
                something the port has no way to express.
        """
        ...
