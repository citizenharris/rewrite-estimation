#!/usr/bin/env python3
"""
gather_facts.py — collect verifiable repo facts that feed a legacy-rewrite estimate.

Machine-gathered facts only. Anything that needs a human, the running system, or an
external service (usage telemetry, DB row counts, team size, integration ownership,
the parity bar, the schema-reuse decision) is left as an explicit TODO in the fact
sheet — it is NOT guessed.

Requirements: `tokei` on PATH (LOC). `git` optional (velocity). Python 3.8+, stdlib only.

Usage:
    python3 gather_facts.py <repo_path> [--out DIR] [--name NAME]

Outputs (to --out, default: ./<name>-rewrite-facts/):
    facts.json   machine-readable
    facts.md     human-readable fact sheet with TODO placeholders for non-verifiable inputs
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

# ---------------------------------------------------------------------------- #
# Config: signal lists. Edit/extend per engagement — these are starting points.
# ---------------------------------------------------------------------------- #

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "bin",
    "obj",
    "dist",
    "build",
    "packages",
    ".vscode",
    ".idea",
    "vendor",
    "__pycache__",
    ".next",
    "out",
    "target",
}

CODE_EXTS = {
    ".cs",
    ".vb",
    ".fs",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".svelte",
    ".sql",
    ".java",
    ".kt",
    ".py",
    ".rb",
    ".go",
    ".php",
    ".aspx",
    ".ascx",
    ".cshtml",
    ".razor",
    ".jsp",
    ".html",
    ".config",
    ".xml",
    ".json",
    ".csproj",
}

MAX_SCAN_BYTES = 2_000_000  # skip files larger than this when grepping

# Surface inventory: glob-ish suffix/regex buckets (heuristic).
SURFACE = {
    "web_pages": [r"\.aspx$", r"\.cshtml$", r"\.razor$", r"\.jsp$", r"\.php$"],
    "ui_components": [r"\.jsx$", r"\.tsx$", r"\.vue$", r"\.svelte$"],
    "controllers": [r"Controller\.(cs|vb|java|ts)$"],
    "services": [r"Service\.(cs|vb|java|ts)$", r"\.svc$"],
    "test_files": [
        r"[Tt]est.*\.(cs|js|jsx|ts|tsx|py|java)$",
        r".*\.spec\.(js|ts|tsx)$",
    ],
}

# SQL object detection inside .sql files.
SQL_OBJ_RE = re.compile(
    r"\bCREATE\s+(?:OR\s+ALTER\s+)?(PROCEDURE|PROC|FUNCTION|VIEW|TRIGGER|TABLE)\b",
    re.IGNORECASE,
)

# Integration signals: name -> regex. Counts files matched + total hits.
INTEGRATIONS = {
    "saml_sso": r"saml|SingleSignOn|Saml2|WsFederation|Federation",
    "smtp_email": r"SmtpClient|MailMessage|System\.Net\.Mail|nodemailer|sendmail",
    "http_outbound": r"HttpClient|WebClient|HttpWebRequest|RestClient|RestSharp|axios|fetch\(",
    "soap_wcf": r"ServiceContract|System\.ServiceModel|basicHttpBinding|\.svc\b|OperationContract",
    "db_access": r"SqlConnection|OleDbConnection|connectionString|DbContext|Dapper|NHibernate",
    "file_doc_store": r"SharePoint|BlobClient|FtpWebRequest|Microsoft\.SharePoint|S3Client",
    "message_queue": r"MSMQ|ServiceBus|RabbitMQ|Kafka|SqlDependency|MessageQueue",
    "scheduling": r"Quartz|Hangfire|TimerCallback|System\.Timers|cron",
    "auth_secrets": r"machineKey|passphrase|EncryptString|BinaryFormatter",
}

# Commercial / licensed components: name -> regex (package id or namespace).
COMMERCIAL = {
    "Syncfusion": r"Syncfusion",
    "Aspose": r"Aspose",
    "Infragistics": r"Infragistics",
    "Telerik": r"Telerik",
    "DevExpress": r"DevExpress",
    "ComponentOne": r"\bC1\b|ComponentOne",
    "Winnovative": r"Winnovative",
    "Stimulsoft": r"Stimulsoft",
    "GrapeCity": r"GrapeCity",
    "CrystalReports": r"CrystalDecisions|CrystalReports",
    "Kendo": r"Kendo",
    "AgGridEnterprise": r"ag-grid-enterprise",
}

DEAD_CODE_MARKERS = re.compile(r"\b(TODO|FIXME|HACK|XXX|DEPRECATED|OBSOLETE)\b")
STALE_NAME_RE = re.compile(r"(\.bak$|\.old$|_old\b|[ _]copy\b|backup)", re.IGNORECASE)


# ---------------------------------------------------------------------------- #


def run(cmd, cwd=None):
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600)
        return out.returncode, out.stdout, out.stderr
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        return 1, "", str(e)


def tokei_loc(repo):
    rc, out, err = run(["tokei", "--output", "json", repo])
    if rc != 0 or not out.strip():
        return {"error": f"tokei failed: {err.strip() or 'no output'}", "languages": {}}
    data = json.loads(out)
    langs, total = {}, {"code": 0, "comments": 0, "blanks": 0, "files": 0}
    for name, v in data.items():
        if name == "Total" or not isinstance(v, dict) or "code" not in v:
            continue
        files = len(v.get("reports", []) or [])
        entry = {
            "code": v.get("code", 0),
            "comments": v.get("comments", 0),
            "blanks": v.get("blanks", 0),
            "files": files,
        }
        langs[name] = entry
        for k in ("code", "comments", "blanks"):
            total[k] += entry[k]
        total["files"] += files
    # comment-to-code ratio is a (weak) dead-code/doc signal
    for name, e in langs.items():
        e["comment_to_code_pct"] = (
            round(100 * e["comments"] / e["code"], 1) if e["code"] else 0.0
        )
    total["comment_to_code_pct"] = (
        round(100 * total["comments"] / total["code"], 1) if total["code"] else 0.0
    )
    return {
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1]["code"])),
        "total": total,
    }


def walk_files(repo):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for f in files:
            yield os.path.join(root, f), f


def read_text(path):
    try:
        if os.path.getsize(path) > MAX_SCAN_BYTES:
            return None
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read()
    except OSError:
        return None


def surface_inventory(repo):
    counts = defaultdict(int)
    compiled = {k: [re.compile(p) for p in pats] for k, pats in SURFACE.items()}
    for path, name in walk_files(repo):
        for bucket, regs in compiled.items():
            if any(r.search(name) for r in regs):
                counts[bucket] += 1
    return dict(counts)


def project_inventory(repo):
    manifests = defaultdict(list)
    patterns = {
        "dotnet_project": (".csproj", ".vbproj", ".fsproj"),
        "dotnet_solution": (".sln",),
        "node_package": ("package.json",),
        "maven": ("pom.xml",),
        "gradle": ("build.gradle", "build.gradle.kts"),
        "go_module": ("go.mod",),
        "python_pkg": ("pyproject.toml", "setup.py"),
        "wcf_service": (".svc",),
        "windows_service_installer": ("ProjectInstaller.cs",),
    }
    for path, name in walk_files(repo):
        for kind, suffixes in patterns.items():
            if name.endswith(suffixes) or name in suffixes:
                manifests[kind].append(os.path.relpath(path, repo))
    return {
        k: {"count": len(v), "samples": sorted(v)[:15]} for k, v in manifests.items()
    }


def sql_objects(repo):
    counts = defaultdict(int)
    files = 0
    for path, name in walk_files(repo):
        if not name.lower().endswith(".sql"):
            continue
        files += 1
        txt = read_text(path)
        if not txt:
            continue
        for m in SQL_OBJ_RE.finditer(txt):
            kind = m.group(1).upper()
            kind = "PROCEDURE" if kind == "PROC" else kind
            counts[kind] += 1
    return {"sql_files": files, "objects": dict(counts)}


def signal_scan(repo, signals):
    compiled = {k: re.compile(p, re.IGNORECASE) for k, p in signals.items()}
    files_matched = defaultdict(set)
    hits = defaultdict(int)
    for path, name in walk_files(repo):
        ext = os.path.splitext(name)[1].lower()
        if ext not in CODE_EXTS:
            continue
        txt = read_text(path)
        if not txt:
            continue
        rel = os.path.relpath(path, repo)
        for key, rx in compiled.items():
            found = rx.findall(txt)
            if found:
                files_matched[key].add(rel)
                hits[key] += len(found)
    return {
        k: {
            "files": len(files_matched[k]),
            "hits": hits[k],
            "samples": sorted(files_matched[k])[:5],
        }
        for k in signals
        if files_matched[k]
    }


def dead_code_signals(repo):
    marker_hits = 0
    stale_files = []
    for path, name in walk_files(repo):
        if STALE_NAME_RE.search(name):
            stale_files.append(os.path.relpath(path, repo))
        ext = os.path.splitext(name)[1].lower()
        if ext in CODE_EXTS:
            txt = read_text(path)
            if txt:
                marker_hits += len(DEAD_CODE_MARKERS.findall(txt))
    return {
        "todo_fixme_hack_markers": marker_hits,
        "stale_named_files": {
            "count": len(stale_files),
            "samples": sorted(stale_files)[:15],
        },
    }


def git_velocity(repo):
    rc, _, _ = run(["git", "rev-parse", "--is-inside-work-tree"], cwd=repo)
    if rc != 0:
        return {"available": False, "note": "not a git repo or git unavailable"}

    def g(args):
        _, out, _ = run(["git"] + args, cwd=repo)
        return out.strip()

    total = g(["rev-list", "--count", "HEAD"]) or "0"
    authors = g(["log", "--pretty=%ae"]).splitlines()
    uniq_authors = sorted(set(a for a in authors if a))
    author_counts = sorted(((authors.count(a), a) for a in uniq_authors), reverse=True)
    first = g(["log", "--reverse", "--date=short", "--pretty=%ad"]).splitlines()
    first_date = first[0] if first else ""
    last_date = g(["log", "-1", "--date=short", "--pretty=%ad"])
    last12 = g(["rev-list", "--count", "--since=12.months", "HEAD"]) or "0"
    top_share = round(100 * author_counts[0][0] / len(authors), 1) if authors else 0.0
    return {
        "available": True,
        "total_commits": int(total),
        "distinct_authors": len(uniq_authors),
        "first_commit": first_date,
        "last_commit": last_date,
        "commits_last_12_months": int(last12),
        "top_author_share_pct": top_share,
        "top_authors": [{"commits": c, "author": a} for c, a in author_counts[:5]],
    }


def build(repo, name):
    return {
        "subject": name,
        "repo_path": os.path.abspath(repo),
        "loc": tokei_loc(repo),
        "projects_modules": project_inventory(repo),
        "sql": sql_objects(repo),
        "surface_inventory": surface_inventory(repo),
        "integrations": signal_scan(repo, INTEGRATIONS),
        "commercial_components": signal_scan(repo, COMMERCIAL),
        "dead_code_signals": dead_code_signals(repo),
        "velocity": git_velocity(repo),
    }


# ---------------------------------------------------------------------------- #
# Fact sheet rendering
# ---------------------------------------------------------------------------- #

HUMAN_TODOS = [
    (
        "Usage telemetry",
        "Page-hit analytics + SQL Server query-store proc execution counts. "
        "Turns the surface inventory into used/rarely-used/dead. **Highest-leverage scope input.**",
    ),
    (
        "DB data volume",
        "Row counts per table, total DB size — for data-migration sizing.",
    ),
    (
        "Schema-reuse decision",
        "Reuse SQL Server schema+procs behind a new app layer, or re-platform "
        "the data tier? Can ~halve or double the effort.",
    ),
    ("Parity bar", "Full feature parity vs. core-plus-retire-the-long-tail."),
    (
        "Integration contracts",
        "For each integration found below: documented? versioned? owner? "
        "can it be stubbed for tests?",
    ),
    (
        "Commercial licences",
        "Current entitlements/seat counts/SaaS rights for each vendor below, "
        "and the modern replacement chosen for each.",
    ),
    (
        "Team",
        "Rewrite team size, seniority, .NET-Core/React depth, SME/original-dev availability.",
    ),
    (
        "Non-functional reqs",
        "Concurrency, performance SLAs, uptime during cutover, compliance (PII/GDPR).",
    ),
]


def md(facts):
    L = facts["loc"]
    lines = [f"# Rewrite-sizing fact sheet — {facts['subject']}", ""]
    lines += [
        f"_Repo: `{facts['repo_path']}`_",
        "",
        "> Machine-gathered facts below. Heuristic buckets are labelled. "
        "The **Inputs to obtain (non-verifiable)** section lists what the script cannot "
        "produce — these must come from humans, the running system, or external services.",
        "",
    ]

    lines += ["## 1. Code volume (tokei)", ""]
    if "error" in L:
        lines += [f"⚠️ {L['error']}", ""]
    else:
        t = L["total"]
        lines += [
            f"**Total: {t['code']:,} code LOC** across {t['files']:,} files "
            f"({t['comments']:,} comment, {t['blanks']:,} blank; "
            f"comment:code {t['comment_to_code_pct']}%).",
            "",
            "| Language | Code LOC | Files | Comment:Code % |",
            "|---|--:|--:|--:|",
        ]
        for lang, e in L["languages"].items():
            lines.append(
                f"| {lang} | {e['code']:,} | {e['files']:,} | {e['comment_to_code_pct']} |"
            )
        lines.append("")

    s = facts["sql"]
    lines += [
        "## 2. SQL logic volume",
        "",
        f"{s['sql_files']:,} `.sql` files. Objects detected: "
        + (", ".join(f"{k} × {v}" for k, v in sorted(s["objects"].items())) or "none")
        + ".",
        "",
        "_SQL code LOC is in the table above. Object LOC must be read live "
        "(per-object breakdown not computed)._",
        "",
    ]

    lines += ["## 3. Projects / modules", ""]
    for kind, v in facts["projects_modules"].items():
        lines.append(
            f"- **{kind}**: {v['count']}"
            + (f" — e.g. {', '.join(v['samples'][:5])}" if v["samples"] else "")
        )
    lines.append("")

    si = facts["surface_inventory"]
    lines += [
        "## 4. Functional surface (heuristic)",
        "",
        "| Bucket | Count |",
        "|---|--:|",
    ]
    for k in ["web_pages", "ui_components", "controllers", "services", "test_files"]:
        lines.append(f"| {k} | {si.get(k, 0)} |")
    lines += [
        "",
        "_Counts are filename-pattern heuristics — confirm against real routes/journeys._",
        "",
    ]

    lines += [
        "## 5. Integrations detected (signal scan)",
        "",
        "| Signal | Files | Hits | Samples |",
        "|---|--:|--:|---|",
    ]
    for k, v in sorted(facts["integrations"].items(), key=lambda kv: -kv[1]["files"]):
        lines.append(
            f"| {k} | {v['files']} | {v['hits']} | {', '.join(v['samples'][:3])} |"
        )
    lines.append("")

    cc = facts["commercial_components"]
    lines += ["## 6. Commercial / licensed components", ""]
    if cc:
        lines += ["| Component | Files | Hits |", "|---|--:|--:|"]
        for k, v in sorted(cc.items(), key=lambda kv: -kv[1]["files"]):
            lines.append(f"| {k} | {v['files']} | {v['hits']} |")
    else:
        lines.append("None of the configured vendor signals matched.")
    lines.append("")

    dc = facts["dead_code_signals"]
    lines += [
        "## 7. Dead-code signals (heuristic)",
        "",
        f"- TODO/FIXME/HACK markers: {dc['todo_fixme_hack_markers']:,}",
        f"- Stale-named files (.bak/_old/copy…): {dc['stale_named_files']['count']}"
        + (
            f" — e.g. {', '.join(dc['stale_named_files']['samples'][:5])}"
            if dc["stale_named_files"]["samples"]
            else ""
        ),
        "",
        "_Weak signals. Real dead-code/unused-feature proof needs usage telemetry "
        "(section 9) + reference analysis._",
        "",
    ]

    v = facts["velocity"]
    lines += ["## 8. Velocity inputs (git history)", ""]
    if not v.get("available"):
        lines += [f"⚠️ {v.get('note')}", ""]
    else:
        lines += [
            f"- Total commits: {v['total_commits']:,}",
            f"- Distinct authors: {v['distinct_authors']}",
            f"- Active span: {v['first_commit']} → {v['last_commit']}",
            f"- Commits last 12 months: {v['commits_last_12_months']:,}",
            f"- Top author share: {v['top_author_share_pct']}% (bus-factor signal)",
            "",
            "_Historical throughput is a sanity bound, not a target for the rewrite team._",
            "",
        ]

    lines += ["## 9. Inputs to obtain (non-verifiable — not guessed)", ""]
    for label, why in HUMAN_TODOS:
        lines.append(f"- [ ] **{label}** — {why}")
    lines += [
        "",
        "## 10. Next step",
        "",
        "Feed sections 1–8 + the obtained inputs (9) into the bottom-up estimation "
        "worksheet in the skill's `REFERENCE.md`. Do **not** convert these facts to a "
        "duration with a single guess — use the unit-counts × per-unit-effort method, then "
        "recalibrate from a tracer-bullet slice's observed velocity.",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", help="path to the subject repository")
    ap.add_argument("--out", default=None, help="output directory")
    ap.add_argument(
        "--name", default=None, help="subject name (default: repo dir name)"
    )
    args = ap.parse_args()

    repo = os.path.abspath(args.repo)
    if not os.path.isdir(repo):
        sys.exit(f"not a directory: {repo}")
    name = args.name or os.path.basename(repo.rstrip("/"))
    out = args.out or os.path.join(os.getcwd(), f"{name}-rewrite-facts")
    os.makedirs(out, exist_ok=True)

    facts = build(repo, name)
    with open(os.path.join(out, "facts.json"), "w") as fh:
        json.dump(facts, fh, indent=2)
    with open(os.path.join(out, "facts.md"), "w") as fh:
        fh.write(md(facts))
    print(
        f"Wrote:\n  {os.path.join(out, 'facts.json')}\n  {os.path.join(out, 'facts.md')}"
    )


if __name__ == "__main__":
    main()
