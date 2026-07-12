from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml

BASE_DIR: Path = Path(__file__).parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="loremaster_", env_file=".env")

    # --- Text LLM (any litellm-supported provider) ---
    # Use the litellm model format, e.g. "gemini/gemini-3-pro-preview",
    # "openai/gpt-4o", "anthropic/claude-sonnet-4", "ollama/llama3".
    LLM_MODEL: str = "gemini/gemini-3-pro-preview"
    # Explicit API key for the text model. If left unset, litellm resolves the
    # key from the provider's standard environment variable (OPENAI_API_KEY,
    # ANTHROPIC_API_KEY, GEMINI_API_KEY, ...).
    LLM_API_KEY: str | None = None
    # Base URL for the text model's API. Required for self-hosted / remote
    # OpenAI-compatible endpoints such as Ollama, e.g.
    # "http://192.168.1.8:11434". Leave unset for hosted providers.
    LLM_API_BASE: str | None = None

    # --- Image generation ---
    # Registry key selecting one of the tools in `loremaster.tools`.
    IMAGE_GENERATION_TOOL: str = "gemini"
    # Model + key used by the generic, litellm-backed image tool ("litellm"),
    # e.g. "dall-e-3", "gpt-image-1".
    IMAGE_MODEL: str = "dall-e-3"
    IMAGE_API_KEY: str | None = None

    # Gemini/Imagen image tools use the google-genai SDK directly.
    GEMINI_API_KEY: str | None = None
    GEMINI_IMAGE_MODEL: str = "gemini-3-pro-image-preview"
    IMAGEN_MODEL: str = "imagen-4.0-generate-001"

    # --- Cloudinary ---
    CLOUD_NAME: str
    CLOUD_API_KEY: str
    CLOUD_API_SECRET: str

    DEFAULT_TEMPERATURE: float = 0.8
    DEBUG: bool = False

    DEFAULT_TEXT_STYLE: str = "traditional fantasy novel"
    DEFAULT_VISUAL_STYLE: str = "hand-drawn pencil sketch"
    DEFAULT_PARAGRAPHS: int = 2

    AGENTS_CONFIG_FILE: str = "agents.yaml"
    MAX_RETRIES: int = 1
    IMAGES_DIR_PATH: str = "images"

    @property
    def llm_api_key(self) -> str | None:
        """Resolve the text-model API key.

        Prefers the explicit ``LLM_API_KEY``; for Gemini models it falls back to
        the legacy ``GEMINI_API_KEY`` so existing configurations keep working.
        Returns ``None`` otherwise, letting litellm read the provider's standard
        environment variable.
        """
        if self.LLM_API_KEY:
            return self.LLM_API_KEY
        if self.LLM_MODEL.startswith("gemini/"):
            return self.GEMINI_API_KEY
        return None

    @property
    def agents(self):
        return yaml.safe_load((BASE_DIR / self.AGENTS_CONFIG_FILE).read_text())


settings = Settings()  # type: ignore [call-arg]
