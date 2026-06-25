# Worked examples

Three sample profiles, each illustrating how a verdict grid maps to a posture. The profiles span the decision space: a
rewrite that can be sized, one that should be refused as a rewrite altogether, and one that needs discovery before it
can be quoted.

These are teaching tools, not templates. Real engagements will produce profiles that do not match any of the three
exactly; the postures here show the _shape_ of the reasoning, not a lookup table.

---

## Example one - "Sizeable rewrite"

**Stack.** Mid-sized Java Spring Boot monolith, PostgreSQL, single AWS account.

**Verdicts.**

| Dimension | Verdict | Rationale |
| --------- | ------- | --------- |
| [Behaviour-spec gap](dimensions/behaviour-spec-gap.md) | 🟡 guarded | Decent tests on critical paths, Confluence PRDs that mostly match the deployed product, no ADRs. |
| [Structural translatability](dimensions/structural-translatability.md) | 🟢 contained | Clean layered architecture, hexagonal-ish; clear slice points. |
| [Hidden complexity](dimensions/hidden-complexity.md) | 🟡 guarded | Known hotspots concentrated in the payment module. |
| [Interface surface](dimensions/interface-surface.md) | 🟢 contained | REST in and out, PostgreSQL, portable libraries; no managed-service lock-in features. |
| [Data state and migration risk](dimensions/data-state-and-migration-risk.md) | 🟢 contained | Flyway-managed schema, no stored procedures, modest volume, weekly maintenance window available. |
| [Parity verification cost](dimensions/parity-verification-cost.md) | 🟡 guarded | OpenTelemetry tracing, partial behaviour tests, canary infrastructure in place. |

**Posture.** Sizeable. Quote with explicit spikes on the hidden-complexity hotspots and a discovery sub-phase to close
the behaviour-spec gap before the bulk of translation work begins. The two 🟡 verdicts are bounded; neither requires
research before the engagement can start.

---

## Example two - "Research project, not a rewrite"

**Stack.** Twenty-year-old VB.NET and classic ASP, SQL Server backend, regulated industry.

**Verdicts.**

| Dimension | Verdict | Rationale |
| --- | --- | --- |
| [Behaviour-spec gap](dimensions/behaviour-spec-gap.md) | 🔴 open-ended | No tests; original team has dispersed; only operations staff know how it behaves. |
| [Structural translatability](dimensions/structural-translatability.md) | 🔴 open-ended | UI logic in stored procedures; business rules in form events. |
| [Hidden complexity](dimensions/hidden-complexity.md) | 🔴 open-ended | Pervasive duplication; 100+ stored procedures replicating business logic in unpredictable variations. |
| [Interface surface](dimensions/interface-surface.md) | ⚪ blind | Operations team will not share the integration inventory. |
| [Data state and migration risk](dimensions/data-state-and-migration-risk.md) | 🔴 open-ended | 800 stored procedures; multi-TB volume; 24/7 traffic; regulatory retention obligations. |
| [Parity verification cost](dimensions/parity-verification-cost.md) | 🔴 open-ended | No observability beyond IIS logs. |

**Posture.** Refuse to quote as a rewrite. Propose a discovery engagement - behaviour archaeology, stored-procedure
inventory, integration mapping - before any rewrite scoping conversation. Surface the structural-and-data-state
combination as the primary blocker, not the system's age or volume. Volume is a logistics problem; the open-endedness of
the behaviour and structure are the cost driver.

---

## Example three - "Close the gaps before quoting"

**Stack.** Five-year-old Rails application, Heroku PostgreSQL plus Redis, significant team turnover in the last year.

**Verdicts.**

| Dimension | Verdict | Rationale |
| --- | --- | --- |
| [Behaviour-spec gap](dimensions/behaviour-spec-gap.md) | 🟡 guarded | Some RSpec coverage; documentation bit-rot. |
| [Structural translatability](dimensions/structural-translatability.md) | 🟢 contained | Rails MVC followed; conventional structure throughout. |
| [Hidden complexity](dimensions/hidden-complexity.md) | 🟡 guarded | Fat models. |
| [Interface surface](dimensions/interface-surface.md) | ⚪ blind | Third-party integrations only operations knows; operations contact pending. |
| [Data state and migration risk](dimensions/data-state-and-migration-risk.md) | ⚪ blind | Heroku-managed; no DBA; volume and cache role unverified. |
| [Parity verification cost](dimensions/parity-verification-cost.md) | 🟡 guarded | Sentry plus Skylight in place; no canary infrastructure. |

**Posture.** Refuse to quote until the two ⚪ dimensions close. Discovery prerequisites: a full integration inventory
from operations, and a data-tier walkthrough covering volume, the role of the cache, and any third-party data
processors. Once closed, the profile is likely to settle at 🟢/🟡 throughout and the engagement becomes sizeable with
spikes. The refusal is temporary; flag it as such in the proposal.
