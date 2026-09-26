import json

import pytest

from loremaster.application.chat import ChatModelError, Message, Role
from loremaster.infrastructure.models.wrappers import ChatModelLoggingWrapper
from tests.fakes import ScriptedChatModel, a_reply

CONVERSATION = [Message(role=Role.USER, text="I knock on the door of the inn.")]


def read_log(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


async def test_logging_wrapper_returns_the_wrapped_models_reply(tmp_path):
    reply = a_reply("The door opens a crack.")
    model = ChatModelLoggingWrapper(ScriptedChatModel(reply), tmp_path / "calls.jsonl")

    assert await model.complete("You are the narrator.", CONVERSATION) == reply


async def test_logging_wrapper_records_the_whole_request_and_reply(tmp_path):
    log_path = tmp_path / "logs" / "calls.jsonl"
    model = ChatModelLoggingWrapper(
        ScriptedChatModel(a_reply("The door opens a crack.")), log_path
    )

    await model.complete("You are the narrator.", CONVERSATION)

    [record] = read_log(log_path)
    assert record["system"] == "You are the narrator."
    assert record["messages"] == [
        {"role": "user", "text": "I knock on the door of the inn."}
    ]
    assert record["reply"]["text"] == "The door opens a crack."
    assert record["reply"]["usage"]["input_tokens"] == 10
    assert record["error"] is None


async def test_logging_wrapper_appends_one_line_per_call(tmp_path):
    log_path = tmp_path / "calls.jsonl"
    model = ChatModelLoggingWrapper(
        ScriptedChatModel(a_reply("First."), a_reply("Second.")), log_path
    )

    await model.complete("You are the narrator.", CONVERSATION)
    await model.complete("You are the narrator.", CONVERSATION)

    assert [record["reply"]["text"] for record in read_log(log_path)] == [
        "First.",
        "Second.",
    ]


async def test_logging_wrapper_records_a_failed_call_and_lets_the_error_through(
    tmp_path,
):
    log_path = tmp_path / "calls.jsonl"
    model = ChatModelLoggingWrapper(
        ScriptedChatModel(ChatModelError("Overloaded")), log_path
    )

    with pytest.raises(ChatModelError, match="Overloaded"):
        await model.complete("You are the narrator.", CONVERSATION)

    [record] = read_log(log_path)
    assert record["error"] == "Overloaded"
    assert record["reply"] is None
