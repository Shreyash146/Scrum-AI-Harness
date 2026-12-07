"""Outbound Microsoft Teams Workflows webhook adapter for Stage 4 Scrum Harness."""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPLY_KEYWORDS: tuple[str, ...] = (
    "Verified \u2013 No Changes Required",
    "Changes Required",
    "Clarification Required",
)

MODE_TITLES: dict[str, str] = {
    "verification": "Stage 4 Product Backlog Verification Request",
    "sync": "Stage 4 OpenProject Synchronization Summary",
    "blocker": "Stage 4 Clarification & Blocker Escalation",
}


def _resolve_workspace_root(summary_path: Path) -> Path:
    """Resolve workspace root from summary_path ancestors, CWD, or script location."""
    for parent in summary_path.resolve().parents:
        if parent.name == "scrum-harness":
            return parent.parent
    cwd = Path.cwd()
    if (cwd / "scrum-harness").is_dir():
        return cwd
    return Path(__file__).resolve().parents[4]


def _load_webhook_url(workspace_root: Path) -> str:
    """Read TEAMS_WEBHOOK_URL from environment or local scrum-harness/.env."""
    env_val = os.environ.get("TEAMS_WEBHOOK_URL", "").strip()
    if env_val:
        return env_val

    dotenv_path = workspace_root / "scrum-harness" / ".env"
    if not dotenv_path.is_file():
        return ""

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "TEAMS_WEBHOOK_URL":
            cleaned = value.strip().strip('"').strip("'").strip()
            return cleaned
    return ""


def _redact_secret(message: str, webhook_url: str) -> str:
    """Remove webhook URL, host, path, query, and tokens from error strings."""
    if not message:
        return "Teams webhook request failed."

    sanitized = message
    if webhook_url:
        parsed = urllib.parse.urlsplit(webhook_url)
        candidates: list[str] = [webhook_url]
        if parsed.scheme and parsed.netloc:
            candidates.append(f"{parsed.scheme}://{parsed.netloc}{parsed.path}")
            candidates.append(parsed.netloc)
        if parsed.query:
            candidates.append(parsed.query)
            for values in urllib.parse.parse_qs(parsed.query).values():
                candidates.extend(v for v in values if v and len(v) >= 6)
        if parsed.path and parsed.path != "/":
            candidates.append(parsed.path)
            segments = [seg for seg in parsed.path.split("/") if seg]
            if segments:
                candidates.append(segments[-1])
                candidates.extend(seg for seg in segments if len(seg) >= 6)

        for secret in sorted(set(candidates), key=len, reverse=True):
            if secret:
                sanitized = sanitized.replace(secret, "[REDACTED]")

    sanitized = re.sub(r"https?://\S+", "[REDACTED_URL]", sanitized)
    return sanitized


def _format_epics(epics: list[Any]) -> str:
    """Render compact one-line summary of Epics."""
    if not epics:
        return "None"
    parts: list[str] = []
    for item in epics:
        if isinstance(item, dict):
            ref = item.get("doc_ref") or item.get("id") or "EP"
            subj = item.get("subject") or item.get("title") or ""
            parts.append(f"{ref}: {subj}".strip(": "))
        else:
            parts.append(str(item))
    return "; ".join(parts)


def _format_features(features: list[Any]) -> list[str]:
    """Render compact per-Feature summary lines without Section E prose."""
    if not features:
        return ["- None"]
    lines: list[str] = []
    for item in features:
        if isinstance(item, dict):
            ref = item.get("doc_ref") or item.get("id") or "FT"
            subj = item.get("subject") or item.get("title") or "Untitled Feature"
            lead = item.get("team_lead") or "Unassigned"
            stories = item.get("story_count")
            story_suffix = f", {stories} stories" if stories is not None else ""
            lines.append(f"- {ref}: {subj} (Lead: {lead}{story_suffix})")
        else:
            lines.append(f"- {item}")
    return lines


def _require_list(summary: dict[str, Any], field: str) -> list[Any]:
    """Return summary[field] as a list when present, or [] if None."""
    value = summary.get(field)
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"Invalid {field} in summary: expected a list.")
    return value


