# Limitations and refuse-to-quote triggers

This framework is honest about what it cannot do. Two failure modes drive the design: overconfidence (quoting a rewrite
that turns out to be a research project) and false certainty (treating a per-dimension verdict as a number). The
triggers below help avoid both.

## What this framework cannot do

- **Produce a number.** Days, weeks, FTEs - none. The framework rates knowability of cost, not magnitude. Numbers come
  from judgement applied on top, never from the rubric.
- **Account for team capability.** The rewrite team's familiarity with the target stack is at least as influential as
  the legacy quality, and this document does not measure it.
- **Account for organisational drag.** Decision latency, stakeholder alignment, procurement, security review,
  change-management approval - none are visible from the code.
- **Capture latent regulatory exposure.** What the client has not surfaced, the framework cannot infer. PII, PHI, audit,
  data-residency, sector-specific obligations may surface mid-rewrite.
- **Predict scope creep.** Stakeholders rediscovering the product during a rewrite is the rule, not the exception. This
  framework does not model it.

## When this framework is misapplied

- **Partial or strangler-fig migrations.** [Interface surface](dimensions/interface-surface.md) and [parity
  verification cost](dimensions/parity-verification-cost.md) bias hard against incremental work, because the interim
  system carries both old and new contracts. Use a different lens for incremental migration planning.
- **Stack modernisations within the same paradigm** (e.g. Java 8 to Java 21, Python 2 to Python 3). The framework
  over-weights translation cost when the work is genuinely a refactor.
- **UI-only rewrites** (e.g. Angular.js to React, server-rendered to SPA). [Data state and migration
  risk](dimensions/data-state-and-migration-risk.md) largely does not apply; the framework's verdict grid will
  over-represent data risk relative to the actual work.
- **Greenfield builds with the prior system as reference, not source.** The rewrite team is not constrained to match
  behaviour. This framework presumes parity is the goal.

## Refuse to quote when

Any of the following should prompt a refusal to give a fixed-price quote or a calendar-time estimate. Discovery work,
time-and-materials, or scoped spikes are appropriate alternatives.

- Any 🔴 verdict on a dimension where the cost magnitude hinges on the unknowns behind the red. A red verdict on a
  dimension you can investigate during discovery is different from a red verdict on a dimension whose worst case is
  unbounded.
- Two or more ⚪ verdicts that cannot be closed within the engagement window. Quoting on blind dimensions is the failure
  mode the framework exists to prevent.
- Client expectations require a fixed-price quote _and_ any dimension is below 🟢. A fixed price on a 🟡 dimension is a
  hidden contingency budget that does not exist.

## Using this list defensively

- Open the engagement by naming the dimensions that risk pushing toward refusal. Better an early "we need discovery
  first" than a late "we mis-scoped."
- Keep the verdict grid in the proposal as evidence backing any caveat, spike phase, or refusal. The grid is the audit
  trail.
- When the client pushes back on a refusal, point at the worked example in [worked examples](worked-examples.md) that
  most resembles their situation. Pattern matching tends to land better than abstract argument.
