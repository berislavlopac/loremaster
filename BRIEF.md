# Virtual GM — project brief

Working title. A single-player "virtual gamemaster" harness for solo tabletop roleplaying, built on LangChain/LangGraph. Initial target system: *The One Ring* (2nd ed.), Strider Mode.

This brief is a **starting point**, not a spec. Many decisions are deliberately left open (see §10). Do not make those decisions silently. Propose options and ask.

---

## 1. Goals

| # | Goal | What it means in practice |
|---|---|---|
| 1 | **Learning** | I want to understand every abstraction, decision and component as we build. LangChain/LangGraph is new to me; I know Pydantic AI and CrewAI. |
| 2 | **Usefulness** | The result must be actually playable, not a demo. Every milestone ends in something I can run and play. |

When the two goals conflict, prefer the explicit, understandable option over the magic one, even at the cost of more code.

## 2. Working agreement (for the coding agent)

| Rule | Detail |
|---|---|
| Explain before coding | Before introducing a LangChain/LangGraph concept, explain what it is, what problem it solves, and what the alternative would be. Map it to Pydantic AI or CrewAI equivalents where useful. |
| One concept per step | Introduce new abstractions incrementally. Avoid landing graph, tools, checkpointing and tracing all in one change. |
| Decision log | Record each non-trivial decision as a short ADR in `docs/decisions/NNNN-title.md`: context, options, choice, consequences. |
| Verify APIs | LangChain moves fast and older tutorials are often wrong. Check current docs, pin versions, and flag when unsure rather than guessing. |
| Prefer the lower layer | Use LangGraph `StateGraph` directly for the main loop. Use LangChain `create_agent` only inside nodes where a plain tool loop suffices. Do not use Deep Agents; its general-purpose defaults work against a domain-specific harness. |
| Code style | Protocols over ABCs. No code generation. Pydantic for domain models. Follow my global CLAUDE.md for tooling and conventions. |

## 3. Problem being solved

Solo play with oracle tables often feels unsatisfying:

- random events are **incoherent**; each roll is interpreted in isolation;
- there is **no story arc** tied to the characters' backgrounds, which is what a human GM provides;
- the player knows everything, so there are **no secrets**.

The harness should keep the randomness of the solo rules while adding a GM's coherence, long-term planning and hidden knowledge.

## 4. Core design principle: hard split of responsibilities

| Concern | Owner | Reason |
|---|---|---|
| Dice, tests, Endurance, Hope, Shadow, fatigue, journey rolls | **Code** (tools) | LLMs are unreliable at arithmetic and bookkeeping |
| Oracle rolls (Telling Table, Lore Table, events) | **Code** rolls; **model** interprets | Real randomness, with coherence added by the model |
| Narration, NPC voices, scene framing | **Model** | Its strength |
| Campaign arc, secrets, thread weaving | **Model** decides; **code** persists | The "GM brain" |
| Phase and procedure (Adventuring, Journey, Council, Fellowship) | **Code** state machine | Makes this harness system-specific |

Key rule: **oracle results are inputs, and the arc is the filter.** The model never chooses outcomes. It interprets rolled outcomes in the light of the arc, open threads and character backgrounds.

Structured state is authoritative. Prompts quote state; the model's recollection of earlier conversation is never the source of truth.

## 5. Architecture

| Layer | Content | Framework dependency |
|---|---|---|
| **Domain core** | Rules engine, dice, character sheet, campaign state, arc, threads, NPCs, oracle tables | None: plain Python + Pydantic |
| **Tool functions** | `roll_test()`, `oracle()`, `update_sheet()`, `add_thread()`… | None: plain typed functions |
| **Harness** | LangGraph graph: nodes, routing, checkpointing, player-input interrupts | LangGraph / LangChain |
| **Model access** | Chat models chosen by config per role | LangChain chat model integrations |
| **UI** | Initially a minimal CLI | TBD (§10) |

The domain core must stay framework-agnostic. That keeps it testable, keeps LangChain concepts isolated for learning, and leaves room for other harness adapters later (e.g. a Claude Agent SDK adapter, or a Pydantic AI one for comparison).

### Loop levels

