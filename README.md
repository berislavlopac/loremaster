# LoreMaster

LoreMaster is a small agentic AI workflow with the following functionalities:

First, the workflow takes the following details as input:
* some information about the setting
* short description of a fictional character concept
* optional: name for the character
* optional: details about the desired styles for the writing and image

If the name is not provided, the agent will generate one based on the setting. Similarly, if the style details are not provided, it will try to infer the most appropriate ones, based on the setting details.

Then, the flow generates a detailed narrative description of the character.

Finally, as an option, the flow can generate a relevant prompt and trigger the generation of an image of that character, in the corresponding setting, in the specified or inferred visual style.

## Choosing models

### Text model

The text agents run through CrewAI's litellm-backed `LLM`, so **any litellm-supported
provider** can be used. Select it with two settings (via environment variables or
`.env`, all prefixed with `LOREMASTER_`):

| Setting | Description |
| --- | --- |
| `LLM_MODEL` | litellm model string, e.g. `gemini/gemini-3-pro-preview`, `openai/gpt-4o`, `anthropic/claude-sonnet-4`, `ollama/gemma3:27b`. |
| `LLM_API_KEY` | API key for that provider. If left unset, litellm reads the provider's standard variable (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, ...). For Gemini models it falls back to `LOREMASTER_GEMINI_API_KEY`. |
| `LLM_API_BASE` | Base URL of the model's API. Needed for self-hosted / remote OpenAI-compatible endpoints such as Ollama; leave unset for hosted providers. |

Example — switch the text model to OpenAI:

```dotenv
LOREMASTER_LLM_MODEL=openai/gpt-4o
LOREMASTER_LLM_API_KEY=sk-...
```

Example — use a self-hosted Ollama server (no API key needed):

```dotenv
LOREMASTER_LLM_MODEL=ollama/gemma3:27b
LOREMASTER_LLM_API_BASE=http://192.168.1.8:11434
```

> **Note on images with Ollama:** Ollama only serves text/vision language
> models — it cannot generate images. When using Ollama for text, keep
> `IMAGE_GENERATION_TOOL` on `gemini`/`imagen` or the `litellm` tool.

### Image model

Image generation uses a small pluggable registry. Select the active tool with
`LOREMASTER_IMAGE_GENERATION_TOOL`; built-in options are:

| Value | Backend |
| --- | --- |
| `gemini` | Gemini image model (`google-genai`), uses `LOREMASTER_GEMINI_API_KEY` / `GEMINI_IMAGE_MODEL`. |
| `imagen` | Imagen model (`google-genai`), uses `LOREMASTER_GEMINI_API_KEY` / `IMAGEN_MODEL`. |
| `litellm` | Any litellm-supported image model (e.g. `dall-e-3`, `gpt-image-1`), configured with `LOREMASTER_IMAGE_MODEL` / `LOREMASTER_IMAGE_API_KEY`. |

To add another image provider, write a `crewai.tools.BaseTool` subclass in
`loremaster/tools.py` and decorate it with `@register_image_tool("<name>")`; it
then becomes selectable by that name.

