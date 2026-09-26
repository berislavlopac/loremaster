# 1. Chat models and the `ChatModel` port

Introduced in M0 step 2. Code: `src/loremaster/application/chat.py` (the port),
`src/loremaster/infrastructure/models/` (the adapter and the wrapper).

## What a call to a chat model is

A chat model API is **stateless**. It remembers nothing between calls. Each call sends
everything the model should take into account, and gets back one reply:

- **The system prompt**: instructions that frame the whole conversation ("you are the
  narrator of a game set in Middle-earth...").
- **The messages**: the conversation so far, oldest first, alternating between the
  *user* (here, the player) and the *assistant* (the model's earlier replies).
- **Limits and options**: which model, and the longest reply allowed.

The reply carries the model's text, **why it stopped** (it finished, it ran out of
room, it declined), and **how much it used**. Models read and write text as
**tokens**, fragments of a word or so each, and providers bill per token read and per
token written.

Anything that looks like the model remembering is the harness sending the history
again. That is why the harness, not the model, is the place where a conversation, a
game state or a secret actually lives.

## The port

The application does not call a provider's SDK. It calls a **port**: a Protocol that
states, in our own types, what it needs from a model.

```python
class ChatModel(Protocol):
    async def complete(self, system: str, messages: Sequence[Message]) -> Reply: ...
```

`Message`, `Reply`, `StopReason` and `Usage` are ours too. Each provider's types stop
inside its **adapter**, the class that implements the port for that provider. Swapping
providers is then a change in configuration, and a test can put a scripted fake where
the model would be, with no network involved.

For now the port carries text only. Tool calls join it in M1.

| Framework | Its equivalent |
|---|---|
| Pydantic AI | The `Model` class, with its own `ModelMessage` types; one subclass per provider |
| CrewAI | `LLM.call()`, with LiteLLM translating to each provider behind it |
| LangChain | `BaseChatModel`, with `HumanMessage`/`AIMessage`; one integration package per provider |

All three solve the same problem the same way: one set of message types, translated
per provider. Writing the translation ourselves shows what they hide: how providers
actually differ.

## Adapters and wrappers

```mermaid
classDiagram
    class ChatModel {
        <<Protocol>>
        +complete(system, messages) Reply
    }
    class AnthropicChatModel {
        translates to and from the Anthropic API
    }
    class ChatModelLoggingWrapper {
        records every call
    }
    ChatModel <|.. AnthropicChatModel : implements
    ChatModel <|.. ChatModelLoggingWrapper : implements
    ChatModelLoggingWrapper o-- ChatModel : wraps
```

An **adapter** implements the port for one provider. A **wrapper** implements the port
by holding another implementation and passing each call on to it, adding something on
the way: the logging wrapper records the call to the model-call log. This is the
Decorator design pattern, the object-level version of what a Python `@decorator` does to
a function. It is an object rather than a Python decorator because it is applied when
`wiring` builds the model, not when a class is defined: configuration decides whether
it is used, it works around any adapter, and wrappers stack in an order that `wiring`
makes visible.

The names keep the two apart: `AnthropicChatModel` is a chat model;
`ChatModelLoggingWrapper` is something wrapped around one.

## Prompt caching

Before a model can write a reply it has to read the whole input, building internal
state for every token. For long inputs that reading is most of the work. In a
conversation, each call repeats the previous call's input plus a little more, so the
provider can keep the state it built for that beginning and reuse it when a request
arrives that starts with exactly the same content.

We still send everything: the server needs the full text to check that the beginning
matches, and to read whatever is new. What changes is the price and the speed. At
Anthropic, input read from the cache costs about a tenth of the normal price; writing
it to the cache costs a quarter more than normal. An entry lives for five minutes,
renewed each time it is used.

Anthropic caches only when asked. The adapter asks with `cache_control`, which marks
the end of the request as the point up to which it may be cached. Caching starts only
once the request passes a minimum size set per model, so the first turns of a game
will not show it.

The match is exact, which constrains the harness:

- the system prompt stays fixed;
- history is only ever appended to, never edited;
- anything that changes every turn goes after the history, not before it.

Quoting the character sheet in the system prompt, for example, would change the start
of every request whenever Hope or Endurance moved, and nothing after it could be read
from the cache.

The model-call log shows the effect: `cache_read_tokens` and `cache_write_tokens` in
each reply's usage.

## Thinking

Current Claude models may think before answering; the reply then contains thinking
blocks before the text. The adapter keeps only the text, so thinking never enters the
conversation's history. Thinking is still billed, as output tokens.

## Why the model stopped

| Stop reason | Meaning |
|---|---|
| `END_TURN` | The model finished what it had to say |
| `MAX_TOKENS` | The reply hit its length limit and is cut short |
| `REFUSAL` | The provider declined to answer; the text may be empty or partial |
| `CONTEXT_WINDOW_EXCEEDED` | The conversation is too long for the model to read at once |

These are reported, not handled: the reply comes back with its stop reason, and the
caller decides what to do. Any other reason the API can give comes from a feature the adapter never requested
(tools, for instance), and is reported as a `ChatModelError`.

## Why `async`

`complete` is a coroutine: calling it starts the request, and `await` suspends the
caller until the reply arrives, leaving the program free to do other work in the
meantime. A single player waiting for one reply gains nothing from that yet, but
streaming a reply as it is written, running several tool calls at once, or serving
more than one player all need it, and changing the port later would mean changing
every adapter and every caller. See [decision 0005](../decisions/0005-async-throughout.md).
