# Compilers

Per-target compilation guide. One page per reference compiler.

- [n8n (no-code)](./n8n.md) — import-ready n8n workflow JSON.
- [Temporal (Python SDK)](./temporal.md) — durable workflow stubs.
- [LangGraph (agentic)](./langgraph.md) — graph topology + typed state + `@tool` bindings.

All three render a step's `core_body` binding as text.
[How a CORE binding executes](./core-binding-execution.md) says what that
text means when a playbook runs, and is the reference a target is checked
against.
