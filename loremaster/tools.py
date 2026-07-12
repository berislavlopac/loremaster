import base64
from collections.abc import Callable
from functools import cache

import cloudinary.uploader
from crewai.tools import BaseTool

from loremaster.config import settings

cloudinary.config(
    cloud_name=settings.CLOUD_NAME,
    api_key=settings.CLOUD_API_KEY,
    api_secret=settings.CLOUD_API_SECRET,
    secure=True,
)


# --- Pluggable image tool registry ---
# Any provider can be added by writing a `BaseTool` subclass and decorating it
# with `@register_image_tool("<name>")`. Select the active one via the
# `LOREMASTER_IMAGE_GENERATION_TOOL` setting.
image_generation: dict[str, type[BaseTool]] = {}


def register_image_tool(name: str) -> Callable[[type[BaseTool]], type[BaseTool]]:
    def decorator(cls: type[BaseTool]) -> type[BaseTool]:
        image_generation[name] = cls
        return cls

    return decorator


@cache
def _gemini_client():
    """Lazily build the google-genai client so its key is only required when a
    Gemini/Imagen image tool is actually used."""
    from google import genai

    return genai.Client(api_key=settings.GEMINI_API_KEY)


@register_image_tool("imagen")
class ImagenTool(BaseTool):
    """Generates images using an Imagen model."""

    name: str = "Imagen Generator"
    description: str = (
        "Generates a high-quality image from a text prompt using the Imagen model."
    )

    def _run(self, prompt: str) -> str:
        """
        Generates the image and returns a URL or a confirmation message.
        """
        from google import genai

        # Call the Imagen model via the Gemini client
        response = _gemini_client().models.generate_images(
            model=settings.IMAGEN_MODEL,
            prompt=prompt,
            config=genai.types.GenerateImagesConfig(
                number_of_images=1,
                # You can add more configurations here, like aspect_ratio='16:9'
            ),
        )

        images = response.generated_images or []
        if images:
            image_data = images[0].image.image_bytes  # type: ignore [union-attr]
            encoded_image = base64.b64encode(image_data).decode("utf-8")
            return f"data:image/png;base64,{encoded_image}"
        else:
            raise RuntimeError(  # noqa: TRY003
                "ERROR: Image generation failed to return a valid image."
            )


@register_image_tool("gemini")
class GeminiImageTool(BaseTool):
    """Generates images using a Gemini model.."""

    name: str = "Gemini Image Generator"
    description: str = (
        "Generates a high-quality image from a text prompt using a Gemini model."
    )

    def _run(self, prompt: str) -> str:
        """
        Generates the image and returns a URL or a confirmation message.
        """
        from google import genai

        response = _gemini_client().models.generate_content(
            model=settings.GEMINI_IMAGE_MODEL,
            contents=f"Generate an image based on the following description: {prompt}",
            config=genai.types.GenerateContentConfig(response_modalities=["IMAGE"]),
        )

        for part in response.candidates[0].content.parts:
            if part.inline_data:
                image_data = part.inline_data.data
                encoded_image = base64.b64encode(image_data).decode("utf-8")
                return f"data:image/png;base64,{encoded_image}"

        raise RuntimeError(  # noqa: TRY003
            "ERROR: Image generation failed to return a valid image."
        )


@register_image_tool("litellm")
class LiteLLMImageTool(BaseTool):
    """Generates images using any litellm-supported image model.

    Configure the model and key via ``LOREMASTER_IMAGE_MODEL`` and
    ``LOREMASTER_IMAGE_API_KEY`` (e.g. ``dall-e-3``, ``gpt-image-1``). No
    provider-specific SDK is needed — litellm is already a dependency.
    """

    name: str = "LiteLLM Image Generator"
    description: str = (
        "Generates a high-quality image from a text prompt using any"
        " litellm-supported image model."
    )

    def _run(self, prompt: str) -> str:
        import litellm

        response = litellm.image_generation(
            model=settings.IMAGE_MODEL,
            prompt=prompt,
            api_key=settings.IMAGE_API_KEY,
        )

        data_list = response.data or []
        if data_list:
            data = data_list[0]
            if getattr(data, "b64_json", None):
                return f"data:image/png;base64,{data.b64_json}"
            if getattr(data, "url", None):
                return str(data.url)

        raise RuntimeError(  # noqa: TRY003
            "ERROR: Image generation failed to return a valid image."
        )
