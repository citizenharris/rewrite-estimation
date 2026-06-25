# Rewrite Estimation

<!--toc:start-->
- [Assess knowability, not magnitude](#assess-knowability-not-magnitude)
- [What's in the repo](#whats-in-the-repo)
  - [The knowability framework](#the-knowability-framework)
  - [Bootstrapping AI into the work](#bootstrapping-ai-into-the-work)
- [Running it](#running-it)
- [The one honest number](#the-one-honest-number)
<!--toc:end-->

Notes and tooling on how to approach legacy rewrites, and how to bootstrap AI into helping with them.

This started as somewhere to jot down thoughts on the question every consultant gets asked and nobody can answer
honestly off the cuff: _"how long would it take to rewrite this?"_ It has since grown a small framework and two Claude
Code skills that turn those thoughts into a repeatable workflow.

## Assess knowability, not magnitude

**Don't ask how big the rewrite is. Ask how _knowable_ its cost is.**

Magnitude (days, FTEs, calendar time) is a judgement call that depends on the rewrite team, the target stack, and a
dozen organisational factors no codebase can reveal. LLMs are bad at it, and so are rubrics. Pretending otherwise is how
rewrites get mis-sold.

What you _can_ assess, from the repo and a few client questions, is whether the cost is _visible and contained_ or
_hidden and open-ended_. That assessment gates everything else:

- If the cost is knowable → size it transparently and quote.
- If it isn't → name what would have to be true first, and propose discovery instead of a number.

Two failure modes drive the whole design: **overconfidence** (quoting a rewrite that turns out to be a research project)
and **false certainty** (treating a colour-coded verdict as if it were a number).

## What's in the repo

### The knowability framework

The [rewrite directory](rewrite/) holds a reasoning aid for assessing a legacy codebase before committing to an
estimate. It produces a per-dimension risk profile, not a number.

- [`framework.md`](rewrite/framework.md): how to gather evidence, assign verdicts, and derive a posture.
- [`dimensions/`](rewrite/dimensions/): the six things that drive rewrite cost, each with a verdict rubric:
  - [Behaviour-spec gap](rewrite/dimensions/behaviour-spec-gap.md): how much behaviour lives outside running code.
  - [Structural translatability](rewrite/dimensions/structural-translatability.md): how cleanly the current shape maps
    to a new stack.
  - [Hidden complexity](rewrite/dimensions/hidden-complexity.md): tangled flows, duplication, smells.
  - [Interface surface](rewrite/dimensions/interface-surface.md): the contract with the outside world, including vendor
    lock-in.
  - [Data state and migration risk](rewrite/dimensions/data-state-and-migration-risk.md): the weight of the data the
    rewrite must carry.
  - [Parity verification cost](rewrite/dimensions/parity-verification-cost.md): how cheaply you can prove the new system
    matches the old.
- [`worked-examples.md`](rewrite/worked-examples.md): three sample profiles mapped to postures (sizeable /
  refuse-as-rewrite / close-the-gaps-first).
- [`limitations.md`](rewrite/limitations.md): what the framework can't tell you, when it's misapplied, and the explicit
  refuse-to-quote triggers.

Each dimension gets one of four verdicts (**🟢 contained, 🟡 guarded, 🔴 open-ended, ⚪ blind**) that describe how
_visible_ its cost is, not how _large_. There is deliberately no formula that rolls six verdicts into a score; the
consultant supplies the judgement, and the grid is the audit trail.

### Bootstrapping AI into the work

Two [Claude Code skills](.claude/skills/) automate the evidence-gathering and orchestrate the
framework. They're the "ways to bootstrap AI into helping" part of the title.

- **[`rewrite-sizing`](.claude/skills/rewrite-sizing/SKILL.md)** gathers _verifiable_ repo facts into a fact sheet, then
  drives a transparent unit-counts × per-unit-effort worksheet. It produces facts and leaves placeholders for the inputs
  only a human can supply. It never guesses a duration.
  - Facts gathered:
    - LOC via `tokei` (feel free to swap it for `cloc` if you prefer)
    - SQL logic volume
    - module counts
    - integration/commercial-component signals
    - dead-code hints
    - git velocity
- **[`rewrite-knowability`](.claude/skills/rewrite-knowability/SKILL.md)** is the orchestrator. It reads the `rewrite/`
  framework, runs the fact gatherer, assigns a verdict per dimension, assembles the profile, derives a posture, and only
  proceeds to a bottom-up estimate if the cost is actually knowable.

The design principle behind both: **let the machine do what it can verify, and force a human judgement everywhere it
can't.** Repo-verified facts are kept distinct from target-reported ones; a missing fact widens the range rather than
narrowing it on a guess.

## Running it

If you have Claude Code, just ask it to assess a rewrite and let the skills drive; they'll read the framework and walk
the workflow. To run the fact gatherer directly:

```bash
python3 .claude/skills/rewrite-sizing/scripts/gather_facts.py \
    <path-to-subject-repo> \
    --out <out-dir> \
    --name <subject>
```

(Requires `tokei` on PATH for LOC; `git` optional for velocity. Stdlib-only Python 3.8+.)

If you don't, the framework in `rewrite/` stands entirely on its own. Read the dimensions, gather evidence by hand, and
apply the rubrics. The AI tooling only speeds up the evidence-gathering; it doesn't replace the judgement.

## The one honest number

Whatever the posture, the only number worth trusting comes _after_ a tracer-bullet vertical slice through one real
journey on the target stack. Re-estimate from observed velocity and throw the prior guesses away.
