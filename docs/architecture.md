# Architecture

How LoreMaster is put together. This describes the code as it stands; the reasons
behind each choice are in the [decision records](decisions/README.md).

## The split of responsibilities

The design rests on one rule: **code decides what happens, the model decides how it is
told.** Dice, tests, bookkeeping and procedure are code, because models are unreliable
at arithmetic and at keeping records. Narration, voices and interpretation are the
model's. Oracle results are rolled by code and interpreted by the model in the light of
the story; the model never chooses an outcome.

## Layers

The code is arranged in layers, each allowed to depend only on the layers inside it
([decision 0002](decisions/0002-layered-architecture.md)).

```mermaid
flowchart TD
    presentation["presentation<br/>command-line interface"]
    wiring["wiring<br/>configuration, builds adapters"]
    application["application<br/>use cases, ports, play graph"]
    infrastructure["infrastructure<br/>model providers, storage"]
    domain["domain<br/>rules, characters, story"]

    presentation --> application
    presentation --> wiring
    wiring --> application
    wiring --> infrastructure
    infrastructure --> application
    infrastructure --> domain
    application --> domain
```

A **use case** is one thing the player can do with the game, such as taking a turn or
starting a campaign; the application layer is where each one is carried out.

An arrow means "imports". Nothing points out of `domain`, so the rules of the game can
be tested without a model, a graph or a database. `common` (logging and other
utilities) is left out of the diagram: any layer but `domain` may use it.

## Ports and adapters

A **port** is a Protocol that the application declares for something it needs from the
outside world. An **adapter** is a class in `infrastructure` that implements it for one
particular technology. The application only ever sees the port; `wiring` decides which
adapter stands behind it, from configuration.

A port exists only where there are two real implementations, or where a test needs a
fake one.

| Port | Adapters | Introduced |
|---|---|---|
| `ChatModel`: send messages to a model, get a reply | Planned: Anthropic API, OpenAI-compatible (Ollama, OpenRouter, Gemini), a logging wrapper, a fake for tests | M0 ([decision 0003](decisions/0003-model-access-through-our-own-port.md)) |

## The play graph

The play loop is a LangGraph graph in the application layer. Its diagram and a
walk-through arrive with M0 step 3.
