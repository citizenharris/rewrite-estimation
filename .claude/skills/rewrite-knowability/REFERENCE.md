# Rewrite Knowability — Reference

This skill orchestrates the framework in `rewrite/`; it does not restate it. Read `rewrite/framework.md` and
the six `rewrite/dimensions/*.md` files for what each dimension measures and its verdict rubric. This reference
adds the three things the framework leaves to the consultant: **which gathered evidence feeds which verdict**,
**how the profile maps to a posture**, and **how the posture gates sizing**.

Paths are relative to the repo root (the `evidence-comparison` working directory).

## A. Evidence crosswalk {#crosswalk}

For each dimension: the `facts.json` fields from `gather_facts.py` that inform it, the TDD-pipeline categories
that accelerate it, the `rewrite-risk` pillar signal (where one exists), and the verdict rubric to apply.
Source legend: **[S]** script facts · **[P]** TDD pipeline · **[K]** rewrite-risk pillar · **[H/R]** human /
running-system (the dimension file lists the questions).

| Dimension | `facts.json` signals **[S]** | TDD pipeline **[P]** | rewrite-risk **[K]** | Rubric |
|---|---|---|---|---|
| [Behaviour-spec gap](rewrite/dimensions/behaviour-spec-gap.md) | git velocity: lone-author files, bus-factor, long-tenured hotspots | `test-automation/coverage`, `/distribution`, `/reliability`; `dev-process/business-req-traceability`; `code-quality/inline-documentation`; `ai-readiness/knowledge-clarity` | — | spec recoverable from artefacts alone? |
| [Structural translatability](rewrite/dimensions/structural-translatability.md) | project / module / deployable-unit counts, dependency graph | `ai-readiness/structural-integrity`; `code-extensibility/separation-of-concerns`, `/bounded-context-modularity`, `/change-locality` | — (framework-coupling via the grep recipes in the dimension file) | clean layers + slice points, or a redesign? |
| [Hidden complexity](rewrite/dimensions/hidden-complexity.md) | LOC by language, dead-code signals | `code-quality/complexity`, `/duplication`, `/smell-and-bugs`; `code-extensibility/change-locality` | — | complexity concentrated (hotspots) or distributed (everywhere)? |
| [Interface surface](rewrite/dimensions/interface-surface.md) | integration inventory, commercial-component map (`INTEGRATIONS` / `COMMERCIAL` dicts) | `code-extensibility/api-quality` (own surface, partial); `code-security/dependency-vulnerabilities` (which clients are in deps) | **`integration-surface`** (primary: cloud-SDK inventory, external deps, inbound endpoints, lock-in features) | small/portable/documented, or sprawl + lock-in + ops-only? |
| [Data state & migration risk](rewrite/dimensions/data-state-and-migration-risk.md) | SQL logic volume (object counts + SQL LOC) | none direct | **`data-layer-inventory`** (primary: store topology, schema mgmt, ORM vs raw SQL, DB-resident logic, state outside the store) — *gated on `persistence`/`data_schema` roles; until then fully manual* | ORM + clean migrations + cut-over window, or logic-in-procs + no rollback + state-bearing cache? |
| [Parity verification cost](rewrite/dimensions/parity-verification-cost.md) | functional surface (top journeys to verify) | `test-automation/coverage`, `/reliability`, `/pyramid`, `/distribution`, `/maintainability`; `dev-process/business-req-traceability` | **`observability-fingerprint`** (primary: logging/metrics/tracing/error-tracking) — *gated on an `instrumentation` role; until then fully manual* | transplantable tests + end-to-end trace IDs, or ad-hoc logs + no canary? |

Two dimensions (**data state**, **parity verification**) have the weakest automated coverage and lean hardest
on the human/running-system questions in their dimension files — treat a ⚪ there as the default until those
questions are answered, not a 🟢.

## B. Verdict grid template

Fill one row per dimension; cite the evidence behind each verdict and tag its provenance.

```
| Dimension                    | Verdict | Evidence (cite facts.json field / pipeline category / client answer) | Provenance |
| ---------------------------- | ------- | -------------------------------------------------------------------- | ---------- |
| Behaviour-spec gap           | 🟢🟡🔴⚪ | …                                                                    | repo / target |
| Structural translatability   | …       | …                                                                    | … |
| Hidden complexity            | …       | …                                                                    | … |
| Interface surface            | …       | …                                                                    | … |
| Data state & migration risk  | …       | …                                                                    | … |
| Parity verification cost     | …       | …                                                                    | … |
```

Provenance = **repo** (verified from the codebase/facts) vs **target** (reported by the company / running
system / SME). Never blend the two silently.

## C. Profile → posture

There is no scoring formula (see `rewrite/framework.md` "A note on aggregation"). Pattern-match the grid against
`rewrite/worked-examples.md`. The shapes:

| Profile shape | Posture |
|---|---|
| All 🟢, at most one or two bounded 🟡 | **Sizeable.** Quote with confidence; spike the 🟡s. → proceed to sizing (§D). |
| Several 🟡, no cost-unbounded 🔴, no un-closable ⚪ | **Sizeable with spikes.** Quote with an explicit discovery sub-phase / spike budget per 🟡. → sizing (§D), with spike lines. |
| Any ⚪ that can't close in-engagement (esp. two or more) | **Close gaps first.** Refuse to quote *temporarily*; list the discovery prerequisites that close each ⚪. No number yet. |
| Cost-unbounded 🔴 (worst case unbounded), or 🔴 clusters in structure + data | **Not a rewrite.** Refuse to quote as a rewrite; propose a discovery engagement (behaviour archaeology, proc inventory, integration mapping). |

Then apply `rewrite/limitations.md` refuse-to-quote triggers and misapplication cases — they can override a
posture (e.g. a fixed-price ask with any sub-🟢 dimension forces refusal regardless of how good the grid looks).

## D. Gate to sizing (sizeable postures only)

When — and only when — the posture is *sizeable* or *sizeable-with-spikes*, run the bottom-up worksheet in
[rewrite-sizing/REFERENCE.md](.claude/skills/rewrite-sizing/REFERENCE.md) §B: `unit counts × per-unit effort × multipliers →
person-days ÷ team capacity → calendar`. Carry the profile into the worksheet:

- Each **🟡** dimension → an explicit **spike line** in the estimate (a timeboxed discovery cost), not a silent
  contingency buffer.
- The worksheet's multipliers map directly onto dimension verdicts — justify each from the grid:
  - no-test-safety-net / no-docs ← **behaviour-spec gap**, **parity verification cost**
  - high structural debt / runtime coupling ← **structural translatability**, **hidden complexity**
  - schema re-platform ← **data state & migration risk** (and the human schema-reuse decision)
  - integration-contract opacity ← **interface surface**
- For a **refuse** posture, do **not** run the worksheet. Produce a discovery plan whose deliverable is the
  evidence that would re-colour the ⚪/🔴 dimensions.

## E. Calibration

Regardless of posture, the only trustworthy number comes after a tracer-bullet vertical slice through one real
journey on the target stack — measure actual person-days, re-estimate the remainder from observed velocity, and
retire all prior guesses. State this in any write-up (see rewrite-sizing/REFERENCE.md §C).
