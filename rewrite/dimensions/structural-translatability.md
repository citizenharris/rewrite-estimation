# Structural translatability

## What it measures

How cleanly the current shape of the codebase maps to a new stack. Will the existing layers, module boundaries,
abstractions, and naming survive translation, or must the rewrite redesign the structure before it can begin
translating?

This dimension addresses macro shape. Micro tangles inside and across individual files are covered by [hidden
complexity](hidden-complexity.md).

## Why it drives cost

A rewrite that preserves the current structure is a typing exercise: each module ports across with predictable effort,
slices can run in parallel, and the team can use the legacy structure as a checklist. A rewrite that must first redesign
the structure is a research project: the team is making architectural decisions before they can write a line of code,
and every decision invalidates the previous estimate.

A target-stack mismatch - synchronous to asynchronous, request-response to event-driven, object-oriented to functional,
monolith to services - compounds this cost. The more paradigm distance there is, the less of the current shape survives.

## What to look for

- Visible layered separation (e.g. controller, service, repository, domain) that is _respected_, not leaky.
- Domain logic isolated from framework idioms - or framework calls reaching into business rules.
- Modules aligned to business capabilities, not only to technical strata.
- Consistent architectural style across the repo; not three generations of conflicting patterns side by side.
- Dependency direction sane: outer layers depend on inner; the domain has no knowledge of the framework or persistence.
- Cross-module coupling low and traceable; not a graph of mutual references.
- Naming carries intent; the structure tells you what each part does.
- Clear seams the rewrite can slice along (strangler-fig candidates, bounded contexts, deployable subsystems).

### Framework-coupling grep recipes

The `rewrite-risk` pillar does not (yet) cover framework gravity. Until it does, gather framework-coupling evidence by
inspection:

- Search for framework annotations or decorators on classes or functions that represent business entities (e.g.
  `@Entity` on a domain object, ORM-derived classes used as the canonical domain model).
- Search for controller / handler / route methods that contain business logic inline rather than delegating to a service
  or domain object.
- Search for deep dependency-injection references reaching into domain code (e.g. constructor injection of
  framework-specific types into domain services).
- Search for framework lifecycle hooks (request filters, middleware, event listeners) carrying load-bearing business
  behaviour.
- Search for framework-supplied collections, futures, streams, or context objects passed through domain layer
  signatures.

Each instance increases framework gravity and reduces translatability.

## Manual investigations and client questions

- Does the current team agree on the architecture? Is there a single mental model, or are there faction lines?
- Has anyone successfully refactored a slice recently? Evidence that the structure is malleable, not folklore.
- "Scary" areas the team avoids - flag explicitly as structural risk.
- Is the target stack architecturally similar to the source, or a fundamentally different paradigm? The larger the
  paradigm jump, the less of the current shape survives.
- Is the original architect available? Or has the shape become folklore?

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: `ai-readiness/structural-integrity`.
- TDD pipeline: `code-extensibility/separation-of-concerns`, `code-extensibility/bounded-context-modularity`,
  `code-extensibility/change-locality`.
- `rewrite-risk` pillar: no dedicated category. (Framework-coupling depth is left to manual grep recipes above.)

## Verdict rubric

- **🟢 contained.** Clear layers, domain isolated from framework, modules aligned to business capabilities, consistent
  style across the repo, evident slice points.
- **🟡 guarded.** Layers exist but leak in places; some modules clean, others tangled. A focused refactor pass before
  the bulk of the rewrite is viable.
- **🔴 open-ended.** Framework idioms reach throughout the business logic, no isolatable domain, god-modules, no slice
  points. The rewrite is a redesign.
- **⚪ blind.** Source not accessible, no working build, or a monorepo with no entry-point map.
