# Roadmap

What is next, and what is still open. Milestones come from `BRIEF.md` section 11;
each one ends in something playable. Steps within a milestone introduce one concept
each, and are proposals until they are started.

## Milestones

| # | Milestone | Status |
|---|---|---|
| M0 | Skeleton: CLI loop, narrator only, save and resume, model-call logging | **In progress** |
| M1 | Character sheet and `roll_test()` for one kind of test | |
| M2 | Telling Table oracle as a tool | |
| M3 | Session end: recap, and a planner updating threads and arc | |
| M4 | Journey phase | |
| M5+ | Council, Fellowship phase, character maker integration, a better UI | |

### M0 steps

A step is finished when its documentation is: `docs/architecture.md` updated, with
Mermaid diagrams of what the step built (the graph above all), and a note in
`docs/concepts/` for each concept it introduced.

1. **Scaffolding**: layered package, tooling, agent instructions, first decisions,
   documentation skeleton with the layer diagram. *Done.*
2. **The `ChatModel` port**, the Anthropic adapter, and the logging wrapper around it.
   *Done.*
3. **The narrator graph**: state, the narrator and player nodes, `interrupt()`, run
   in memory.
4. **Save and resume**: the SQLite checkpointer, one saved thread per campaign.
5. **The command-line interface**: `loremaster play <campaign>`.

After M0, as a step of its own: **tracing with Langfuse**, self-hosted through Docker
Compose. The logging adapter covers what M0 needs until then.

## Open questions

| Question | Notes |
|---|---|
| OpenAI-compatible adapter | For the local Ollama server, OpenRouter and Gemini. When to add it. |
| Refusal retries | A `ChatModelRetryWrapper`, once the model-call log shows how often refusals happen. |
| Graph state and domain state | Where domain state lives, and how the checkpointer relates to repositories. To be decided at M1, when domain state first exists. |
| Model per role | Narrator, planner and summariser may differ; all set by configuration. |
| Writing style | Narrator voice, length and tone. |
| Relationship to the character maker | Reuse it for NPCs and scene images? The original code is at the tag `original-character-maker`. |
| System scope | Strider Mode specific, or a generic core with a *The One Ring* plugin. |
| UI after the CLI | A TUI or a web interface. |

## Settled

| Question | Decision |
|---|---|
| Project name and repository | Keep both: [0001](docs/decisions/0001-reuse-the-repository.md) |
| Architecture | DDD layers, the graph as the application layer: [0002](docs/decisions/0002-layered-architecture.md) |
| Model access | Our own port, API keys only: [0003](docs/decisions/0003-model-access-through-our-own-port.md) |
| Tracing for M0 | Full model-call logging; Langfuse after M0: [0004](docs/decisions/0004-log-model-calls-in-full.md) |
| Sync or async | Async throughout: [0005](docs/decisions/0005-async-throughout.md) |
| First model adapter | The Anthropic API, with `claude-sonnet-5` as the default narrator |
