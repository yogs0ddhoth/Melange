# ADR 0010 — Retaining context7 as the One External Dependency

**Status:** Accepted  
**Date:** 2026-06-25

---

## Context

The plugin-absorption effort (ADR 0008) folded the useful capabilities of three external
plugins into Melange precisely so the framework would stop depending on them. Carried to its
logical end, that goal would eliminate *every* external dependency. But one capability cannot be
absorbed as prompt text: **live, version-current documentation for upstream third-party
libraries and frameworks.**

Melange already bundles `context-creator`, which analyzes existing and local code. It does not
provide upstream library docs, and it cannot — those docs change continuously as libraries
release new versions, and they are not present in the project's own source tree. An agent that
relies on training-cutoff knowledge for library APIs will confidently emit stale or removed
APIs, which is a primary source of architectural debt. `context7` (`npx -y
@upstash/context7-mcp`) fetches this documentation live from upstream.

CLAUDE.md treats adding an external dependency as ADR-worthy, so retaining `context7` while
removing three plugins requires an explicit record.

---

## Decision

**Keep `context7` as a declared MCP server in `.mcp.json`** (`npx -y @upstash/context7-mcp`)
even as the three plugins are absorbed and dropped. It is the one deliberately retained external
dependency.

The rationale is capability, not convenience: `context7` supplies live upstream
library/framework documentation that genuinely cannot be embedded as static prompt text or
derived from the local code tree.

**Division of labor (recorded so future readers do not conflate the two MCP servers):**

- `context-creator` — analyzes **existing / local** code (the project's own source tree).
- `context7` — fetches **upstream third-party** library and framework documentation, version-current.

---

## Alternatives Considered

| Alternative | Why rejected |
|-------------|-------------|
| Absorb nothing for upstream docs; rely on training-cutoff knowledge | Stale or removed library APIs are a primary source of architectural debt. Training data does not reflect recent releases. |
| Vendor library docs into the framework | Impossible to keep current — upstream libraries release continuously; any vendored snapshot is stale on arrival and a maintenance sink. |
| Drop `context7` along with the plugins for full zero-dependency purity | Would remove a capability the framework genuinely lacks. Purity is not worth shipping agents that hallucinate stale APIs. |

---

## Consequences

### Positive

- Agents can consult version-current upstream docs instead of relying on training-cutoff
  recall, reducing a major class of architectural debt.
- The two MCP servers have a clear, documented split, so contributors reach for the right one.

### Negative

- The framework retains one external runtime dependency (`npx` + the `@upstash/context7-mcp`
  package), with the network and availability considerations that implies.

### Neutral

- `context7` is declared in `.mcp.json` alongside the other MCP servers; the division of labor
  is documented in the MCP tables of README/CLAUDE/AGENTS.
- Any *additional* external dependency in the future requires its own ADR, per CLAUDE.md.
