# 0005: Async throughout

- **Status:** Accepted
- **Date:** 2026-09-26

## Context

The `ChatModel` port is the first interface that waits on the network, and its shape
decides how everything that calls it is written. Python offers two styles: ordinary
functions that block until a call returns, and coroutines (`async def`) that suspend
while they wait, so one process can have many calls in progress at once.

For one player waiting on one reply, blocking costs nothing. But the harness is meant
to teach how commercial harnesses are built, and those are asynchronous almost without
exception: replies streamed as they are written, several tool calls running at once,
many users served by one process. LangGraph and the provider SDKs support both styles.

## Options

- **Synchronous.** The simplest code, and plain `input()` and `print()` in the CLI. Moving
  to async later would change the port, every adapter, every graph node and the tests.
- **Asynchronous throughout.** Slightly more ceremony: `async`/`await`, an event loop
  started by the CLI, an asynchronous checkpointer, and an async test plugin.

## Decision

Asynchronous throughout: ports, adapters, graph nodes and storage.

## Consequences

- The CLI starts the event loop with `asyncio.run`.
- Tests of coroutines run through `pytest-asyncio`, in its automatic mode.
- Code inside a coroutine must not block for long. Short local work, such as appending
  a line to a log file, is done directly; anything slow goes to a thread or uses an
  asynchronous library.
- Save and resume (M0 step 4) uses LangGraph's asynchronous SQLite checkpointer.
