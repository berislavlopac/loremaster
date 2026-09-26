"""Builds the adapters that configuration asks for, and plugs them into ports."""

from typing import assert_never

import anthropic

from loremaster.application.chat import ChatModel
from loremaster.infrastructure.models.anthropic_api import AnthropicChatModel
from loremaster.infrastructure.models.wrappers import ChatModelLoggingWrapper
from loremaster.wiring.config import ModelChoice, Provider, Settings


def build_narrator_model(settings: Settings) -> ChatModel:
    """Build the narrator's model, wrapped in the model-call log when that is enabled.

    Args:
        settings: The configuration to build from.

    Returns:
        The model, ready to use.
    """
    model = _build_chat_model(settings.narrator_model, settings)
    if settings.model_call_logging_enabled:
        model = ChatModelLoggingWrapper(model, settings.model_call_log_path)
    return model


def _build_chat_model(choice: ModelChoice, settings: Settings) -> ChatModel:
    match choice.provider:
        case Provider.ANTHROPIC:
            api_key = settings.anthropic_api_key
            client = anthropic.AsyncAnthropic(
                api_key=api_key.get_secret_value() if api_key else None
            )
            return AnthropicChatModel(client, choice.name)
        case unreachable:
            assert_never(unreachable)
