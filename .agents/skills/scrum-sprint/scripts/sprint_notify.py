"""Stage 4.5 Sprint Planning & Management Zoho Mail adapter (reuses zoho_notify SMTP/audit helpers)."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

SPRINT_MODES: tuple[str, ...] = ("sprint-plan", "sprint-kickoff", "sprint-daily", "sprint-closure")


def _load_zoho_module():
    zoho_path = Path(__file__).resolve().parents[2] / "scrum-backlog" / "scripts" / "zoho_notify.py"
    spec = importlib.util.spec_from_file_location("zoho_notify", zoho_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _extract_sent_anchor(run_dir: Path) -> tuple[str, str]:
    for pattern in ("email-sprint-plan-*.json", "email-sprint-kickoff-*.json", "email-sprint-daily-*.json"):
        for art in sorted(run_dir.glob(pattern)):
            try:
                data = json.loads(art.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if data.get("status") != "SENT":
                continue
            mid = str(data.get("in_reply_to") or data.get("message_id") or "").strip()
            subj = str(data.get("subject") or "").strip()
            if mid:
                return mid, subj
    return "", ""


def _find_sprint_anchor(
    artifact_dir: Path,
    runs_root: Path | None = None,
    project: str = "",
    sprint_name: str = "",
) -> tuple[str, str]:
    mid, subj = _extract_sent_anchor(artifact_dir)
    if mid:
        return mid, subj
    if runs_root and runs_root.is_dir() and project and sprint_name:
        target_proj = project.strip().casefold()
        target_sprint = sprint_name.strip().casefold()
        for sibling in sorted(runs_root.iterdir()):
            if not sibling.is_dir() or sibling == artifact_dir:
                continue
            sum_path = sibling / "sprint-summary.json"
            if not sum_path.is_file():
                continue
            try:
                sdata = json.loads(sum_path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if (
                str(sdata.get("project") or "").strip().casefold() == target_proj
                and str(sdata.get("sprint") or "").strip().casefold() == target_sprint
            ):
                mid, subj = _extract_sent_anchor(sibling)
                if mid:
                    return mid, subj
    return "", ""


def _format_sprint_email(
    mode: str,
    run_id: str,
    project: str,
    sprint_name: str,
    version: str,
    summary: dict[str, Any],
) -> tuple[str, str]:
    goal = summary.get("sprint_goal") or "[To be confirmed by team]"
    plan_path = summary.get("plan_path") or "N/A"
    openproject_url = summary.get("openproject_url") or "N/A"

    if mode == "sprint-plan":
        subject = f"Action Required: Sprint Planning Proposal \u2013 {project} | {sprint_name} ({version})"
        candidates = summary.get("candidate_items") or []
        lines = [
            "Dear Team,",
            "",
            f"Prepared the Stage 4.5 Sprint Planning Proposal for {project} ({sprint_name}, {version}).",
            f"Run ID: {run_id}",
            f"Proposed Plan: {plan_path}",
            f"Candidate Items ({len(candidates)}):",
        ]
        for item in candidates:
            lines.append(f"  - {item}")
        lines.extend([
            "",
            "Action Required (Scrum Master / Team Lead):",
            "  1. Approved \u2013 Sprint Plan",
            "  2. Changes Required",
            "",
            "Note: The Scrum Agent does not decide Sprint commitments; OpenProject assignment runs only after authorized approval.",
            "",
            "Regards,",
            "Scrum Agent",
            f"Agentic SDLC \u2013 {project}",
        ])
        return subject, "\n".join(lines) + "\n"

    if mode == "sprint-kickoff":
        subject = f"Re: Action Required: Sprint Planning Proposal \u2013 {project} | {sprint_name} ({version})"
        lines = [
            "Dear Team,",
            "",
            f"{sprint_name} is now active in OpenProject for {project}.",
            f"Sprint Goal: {goal}",
            f"Committed Features: {summary.get('committed_features', 0)} | Committed Stories: {summary.get('committed_stories', 0)}",
            f"OpenProject Sprint: {openproject_url}",
            "",
            "Regards,",
            "Scrum Agent",
            f"Agentic SDLC \u2013 {project}",
        ]
        return subject, "\n".join(lines) + "\n"

    if mode == "sprint-daily":
        subject = f"Re: Action Required: Sprint Planning Proposal \u2013 {project} | {sprint_name} ({version})"
        counts = summary.get("status_counts") or {}
        blockers = summary.get("blockers") or []
        metrics = summary.get("metrics") or {}
        changes = summary.get("daily_changes_summary") or []
        lines = [
            "Dear Team,",
            "",
            f"Daily Sprint Progress Summary \u2014 {project} | {sprint_name}",
            f"Date: {summary.get('date', 'Today')}",
        ]
        if openproject_url != "N/A":
            lines.append(f"OpenProject Sprint: {openproject_url}")
        lines.append("Status Breakdown:")
        if counts:
            for status_name, count in counts.items():
                lines.append(f"  - {status_name}: {count}")
        else:
            lines.append("  - None")
        if metrics:
            lines.append(
                "Sprint Metrics: "
                + ", ".join(f"{k}: {v}" for k, v in metrics.items())
            )
        if changes:
            lines.append(f"Changes on {summary.get('date', 'Report Date')} ({len(changes)}):")
            for ch in changes:
                lines.append(f"  - {ch}")
        lines.append(f"Open Blockers / Carryover Risks ({len(blockers)}):")
        for blk in blockers:
            lines.append(f"  - {blk}")
        lines.extend(["", "Regards,", "Scrum Agent", f"Agentic SDLC \u2013 {project}"])
        return subject, "\n".join(lines) + "\n"

    subject = f"Re: Action Required: Sprint Planning Proposal \u2013 {project} | {sprint_name} ({version})"
    carryover = summary.get("incomplete_items") or []
    lines = [
        "Dear Team,",
        "",
        f"Draft Sprint Closure Report ready for SM/Team review \u2014 {project} | {sprint_name}",
        f"Completed Stories: {summary.get('completed_count', 0)} | Incomplete (Carryover): {len(carryover)}",
        f"Closure Report: {summary.get('closure_report_path', 'N/A')}",
        "Note: Incomplete items were NOT marked Closed and remain for team re-planning.",
        "",
        "Regards,",
        "Scrum Agent",
        f"Agentic SDLC \u2013 {project}",
    ]
    return subject, "\n".join(lines) + "\n"


def send_sprint_notification(
    *,
    mode: str,
    summary_path: Path,
    dry_run: bool,
    workspace_root: Path,
    run_id: str,
    project: str,
    sprint_name: str,
    version: str = "V1.0",
) -> dict[str, Any]:
    if mode not in SPRINT_MODES:
        raise ValueError(f"Unsupported sprint mode: {mode}")
    zoho = _load_zoho_module()
    safe_run_id = zoho._validate_path_segment(run_id, "run_id")
    safe_version = zoho._validate_path_segment(version, "version")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    subject, body = _format_sprint_email(mode, safe_run_id, project, sprint_name, safe_version, summary)
    notify_to = [addr.strip() for addr in zoho._get_setting(workspace_root, "ZOHO_NOTIFY_TO").split(",") if addr.strip()]

    runs_root = workspace_root / "scrum-harness" / "runs"
    artifact_dir = runs_root / safe_run_id
    artifact_dir.mkdir(parents=True, exist_ok=True)
    if mode == "sprint-daily" and summary.get("date"):
        safe_date = zoho._validate_path_segment(str(summary["date"]), "date")
        artifact_path = artifact_dir / f"email-sprint-daily-{safe_date}.json"
    else:
        artifact_path = artifact_dir / f"email-{mode}-{safe_version}.json"

    in_reply_to, anchor_subject = _find_sprint_anchor(
        artifact_dir, runs_root=runs_root, project=project, sprint_name=sprint_name
    )
    if in_reply_to:
        subject = anchor_subject if anchor_subject.lower().startswith("re:") else f"Re: {anchor_subject}"

    attachment_path: Path | None = None
    attach_field = summary.get("closure_report_path") if mode == "sprint-closure" else (
        summary.get("daily_report_path") if mode == "sprint-daily" else summary.get("plan_path")
    )
    if attach_field:
        candidate = (workspace_root / str(attach_field)).resolve()
        if candidate.is_file():
            if candidate.suffix.casefold() == ".md":
                qms_path = Path(__file__).resolve().parents[2] / "scrum-backlog" / "scripts" / "qms_docx.py"
                qms_spec = importlib.util.spec_from_file_location("qms_docx", qms_path)
                assert qms_spec and qms_spec.loader
                qms_mod = importlib.util.module_from_spec(qms_spec)
                qms_spec.loader.exec_module(qms_mod)
                attachment_path = qms_mod.convert_markdown_to_qms_docx(
                    md_path=candidate,
                    doc_type=mode,
                    project=project,
                    version=safe_version,
                    status=mode,
                    workspace_root=workspace_root,
                )
            else:
                attachment_path = candidate

    return zoho._deliver_smtp_message(
        workspace_root=workspace_root,
        run_id=safe_run_id,
        mode=mode,
        version=safe_version,
        recipients=notify_to,
        subject=subject,
        body=body,
        dry_run=dry_run,
        artifact_path=artifact_path,
        in_reply_to=in_reply_to,
        attachment_path=attachment_path,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stage 4.5 Sprint Zoho Mail adapter.")
    parser.add_argument("--mode", required=True, choices=list(SPRINT_MODES))
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--sprint", required=True)
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--summary-file", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    summary_path = Path(args.summary_file)
    zoho = _load_zoho_module()
    ws = zoho._resolve_workspace_root(summary_path)
    res = send_sprint_notification(
        mode=args.mode,
        summary_path=summary_path,
        dry_run=args.dry_run,
        workspace_root=ws,
        run_id=args.run_id,
        project=args.project,
        sprint_name=args.sprint,
        version=args.version,
    )
    print(json.dumps(res, indent=2))
    return 0 if res["status"] in ("SENT", "UNSENT_DRAFT") else 1


if __name__ == "__main__":
    raise SystemExit(main())
