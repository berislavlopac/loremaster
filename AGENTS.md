# AGENTS.md: LoreMaster

Instructions for coding agents (and humans) working on this repository. This file
describes how the project works **now**. It is read at the start of every session, so
keep it current and keep it short: detail belongs in the documents it points to.

| Document | What it holds |
|---|---|
| `BRIEF.md` | The original vision and constraints. A starting point, not a spec: where a decision record disagrees with it, the decision record wins. |
| `ROADMAP.md` | Milestones, the current step, and questions still open. |
| `docs/architecture.md` | How the pieces fit, with Mermaid diagrams: layers, ports and adapters, the play graph. |
| `docs/decisions/` | Decision records: what was chosen, when, and what was turned down. |
| `docs/concepts/` | Learning notes: each harness or framework concept, written up when it is introduced. |
| `docs/playing.md` | User documentation: setup, configuration, how to play. |

## What this is

A single-player virtual gamemaster for solo tabletop roleplaying. The first target is
*The One Ring* (2nd edition) in Strider Mode. Code owns rules, dice, bookkeeping and
procedure; the model owns narration and interprets results that code has rolled; a
separate planner keeps the long-term story coherent and holds secrets the player must
not see. `BRIEF.md` sections 3 and 4 explain why.

## Goals, in priority order

1. **Learning.** The maintainer is learning how agentic harnesses are built, to apply
   it commercially. Every abstraction must be understood, not just working. When
   learning and convenience conflict, prefer the explicit option over the magic one,
   even at the cost of more code.
2. **Usefulness.** Every milestone ends in something actually playable.

## Working agreement

- **Propose, then wait.** Before a piece of work, say what will be done and why, and
  wait for approval. Nothing is committed or pushed unasked.
- **Explain a concept before using it.** Before introducing a framework or harness
  concept, explain what it is, what problem it solves, and the alternative; map it to
  Pydantic AI or CrewAI where that helps. Once it lands in code, write it up in
  `docs/concepts/`.
- **Documentation is part of the step.** A step is not finished until
  `docs/architecture.md` (with Mermaid diagrams of what changed) and the concept notes
  describe it.
- **One concept per step.** Graph, tools, checkpointing and tracing arrive separately.
- **Record decisions.** A non-trivial decision gets a record in `docs/decisions/`
  (see its `README.md`). Open questions are settled by asking, never silently.
- **Verify APIs.** LangGraph and the provider SDKs move fast and older tutorials are
  often wrong. Check the current documentation, and say so when unsure.
- **Reference projects.** `../vespagent`, `../schematalog` and
  `../../informed/cchs-evidence-gap-mapping` may be consulted for structure and
  conventions. Adopting anything from them needs the maintainer's approval first,
  even when it fits.

## Architecture

Domain-driven, in layers. A **port** is a Protocol that a layer declares for something
it needs from outside; an **adapter** is a class in `infrastructure` that implements
it. A **use case** is one thing the player can do with the game, such as taking a turn
or starting a campaign. Dependencies point inwards only.

| Layer | Holds | May import |
|---|---|---|
| `domain` | Rules, dice, character, campaign, arc, threads, NPCs | Nothing but Pydantic and the standard library |
| `application` | Use cases, ports, and the LangGraph play loop | `domain`, LangGraph |
| `infrastructure` | Adapters: model providers, storage | `application`, `domain`, provider SDKs |
| `presentation` | The command-line interface | `application`, `wiring` |
| `wiring` | Configuration; builds adapters and plugs them into ports | Everything |
| `common` | Layer-neutral utilities such as logging | Standard library and utility packages |

- **The graph is the application layer**, not an adapter behind a port: it is the
  orchestration of a turn, and it stays visible, readable code. See decision 0002.
- **Models are reached through our own `ChatModel` port**, with an adapter per
  provider API. No LangChain model classes. See decision 0003.
- **A port exists only where there are two real implementations or a test needs one.**
- **Structured state is authoritative.** Prompts quote state; the model's recollection
  of the conversation is never the source of truth.
- **Secrets are kept by construction.** Each role gets a view of the state built in
  code; what the narrator is not given, it cannot leak. GM-only content is clearly
  delimited wherever it does appear in a prompt.

## Game content and copyright

*The One Ring* rules text and tables belong to Free League and **must never be
committed**. They are loaded from the git-ignored `data/` directory. The repository
ships only schemas and clearly fake sample tables.

## Logging

Two streams, deliberately (decision 0004):

- The **application log** records events and identifiers through `common/logging`.
- The **model-call log** records every model request and response in full, because
  seeing exactly what the model was sent is the point of the project.

## Conventions

The maintainer's general conventions apply; the ones that matter most here:

- `just` recipes for every task (`just` lists them); Python always through `uv run`.
- Dependencies declare lower bounds only; `uv.lock` pins exact versions.
- Type annotations throughout `src/`; `mypy` is the authority.
- Protocols over ABCs. Pydantic for domain models. No code generation.
- Markdown docstrings. Comments describe the code as it stands, not how it changed.
- Test names read as sentences; every test directory is a package.
- Small, focused commits with lowercase imperative subjects.
- ASCII only in code; typographic characters belong in prose.

## Commands

| Recipe | Does |
|---|---|
| `just sync` | Install or update dependencies |
| `just test` | Run the unit tests as a readable specification |
| `just check` | Lint, code quality and type checks; run before every commit |
| `just reformat` | Apply formatting and import sorting |
