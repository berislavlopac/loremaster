# 0001: Reuse the repository and the name

- **Status:** Accepted
- **Date:** 2026-09-26

## Context

The repository held LoreMaster, a CrewAI workflow that wrote a description of an
imaginary character from a short concept and optionally generated a portrait. The new
project, a virtual gamemaster, shares the setting and possibly some future
functionality (NPC descriptions, scene images), but none of the code or architecture.

## Options

- **A new repository.** A clean start, but it loses the name and splits related work.
- **An orphan branch** (a branch with no shared history). A clean tree, but it cuts the
  history for no gain.
- **Keep the old code in a `legacy/` folder.** Nothing is lost, but dead code stays in
  the tree and in every search.
- **Tag the old state, then replace it on `main`.**

## Decision

Tag the last commit of the character maker as `original-character-maker`, then replace
its code on `main`. The project keeps the name LoreMaster.

## Consequences

- The character maker can be recovered from the tag when its relationship to the new
  project is decided (an open question in `ROADMAP.md`).
- History before the tag describes a different project.