def build_card_payload(mode: str, summary: dict[str, Any]) -> dict[str, Any]:
    """Build a compact Microsoft Teams Adaptive Card payload from a backlog summary."""
    if mode not in MODE_TITLES:
        raise ValueError(f"Unsupported Teams notification mode: {mode!r}")

    run_id = str(summary.get("run_id") or "unknown-run")
    project = str(summary.get("project") or "unknown-project")
    doc_version = str(summary.get("doc_version") or "V1.0")
    draft_path = str(summary.get("draft_path") or "N/A")
    epics = _require_list(summary, "epics")
    features = _require_list(summary, "features")
    raw_story_count = summary.get("story_count")
    if isinstance(raw_story_count, bool):
        raise ValueError(f"Invalid story_count in summary: {raw_story_count!r}")
    try:
        story_count = int(raw_story_count) if raw_story_count is not None else 0
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid story_count in summary: {raw_story_count!r}") from exc
    clarifications = [str(item) for item in _require_list(summary, "pending_clarifications")]
    reviewers = [str(item) for item in _require_list(summary, "authorized_reviewers")]
    raw_outstanding = summary.get("outstanding_items")
    outstanding_list = _require_list(summary, "outstanding_items")
    outstanding_items = (
        [str(item) for item in outstanding_list]
        if raw_outstanding is not None
        else clarifications
    )
    sync_counts = summary.get("sync_counts") or summary.get("counts")

    feature_lines = _format_features(features)
    section_items = outstanding_items if mode == "sync" else clarifications
    section_heading = (
        f"Outstanding Items / Errors ({len(section_items)})"
        if mode == "sync"
        else f"Pending Clarification / Blockers ({len(section_items)})"
    )
    section_lines = (
        [f"- {item}" for item in section_items] if section_items else ["- None"]
    )

    facts: list[dict[str, str]] = [
        {"title": "Mode", "value": mode},
        {"title": "Run ID", "value": run_id},
        {"title": "Project", "value": project},
        {"title": "Document Version", "value": doc_version},
        {"title": "Draft Path", "value": draft_path},
        {"title": "Epics", "value": _format_epics(epics)},
        {"title": "Total Stories", "value": str(story_count)},
        {"title": "Pending Clarifications", "value": str(len(clarifications))},
        {
            "title": "Authorized Reviewers",
            "value": ", ".join(reviewers) if reviewers else "See policies.md",
        },
    ]

    if isinstance(sync_counts, dict) and sync_counts:
        sync_summary = ", ".join(f"{k}={v}" for k, v in sync_counts.items())
        facts.append({"title": "Sync Counts", "value": sync_summary})

    if mode == "sync":
        for key, label in (
            ("sync_status", "Sync Status"),
            ("openproject_url", "OpenProject URL"),
            ("sync_report_path", "Sync Report"),
            ("verification_ref", "Verification Ref"),
        ):
            val = summary.get(key)
            if val is not None and str(val).strip():
                facts.append({"title": label, "value": str(val)})

    body: list[dict[str, Any]] = [
        {
            "type": "TextBlock",
            "size": "Medium",
            "weight": "Bolder",
            "text": f"{MODE_TITLES[mode]} ({doc_version})",
            "wrap": True,
        },
        {"type": "FactSet", "facts": facts},
        {
            "type": "TextBlock",
            "weight": "Bolder",
            "text": "Features & Stories Summary",
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "\n".join(feature_lines),
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "weight": "Bolder",
            "text": section_heading,
            "wrap": True,
        },
        {
            "type": "TextBlock",
            "text": "\n".join(section_lines),
            "wrap": True,
        },
    ]

    if mode != "sync":
        body.extend(
            [
                {
                    "type": "TextBlock",
                    "weight": "Bolder",
                    "text": "Reply Keywords (Authorized Reviewers Only)",
                    "wrap": True,
                },
                {
                    "type": "TextBlock",
                    "text": " | ".join(f"`{kw}`" for kw in REPLY_KEYWORDS),
                    "wrap": True,
                },
            ]
        )

    return {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "contentUrl": None,
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.4",
                    "body": body,
                },
            }
        ],
    }


def _write_artifact(
    artifact_path: Path,
    *,
    status: str,
    mode: str,
    run_id: str,
    doc_version: str,
    card: dict[str, Any],
    error: str | None,
) -> None:
    """Persist rendered Teams card and delivery status under runs/<run_id>/."""
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "status": status,
        "sent": status == "SENT",
        "mode": mode,
        "run_id": run_id,
        "doc_version": doc_version,
        "error": error,
        "card": card,
    }
    artifact_path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _validate_path_segment(value: str, field: str) -> str:
    """Validate that a run_id or doc_version segment cannot traverse directories."""
    if (
        not value
        or value in (".", "..")
        or ".." in value
        or "/" in value
        or "\\" in value
        or "\x00" in value
    ):
        raise ValueError(f"Invalid {field} path segment: {value!r}")
    return value


