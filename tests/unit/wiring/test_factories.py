from pydantic import SecretStr

from loremaster.infrastructure.models.anthropic_api import AnthropicChatModel
from loremaster.infrastructure.models.wrappers import ChatModelLoggingWrapper
from loremaster.wiring.config import Settings
from loremaster.wiring.factories import build_narrator_model


def test_narrator_model_is_wrapped_in_the_model_call_log_by_default():
    settings = Settings(_env_file=None, anthropic_api_key=SecretStr("test-key"))  # type: ignore[call-arg]

    assert isinstance(build_narrator_model(settings), ChatModelLoggingWrapper)


def test_narrator_model_is_left_unwrapped_when_model_call_logging_is_disabled():
    settings = Settings(  # type: ignore[call-arg]
        _env_file=None,
        anthropic_api_key=SecretStr("test-key"),
        model_call_logging_enabled=False,
    )

    assert isinstance(build_narrator_model(settings), AnthropicChatModel)
