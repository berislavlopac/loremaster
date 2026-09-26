# Playing

LoreMaster is not playable yet; the first playable version is milestone M0 (see
`ROADMAP.md`). This page will cover starting, saving and resuming a campaign; for now
it covers configuration.

## Configuration

Settings are read from environment variables prefixed with `LOREMASTER_`, or from a
`.env` file in the directory LoreMaster runs from. `.env.example` lists them all; copy
it to `.env` and fill in what you need.

| Variable | Default | What it sets |
|---|---|---|
| `LOREMASTER_ANTHROPIC_API_KEY` | none | Your Anthropic API key, required for Anthropic models. When unset, the standard `ANTHROPIC_API_KEY` variable is used instead; with neither, LoreMaster stops at startup and says so. |
| `LOREMASTER_NARRATOR_MODEL` | `anthropic:claude-sonnet-5` | The model that narrates, as `<provider>:<model>` |
| `LOREMASTER_MODEL_CALL_LOGGING_ENABLED` | `true` | Whether every call to a model is recorded in full |
| `LOREMASTER_MODEL_CALL_LOG_PATH` | `logs/model-calls.jsonl` | Where those records are written |

### Choosing a model

Any Claude model identifier works after `anthropic:`. Three sensible choices:

| Setting | Character |
|---|---|
| `anthropic:claude-sonnet-5` | The default: good narration at a moderate price |
| `anthropic:claude-opus-5` | More capable, and more expensive |
| `anthropic:claude-haiku-4-5` | The fastest and cheapest, and the least capable |

Current prices are on Anthropic's pricing page.

### The model-call log

With logging enabled, every call to a model is appended to the model-call log as one
line of JSON: the system prompt, the whole conversation sent, the reply, why the model
stopped, the tokens used (including what came from the prompt cache), and how long it
took. A failed call is recorded with its error.

The log contains the whole game, including anything the gamemaster keeps hidden from
you. Read it when you want to see how the game works; avoid it when you want to be
surprised.