def send_teams_notification(
    mode: str,
    summary_path: Path,
    dry_run: bool,
    workspace_root: Path,
    *,
    run_id: str | None = None,
    project: str | None = None,
    version: str | None = None,
) -> dict[str, Any]:
    """Render Teams card, always save artifact, and post unless dry_run or URL missing."""
    summary = json.loads(Path(summary_path).read_text(encoding="utf-8"))
    if not isinstance(summary, dict):
        raise ValueError("Summary JSON must be an object.")
    if run_id:
        summary["run_id"] = run_id
    if project:
        summary["project"] = project
    if version:
        summary["doc_version"] = version

    resolved_run_id = _validate_path_segment(
        str(summary.get("run_id") or "unknown-run"), "run_id"
    )
    resolved_version = _validate_path_segment(
        str(summary.get("doc_version") or "V1.0"), "doc_version"
    )
    card = build_card_payload(mode, summary)

    runs_root = (Path(workspace_root) / "scrum-harness" / "runs").resolve()
    artifact_path = (
        Path(workspace_root)
        / "scrum-harness"
        / "runs"
        / resolved_run_id
        / f"teams-{mode}-{resolved_version}.json"
    )
    if not artifact_path.resolve().is_relative_to(runs_root):
        raise ValueError(f"Artifact path escapes runs directory: {artifact_path}")

    webhook_url = _load_webhook_url(Path(workspace_root))
    status = "UNSENT_DRAFT"
    error: str | None = None

    if not dry_run and webhook_url:
        if urllib.parse.urlsplit(webhook_url).scheme.lower() != "https":
            status = "FAILED"
            error = _redact_secret(
                "Invalid TEAMS_WEBHOOK_URL: https scheme is required.", webhook_url
            )
        else:
            req = urllib.request.Request(
                webhook_url,
                data=json.dumps(card, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as response:
                    http_status = getattr(response, "status", 200)
                    if not (200 <= int(http_status) < 300):
                        raise urllib.error.HTTPError(
                            webhook_url,
                            int(http_status),
                            f"Unexpected HTTP status {http_status}",
                            hdrs=None,
                            fp=None,
                        )
                status = "SENT"
            except (http.client.HTTPException, OSError, ValueError) as exc:
                status = "FAILED"
                error = _redact_secret(str(exc), webhook_url)

    _write_artifact(
        artifact_path,
        status=status,
        mode=mode,
        run_id=resolved_run_id,
        doc_version=resolved_version,
        card=card,
        error=error,
    )
    return {
        "status": status,
        "artifact_path": str(artifact_path),
        "error": error,
    }


def _build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser matching the Teams adapter contract."""
    parser = argparse.ArgumentParser(
        description="Stage 4 Microsoft Teams Workflows webhook notification adapter."
    )
    parser.add_argument(
        "--mode",
        required=True,
        choices=["verification", "sync", "blocker"],
        help="Notification card mode.",
    )
    parser.add_argument("--run-id", required=True, help="Stage 4 run identifier.")
    parser.add_argument("--project", required=True, help="Target OpenProject project name.")
    parser.add_argument("--version", required=True, help="Backlog document version (e.g. V1.0).")
    parser.add_argument(
        "--summary-file",
        required=True,
        help="Path to compact backlog summary JSON file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Write rendered Teams card JSON without posting to TEAMS_WEBHOOK_URL.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for outbound Microsoft Teams notifications."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    summary_path = Path(args.summary_file)
    try:
        workspace_root = _resolve_workspace_root(summary_path)
        result = send_teams_notification(
            mode=args.mode,
            summary_path=summary_path,
            dry_run=args.dry_run,
            workspace_root=workspace_root,
            run_id=args.run_id,
            project=args.project,
            version=args.version,
        )
    except (OSError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "status": "FAILED",
                    "artifact_path": None,
                    "error": _redact_secret(str(exc), ""),
                },
                indent=2,
            )
        )
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("SENT", "UNSENT_DRAFT") else 1


if __name__ == "__main__":
    sys.exit(main())
