"""Generate deterministic observability/latest-run.md from harness state and JSONL audit logs."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path


def _read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    events: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        events.append(json.loads(stripped))
    return events


def _escape_md_cell(value: object) -> str:
    text = str(value if value is not None else "")
    return text.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def _format_sync_report_link(run_id: str, report_path: str | None) -> str:
    if report_path:
        norm = report_path.replace("\\", "/")
        prefix = "scrum-harness/audit/sync-reports/"
        if norm.startswith(prefix):
            return f"../audit/sync-reports/{norm[len(prefix):]}"
        if norm.startswith("scrum-harness/"):
            return f"../{norm[len('scrum-harness/'):]}"
        return norm
    return f"../audit/sync-reports/{run_id}.md"


def generate_latest_run(workspace_root: Path) -> Path:
    """Read workflow-state.json, sync-events.jsonl, and tool-events.jsonl and write latest-run.md."""
    workspace_root = Path(workspace_root).resolve()
    harness_root = workspace_root / "scrum-harness"

    state_data = _read_json(harness_root / "memory" / "workflow-state.json")
    sprint_state_data = _read_json(harness_root / "memory" / "sprint-state.json")
    sync_events = _read_jsonl(harness_root / "audit" / "sync-events.jsonl")
    tool_events = _read_jsonl(harness_root / "audit" / "tool-events.jsonl")
    mail_events = _read_jsonl(harness_root / "audit" / "mail-events.jsonl")

    latest_sync = sync_events[-1] if sync_events else {}

    pre_counts: Counter[str] = Counter()
    post_counts: Counter[str] = Counter()
    actors: set[str] = set()
    guard_highlights: list[dict] = []

    for ev in tool_events:
        actor = ev.get("actor")
        if isinstance(actor, str) and actor.strip():
            actors.add(actor.strip())

        event_type = ev.get("event")
        if event_type == "PreToolUse":
            decision = str(ev.get("decision") or "")
            pre_counts[decision] += 1
            if decision in {"force_ask", "deny"}:
                guard_highlights.append(ev)
        elif event_type == "PostToolUse":
            status = str(ev.get("status") or "")
            post_counts[status] += 1

    sync_actor = latest_sync.get("actor")
    if isinstance(sync_actor, str) and sync_actor.strip():
        actors.add(sync_actor.strip())

    run_id = str(state_data.get("run_id") or latest_sync.get("run_id") or "unknown")
    state = str(state_data.get("state") or "unknown")
    actor_display = ", ".join(sorted(actors)) if actors else "unknown"

    op_user = latest_sync.get("openproject_user") or {}
    if isinstance(op_user, dict) and op_user:
        op_name = op_user.get("name") or "unknown"
        op_id = op_user.get("id")
        op_login = op_user.get("login")
        op_parts = [str(op_name)]
        meta_parts = []
        if op_id is not None:
            meta_parts.append(f"id: {op_id}")
        if op_login:
            meta_parts.append(f"login: {op_login}")
        if meta_parts:
            op_parts.append(f"({', '.join(meta_parts)})")
        op_user_display = " ".join(op_parts)
    else:
        op_user_display = "unknown"

    project = state_data.get("project") or latest_sync.get("project") or {}
    proj_name = project.get("name") or "unknown"
    proj_id = project.get("id")
    proj_ident = project.get("identifier") or "unknown"
    target_version = project.get("target_version") or "Product Backlog"
    target_version_id = (latest_sync.get("project") or {}).get("target_version_id") or (
        (state_data.get("preflight") or {}).get("version_id")
    )
    version_suffix = f" (id: {target_version_id})" if target_version_id is not None else ""
    project_display = f"`{proj_name}` (`id: {proj_id}`, `identifier: {proj_ident}`, target version: `{target_version}`{version_suffix})"

    doc = state_data.get("document") or latest_sync.get("document") or {}
    doc_path = doc.get("path") or "unknown"
    doc_version = doc.get("version") or "unknown"
    verified_by = (state_data.get("verification") or {}).get("verified_by") or (
        (latest_sync.get("verification") or {}).get("verified_by")
    )
    verified_suffix = f", verified by `{verified_by}`" if verified_by else ""
    doc_display = f"`{doc_path}` (`{doc_version}`{verified_suffix})"

    sync_report_rel = _format_sync_report_link(run_id, latest_sync.get("report_path"))

    total_events = len(tool_events)
    allow_count = pre_counts["allow"]
    force_ask_count = pre_counts["force_ask"]
    deny_count = pre_counts["deny"]
    ok_count = post_counts["ok"]
    error_count = post_counts["error"]

    lines: list[str] = [
        "# Stage 4 Scrum Harness — Latest Run Observability",
        "",
        f"- **Run ID:** `{run_id}`",
        f"- **State:** `{state}`",
        f"- **Actor:** `{actor_display}`",
        f"- **OpenProject User:** {op_user_display}",
        f"- **Target Project:** {project_display}",
        f"- **Document Baseline:** {doc_display}",
        "- **Audit Tool Log:** [`../audit/tool-events.jsonl`](../audit/tool-events.jsonl)",
        "- **Audit Sync Log:** [`../audit/sync-events.jsonl`](../audit/sync-events.jsonl)",
        f"- **Sync Report:** [`{sync_report_rel}`]({sync_report_rel})",
        "",
        "## Hook Decision Summary",
        "",
        "| Total Events | PreToolUse (allow) | PreToolUse (force_ask) | PreToolUse (deny) | PostToolUse (ok) | PostToolUse (error) |",
        "|---:|---:|---:|---:|---:|---:|",
        f"| `{total_events}` | `{allow_count}` | `{force_ask_count}` | `{deny_count}` | `{ok_count}` | `{error_count}` |",
        "",
        "## Recent Guard Highlights (force_ask / deny)",
        "",
    ]

    recent_highlights = guard_highlights[-8:]
    if recent_highlights:
        lines.extend([
            "| Timestamp | Decision | Actor | Tool | Summary / Reason |",
            "|---|---|---|---|---|",
        ])
        for ev in recent_highlights:
            ts = _escape_md_cell(ev.get("timestamp") or "")
            decision = _escape_md_cell(ev.get("decision") or "")
            ev_actor = _escape_md_cell(ev.get("actor") or "unknown")
            tool_name = _escape_md_cell(ev.get("mcp_tool") or ev.get("tool") or "")
            summary = _escape_md_cell(ev.get("action_summary") or ev.get("reason") or "")
            lines.append(f"| `{ts}` | `{decision}` | `{ev_actor}` | `{tool_name}` | {summary} |")
    else:
        lines.append("- None recorded.")

    lines.extend([
        "",
        "## Latest Sync Event Summary",
        "",
    ])

    if latest_sync:
        phase = latest_sync.get("phase") or "unknown"
        preflight_passed = latest_sync.get("preflight_passed")
        counts = latest_sync.get("counts") or {}
        matched = counts.get("matched", 0)
        created = counts.get("created", 0)
        updated = counts.get("updated", 0)
        skipped = counts.get("skipped", 0)
        failed = counts.get("failed", 0)
        verdict = latest_sync.get("verdict") or "UNKNOWN"
        lines.extend([
            f"- **phase:** `{phase}`",
            f"- **preflight_passed:** `{preflight_passed}`",
            (
                "- **counts:** "
                f"`matched={matched}`, `created={created}`, `updated={updated}`, "
                f"`skipped={skipped}`, `failed={failed}`"
            ),
            f"- **VERDICT: {verdict}**",
        ])
    else:
        lines.append("- No sync events recorded yet.")

    lines.extend([
        "",
        "## Latest Mail Activity",
        "",
    ])
    if mail_events:
        mail_status_counts = Counter(str(m.get("status") or "") for m in mail_events)
        latest_mail = mail_events[-1]
        lines.extend([
            f"- **Total Mail Events:** `{len(mail_events)}` (`SENT={mail_status_counts['SENT']}`, `UNSENT_DRAFT={mail_status_counts['UNSENT_DRAFT']}`, `FAILED={mail_status_counts['FAILED']}`, `INBOUND_OK={mail_status_counts['OK']}`)",
            f"- **Latest:** `{_escape_md_cell(latest_mail.get('timestamp'))}` | `{_escape_md_cell(latest_mail.get('direction'))}` | `{_escape_md_cell(latest_mail.get('status'))}` | keyword=`{_escape_md_cell(latest_mail.get('keyword') or 'None')}` | {_escape_md_cell(latest_mail.get('subject') or '')}",
        ])
    else:
        lines.append("- No mail events recorded yet.")

    lines.extend([
        "",
        "## Stage 4.5 Multi-Project Sprint Status",
        "",
    ])
    sprint_projects = sprint_state_data.get("projects") or {}
    if isinstance(sprint_projects, dict) and sprint_projects:
        lines.extend([
            "| Project | Sprint | Run ID | State | Updated |",
            "|---|---|---|---|---|",
        ])
        for ident in sorted(sprint_projects):
            entry = sprint_projects[ident] or {}
            p_name = _escape_md_cell((entry.get("project") or {}).get("name") or ident)
            s_name = _escape_md_cell((entry.get("sprint") or {}).get("name") or "unknown")
            s_run = _escape_md_cell(entry.get("sprint_run_id") or "unknown")
            s_state = _escape_md_cell(entry.get("state") or "unknown")
            s_upd = _escape_md_cell(entry.get("updated_at") or "unknown")
            lines.append(f"| `{p_name}` (`{ident}`) | `{s_name}` | `{s_run}` | `{s_state}` | `{s_upd}` |")
    elif sprint_state_data:
        p_name = _escape_md_cell((sprint_state_data.get("project") or {}).get("name") or "unknown")
        s_name = _escape_md_cell((sprint_state_data.get("sprint") or {}).get("name") or "unknown")
        s_run = _escape_md_cell(sprint_state_data.get("sprint_run_id") or "unknown")
        s_state = _escape_md_cell(sprint_state_data.get("state") or "unknown")
        lines.append(f"- `{p_name}` | `{s_name}` | `{s_run}` | `{s_state}`")
    else:
        lines.append("- No Stage 4.5 Sprint state recorded yet.")

    lines.append("")

    out_path = harness_root / "observability" / "latest-run.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate scrum-harness/observability/latest-run.md")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Workspace root directory (defaults to repo root).",
    )
    args = parser.parse_args()
    out_path = generate_latest_run(args.workspace)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
