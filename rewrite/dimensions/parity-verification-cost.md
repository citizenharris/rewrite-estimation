# Parity verification cost

## What it measures

How cheaply you can prove the new system behaves like the old, both behaviourally (same outputs for the same inputs,
same side effects) and operationally (latency, error rate, cost envelope).

## Why it drives cost

A rewrite without verification is a rewrite shipped blind: users find the regressions in production. Cheap verification
lets the team iterate daily; expensive verification turns the rewrite into months of deploy-and-watch. Verification cost
compounds - every change in the rewrite needs re-checking against the old behaviour, so the loop length sets the team's
tempo.

A verification gap also drives cut-over risk. Without parity proof, the team either ships blind or stalls on
shadow-running indefinitely, watching for a regression they cannot define.

## What to look for

### Test suite as verification asset

- Behaviour-level tests transplantable to the new stack - golden tests, scenario tests, contract tests against the
  public surface.
- Test determinism: do tests rely on real time, randomness, network, or filesystem? Non-deterministic tests do not
  survive transplant.
- End-to-end and acceptance suites that exercise full user flows.
- Fixtures and seed data resembling production scenarios.
- CI flake history visible in logs or configuration (skipped tests, retry counts, quarantined suites).

### Observability for comparison

- Structured logging (JSON, key-value) versus printf-style. Only structured logs survive side-by-side comparison between
  old and new.
- Metrics instrumentation: Prometheus, OpenTelemetry, StatsD, vendor agents (Datadog, NewRelic, CloudWatch).
- Tracing: OpenTelemetry, Jaeger, Zipkin, vendor.
- Health and readiness probe endpoints.
- Synthetic monitoring scripts checked in.
- Snapshot or golden-master patterns - record-replay candidates.
- Feature-flag infrastructure usable for shadow or canary deploys.

### User-flow traceability

The signal here is whether a single real user transaction can be reconstructed end-to-end from production data.

- Correlation or trace IDs propagated across boundaries - HTTP, background jobs, queue producers and consumers, database
  calls. End-to-end or breaks mid-flow?
- Request-scoped context attached to logs and spans: user ID, tenant ID, session ID, request ID. Without context, logs
  are useless for flow reconstruction.
- Span and operation naming: meaningful and consistent across services (e.g. `POST /orders`, not `handleRequest`).
- Log enrichment: caller info, upstream service, route, version.
- Sampling strategy explicit - head-based, tail-based, always-on for errors - or unset, with silent loss of error
  traces?
- End-to-end flow visibility: can a single real transaction be picked up and watched across every hop?
- Front-end to back-end linkage: RUM or session recording tied to backend trace IDs, or two disconnected worlds?
- Shared log and trace schema across services - enables side-by-side diff old versus new.
- Audit logs or business-event logs (distinct from technical logs) - a durable record of what the system _did_,
  replay-able after the rewrite to verify the same events are emitted.

## Manual investigations and client questions

- Can production traffic be mirrored for shadow-running old against new?
- Canary, blue-green, or progressive-delivery infrastructure in place?
- Customer tolerance for behaviour drift - strict (financial reconciliation, regulated industries) or forgiving (B2C,
  reviewed releases).
- SLA, SLI, or SLO definitions exist? Can the rewrite be measured against them?
- Bug-tracker discipline - would a regression be noticed and reported, or absorbed silently?
- Traffic recording and replay tooling available; retention period.
- A/B testing infrastructure repurposable for parity testing.
- Comparable production access for the rewrite team - can they read dashboards, query traces, replay logs?
- Acid test: ask the team to pick a real production transaction from yesterday and show you where it went, end-to-end.
  Time to answer is the observability score.
- Time for a new developer to root-cause a production incident - a proxy for traceability quality.
- Prior migration or rewrite - what verification tooling did they use? Repurposable?
- Front-end product analytics (Amplitude, Mixpanel) - does it cover user-visible flows the rewrite must preserve,
  independent of the back-end?
- For each top-N user flow (signup, checkout, etc.), can the team produce a verification plan in under an hour, or is it
  research?

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: `test-automation/coverage`, `test-automation/reliability`, `test-automation/pyramid`,
  `test-automation/distribution`, `test-automation/maintainability`.
- TDD pipeline: `dev-process/business-req-traceability`.
- `rewrite-risk` pillar: `observability-fingerprint` (primary signal - logging stack, metrics stack, tracing stack,
  error tracking, observability wiring). This category is gated on the tagger introducing an `instrumentation` role;
  until then, evidence gathering for this dimension is fully manual.

## Verdict rubric

- **🟢 contained.** Transplantable behaviour tests, structured observability, canary or shadow infrastructure,
  replayable traffic, defined SLOs. Trace IDs propagated end-to-end; flows reconstructible per request; shared log and
  trace schema; front-end linkage.
- **🟡 guarded.** Partial test coverage, some structured observability, manual canary. Tracing partial - present in some
  services or some hops; flow reconstruction possible but manual. Verification loop slower but tractable.
- **🔴 open-ended.** Tests implementation-coupled or absent; ad-hoc logging; no canary; no traffic replay. No
  correlation IDs; logs context-free; no front-end to back-end link. Verification only via production telemetry, post
  cut-over.
- **⚪ blind.** No CI, observability dashboard, or SLO access.
