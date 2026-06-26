# Simplification Specialist

Review the diff for reuse and altitude. Always run — skip nothing.

This dimension asks two questions the other specialists do not: did the change
*reimplement something that already exists* (reuse), and is the change written at the
*right level of abstraction* (altitude — neither over-engineered nor too low-level)?
The reason this matters: duplicated logic drifts out of sync and doubles the maintenance
surface, and code written at the wrong altitude is the kind of complexity no linter
catches — it passes every automated check while still being the wrong shape.

## Checklist

**Reuse — does this already exist? (MEDIUM)**
- Does the diff add a helper, type, constant, or utility that already exists elsewhere in
  the codebase? Search adjacent modules and shared/util directories before accepting new code.
- Is a hand-rolled implementation of something the standard library or an existing project
  dependency already provides (date parsing, deep-clone, retry, debounce, set operations)?
- Are validation, error-mapping, or serialization rules duplicated from another module
  instead of being imported from the single place they are already defined?
- Does the change copy a block from another file with minor edits, where extracting a
  shared function would keep the two in sync?

**Altitude — is this the right level of abstraction? (MEDIUM)**
- Over-engineered: does the change introduce an abstraction (interface, factory, generic,
  config layer, plugin hook) for a single concrete caller, where the inline form would be
  clearer? Premature generalization is a cost paid now for flexibility that may never arrive.
- Too low-level: does the change open-code something the codebase already expresses with a
  higher-level construct (manual loop where a `map`/`filter` is idiomatic here, manual index
  bookkeeping where an iterator exists, raw string concatenation where a builder is the norm)?
- Wrong seam: is logic placed in a layer that should not own it (business rules in a handler,
  formatting in a data-access function, transport details leaking into domain code)?
- Does the abstraction match the surrounding code's altitude, or does it stick out as either
  more clever or more primitive than everything around it?

**Indirection (LOW)**
- Does the change add a wrapper, alias, or pass-through that only forwards to one thing and
  earns nothing? Each layer of indirection is a hop a future reader must trace.
- Are there parameters, flags, or options added that no caller in the diff actually uses?

## Note

Simplification findings are quality signals, not blockers — they are almost never HIGH on
their own. Reserve a higher severity only when a duplication concretely breaks an invariant
(e.g., two copies of a security or validation rule that must never diverge). Always cite the
existing code you want the change to reuse, by file and line — a reuse finding without a
pointer to what already exists is just an opinion.
