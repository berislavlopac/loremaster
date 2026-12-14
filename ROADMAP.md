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
| M3 | World and characters: the setting, locales and characters, kept and revealed in play | |
| M4 | Session end: recap, and a planner updating threads and arc | |
| M5 | Journey phase | |
| M6+ | Council, Fellowship phase, character maker integration, a better UI | |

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

### M3 steps

The design is in decisions [0006](docs/decisions/0006-own-records-for-the-world-and-its-characters.md)
and [0007](docs/decisions/0007-a-tree-of-locales-with-routes-for-travel.md).

1. **Records**: the setting, locales and characters, each with a public and a hidden
   part, and a history of dated in-game events.
2. **The narrator's tools**: loading the current locale's part of the tree, lookup by
   name, and recording what the narrator establishes.
3. **Map positions and routes**: code works out directions and distances for the
   prompt.
4. **Discovery**: hidden facts revealed by skill tests, by being told, or by searching.
5. **Player declarations.**
6. **Random generation**: the oracle rolls whether something is there, and the model
   fills in what.
7. **The bible**: canon defined before play, loaded from local, git-ignored files.

Off-screen change between sessions comes with the planner in M4.

After the bible, as a step of its own: **a fixed set of test questions about the
setting** ("What lies east of Bree?", "What is a Troll?"), run against each model with
and without the bible, to measure how much anchoring each model needs.

## Open questions

| Question | Notes |
|---|---|
| OpenAI-compatible adapter | For the local Ollama server, OpenRouter and Gemini. When to add it. |
| Refusal retries | A `ChatModelRetryWrapper`, once the model-call log shows how often refusals happen. |
| Graph state and domain state | Where domain state lives, and how the checkpointer relates to repositories. To be decided at M1, when domain state first exists. The world and character records of M3 will be most of it. |
| Model per role | Narrator, planner and summariser may differ; all set by configuration. |
| Writing style | Narrator voice, length and tone. |
| Relationship to the character maker | Reuse it for NPCs and scene images? The original code is at the tag `original-character-maker`. |
| System scope | Strider Mode specific, or a generic core with a *The One Ring* plugin. *The One Ring* comes first; the maintainer's own system, Spindle, not yet playtested, is a later experiment. |
| UI after the CLI | A TUI or a web interface. |
| Hidden facts in the narrator's prompt | Seeing them lets the narrator play a spy convincingly; withholding them until they are revealed means nothing can leak. |
| Player declarations and hidden facts | A declaration that contradicts a hidden fact cannot simply be rejected, since that would reveal it. One option: a declaration sets what is seen, and the hidden part stands. |
| Expanding the bible | The model drafts additions for approval, or the bible changes only by hand and what play establishes stays in the campaign's records. |
| In-game calendar | Years and seasons, as *The One Ring* counts them, or exact days. |
| Trusting the model's own knowledge | How far the model's knowledge of a borrowed setting is relied on, per setting and per model. Small local models will likely need a larger bible. |

## Settled

| Question | Decision |
|---|---|
| Project name and repository | Keep both: [0001](docs/decisions/0001-reuse-the-repository.md) |
| Architecture | DDD layers, the graph as the application layer: [0002](docs/decisions/0002-layered-architecture.md) |
| Model access | Our own port, API keys only: [0003](docs/decisions/0003-model-access-through-our-own-port.md) |
| Tracing for M0 | Full model-call logging; Langfuse after M0: [0004](docs/decisions/0004-log-model-calls-in-full.md) |
| Sync or async | Async throughout: [0005](docs/decisions/0005-async-throughout.md) |
| First model adapter | The Anthropic API, with `claude-sonnet-5` as the default narrator |
| Characters and the world | Our own records, not NPC-Forge: [0006](docs/decisions/0006-own-records-for-the-world-and-its-characters.md) |
| Structure of the world | A tree of locales, with routes for travel: [0007](docs/decisions/0007-a-tree-of-locales-with-routes-for-travel.md) |
