"""Outbound (SMTP) and inbound reply-reader (IMAP) Zoho Mail adapter for Stage 4 Scrum Harness."""

from __future__ import annotations

import argparse
import email
import email.header
import email.message
import email.utils
import imaplib
import json
import os
import re
import smtplib
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPLY_KEYWORDS: tuple[str, ...] = (
    "Verified \u2013 No Changes Required",
    "Verified - No Changes Required",
    "Changes Required",
    "Clarification Required",
)

MODE_TITLES: dict[str, str] = {
    "verification": "Stage 4 Product Backlog Verification Request",
    "sync": "Stage 4 OpenProject Synchronization Summary",
    "blocker": "Stage 4 Clarification & Blocker Escalation",
}


def _resolve_workspace_root(anchor: Path) -> Path:
    for parent in anchor.resolve().parents:
        if parent.name == "scrum-harness":
            return parent.parent
    cwd = Path.cwd()
    if (cwd / "scrum-harness").is_dir():
        return cwd
    return Path(__file__).resolve().parents[4]


def _load_dotenv(workspace_root: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    dotenv_path = workspace_root / "scrum-harness" / ".env"
    if not dotenv_path.is_file():
        return values
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'").strip()
    return values


def _get_setting(workspace_root: Path, key: str, default: str = "") -> str:
    env_val = os.environ.get(key, "").strip()
    if env_val:
        return env_val
    return _load_dotenv(workspace_root).get(key, default).strip()


def _redact_secret(message: str, secret: str) -> str:
    text = message or "Zoho Mail operation failed."
    if secret:
        text = text.replace(secret, "[REDACTED]")
    return text


def _append_mail_event(workspace_root: Path, record: dict[str, Any]) -> None:
    log_path = workspace_root / "scrum-harness" / "audit" / "mail-events.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _validate_path_segment(value: str, label: str) -> str:
    cleaned = str(value).strip()
    if not cleaned or cleaned in {".", ".."} or "/" in cleaned or "\\" in cleaned:
        raise ValueError(f"Invalid {label}: {value!r}")
    return cleaned


def _format_body(mode: str, run_id: str, project: str, version: str, summary: dict[str, Any]) -> tuple[str, str]:
    epics = summary.get("epics") or []
    features = summary.get("features") or []
    pending = summary.get("pending_clarifications") or []
    story_count = summary.get("story_count", sum(ft.get("story_count", 0) for ft in features if isinstance(ft, dict)))
    draft_path = summary.get("draft_path", "N/A")
    reference = summary.get("source_reference") or summary.get("reference") or "Approved BRD / SRS Baseline"
    due_date = summary.get("due_date") or "[Due date not specified]"

    if mode == "verification":
        subject = f"Action Required: Product Backlog Verification \u2013 {project} | {version}"
        lines = [
            "Dear Team,",
            "",
            "As part of Stage 4 \u2013 Specification & Product Backlog Creation of our Agentic SDLC process, the consolidated Product Backlog Document has been prepared based on the approved requirements and design references.",
            "",
            f"Run ID: {run_id}",
            f"Project: {project}",
            f"Document: Product Backlog \u2013 {version}",
            f"Reference: {reference}",
            f"Document Link: {draft_path}",
            "",
            "The document contains:",
            f"- Epics: All identified major functional areas ({len(epics)} Epics).",
            f"- Features: Detailed descriptions covering functional scope, workflows, business rules, field validations, role permissions, acceptance criteria, 10 common technical standards and Definition of Done ({len(features)} Features).",
            f"- Execution Stories: Five standardized AI-assisted execution stories under each Feature (AI-01, DEV-01, DEV-02, REV-01 and QA-01) ({story_count} Stories).",
            "",
            "Verification Required",
            "",
            "Business Analyst (BA)",
            "- Verify that all approved requirements are correctly covered.",
            "- Validate Feature descriptions, business rules, workflows, validations and acceptance criteria.",
            "- Identify missing, incorrect or duplicate functionality.",
            "",
            "Scrum Master (SM)",
            "- Verify Epic \u2192 Feature \u2192 Execution Story hierarchy.",
            "- Validate Feature and story naming conventions.",
            "- Check completeness, duplicate work packages and backlog structure.",
            "- Confirm readiness for OpenProject creation.",
            "",
            "Action Required",
            "",
            "Please review the attached/linked document and respond with one of the following:",
            "",
            "1. Verified \u2013 No Changes Required",
            "The document has been reviewed and is acceptable.",
            "",
            "2. Changes Required",
            "Please provide the corrections or missing details, mentioning the Epic/Feature reference wherever applicable.",
            "",
            "3. Clarification Required",
            "Please specify the open questions that need resolution before verification.",
            "",
            f"Verification Due Date: {due_date}",
            "",
            "Once the required verification and approvals are completed, the verified backlog will be created in OpenProject.",
            "",
            "Regards,",
            "Scrum Agent",
            f"Agentic SDLC \u2013 {project}",
            "",
            "This is an AI-generated verification request. Final verification and approval remain the responsibility of the designated human reviewers.",
        ]
        if pending:
            lines.extend(["", f"Pending Clarifications ({len(pending)}):"])
            for item in pending:
                lines.append(f"- {item}")
        return subject, "\n".join(lines) + "\n"

    if mode == "sync":
        subject = f"Re: Action Required: Product Backlog Verification \u2013 {project} | {version}"
        counts = summary.get("sync_counts") or {}
        ep_sk = int(counts.get("Epics Skipped", 0)) + int(counts.get("Epics Failed", 0))
        ft_sk = int(counts.get("Features Skipped", 0)) + int(counts.get("Features Failed", 0))
        st_sk = int(counts.get("Stories Skipped", 0)) + int(counts.get("Stories Failed", 0))
        outstanding = summary.get("outstanding_items") or "None"
        if isinstance(outstanding, list):
            outstanding = ", ".join(str(x) for x in outstanding) if outstanding else "None"
        lines = [
            "Dear Team,",
            "",
            f"Product Backlog synchronization has {summary.get('sync_status', 'Completed')}.",
            "",
            f"Project: {project}",
            f"Verified document: {version}",
            f"OpenProject Product Backlog: {summary.get('openproject_url', 'N/A')}",
            "",
            f"Epics \u2014 Created: {counts.get('Epics Created', 0)} | Reused: {counts.get('Epics Reused', 0)} | Updated: {counts.get('Epics Updated', 0)} | Skipped/Failed: {ep_sk}",
            f"Features \u2014 Created: {counts.get('Features Created', 0)} | Reused: {counts.get('Features Reused', 0)} | Updated: {counts.get('Features Updated', 0)} | Skipped/Failed: {ft_sk}",
            f"Execution Stories \u2014 Created: {counts.get('Stories Created', 0)} | Reused: {counts.get('Stories Reused', 0)} | Updated: {counts.get('Stories Updated', 0)} | Skipped/Failed: {st_sk}",
            "",
            f"Outstanding items / errors: {outstanding}",
            f"Verification reference: {summary.get('verification_ref', 'N/A')}",
            f"Synchronization evidence: {summary.get('sync_report_path', 'N/A')}",
            "",
            "Regards,",
            "Scrum Agent",
            f"Agentic SDLC \u2013 {project}",
        ]
        return subject, "\n".join(lines) + "\n"

    subject = f"[Stage 4][{run_id}] {MODE_TITLES[mode]} ({project} {version})"
    lines = [
        MODE_TITLES[mode],
        f"Run ID: {run_id}",
        f"Project: {project}",
        f"Document Version: {version}",
        f"Draft Path: {draft_path}",
        "",
        f"Outstanding Blockers / Clarifications ({len(pending)}):",
    ]
    for item in pending:
        lines.append(f"  - {item}")
    return subject, "\n".join(lines) + "\n"


def _deliver_smtp_message(
    *,
    workspace_root: Path,
    run_id: str,
    mode: str,
    version: str,
    recipients: list[str],
    subject: str,
    body: str,
    dry_run: bool,
    artifact_path: Path,
    in_reply_to: str = "",
    attachment_path: Path | None = None,
) -> dict[str, Any]:
    smtp_host = _get_setting(workspace_root, "ZOHO_SMTP_HOST", "smtp.zoho.in")
    smtp_port = int(_get_setting(workspace_root, "ZOHO_SMTP_PORT", "465") or "465")
    smtp_user = _get_setting(workspace_root, "ZOHO_SMTP_USER")
    smtp_pass = _get_setting(workspace_root, "ZOHO_SMTP_PASS")
    domain = smtp_user.split("@", 1)[1] if "@" in smtp_user else "scrum-harness.local"
    message_id = email.utils.make_msgid(domain=domain)

    status = "UNSENT_DRAFT"
    error: str | None = None

    if not dry_run and smtp_user and smtp_pass and recipients:
        msg = email.message.EmailMessage()
        msg["From"] = smtp_user
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = subject
        msg["Message-ID"] = message_id
        if in_reply_to:
            msg["In-Reply-To"] = in_reply_to
            msg["References"] = in_reply_to
        msg.set_content(body)
        if attachment_path and attachment_path.is_file():
            if attachment_path.suffix.casefold() == ".docx":
                maintype, subtype = "application", "vnd.openxmlformats-officedocument.wordprocessingml.document"
            else:
                maintype, subtype = "text", "markdown"
            msg.add_attachment(
                attachment_path.read_bytes(),
                maintype=maintype,
                subtype=subtype,
                filename=attachment_path.name,
            )
        try:
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=20) as client:
                    client.login(smtp_user, smtp_pass)
                    client.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as client:
                    client.starttls()
                    client.login(smtp_user, smtp_pass)
                    client.send_message(msg)
            status = "SENT"
        except (OSError, smtplib.SMTPException, ValueError) as exc:
            status = "FAILED"
            error = _redact_secret(str(exc), smtp_pass)

    artifact_payload: dict[str, Any] = {
        "status": status,
        "mode": mode,
        "run_id": run_id,
        "doc_version": version,
        "message_id": message_id,
        "to": recipients,
        "subject": subject,
        "body": body,
        "error": error,
    }
    if in_reply_to:
        artifact_payload["in_reply_to"] = in_reply_to

    artifact_path.write_text(json.dumps(artifact_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _append_mail_event(
        workspace_root,
        {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "run_id": run_id,
            "direction": "outbound",
            "mode": mode,
            "doc_version": version,
            "message_id": message_id,
            "status": status,
            "recipients": recipients,
            "subject": subject,
            "artifact_path": str(artifact_path),
            "error": error,
        },
    )
    return {"status": status, "artifact_path": str(artifact_path), "message_id": message_id, "error": error}


def _find_thread_anchor(artifact_dir: Path, exclude_name: str = "") -> tuple[str, str]:
    """Return (message_id, subject) of the earliest verification email in this run, if any."""
    for art in sorted(artifact_dir.glob("email-verification-*.json")):
        if art.name == exclude_name:
            continue
        try:
            data = json.loads(art.read_text(encoding="utf-8"))
        except ValueError:
            continue
        mid = str(data.get("in_reply_to") or data.get("message_id") or "").strip()
        subj = str(data.get("subject") or "").strip()
        if mid:
            return mid, subj
    return "", ""


def _load_authorized_emails(workspace_root: Path) -> dict[str, dict[str, Any]]:
    policies_path = workspace_root / "scrum-harness" / "knowledge" / "policies.md"
    if not policies_path.is_file():
        return {}
    text = policies_path.read_text(encoding="utf-8")
    mapping: dict[str, dict[str, Any]] = {}
    for block in re.findall(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL):
        try:
            parsed = json.loads(block)
        except ValueError:
            continue
        reviewers = parsed.get("authorized_reviewers")
        if not isinstance(reviewers, list):
            continue
        for rev in reviewers:
            if not isinstance(rev, dict):
                continue
            raw_emails: list[str] = []
            if isinstance(rev.get("email"), str) and rev["email"].strip():
                raw_emails.append(rev["email"].strip())
            if isinstance(rev.get("emails"), list):
                raw_emails.extend(str(e).strip() for e in rev["emails"] if str(e).strip())
            for addr in raw_emails:
                mapping[addr.casefold()] = rev
    return mapping


def send_zoho_notification(
    *,
    mode: str,
    summary_path: Path,
    dry_run: bool,
    workspace_root: Path,
    run_id: str,
    project: str,
    version: str,
) -> dict[str, Any]:
    if mode not in MODE_TITLES:
        raise ValueError(f"Unsupported mode: {mode}")
    safe_run_id = _validate_path_segment(run_id, "run_id")
    safe_version = _validate_path_segment(version, "version")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    subject, body = _format_body(mode, safe_run_id, project, safe_version, summary)
    notify_to = [addr.strip() for addr in _get_setting(workspace_root, "ZOHO_NOTIFY_TO").split(",") if addr.strip()]

    artifact_dir = workspace_root / "scrum-harness" / "runs" / safe_run_id
    artifact_dir.mkdir(parents=True, exist_ok=True)
    artifact_path = artifact_dir / f"email-{mode}-{safe_version}.json"

    in_reply_to, anchor_subject = _find_thread_anchor(artifact_dir)
    if in_reply_to and mode in ("sync", "blocker", "verification"):
        base_subj = anchor_subject or f"Action Required: Product Backlog Verification \u2013 {project} | {safe_version}"
        subject = base_subj if base_subj.lower().startswith("re:") else f"Re: {base_subj}"

    attachment_path: Path | None = None
    if mode == "verification" and summary.get("draft_path"):
        candidate = (workspace_root / str(summary["draft_path"])).resolve()
        if candidate.is_file():
            if candidate.suffix.casefold() == ".md":
                import importlib.util
                qms_spec = importlib.util.spec_from_file_location("qms_docx", Path(__file__).resolve().with_name("qms_docx.py"))
                assert qms_spec and qms_spec.loader
                qms_mod = importlib.util.module_from_spec(qms_spec)
                qms_spec.loader.exec_module(qms_mod)
                attachment_path = qms_mod.convert_markdown_to_qms_docx(
                    md_path=candidate,
                    doc_type="backlog",
                    project=project,
                    version=safe_version,
                    status="Sent for Verification",
                    workspace_root=workspace_root,
                )
            else:
                attachment_path = candidate

    return _deliver_smtp_message(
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


def _parse_latest_reply(reply_md_path: Path) -> dict[str, str]:
    if not reply_md_path.is_file():
        return {}
    latest: dict[str, str] = {}
    for line in reply_md_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Reply "):
            latest = {}
        elif line.startswith("- **Sender:** "):
            latest["sender"] = line.split(":** ", 1)[1].strip()
        elif line.startswith("- **Subject:** "):
            latest["subject"] = line.split(":** ", 1)[1].strip()
        elif line.startswith("- **Message-ID:** "):
            mid = line.split(":** ", 1)[1].strip()
            latest["message_id"] = "" if mid == "None" else mid
    return latest


def send_zoho_reply(
    *,
    workspace_root: Path,
    run_id: str,
    reply_text: str,
    version: str = "V1.0",
    to: str = "",
    subject: str = "",
    in_reply_to: str = "",
    dry_run: bool = False,
) -> dict[str, Any]:
    safe_run_id = _validate_path_segment(run_id, "run_id")
    safe_version = _validate_path_segment(version, "version")
    cleaned_body = reply_text.strip()
    if not cleaned_body:
        raise ValueError("Reply text must not be empty.")

    run_dir = workspace_root / "scrum-harness" / "runs" / safe_run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    latest = _parse_latest_reply(run_dir / "email-reply.md")

    if to.strip():
        recipients = [addr.strip() for addr in to.split(",") if addr.strip()]
    elif latest.get("sender"):
        recipients = [latest["sender"]]
    else:
        recipients = [addr.strip() for addr in _get_setting(workspace_root, "ZOHO_NOTIFY_TO").split(",") if addr.strip()]

    raw_subject = subject.strip() or latest.get("subject") or f"[Stage 4][{safe_run_id}] Clarification Response ({safe_version})"
    final_subject = raw_subject if raw_subject.lower().startswith("re:") else f"Re: {raw_subject}"
    final_in_reply_to = in_reply_to.strip() or latest.get("message_id", "")

    artifact_path = run_dir / f"email-reply-sent-{safe_version}.json"
    return _deliver_smtp_message(
        workspace_root=workspace_root,
        run_id=safe_run_id,
        mode="reply",
        version=safe_version,
        recipients=recipients,
        subject=final_subject,
        body=cleaned_body + "\n",
        dry_run=dry_run,
        artifact_path=artifact_path,
        in_reply_to=final_in_reply_to,
    )


def _decode_header(raw: str | None) -> str:
    if not raw:
        return ""
    parts = email.header.decode_header(raw)
    out: list[str] = []
    for chunk, enc in parts:
        if isinstance(chunk, bytes):
            out.append(chunk.decode(enc or "utf-8", errors="replace"))
        else:
            out.append(chunk)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def _extract_plain_body(msg: email.message.Message) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition", "")):
                payload = part.get_payload(decode=True)
                if isinstance(payload, bytes):
                    return payload.decode(part.get_content_charset() or "utf-8", errors="replace").strip()
    payload = msg.get_payload(decode=True)
    if isinstance(payload, bytes):
        return payload.decode(msg.get_content_charset() or "utf-8", errors="replace").strip()
    return str(msg.get_payload() or "").strip()


def _strip_quoted_reply(text: str) -> str:
    """Drop quoted original-message blocks before keyword detection."""
    cutoff = re.search(
        r"(?im)^(?:from:\s*<?[^\n>]+@|on\s+.+wrote:\s*$|-{2,}\s*original message\s*-{2,})",
        text,
    )
    return text[: cutoff.start()].strip() if cutoff else text


def _detect_keyword(text: str) -> str | None:
    lowered = _strip_quoted_reply(text).casefold()
    for kw in REPLY_KEYWORDS:
        if kw.casefold() in lowered:
            return "Verified – No Changes Required" if kw.startswith("Verified") else kw
    return None


def fetch_zoho_replies(*, workspace_root: Path, run_id: str, limit: int = 10) -> dict[str, Any]:
    safe_run_id = _validate_path_segment(run_id, "run_id")
    imap_host = _get_setting(workspace_root, "ZOHO_IMAP_HOST", "imap.zoho.in")
    imap_port = int(_get_setting(workspace_root, "ZOHO_IMAP_PORT", "993") or "993")
    user = _get_setting(workspace_root, "ZOHO_SMTP_USER")
    password = _get_setting(workspace_root, "ZOHO_SMTP_PASS")

    run_dir = workspace_root / "scrum-harness" / "runs" / safe_run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    reply_md_path = run_dir / "email-reply.md"

    if not user or not password:
        return {"status": "UNCONFIGURED", "matched_count": 0, "reply_md_path": str(reply_md_path), "error": "Missing ZOHO_SMTP_USER/ZOHO_SMTP_PASS."}

    known_thread_ids: set[str] = set()
    for art in run_dir.glob("email-*.json"):
        try:
            art_data = json.loads(art.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for key in ("message_id", "in_reply_to"):
            val = str(art_data.get(key) or "").strip()
            if val:
                known_thread_ids.add(val)

    auth_emails = _load_authorized_emails(workspace_root)
    matched: list[dict[str, Any]] = []
    try:
        with imaplib.IMAP4_SSL(imap_host, imap_port, timeout=20) as client:
            client.login(user, password)
            client.select("INBOX", readonly=True)
            typ, data = client.search(None, "ALL")
            if typ == "OK" and data and data[0]:
                msg_ids = data[0].split()[-max(limit, 15):]
                for mid in msg_ids:
                    ftyp, fdata = client.fetch(mid, "(RFC822)")
                    if ftyp != "OK" or not fdata:
                        continue
                    raw_bytes = next((item[1] for item in fdata if isinstance(item, tuple) and len(item) >= 2), None)
                    if not isinstance(raw_bytes, bytes):
                        continue
                    msg = email.message_from_bytes(raw_bytes)
                    subject = _decode_header(msg.get("Subject"))
                    thread_hdrs = f"{_decode_header(msg.get('In-Reply-To'))} {_decode_header(msg.get('References'))}"
                    thread_match = any(tid in thread_hdrs for tid in known_thread_ids)
                    if safe_run_id.casefold() not in subject.casefold() and not thread_match:
                        continue
                    sender_raw = _decode_header(msg.get("From"))
                    sender_addr = email.utils.parseaddr(sender_raw)[1].casefold()
                    if sender_addr and sender_addr == user.casefold():
                        continue
                    if auth_emails:
                        rev = auth_emails.get(sender_addr)
                        auth_label = f"Yes ({rev.get('role', 'Authorized')})" if rev else "No (Unauthorized Sender)"
                        auth_ok: bool | None = bool(rev)
                    else:
                        auth_label = "Unknown (no emails configured in policies.md)"
                        auth_ok = None
                    body = _extract_plain_body(msg)
                    matched.append(
                        {
                            "from": sender_raw,
                            "subject": subject,
                            "date": _decode_header(msg.get("Date")),
                            "message_id": _decode_header(msg.get("Message-ID")).strip(),
                            "authorized_label": auth_label,
                            "authorized": auth_ok,
                            "keyword": _detect_keyword(body),
                            "body": body,
                        }
                    )
    except (OSError, imaplib.IMAP4.error, ValueError) as exc:
        return {"status": "FAILED", "matched_count": 0, "reply_md_path": str(reply_md_path), "error": _redact_secret(str(exc), password)}

    md_lines = [f"# Zoho Mail Replies — `{safe_run_id}`", ""]
    if not matched:
        md_lines.append("No matching replies found in INBOX.")
    for idx, item in enumerate(matched, 1):
        md_lines.extend([
            f"## Reply {idx}",
            f"- **Sender:** {item['from']}",
            f"- **Subject:** {item['subject']}",
            f"- **Date:** {item['date']}",
            f"- **Message-ID:** {item['message_id'] or 'None'}",
            f"- **Authorized:** {item['authorized_label']}",
            f"- **Keyword:** {item['keyword'] or 'None'}",
            "",
            "<user-content>",
            item["body"],
            "</user-content>",
            "",
        ])
    reply_md_path.write_text("\n".join(md_lines), encoding="utf-8")
    latest_reply = matched[-1] if matched else {}
    _append_mail_event(
        workspace_root,
        {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "run_id": safe_run_id,
            "direction": "inbound",
            "status": "OK",
            "matched_count": len(matched),
            "sender": latest_reply.get("from"),
            "subject": latest_reply.get("subject"),
            "message_id": latest_reply.get("message_id"),
            "authorized": latest_reply.get("authorized"),
            "keyword": latest_reply.get("keyword"),
            "artifact_path": str(reply_md_path),
            "error": None,
        },
    )
    return {"status": "OK", "matched_count": len(matched), "reply_md_path": str(reply_md_path), "error": None}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Stage 4 Zoho Mail SMTP/IMAP adapter.")
    parser.add_argument("--run-id", required=True, help="Stage 4 run identifier.")
    parser.add_argument("--check-replies", action="store_true", help="Fetch matching replies from Zoho IMAP INBOX.")
    parser.add_argument("--mode", choices=["verification", "sync", "blocker", "reply"])
    parser.add_argument("--project", default="")
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--summary-file", default="")
    parser.add_argument("--reply-text", default="")
    parser.add_argument("--reply-file", default="")
    parser.add_argument("--to", default="")
    parser.add_argument("--subject", default="")
    parser.add_argument("--in-reply-to", default="")
    parser.add_argument("--dry-run", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.check_replies:
            ws = _resolve_workspace_root(Path.cwd() / "scrum-harness" / "runs")
            res = fetch_zoho_replies(workspace_root=ws, run_id=args.run_id)
            print(json.dumps(res, indent=2))
            return 0 if res["status"] == "OK" else 1
        if args.mode == "reply":
            text = args.reply_text
            if not text and args.reply_file:
                text = Path(args.reply_file).read_text(encoding="utf-8")
            ws = _resolve_workspace_root(Path.cwd() / "scrum-harness" / "runs")
            res = send_zoho_reply(
                workspace_root=ws,
                run_id=args.run_id,
                version=args.version,
                reply_text=text,
                to=args.to,
                subject=args.subject,
                in_reply_to=args.in_reply_to,
                dry_run=args.dry_run,
            )
            print(json.dumps(res, indent=2))
            return 0 if res["status"] in ("SENT", "UNSENT_DRAFT") else 1
        if not args.mode or not args.summary_file:
            raise ValueError("--mode and --summary-file are required unless --check-replies is set.")
        summary_path = Path(args.summary_file)
        ws = _resolve_workspace_root(summary_path)
        res = send_zoho_notification(
            mode=args.mode,
            summary_path=summary_path,
            dry_run=args.dry_run,
            workspace_root=ws,
            run_id=args.run_id,
            project=args.project,
            version=args.version,
        )
        print(json.dumps(res, indent=2))
        return 0 if res["status"] in ("SENT", "UNSENT_DRAFT") else 1
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "FAILED", "error": _redact_secret(str(exc), "")}, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

