---
name: rewrite-knowability
description: Assess how *knowable* the cost of a legacy rewrite/re-platform/migration is before committing to a number. Gathers the same verifiable repo facts as rewrite-sizing, then drives the six-dimension knowability framework in rewrite/ (behaviour-spec gap, structural translatability, hidden complexity, interface surface, data state & migration risk, parity verification cost) to a per-dimension 🟢🟡🔴⚪ profile and a defensible quoting posture — quote with confidence, quote with spikes, refuse until discovery closes gaps, or refuse as a rewrite altogether. Only when the posture is "sizeable" does it proceed to the bottom-up effort estimate. Use when the user asks whether/how confidently a rewrite can be quoted, wants a rewrite-risk profile for a TDD report, or wants to know what discovery a rewrite needs before scoping.
---

# Rewrite Knowability

Decides **whether a rewrite can be honestly quoted, and what would have to be true first** — *before*
anyone produces a duration. It fuses two existing assets:

- the verifiable fact gathering from the **rewrite-sizing** skill, and
- the **knowability framework** in `rewrite/` (six dimensions → posture).

The framework rates *knowability of cost, not magnitude*: a 🟢 dimension may still be expensive, but its
expense is visible and contained. The posture gates sizing — you only reach a number when the profile says
the cost is knowable.

> Paths below are relative to the repo root (the `evidence-comparison` working directory).

## Workflow

1. **Read the framework first.** Read `rewrite/framework.md`, then each of the six dimension files in
   `rewrite/dimensions/`. They define what each dimension measures and its 🟢🟡🔴⚪ verdict rubric. This skill
   orchestrates that framework; it does not restate it.
2. **Gather facts.** Run the rewrite-sizing fact gatherer (single source of truth — do not fork it):
   ```bash
   python3 .claude/skills/rewrite-sizing/scripts/gather_facts.py <path-to-subject-repo> --out <out-dir> --name <subject>
   ```
   Requires `tokei` (LOC); `git` optional (velocity). Writes `facts.json` + `facts.md`. If only an evidence
   run exists (e.g. `HRCT/r7/`), the script needs the live repo for LOC/velocity — you can still pre-fill
   surface/SQL counts from `roles.json`.
3. **Pull pipeline evidence if it exists.** For each dimension, the [evidence crosswalk](REFERENCE.md#crosswalk)
   maps `facts.json` fields, TDD-pipeline categories, and `rewrite-risk` pillar outputs to the verdict. Pipeline
   outputs are accelerators, not anchors — the framework stands without them.
4. **Assign a verdict per dimension.** Apply each dimension file's rubric using the gathered evidence plus the
   manual investigations / client questions that dimension lists. Pick exactly one of 🟢 🟡 🔴 ⚪. Where evidence
   is absent, the honest verdict is ⚪ blind — do not guess a colour to look decisive.
5. **Assemble the profile and derive a posture.** Lay out the six verdicts as a grid, then pattern-match against
   `rewrite/worked-examples.md` to land a posture. There is no formula that collapses six verdicts into a score
   — the consultant supplies the judgement; the grid is the audit trail.
6. **Check the refuse-to-quote triggers.** Apply `rewrite/limitations.md`. If any trigger fires (a cost-unbounded
   🔴, two-plus un-closable ⚪, or a fixed-price ask with any sub-🟢 dimension), refuse to quote and propose
   discovery / T&M / scoped spikes instead. Also confirm the engagement is an in-paradigm rewrite — the
   misapplication cases in `limitations.md` (strangler-fig, same-paradigm modernisation, UI-only, greenfield)
   mean a different lens.
7. **Gate the estimate.** Only if the posture is *sizeable* (or *sizeable-with-spikes*) proceed to the bottom-up
   worksheet in [rewrite-sizing/REFERENCE.md](../rewrite-sizing/REFERENCE.md) (`.claude/skills/rewrite-sizing/REFERENCE.md`): convert unit counts × per-unit
   effort × multipliers to a person-effort range, scoping an explicit spike for each 🟡 dimension. For a
   refuse posture, produce a discovery plan instead of a number.
8. **Calibrate.** Whatever the posture, state that the only trustworthy number comes after a tracer-bullet
   vertical slice through one real journey on the target stack — re-estimate from observed velocity and retire
   prior guesses.

## Output

A rewrite-risk write-up suitable for a TDD report:

- the six-dimension verdict grid, each verdict justified from cited evidence (verified-from-repo vs
  reported-by-target made explicit);
- the posture, with the worked example it most resembles;
- any fired refuse-to-quote triggers and the discovery work that would close them;
- for a sizeable posture only, the bottom-up effort range with its assumptions printed beside it.

## Guardrails

- **Knowability, not a number.** The grid never collapses to a score, and a number is emitted only behind a
  sizeable posture with the worksheet shown.
- **⚪ is a valid, honest verdict.** A blind dimension widens the range or triggers discovery — never paint it a
  colour to appear confident.
- **Pipeline outputs accelerate, they don't decide.** Confirm heuristic/automated signals against the manual
  checks and client questions each dimension lists.
- **Flag every gap.** Distinguish repo-verified facts from target-reported ones; a missing Tier-1/2 fact widens
  the range rather than narrowing it on a guess.
