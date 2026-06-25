---
name: rewrite-sizing
description: Gather verifiable repo facts (LOC via tokei, SQL logic volume, project/module counts, functional surface, integrations, commercial components, dead-code signals, git velocity) and assemble them into a fact sheet that feeds a transparent, bottom-up legacy-rewrite estimate. Use when the user asks how long/hard a rewrite, re-platform, or migration would take, wants to size/scope rewriting a legacy system, or wants facts to base a rewrite estimate on rather than a guessed duration.
---

# Rewrite Sizing

Produces **facts**, not a guessed duration. LLM time estimates are unreliable; this skill
separates machine-verifiable repo metrics from the human/external inputs an estimate needs,
then drives a transparent unit-counts × per-unit-effort worksheet the user controls.

## Quick start

```bash
python3 scripts/gather_facts.py <path-to-subject-repo> --out <out-dir> --name <subject>
```

Requires `tokei` on PATH (LOC). `git` optional (velocity). Stdlib-only Python 3.8+.
Writes `facts.json` + `facts.md` (a fact sheet with TODO placeholders for non-verifiable inputs).

## Workflow

1. **Locate the subject repo.** The script analyses a *source repository*, not an
   evidence-run folder. If the user only has an evidence run (e.g. `HRCT/r7/`), tell them the
   script needs the live repo for LOC/velocity; you can still pre-fill surface/SQL counts from
   `roles.json` and complexity hotspots from the run's synthesis files.
2. **Run the script.** Review `facts.md`. If vendor/integration signals miss something
   stack-specific, extend the `INTEGRATIONS` / `COMMERCIAL` / `SURFACE` dicts at the top of
   `scripts/gather_facts.py` and re-run.
3. **Obtain the non-verifiable inputs** (section 9 of the fact sheet) from the user / target
   company / running system. Do not invent them. The two highest-leverage are **usage
   telemetry** (scopes out dead features) and the **schema-reuse decision**.
4. **Estimate transparently** using the worksheet in [REFERENCE.md](REFERENCE.md): convert unit
   counts to a person-effort range with explicit per-unit assumptions and multipliers. Present
   it as a range tied to stated assumptions, never a single number.
5. **Calibrate.** State plainly that the only reliable number comes *after* a tracer-bullet
   slice through one real journey — re-estimate from observed velocity and discard prior guesses.

## What it gathers

Tier 1 (biggest drivers): LOC by language, SQL logic volume, schema-reuse flag (human).
Tier 2 (scope): surface inventory, project/module counts, commercial component usage, dead code.
Tier 3 (risk multipliers): integration inventory.
Tier 4 (velocity → calendar): git history (commits, authors, active span, bus-factor).

Full fact catalog (with the source of each fact) and the estimation method: see
[REFERENCE.md](REFERENCE.md).

## Guardrails

- Heuristic buckets (surface inventory, dead-code signals) are labelled as such — confirm before
  relying on them.
- Never emit a duration without showing the unit counts and per-unit assumptions behind it.
- Flag every gap: a missing fact widens the range; say so rather than narrowing on a guess.
