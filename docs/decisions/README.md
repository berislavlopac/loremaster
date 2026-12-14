# Decision records

One file per decision, numbered in order: `NNNN-short-title.md`. Each records the
situation, the options considered, the choice, and what follows from it.

The rejected options are the part most worth keeping. A reader meeting the code later
will reasonably ask why it was not done the obvious other way; the record answers
before the question is asked.

- A decision belongs here when a reasonable person might later propose the opposite,
  and the reasons are not obvious from the code.
- Records are not rewritten when circumstances change. A reversal is a new record that
  supersedes the old one, and the old one's status is updated to point at it.
- Where a record departs from `BRIEF.md`, it says so, and the record wins.

## Template

```markdown
# NNNN: Title

- **Status:** Accepted | Superseded by NNNN
- **Date:** YYYY-MM-DD

## Context

## Options

## Decision

## Consequences
```

## Index

| # | Decision | Status |
|---|---|---|
| 0001 | [Reuse the repository and the name](0001-reuse-the-repository.md) | Accepted |
| 0002 | [Layered architecture, with the graph as the application layer](0002-layered-architecture.md) | Accepted |
| 0003 | [Model access through our own port](0003-model-access-through-our-own-port.md) | Accepted |
| 0004 | [Log model calls in full](0004-log-model-calls-in-full.md) | Accepted |
| 0005 | [Async throughout](0005-async-throughout.md) | Accepted |
| 0006 | [Our own records for the world and its characters](0006-own-records-for-the-world-and-its-characters.md) | Accepted |
| 0007 | [A tree of locales, with routes for travel](0007-a-tree-of-locales-with-routes-for-travel.md) | Accepted |