| Level | Behaviour |
|---|---|
| Turn | Player action → narrator responds, calling tools as needed → harness applies rules → output |
| Phase | The harness switches prompt fragments and available tools per phase (journey tools only in a Journey, etc.) |
| Between sessions | A separate **planner** step reviews the session log, updates arc and threads, and advances the Shadow (the GM's "prep time") |

The narrator/planner split is the most important design decision. It separates improvisation from long-horizon story thinking.

## 6. LangGraph concepts to learn, mapped to this project

| Concept | Role here |
|---|---|
| Graph state | Current phase, recent messages, pending player input; references to domain state rather than a copy of it (to be decided in an ADR) |
| Nodes | Narrator, rules/tool execution, planner, recap/summariser |
| Conditional edges | Phase routing; ending a turn vs continuing the tool loop |
| Tools / `ToolNode` | Domain tool functions exposed to the model |
| `interrupt()` | Waiting for player input without ending the run |
| Checkpointer (SQLite) | **Save game / resume campaign** |
| Subgraphs | Possibly a Journey or Council as a self-contained subgraph |
| Chat model init | Switching providers and models by config |
| Tracing | Seeing exactly what is sent to the model at each step, for learning as much as debugging |

## 7. Domain model sketch (initial, expected to change)

| Entity | Visible to player? | Notes |
|---|---|---|
| Character | Yes | Stats, skills, gear, Hope, Shadow, background |
| Campaign | Yes | Year, region, tone, canon constraints |
| Arc | **No** | Antagonist, secrets, planned beats, links to backgrounds |
| Thread | Partly | Open questions and hooks; some may be GM-only |
| NPC | Partly | Public face vs hidden motives |
| Session log | Yes | Condensed recaps, not raw transcripts |
| Phase | Yes | Current procedural phase |

Hidden information must never leak into narration. Keep GM-only content clearly delimited in prompts, and test for leaks.

## 8. Models and providers

| Topic | Position |
|---|---|
| Access | LangChain uses **API keys**. My Claude subscription cannot be used through it. |
| Providers | Anthropic API for main play; Ollama running on a separate machine on my network (configurable `base_url`) for cheap iteration; others (OpenRouter, Gemini API) as experiments |
| Per-role models | Narrator, planner and summariser may use different models, all set by config |
| Comparisons | When comparing setups, vary one axis at a time (model *or* prompt *or* harness) |

## 9. Constraints

| Constraint | Detail |
|---|---|
| Copyright | *The One Ring* rules text and tables are Free League's. **They must not be committed.** Load them from a local, git-ignored data directory. The repo ships only a schema and clearly fake sample tables. |
| Canon | Setting is Middle-earth; I know it well, so canon accuracy matters |
| Single user | No multi-user, auth or hosting concerns |

## 10. Open decisions (to be settled as we go)

| Decision | Notes |
|---|---|
| UI | CLI first; later maybe TUI or web |
| Writing style | Narrator voice, length, tone |
| Relationship to LoreMaster | Reuse for NPC generation and scene images? Shared library? Merged? |
| System scope | Strider-mode-specific, or a generic core with a TOR plugin |
| Graph state vs domain state | Where domain state lives and how the checkpointer relates to it |
| Tracing tool | LangSmith (native) vs Langfuse (vendor-neutral) |
| Model choices | Per role |
| Project name | — |

## 11. Milestones (each one playable)

| # | Milestone | Learning focus |
|---|---|---|
| M0 | Skeleton: CLI loop, narrator node only, SQLite checkpointer (save/resume), tracing on | `StateGraph`, chat model init, checkpointing, `interrupt()`, tracing |
| M1 | Character sheet and `roll_test()` for one test type | Tools, tool-calling loop, deterministic state updates |
| M2 | Telling Table oracle as a tool | Model interpreting code-rolled results |
| M3 | World and characters: setting, locales and characters, kept and revealed in play | Domain state outside the graph, tools that read and write it, loading only the relevant records |
| M4 | Session end: recap plus planner updating threads and arc | Multi-node flow, hidden state, summarisation. **This is the real test of whether it fixes the coherence problem.** |
| M5 | Journey phase | Phase routing, per-phase tools and prompts, possibly subgraphs |
| M6+ | TBD (Council, Fellowship phase, LoreMaster integration, UI) | — |

Start with M0. Before writing code, propose the project layout and the M0 design, and explain the LangGraph concepts involved.

## 12. Testing

| Area | Approach |
|---|---|
| Rules, dice, state | Deterministic unit tests with seeded RNG |
| Graph wiring | Fake chat models (LangChain provides them) to test routing without API calls |
| Narrative quality | Manual play |
| Continuity and secret leaks | Later: LLM-judge checks against structured state |

## 13. Non-goals

- A general-purpose character-chat frontend (SillyTavern already exists)
- Deployment or hosting platforms (LangSmith Deployment etc.)
- Supporting many game systems up front
