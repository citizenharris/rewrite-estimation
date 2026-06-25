# Hidden complexity

## What it measures

Tangled flows, duplication, code smells, and surprising control flow within and across files. This dimension is the
micro counterpart to [structural translatability](structural-translatability.md) - the latter is macro shape, this is
the texture inside.

## Why it drives cost

Every duplicated family multiplies the rewrite: N places to re-derive behaviour, and N places where the copies have
quietly diverged. Every high-complexity function carries a sequential cost: read, understand, translate, verify. Every
code smell forces an "intentional, or bug?" judgement that the rewrite team cannot make without the original author. The
cumulative effect is that nominal effort balloons against initial estimates.

## What to look for

- Cyclomatic complexity hotspots - fat methods, deep nesting, long conditional cascades.
- Duplication families. Near-duplicates with behavioural drift between copies are worse than exact copies, because each
  copy is now its own canonical form.
- Smell density: long methods, large classes, parameter explosions, magic numbers, dead code, commented-out blocks.
- "Surprising" call sites - functions that do more than their name suggests.
- Implicit state: globals, singletons, module-level mutation, hidden caches.
- Error-handling chaos: swallowed exceptions, inconsistent strategies, retry and timeout sprawl.
- Time, IO, or randomness woven through otherwise pure logic - hard to test, hard to port.
- Side-effect tangles - pure-looking functions with hidden writes.

## Manual investigations and client questions

- Where do production bugs cluster? The bug tracker, mapped to source paths, surfaces hotspots faster than static
  analysis.
- Which areas slow new-feature velocity? Ask the team directly.
- "Haunted" files the team refuses to touch - flag explicitly.
- Past refactor attempts that stalled - why did they stall? The reasons are usually load-bearing.
- Performance hotspots that block clean translation (e.g. caching baked into business logic, micro-optimisations that
  obscure intent).

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: `code-quality/complexity`, `code-quality/duplication`, `code-quality/smell-and-bugs`.
- TDD pipeline: `code-extensibility/change-locality` (proxy for tangles - high change locality means small isolated
  changes, low means everything touches everything).
- `rewrite-risk` pillar: no dedicated category.

## Verdict rubric

- **🟢 contained.** Low complexity median, duplication minimal or managed, smells rare. The rewrite can be a
  translation.
- **🟡 guarded.** Complexity skewed to identifiable hotspots; duplication concentrated in known families; addressable
  with focused passes during the rewrite. Quote a clean-up budget alongside the translation.
- **🔴 open-ended.** Pervasive smells, copy-paste throughout, complexity distributed not concentrated. No clean targets
  to focus on; every slice carries the same weight.
- **⚪ blind.** No source access, or no working static analysis to assess at scale.
