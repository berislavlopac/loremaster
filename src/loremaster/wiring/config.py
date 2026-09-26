"""Settings, read from `LOREMASTER_`-prefixed environment variables and `.env`."""

from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import (
    AliasChoices,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    SecretStr,
)
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class ConfigurationError(Exception):
    """The settings do not allow what was asked for, such as a model with no key."""


class Provider(StrEnum):
    """An API through which models are reached; each has its own adapter."""

    ANTHROPIC = "anthropic"


class ModelChoice(BaseModel):
    """A model, and the provider that serves it."""

    model_config = ConfigDict(frozen=True)

    provider: Provider
    name: str
    """The model's identifier, as the provider names it."""


def _split_provider(value: object) -> object:
    """Read a model choice written in configuration as `<provider>:<model>`.

    Raises:
        ValueError: When the string lacks the provider or the model.
    """
    if not isinstance(value, str):
        return value
    provider, separator, name = value.partition(":")
    if not (provider and separator and name):
        raise ValueError(
            f"Expected '<provider>:<model>', such as 'anthropic:claude-sonnet-5';"
            f" got {value!r}."
        )
    return {"provider": provider, "name": name}


type ModelChoiceSetting = Annotated[
    ModelChoice,
    NoDecode,  # the value is a plain `<provider>:<model>` string, not JSON
    BeforeValidator(_split_provider),
]
"""A `ModelChoice` as written in configuration, such as `anthropic:claude-sonnet-5`."""


class Settings(BaseSettings):
    """Everything that can be configured, with the defaults used when it is not."""

    model_config = SettingsConfigDict(
        env_prefix="LOREMASTER_",
        env_file=".env",
        env_ignore_empty=True,  # a variable left blank means "use the default"
        extra="ignore",
        validate_by_name=True,  # fields with aliases can still be set by name
    )

    narrator_model: ModelChoiceSetting = ModelChoice(
        provider=Provider.ANTHROPIC, name="claude-sonnet-5"
    )
    """The model that narrates the game."""
    anthropic_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "LOREMASTER_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY"
        ),
    )
    """The Anthropic API key, from `LOREMASTER_ANTHROPIC_API_KEY` or, failing that,
    the standard `ANTHROPIC_API_KEY`."""
    model_call_logging_enabled: bool = True
    """Whether every model call is recorded, in full, to the model-call log."""
    model_call_log_path: Path = Path("logs/model-calls.jsonl")
    """Where the model-call log is written."""
