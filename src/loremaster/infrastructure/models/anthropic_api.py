"""The `ChatModel` port implemented on the Anthropic Messages API.

The SDK's types stay in this module: requests are built from our `Message`s and
responses are read back into our `Reply`.
"""

from collections.abc import Sequence
from typing import assert_never

import anthropic
from anthropic.types import MessageParam
from anthropic.types import StopReason as AnthropicStopReason

from loremaster.application.chat import (
    ChatModelError,
    Message,
    Reply,
    Role,
    StopReason,
    Usage,
)


class AnthropicChatModel:
    """A Claude model reached through the Anthropic API."""

    def __init__(
        self,
        client: anthropic.AsyncAnthropic,
        model: str,
        *,
        max_tokens: int = 16_000,
    ) -> None:
        """Wrap an API client for one model.

        Args:
            client: The API client, carrying the credentials.
            model: The model identifier, such as `claude-sonnet-5`.
            max_tokens: The ceiling on a reply's length, thinking included. Only a
                limit: the model writes as much as it needs, up to this.
        """
        self._client = client
        self._model = model
        self._max_tokens = max_tokens

    async def complete(self, system: str, messages: Sequence[Message]) -> Reply:
        """Send the conversation to the model and return its reply.

        The request asks for prompt caching, so the provider can reuse the work of
        reading the part of the conversation it has already seen.

        Raises:
            ChatModelError: When the API fails or cannot be reached (after the
                client's own retries), or stops for a reason the port cannot express.
        """
        try:
            response = await self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=system,
                messages=[_to_message_param(message) for message in messages],
                cache_control={"type": "ephemeral"},
            )
        except anthropic.APIError as error:
            raise ChatModelError(f"The Anthropic API call failed: {error}") from error

        if response.stop_reason is None:
            raise ChatModelError("The Anthropic API returned no stop reason.")
        return Reply(
            # Thinking blocks are left out: only the text is part of the conversation.
            text="".join(
                block.text for block in response.content if block.type == "text"
            ),
            stop_reason=_to_stop_reason(response.stop_reason),
            usage=Usage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                cache_read_tokens=response.usage.cache_read_input_tokens or 0,
                cache_write_tokens=response.usage.cache_creation_input_tokens or 0,
            ),
            model=response.model,
            request_id=response._request_id,
        )


def _to_message_param(message: Message) -> MessageParam:
    match message.role:
        case Role.USER:
            return {"role": "user", "content": message.text}
        case Role.ASSISTANT:
            return {"role": "assistant", "content": message.text}
        case unreachable:
            assert_never(unreachable)


def _to_stop_reason(stop_reason: AnthropicStopReason) -> StopReason:
    """Translate the API's stop reason into the port's.

    Raises:
        ChatModelError: For stop reasons that only arise from features this adapter
            does not request: tools, stop sequences and server-side tools.
    """
    match stop_reason:
        case "end_turn":
            return StopReason.END_TURN
        case "max_tokens":
            return StopReason.MAX_TOKENS
        case "refusal":
            return StopReason.REFUSAL
        case "model_context_window_exceeded":
            return StopReason.CONTEXT_WINDOW_EXCEEDED
        case "tool_use" | "stop_sequence" | "pause_turn":
            raise ChatModelError(f"Unexpected stop reason: {stop_reason}")
        case unreachable:
            assert_never(unreachable)
