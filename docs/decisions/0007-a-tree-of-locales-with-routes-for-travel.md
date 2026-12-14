# 0007: A tree of locales, with routes for travel

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

The world is far too large to quote in a prompt, so the narrator must load only the part that matters to the scene. That needs a structure that says what lies within what.

The first idea was fixed levels: world, continent, country, region, town, location, character. Middle-earth does not fit them. Mirkwood is a forest spread across several realms, Eriador has hardly any countries, and a ship or a cave belongs to no level at all.

Models also lose track of fixed geography, such as what lies east of what. They know the world only from text about it, which is inconsistent, and they have never seen the map.

Travel is a separate concern. From Bree to Weathertop one can take the Great East Road, cut through the Midgewater Marshes, or go round the northern edge of the marshes and down the Weather Hills. These are different journeys between the same two places.

## Options

- **Fixed levels.** Simple to query, but the levels do not match the setting.
- **A free graph of locales**, where a locale can lie within several others. Flexible, but a locale no longer has a single chain of ancestors, so "what is around here" has no single answer.
- **A tree for containment, and a separate graph of routes for travel.**

## Decision

A tree for containment, and a separate graph of routes.

- The setting is the root. Every locale has exactly one parent, and there are no cycles. A locale's depth comes from its place in the tree. Its `kind` ("realm", "forest", "town", "inn") is a descriptive label, not a level.
- A place that spans several others goes under the nearest locale containing all of them, so Mirkwood sits under Rhovanion rather than under each realm it touches. Where that is too coarse, it is split into parts.
- Each locale has a position on the map, such as a hex reference on *The One Ring*'s maps. Code works out the direction and distance between locales, and the prompt states them as facts ("Weathertop: about three days east, by the Great East Road"). The model never reasons about geography.
- A character has a home locale and, separately, a current locale.
- A locale can exist as a name and one line, and is filled in when play reaches it. Only the places the player has been near are ever detailed.
- **Routes** join two locales at any depth, and several routes may join the same pair. A route has a name, terrain, a length in days and its hazards, and may list the locales it passes through. Routes go both ways unless marked one-way, such as downriver by boat.
- For a turn, the narrator loads the current locale in full; its ancestors, one line each; its children, by name and one line; the characters present; and the routes leading out. Anything else is reached with a lookup by name.

## Consequences

- "Everything in Bree" is a query over a subtree. The chain from a locale up to the root is the context for generating anything new in it, so a new inn in Bree is written knowing it is in Bree, in Eriador, in the Third Age.
- Routes and map positions are the input to the Journey phase, which works from distance and terrain.
- Geography is bookkeeping owned by code, like dice and Endurance. The prompt always states it correctly, and the narrator has no reason to work it out for itself.
- Loading by the tree needs no search infrastructure. Free-text search over records is added only if lookup by name proves too blunt.
- Each locale names its parent, so moving one moves its whole subtree.
