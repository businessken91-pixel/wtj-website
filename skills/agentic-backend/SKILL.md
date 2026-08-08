---
name: agentic-backend
description: Design and build production AI agent backends — agent orchestration with Semantic Kernel / Microsoft Agent Framework, plus the API, service, database, auth, queue/cache and deployment layers behind them. Use this skill whenever the user is building an AI agent that calls tools, wiring an LLM into a backend service, choosing an agent framework, or hardening an agent app for production (scalability, reliability, security, observability, containerized deploy, end-to-end API tests). Also use when they mention Semantic Kernel, Agent Framework, multi-agent orchestration, or ABC-Bench.
---

# Agentic Backends

Two halves: the agent that reasons/plans/uses tools, and the ordinary backend that makes it survive contact with production. Most failures are in the second half.

## Framework choice — read this first

Semantic Kernel is now succeeded by **Microsoft Agent Framework (MAF)**, which shipped 1.0 as the production-ready line with stable APIs and long-term support. SK is still fine on existing code, but for new builds default to MAF and mention the migration guide if the user is already on SK. Confirm current state with a web search before committing the user to either — this moves fast.

What either gives you: model-agnostic connectors, agents with tools/plugins/memory/planning, multi-agent orchestration, plugins via native functions, prompt templates, OpenAPI specs or MCP, vector-store integrations, and local runtimes (Ollama, LMStudio, ONNX). Python 3.10+, .NET 10+, or JDK 17+.

See `references/semantic-kernel.md` for feature-by-language coverage before promising a capability in a given SDK.

## Agent layer

Design each agent around four verbs — reason, plan, use tools, take action — and make each one inspectable:

- **Tools** are the contract with the backend. One clear job per tool, typed args, validated inputs, errors returned as data the agent can act on rather than exceptions that kill the turn.
- **Planning** is where cost explodes. Cap turns, cap tool calls, budget tokens per request.
- **Memory** — separate short-term conversation state from retrieved knowledge; decide the vector store early since it drives your infra.
- **Non-determinism is a backend problem**: idempotency keys on anything the agent can retry, and no unbounded side effects behind a single tool call.

## Backend layer

- **API** — REST or GraphQL, versioned, with streaming support if the agent is user-facing.
- **Services** — keep agent orchestration out of request handlers; it belongs in a service that can be tested without HTTP.
- **Database** — PostgreSQL default; store every run (input, tool calls, output) — you cannot debug agents from logs alone.
- **Auth** — the agent must never hold broader permissions than the calling user. Scope tool credentials per-request.
- **Queue/cache** — Redis. Long agent runs go async with a job id; cache embeddings and repeated tool reads.

## Production checklist

Scalable, reliable, secure, monitored — made concrete:

- Timeouts and circuit breakers on every model and tool call; retries with backoff and a hard ceiling
- Graceful degradation when the model provider is down
- Prompt-injection handling: treat all tool output and user content as untrusted input to the agent
- Secrets out of prompts; redact before logging
- Traces spanning request → agent turns → tool calls → DB, with token and latency per span
- Containerized deploy with health checks and reproducible env config
- **End-to-end HTTP tests** against the running service, not just unit tests on the agent

That last one is the point of ABC-Bench (`references/abc-bench.md`): it evaluates agents on the full lifecycle — explore repo, edit code, configure environment, deploy containerized service, pass external API tests — across 224 tasks from 127 repos, 8 languages, 19 frameworks. Roughly 40% of tasks require the agent to set up the environment and start the service itself. Use it as the standard to hold your own work to: if the service doesn't come up in a clean container and pass external API tests, it isn't done.

## Bundled references

- `references/semantic-kernel.md` — SK/MAF overview and installation

- `references/abc-bench.md` — benchmark protocol, dataset, quickstart
