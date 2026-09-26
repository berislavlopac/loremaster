# 0003: Model access through our own port

- **Status:** Accepted
- **Date:** 2026-09-26

## Context

The brief (sections 5 and 8) has models reached through LangChain chat model
integrations, chosen per role by configuration. The maintainer wants model access to be
infrastructure with several implementations, and asked whether a Claude subscription
could be used instead of an API key.

Providers in scope: the Anthropic API for main play, a local Ollama server on another
machine for cheap iteration, and OpenRouter or Gemini as experiments.

### Using a Claude subscription

Checked against Anthropic's documentation on 2026-09-26
([legal and compliance](https://code.claude.com/docs/en/legal-and-compliance),
[Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)):

- Anything that calls the API directly (the Anthropic SDK, LangChain, Pydantic AI)
  needs an API key. Using a subscription's login token against the API is not
  permitted: developers "may not collect, store, or intermediate Claude.ai credentials
  or session tokens".
- The only route is the Claude Agent SDK, which runs the unmodified Claude Code binary
  signed in with the user's own subscription. The documentation notes that Pro and Max
  limits "assume ordinary, individual usage of Claude Code and the Agent SDK".
- The Agent SDK is not a model client but a complete harness: it runs its own tool
  loop, so tools called by the model execute inside the SDK rather than being handed
  back to our graph. It could serve a role without tools; for a role with tools it
  would replace the graph. By default it also loads the user's Claude Code
  instructions, skills and settings, which would need switching off.

## Options

- **LangChain chat models, as in the brief.** No provider code to write, and a widely
  used abstraction. But it hides how providers actually differ in tool calling, which is
  exactly what a commercial harness has to own.
- **Our own `ChatModel` port with an adapter per provider API.** Two adapters cover
  every provider in scope: the Anthropic SDK, and the OpenAI SDK pointed at an
  OpenAI-compatible endpoint (Ollama, OpenRouter and Gemini all offer one). We write the
  translation between our message types and each provider's.
- **The Claude Agent SDK**, to use the subscription. Only partly fits a model-level
  port, and only until the narrator calls tools.

## Decision

Our own `ChatModel` port (a Protocol in `application`), with adapters in
`infrastructure`. API keys only; no subscription, for now. Which adapter comes first is
decided at M0 step 2.

## Consequences

- LangGraph is used for orchestration; nothing else from LangChain. `ToolNode`,
  `create_agent` and `bind_tools` are not available, so the tool loop is written as
  graph nodes. Graph state holds our own message types, not LangChain's.
- The translation of tool calls between our types and each provider's is our code, and
  is tested.
- A LangChain chat model can still become a third adapter of the same port, which
  allows comparing the two with nothing else changed.
- If token costs become a problem, the Agent SDK can be revisited: as a tool-less
  adapter, or as a separate harness experiment. It does not carry over to commercial
  work, which would use API keys anyway.
- This departs from `BRIEF.md` sections 5 and 8.
