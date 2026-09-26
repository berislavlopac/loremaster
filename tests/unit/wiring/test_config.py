from pydantic import ValidationError
import pytest

from loremaster.wiring.config import ModelChoice, Provider, Settings


def settings_from_environment() -> Settings:
    """Settings from the environment alone, ignoring any local `.env` file."""
    return Settings(_env_file=None)  # type: ignore[call-arg]


def test_narrator_model_defaults_to_claude_sonnet(monkeypatch):
    monkeypatch.delenv("LOREMASTER_NARRATOR_MODEL", raising=False)

    assert settings_from_environment().narrator_model == ModelChoice(
        provider=Provider.ANTHROPIC, name="claude-sonnet-5"
    )


def test_narrator_model_is_read_as_provider_and_model(monkeypatch):
    monkeypatch.setenv("LOREMASTER_NARRATOR_MODEL", "anthropic:claude-haiku-4-5")

    assert settings_from_environment().narrator_model == ModelChoice(
        provider=Provider.ANTHROPIC, name="claude-haiku-4-5"
    )


@pytest.mark.parametrize(
    "value", ["claude-sonnet-5", "anthropic:", ":claude-sonnet-5", "openai:gpt-5"]
)
def test_narrator_model_rejects_a_missing_or_unknown_provider_or_model(
    monkeypatch, value
):
    monkeypatch.setenv("LOREMASTER_NARRATOR_MODEL", value)

    with pytest.raises(ValidationError):
        settings_from_environment()


def test_a_blank_variable_leaves_its_setting_at_the_default(monkeypatch):
    """A blank API key must not hide the SDK's own `ANTHROPIC_API_KEY`."""
    monkeypatch.setenv("LOREMASTER_ANTHROPIC_API_KEY", "")

    assert settings_from_environment().anthropic_api_key is None


def test_model_call_logging_is_enabled_by_default(monkeypatch):
    monkeypatch.delenv("LOREMASTER_MODEL_CALL_LOGGING_ENABLED", raising=False)

    assert settings_from_environment().model_call_logging_enabled
