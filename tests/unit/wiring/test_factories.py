from pydantic import SecretStr
import pytest

from loremaster.infrastructure.models.anthropic_api import AnthropicChatModel
from loremaster.infrastructure.models.wrappers import ChatModelLoggingWrapper
from loremaster.wiring.config import ConfigurationError, Settings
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


def test_narrator_model_is_refused_without_an_anthropic_api_key(monkeypatch):
    """Refuses at build time, naming both variables that could hold the key."""
    monkeypatch.delenv("LOREMASTER_ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    with pytest.raises(
        ConfigurationError, match=r"LOREMASTER_ANTHROPIC_API_KEY.*ANTHROPIC_API_KEY"
    ):
        build_narrator_model(settings)
