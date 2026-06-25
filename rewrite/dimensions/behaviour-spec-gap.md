# Behaviour-spec gap

## What it measures

The fraction of the system's behaviour captured outside running code - in tests, requirement documents, ADRs, design
notes, and tickets. The inverse is the proportion of behaviour the rewrite team must reverse-engineer.

## Why it drives cost

A rewrite with no specification is bug-for-bug compatibility work. Every undocumented behaviour becomes a mid-build
discovery: "the old system did X, we need to do it too." Discoveries compound - they extend timelines, push contingency,
and shake stakeholder confidence. A well-specified system, by contrast, lets the rewrite team focus on translation
rather than archaeology.

## What to look for

- Tests assert _behaviour_ against the public surface, not implementation detail. Coverage on the user-visible flows
  that matter most to the business.
- Requirement artefacts - PRDs, BDD specs, acceptance criteria - that still match the deployed product, not stale
  fiction from three years ago.
- ADRs or design documents that explain _why_ the current shape exists. Without them, the rewrite team will revisit
  settled trade-offs.
- Inline documentation on non-trivial logic, focused on the _why_, not the _what_.
- Tribal-knowledge signals from git: lone-author files, long-tenured hotspots, post-deploy hotfix patterns. Each signals
  behaviour known only to a few.
- Try answering "what does this application do?" using artefacts alone, no team interview. If you can't, the gap is
  real.

## Manual investigations and client questions

- Who can restate the current behaviour from memory? What is the bus factor?
- Are the old PRDs, Jira tickets, or Confluence pages still accurate, or stale fiction left to rot?
- Cron jobs, ETLs, scheduled tasks - documented anywhere, or folklore?
- Was the product built spec-first or emergent? Emergent products carry a high spec gap by construction.
- Can the product team restate the current requirements, or are they themselves rediscovering the product as they brief
  you?

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: `test-automation/coverage`, `test-automation/distribution`, `test-automation/reliability`.
- TDD pipeline: `dev-process/business-req-traceability`.
- TDD pipeline: `code-quality/inline-documentation`.
- TDD pipeline: `ai-readiness/knowledge-clarity`.
- `rewrite-risk` pillar: no dedicated category.

## Verdict rubric

- **🟢 contained.** Behaviour tests cover the public surface. Current requirement documents exist and match the deployed
  product. ADRs explain the _why_. The specification is recoverable from artefacts alone.
- **🟡 guarded.** Partial tests _or_ partial documentation. Discovery cost is real but bounded; allow for a discovery
  sub-phase in the rewrite plan.
- **🔴 open-ended.** Thin tests, no requirement documents, an emergent product, and the original team has dispersed. The
  rewrite becomes full reverse-engineering.
- **⚪ blind.** No client access to the product team, documentation, or test runs.
