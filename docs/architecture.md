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

A **wrapper** also implements a port, but by holding another implementation and passing
calls on to it, adding behaviour on the way. `wiring` decides which wrappers are
applied, and in what order.

A port exists only where there are two real implementations, or where a test needs a
fake one.

| Port | Adapters | Wrappers | Introduced |
|---|---|---|---|
| `ChatModel`: send a conversation to a model, get a reply | `AnthropicChatModel`; later an OpenAI-compatible one (Ollama, OpenRouter, Gemini) | `ChatModelLoggingWrapper` | M0 step 2 ([decision 0003](decisions/0003-model-access-through-our-own-port.md)) |

Tests use `ScriptedChatModel` (in `tests/fakes.py`), which returns replies written in
advance and remembers what it was sent.

### A call to a model

`wiring` builds the narrator's model from configuration: the adapter for the chosen
provider, wrapped in the model-call log unless that is switched off. The caller sees
only a `ChatModel`.

```mermaid
sequenceDiagram
    participant Caller as Application
    participant Log as ChatModelLoggingWrapper
    participant Adapter as AnthropicChatModel
    participant API as Anthropic API
    participant File as Model-call log

    Caller->>Log: complete(system, messages)
    Log->>Adapter: complete(system, messages)
    Adapter->>API: POST /v1/messages (our types translated to the SDK's)
    API-->>Adapter: response
    Adapter-->>Log: Reply (the SDK's types translated to ours)
    Log->>File: append request and reply as one JSON line
    Log-->>Caller: Reply
```

If the API fails, the adapter raises a `ChatModelError`; the wrapper logs the request
with the error, and lets the error through. How the pieces work, and why, is in
[concept note 1](concepts/0001-chat-models.md).

## The play graph

The play loop is a LangGraph graph in the application layer. Its diagram and a
walk-through arrive with M0 step 3.
