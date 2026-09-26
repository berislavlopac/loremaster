# 0002: Layered architecture, with the graph as the application layer

- **Status:** Accepted
- **Date:** 2026-09-26

## Context

The brief asks for a framework-free domain core, plain typed tool functions, and a
LangGraph harness on top, with room for other harnesses later. The maintainer wants
the architecture to be domain-driven, so that infrastructure (model providers, storage)
can have several implementations.

The domain suits this. It has its own vocabulary (tests, Target Numbers, Hope, Shadow,
phases), and at least three areas that change for different reasons: rules (dice,
tests, the character sheet), story (arc, threads, NPCs and secrets, the GM's knowledge)
and play (the session, its log, the current phase). Only the story holds hidden
information. The domain can also record what happened in play as **domain events**:
small records such as "the hero gained 2 Shadow" or "a thread was opened", emitted by
the rules as they apply. Those are natural raw material for the session log and the
planner.

The open question was where LangGraph belongs.

## Options

- **The graph as an adapter behind a harness port.** The application layer would
  declare a generic "orchestrator" and LangGraph would implement it. Swapping
  harnesses becomes an adapter change, but the graph becomes an implementation detail,
  and the graph is the thing this project exists to learn.
- **The graph as the application layer.** A turn of play is a use case: load state, ask
  the domain to apply rules, call out through ports, save. The graph is where that
  orchestration is written down.

## Decision

Layers `domain`, `application`, `infrastructure`, `presentation`, `wiring` and `common`,
with dependencies pointing inwards (the table is in `AGENTS.md`). The LangGraph graph
is the application layer's play use case. Simpler use cases, such as starting a
campaign or listing saves, are plain functions beside it.

A port exists only where there are two real implementations or a test needs one.

## Consequences

- The application layer depends on LangGraph, deliberately. Only the domain has to be
  free of frameworks.
- A second harness (Pydantic AI, say) would be a second application layer rather than a
  swapped adapter. The domain and the ports are shared; orchestration is exactly what
  such a comparison would be comparing. This departs from `BRIEF.md` section 5, which
  imagined harnesses as adapters.
- LangGraph's checkpointer interface acts as a port the framework defines; the SQLite
  implementation is chosen in `wiring`.
- How checkpoints relate to domain repositories is left to a decision at M1.
