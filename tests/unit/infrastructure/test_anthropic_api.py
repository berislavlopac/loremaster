"""The Anthropic adapter, tested through a fake HTTP transport.

The real SDK client is used, so these tests see the exact request that would go over
the wire, and read back a response shaped like the API's.
"""

from http import HTTPStatus
import json
from typing import Any

import anthropic
import httpx2
import pytest

from loremaster.application.chat import ChatModelError, Message, Role, StopReason
from loremaster.infrastructure.models.anthropic_api import AnthropicChatModel

CONVERSATION = [
    Message(role=Role.USER, text="I take the East Road."),
    Message(role=Role.ASSISTANT, text="The road runs grey under a low sky."),
    Message(role=Role.USER, text="I keep walking until dusk."),
]


def an_api_response(**overrides: Any) -> dict[str, Any]:
    response = {
        "id": "msg_01",
        "type": "message",
        "role": "assistant",
        "model": "claude-sonnet-5",
        "content": [{"type": "text", "text": "Dusk finds you near Weathertop."}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 12, "output_tokens": 8},
    }
    return response | overrides


class FakeApi:
    """Answers every request with one canned response, and keeps the requests."""

    def __init__(
        self,
        body: dict[str, Any] | None = None,
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        self.body = body if body is not None else an_api_response()
        self.status = status
        self.requests: list[dict[str, Any]] = []

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(json.loads(request.content))
        return httpx2.Response(
            self.status, json=self.body, headers={"request-id": "req_01"}
        )

    def model(self, name: str = "claude-sonnet-5") -> AnthropicChatModel:
        client = anthropic.AsyncAnthropic(
            api_key="test-key",
            max_retries=0,
            http_client=anthropic.DefaultAsyncHttpxClient(
                transport=httpx2.MockTransport(self.handle)
            ),
        )
        return AnthropicChatModel(client, name)


async def test_complete_sends_the_system_prompt_and_the_whole_conversation():
    api = FakeApi()

    await api.model().complete("You are the narrator.", CONVERSATION)

    request = api.requests[0]
    assert request["model"] == "claude-sonnet-5"
    assert request["system"] == "You are the narrator."
    assert request["messages"] == [
        {"role": "user", "content": "I take the East Road."},
        {"role": "assistant", "content": "The road runs grey under a low sky."},
        {"role": "user", "content": "I keep walking until dusk."},
    ]


async def test_complete_asks_for_prompt_caching():
    api = FakeApi()

    await api.model().complete("You are the narrator.", CONVERSATION)

    assert api.requests[0]["cache_control"] == {"type": "ephemeral"}


async def test_complete_returns_the_text_of_the_reply_without_the_thinking():
    api = FakeApi(
        an_api_response(
            content=[
                {"type": "thinking", "thinking": "", "signature": "sig"},
                {"type": "text", "text": "Dusk finds you "},
                {"type": "text", "text": "near Weathertop."},
            ]
        )
    )

    reply = await api.model().complete("You are the narrator.", CONVERSATION)

    assert reply.text == "Dusk finds you near Weathertop."


async def test_complete_reports_token_usage_including_the_prompt_cache():
    api = FakeApi(
        an_api_response(
            usage={
                "input_tokens": 12,
                "output_tokens": 8,
                "cache_read_input_tokens": 2048,
                "cache_creation_input_tokens": 64,
            }
        )
    )

    reply = await api.model().complete("You are the narrator.", CONVERSATION)

    assert reply.usage.input_tokens == 12
    assert reply.usage.output_tokens == 8
    assert reply.usage.cache_read_tokens == 2048
    assert reply.usage.cache_write_tokens == 64


async def test_complete_reports_the_answering_model_and_the_request_id():
    api = FakeApi()

    reply = await api.model().complete("You are the narrator.", CONVERSATION)

    assert reply.model == "claude-sonnet-5"
    assert reply.request_id == "req_01"


@pytest.mark.parametrize(
    ("api_stop_reason", "stop_reason"),
    [
        ("end_turn", StopReason.END_TURN),
        ("max_tokens", StopReason.MAX_TOKENS),
        ("refusal", StopReason.REFUSAL),
        ("model_context_window_exceeded", StopReason.CONTEXT_WINDOW_EXCEEDED),
    ],
)
async def test_complete_reports_why_the_model_stopped(api_stop_reason, stop_reason):
    api = FakeApi(an_api_response(stop_reason=api_stop_reason))

    reply = await api.model().complete("You are the narrator.", CONVERSATION)

    assert reply.stop_reason == stop_reason


async def test_complete_refuses_a_stop_reason_from_a_feature_it_never_requested():
    """Tool use cannot happen when no tools were offered, so it is an error."""
    api = FakeApi(an_api_response(stop_reason="tool_use"))

    with pytest.raises(ChatModelError, match="tool_use"):
        await api.model().complete("You are the narrator.", CONVERSATION)


async def test_complete_raises_a_chat_model_error_when_the_api_fails():
    api = FakeApi(
        {"type": "error", "error": {"type": "api_error", "message": "Overloaded"}},
        status=HTTPStatus.INTERNAL_SERVER_ERROR,
    )

    with pytest.raises(ChatModelError, match="Overloaded"):
        await api.model().complete("You are the narrator.", CONVERSATION)
