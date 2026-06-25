# Rewrite Estimation Framework

A reasoning aid for a Codurance consultant assessing how _knowable_ the cost of rewriting a legacy codebase is. It
produces a per-dimension risk profile, not a numeric estimate.

## What this is

A methodology that takes you from "the client wants this rewritten" to a defensible posture: quote with confidence,
quote with spikes, refuse to quote until discovery closes specific gaps, or refuse to quote as a rewrite at all.

It is intended for use during a Technical Due Diligence engagement and is suitable for inclusion as evidence in the
final report.

## What this is not

A number generator. Magnitude estimation remains a judgement call, informed by the rewrite team's capability, the chosen
target stack, and engagement constraints this document does not cover. We do not trust LLMs to estimate effort, and we
should not pretend a rubric can do so either.

## Knowability, not magnitude

The verdict you assign each dimension describes how _visible_ and _contained_ its cost is, not whether the cost is large
or small. A 🟢 dimension may still be expensive - but its expense is known.

| Symbol | Label      | Meaning                                                                      |
| ------ | ---------- | ---------------------------------------------------------------------------- |
| 🟢     | contained  | Visible and favourable. The dimension is size-able.                          |
| 🟡     | guarded    | Visible and unfavourable. Run a spike or discovery sub-phase before quoting. |
| 🔴     | open-ended | Visible and severe. Treat as a research project, not a rewrite.              |
| ⚪     | blind      | Not visible from current inputs. Close the gap before classifying.           |

## How to use this framework

1. Read each dimension once. They are listed below; each links to its own file.
2. For each dimension, gather evidence from:
   - **TDD pipeline outputs**, if the engagement has run the pipeline.
   - **`rewrite-risk` pillar outputs**, if the rewrite-targeted prompts have been run.
   - **Targeted manual investigation** - each dimension file lists what to look for in the codebase even without
     pipeline outputs.
   - **Client questions** - each dimension file lists the questions the pipeline cannot answer.
3. Apply the verdict rubric in that dimension's file. Pick one of 🟢 🟡 🔴 ⚪.
4. Assemble the six verdicts into a profile.
5. Compare the profile against the [worked examples](worked-examples.md) to derive a posture.
6. Check the [limitations and refuse-to-quote triggers](limitations.md). If any apply, refuse to quote and propose
   discovery instead.

Pipeline outputs are accelerators, not anchors. The framework stands on its own when the pipeline has not run; the
pipeline-shortcut callouts only speed up evidence gathering when they are available.

## Dimensions

- [Behaviour-spec gap](dimensions/behaviour-spec-gap.md) - how much of the system's behaviour lives outside running
  code.
- [Structural translatability](dimensions/structural-translatability.md) - how cleanly the current shape maps to a new
  stack.
- [Hidden complexity](dimensions/hidden-complexity.md) - tangled flows, duplication, and code smells within and across
  files.
- [Interface surface](dimensions/interface-surface.md) - the contract with the outside world, including cloud SDKs and
  vendor lock-in features.
- [Data state and migration risk](dimensions/data-state-and-migration-risk.md) - the weight of the data the rewrite
  must carry.
- [Parity verification cost](dimensions/parity-verification-cost.md) - how cheaply you can prove the new system
  behaves like the old.

## Reference

- [Worked examples](worked-examples.md) - three sample profiles mapped to postures.
- [Limitations and refuse-to-quote triggers](limitations.md) - what this framework cannot tell you, and when to walk
  away from quoting.

## A note on aggregation

This framework deliberately stops at the per-dimension profile. There is no formula that combines six verdicts into a
single score. Worked examples teach the posture by pattern; the consultant supplies the judgement. Any rolled-up number
would invite false precision and erode the honesty the framework is designed to enforce.
