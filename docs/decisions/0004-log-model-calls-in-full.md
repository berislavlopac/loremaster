# 0004: Log model calls in full

- **Status:** Accepted
- **Date:** 2026-09-26

## Context

The brief puts tracing into M0, for learning as much as debugging: seeing exactly what
is sent to the model at each step. Its tracing tool is still open, and the preferred
candidate, Langfuse, needs a self-hosted stack of several containers.

The maintainer's commercial projects log through `unclogger` (structured JSON on top of
`structlog`) under a strict rule: log identifiers, never contents. That rule exists for
production systems handling other people's data. Here there is one user, running
locally, and the contents are the thing to look at.

## Options

- **Langfuse from the start.** Full tracing, but it lands a Docker Compose stack and a
  new tool alongside the first graph, against the one-concept-per-step rule.
- **Application logging only, following the identifiers-only rule.** Safe, but it shows
  nothing of what the model saw.
- **Two streams: an application log, and a full model-call log.**

## Decision

Two streams:

- The **application log** uses the `unclogger` setup from the maintainer's other
  projects: `get_logger`, `configure_logging`, typed context binding (campaign,
  session, turn), and a redaction processor as the last line of defence against
  leaked credentials.
- The **model-call log** is written by an adapter that wraps the `ChatModel` port, and
  records every request and response in full, to a file of its own per campaign.

Langfuse follows M0 as a step of its own.

## Consequences

- Model-call logs contain the full game, including GM-only secrets. They live under the
  git-ignored `logs/` directory.
- Wrapping the port means the logging works the same for every provider.
- The identifiers-only rule does not apply to this project, and should not be copied
  back into it from the others.
