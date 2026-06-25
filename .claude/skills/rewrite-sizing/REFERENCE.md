# Rewrite Sizing — Reference

## A. Fact catalog (what drives an estimate, and where each fact comes from)

Source legend: **[S]** script (`gather_facts.py`) · **[L]** live repo only · **[R]** running
system / telemetry · **[H]** humans (target company, SMEs) · **[X]** external service/DB.

### Tier 1 — move the estimate most

| Fact | Source | Notes |
|---|---|---|
| LOC by language (code/comment/blank) | **[S]** tokei | The primary scalar. Weight by language. |
| SQL logic volume (object counts + SQL LOC) | **[S]** counts, **[L]** per-object LOC | Port vs re-derive risk lives here. |
| DB schema-reuse decision | **[H]** | Reuse vs re-platform the data tier — can ~halve or double effort. |
| Parity bar (full vs core + retire tail) | **[H]** | Scope decision; biggest cheap saving. |
| Dead / unused proportion | **[S]** weak signals, **[R]** real proof | Telemetry turns "44 pages" into "12 used". |

### Tier 2 — scope & surface

| Fact | Source |
|---|---|
| Functional surface (pages, components, controllers, services) | **[S]** heuristic, **[H/R]** confirm |
| Usage telemetry (page hits, proc exec counts) | **[R]** query store / analytics |
| Project / module / deployable-unit count + dependency graph | **[S]** manifests, **[L]** graph |
| DB schema metrics (tables, columns, FKs, views, triggers) | **[S]** partial, **[X]** full from DB |
| DB data volume (row counts, total size) | **[X]** |
| Commercial component usage map (where + what for) | **[S]** detect, **[L/H]** purpose |

### Tier 3 — integration & operational (risk multipliers)

| Fact | Source |
|---|---|
| Integration inventory (SSO, SMTP, SOAP/WCF, queues, doc store…) | **[S]** detect, **[H]** contracts |
| Hosting / deployment topology, environments, IaC | **[L/H]** |
| Non-functional reqs (concurrency, perf SLA, uptime, compliance) | **[H]** |

### Tier 4 — velocity (person-effort → calendar time)

| Fact | Source |
|---|---|
| Git history: commits, authors, active span, last-12m, bus-factor | **[S]** |
| Rewrite team size, seniority, stack depth | **[H]** |
| SME / original-developer availability | **[H]** |

## B. Estimation worksheet (bottom-up, transparent — NOT an LLM guess)

The estimate is `unit counts × per-unit effort × multipliers → person-days`, then
`÷ effective team capacity → calendar time`. Every assumption is explicit and the user owns it.

### 1. Base build from unit counts

Pick per-unit effort *bands* (low/high) with the user; defaults below are illustrative ranges
for a competent team on a modern stack — replace with the team's own benchmarks.

| Unit | Count from | Illustrative effort each (person-days) |
|---|---|---|
| Web page / screen rebuilt | surface `web_pages` + `ui_components` | 2–6 |
| API/controller endpoint | `controllers` (+ real route count) | 0.5–2 |
| SQL proc/function reimplemented or ported | SQL objects (× reuse factor) | 0.25–3 |
| Integration re-established | integrations detected | 5–20 |
| Commercial component replaced | commercial components | 10–40 |
| Data migration | schema + row volume | project-specific |

`base = Σ (count × per_unit_effort)` — compute a low and a high total.

### 2. Apply multipliers (justify each from facts)

- **No-test-safety-net** (build characterization/parity harness first): ×1.2–1.5
- **No-docs / no-requirements-traceability** (discovery cost): ×1.1–1.4
- **High structural debt / runtime coupling** (per evidence): ×1.1–1.3
- **Schema re-platform** (if not reusing the DB): ×1.3–1.8 on the SQL + data lines
- **Integration contract opacity** (undocumented/unowned): ×1.1–1.3 on integration lines

`adjusted = base × Π multipliers` (low and high).

### 3. Calendar time

`calendar = adjusted_person_days ÷ (team_size × utilisation × parallelism_factor)`

- `utilisation` ≈ 0.6–0.8 (meetings, support, ramp).
- `parallelism_factor` < 1 if the architecture caps concurrency (e.g. evidence flagged a
  ~3-developer ceiling) — adding people past that yields diminishing returns.

Express the result as a **range with the assumptions printed next to it**.

## C. Calibration (the only number worth trusting)

Up-front estimates of legacy rewrites are routinely wrong by 2–3×. The correct move:

1. Build the parity/characterization harness for the top journeys.
2. Deliver one **tracer-bullet vertical slice** through a real journey on the target stack.
3. Measure actual person-days for that slice.
4. Re-estimate the remainder from observed velocity; retire all prior guesses.

State this explicitly in any report.

## D. Caveats to surface in every write-up

- LOC ≠ effort linearly; it's an anchor, not a verdict.
- Heuristic surface/dead-code counts must be confirmed against real routes + telemetry.
- A missing Tier-1/2 fact **widens** the range — never narrow on a guess to look precise.
- Distinguish "verified from the repo" from "reported by the target" in the fact sheet.

## E. Tuning the scanner

Edit the dicts at the top of `scripts/gather_facts.py`:
`INTEGRATIONS`, `COMMERCIAL`, `SURFACE`, `CODE_EXTS`, `IGNORE_DIRS`. Add stack-specific signals
(e.g. a bespoke ORM, an in-house framework, a specific IdP) and re-run.
