# 0006: Our own records for the world and its characters

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

The maintainer proposed using [NPC-Forge](https://github.com/gioblu/NPC-Forge) to keep a database of the characters the player meets. Each character would be stored in NPC-Forge's dataset format, and the narrator would call it for in-character replies, reaching the model only when a new reply is needed. A character would remember earlier meetings and what it has already said. The same idea extends to the world (geography, history, lore) and to the player's character.

What NPC-Forge is, from its documentation and source, read on 2026-12-14:

- It matches the user's input against a dataset of `input → output` entries: an exact match first, then patterns with slots, then a word-overlap score. It calls a model, through Ollama, only when all three fail, and can save the model's answer as a new entry.
- Its "context" is a set of follow-up entries that become active after a match, so "delete it" resolves after "create a directory".
- The dataset format (NDF) is public domain. The code is AGPL-3.0 and labelled experimental. It installs as top-level modules with generic names (`cli`, `server`, `registry`, `logger`) and runs as a Flask server with its own agent loop.

## Options

- **NPC-Forge, as a library or a server.** In-character replies come from stored text, matched on the player's phrasing.
- **NDF as the storage format only**, with our own code around it.
- **Our own records** for the setting, locales and characters, which the narrator reads and writes through tools.

## Decision

Our own records. The idea is kept: characters and places persist, remember what happened, and remember what they have revealed. NPC-Forge's approach is not:

- A stored reply does not change with the state. A line saved before the arc moved on, or before the NPC learned the player lied, is silently out of date, and answering in the light of the current state is what the brief asks of the GM.
- Players rarely repeat their phrasing at a table, so matching on it would seldom hit.
- The narrator is called every turn anyway, so stored replies save little. Cost is not a concern for now, and local models address it wholesale.
- It duplicates the harness (its own server, agent loop and Ollama access), its module names collide with other packages, and the AGPL would extend to this project.

NDF on its own describes replies to phrasings. It has no place for what a character wants, knows, or has revealed.

The records:

- There are three kinds: the **setting**, **locales** and **characters**. Their structure is in [0007](0007-a-tree-of-locales-with-routes-for-travel.md).
- Each record has a public part and a hidden part. Each fact is marked as revealed to the player or not. Code changes that mark: a skill test (in *The One Ring*, Insight for people; Awareness, Explore, Scan or Lore for places and knowledge), a character choosing to tell, or the player searching the right place. The model never decides that the player discovers something.
- Each record holds its current state and a history of dated in-game events, which are added and never edited. Events are public or hidden like facts. The game state holds the current in-game date. An event's in-world date is kept apart from the session in which it was recorded, since the two differ when the world moves on between sessions.
- Every write goes through the same domain operations and carries its **source**: canon, preparation, the model's knowledge, improvised by the narrator, player, random roll or planner. One set of rules then applies to all of them, including the protection of hidden facts. Canon outranks anything improvised. The model's knowledge of a borrowed setting is kept apart from what it improvised, so the canon claims it made in play can be reviewed and corrected in the bible.
- Records are created and changed in several ways: prepared before play; established by the narrator during play; declared by the player; generated at random, where code rolls whether something is there and the model fills in what; changed off-screen by the planner between sessions; and changed as a consequence of play, such as an inn burning down.
- Canon comes from a **bible**: the maintainer's own files, in the local, git-ignored data directory, loaded with the source "canon". The repository ships only a small, clearly fictional sample.
- For a custom world, the bible contains everything beyond the generic (a tavern, a horse). For a borrowed setting such as Middle-earth, the model already knows a great deal, but that knowledge is blended with adaptations, games and other settings that reuse the same names, so it describes a World of Warcraft Troll as readily as Tolkien's. There the bible anchors that knowledge rather than replacing it, with four things:
  - which sources count: the books and *The One Ring*, not the films or games;
  - the state of the world when the campaign starts: who rules where, what has happened, who is alive;
  - the setting's peoples, creatures and magic, each described positively and specifically, since naming another franchise to avoid tends to pull the model towards it;
  - where the campaign departs from canon.
- Whatever the narrator states from its own knowledge is recorded, so continuity holds from then on even where the canon was wrong.

## Consequences

- This adds a milestone, "World and characters", between the Telling Table oracle and the session-end planner. The later milestones are renumbered, in `BRIEF.md` section 11 as well.
- It extends the domain sketch in `BRIEF.md` section 7: setting and locale are new, and an NPC is a character record. The player's character is expected to get a record like any other, linked to its sheet from M1.
- The records live outside the graph state, so the decision on graph state and domain state, due at M1, covers them.
- Model calls are not reduced. If cost becomes a concern, local models are the answer.
