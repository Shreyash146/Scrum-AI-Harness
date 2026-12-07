"""Deterministic PreToolUse/PostToolUse hook guard and audit logger for Stage 4 & Stage 4.5 Scrum Harness."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

READ_ONLY_PREFIXES = ("list_", "get_", "search_")
READ_ONLY_EXACT = {"execute_query"}

CONFIRM_MUTATION_TOOLS = {
    "create_work_package",
    "update_work_package",
    "bulk_create_work_packages",
    "bulk_update_work_packages",
    "create_subtask",
}

NON_CONFIRM_MUTATION_TOOLS = {
    "add_work_package_comment",
    "create_work_package_relation",
    "update_relation",
    "set_work_package_watcher",
}

OUT_OF_SCOPE_WRITES = {
    "create_time_entry",
    "update_time_entry",
    "create_time_entry_until",
    "update_time_entry_until",
    "delete_time_entry",
    "create_work_package_reminder",
    "update_reminder",
    "delete_reminder",
    "create_work_package_wiki_link",
    "delete_work_package_wiki_link",
    "toggle_activity_emoji_reaction",
    "delete_attachment",
    "delete_file_link",
    "delete_relation",
}

VALID_WRITE_STATES = {
    "Verified Latest Version",
    "OpenProject Preflight Passed",
    "Synchronizing",
}

VALID_SPRINT_WRITE_STATES = {
    "Sprint Plan Approved",
    "Sprint Synchronizing",
}

SPRINT_APPROVED_STATUS_VALUES = {
    "approved \u2013 sprint plan",
    "approved - sprint plan",
}

VERIFIED_STATUS_VALUES = {
    "verified \u2013 no changes required",
    "verified - no changes required",
}

BLOCKING_REVIEW_STATUSES = {
    "changes required",
    "clarification required",
}

ALLOWED_STAGE4_TYPES = {"epic", "feature", "user story", "4", "5", "6"}
ALLOWED_STAGE4_STATUSES = {"new", "ready", "1", "3"}
PROTECTED_LIVE_STATUSES = {"in progress", "closed", "rejected", "7", "12", "14"}

CLEAR_BLOCKED_FIELDS = {
    "assignee",
    "responsible",
    "version",
    "target_versions",
    "parent",
    "parent_work_package_id",
    "category",
    "project_phase",
    "sprint",
    "estimated_time",
    "remaining_time",
    "duration",
}

SENSITIVE_STATE_TOP_KEYS = ("project", "document", "verification", "preflight")
SENSITIVE_SPRINT_STATE_TOP_KEYS = ("project", "sprint", "plan_document", "approval")
CONTROL_PLANE_FILES = ("hooks.json", "scrum_guard.py", "policies.md")
READ_ONLY_SHELL_RE = re.compile(
    r"^\s*(?:"
    r"(?:get-content|gc|cat|type|select-string|sls)\b|"
    r"(?:py|python|python3)\s+-m\s+(?:unittest|py_compile)\b|"
    r"(?:py|python|python3)\s+[^\n]*(?:teams_notify|zoho_notify|sprint_notify)\.py\b"
    r")",
    re.IGNORECASE,
)
SHELL_CHAINING_RE = re.compile(r"[;&|`<>]|\$\(")

SECRET_PATTERN = re.compile(
    r"https?://[^\s\"']*(?:webhook|/workflows/|sig=|sig%3D)[^\s\"']*"
    r"|https?://[^/\s\"'@]+:[^/\s\"'@]+@"
    r"|Bearer\s+[^\s\"']+"
    r"|(?<=[?&])(?:sig|token|apikey|api_key)=[^\s\"'&]+",
    re.IGNORECASE,
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _norm_path(path_value: str | Path) -> str:
    return os.path.normcase(os.path.abspath(str(path_value)))


def _resolve_workspace_root(payload: dict[str, Any]) -> Path:
    ws_paths = payload.get("workspacePaths") or []
    raw_root = ws_paths[0] if isinstance(ws_paths, list) and ws_paths else payload.get("cwd") or "."
    return Path(os.path.abspath(str(raw_root)))


def _resolve_target_path(raw_path: str, workspace_root: Path) -> str:
    candidate = str(raw_path).strip()
    if not os.path.isabs(candidate):
        candidate = str(workspace_root / candidate)
    return _norm_path(candidate)


def _load_dotenv_webhook(workspace_root: Path | None) -> str:
    if workspace_root is None:
        return ""
    dotenv_path = workspace_root / "scrum-harness" / ".env"
    try:
        lines = dotenv_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "TEAMS_WEBHOOK_URL":
            return value.strip().strip('"').strip("'").strip()
    return ""


def _redact_text(value: Any, limit: int = 500, workspace_root: Path | None = None) -> str | None:
    if value is None:
        return None
    text = str(value)
    for secret in (os.environ.get("TEAMS_WEBHOOK_URL", "").strip(), _load_dotenv_webhook(workspace_root)):
        if secret:
            text = text.replace(secret, "[REDACTED_WEBHOOK]")
    text = SECRET_PATTERN.sub("[REDACTED_URL]", text)
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


def _read_json_dict(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _load_authorized_reviewers(policies_path: Path) -> set[str]:
    try:
        content = policies_path.read_text(encoding="utf-8")
    except OSError:
        return set()
    for match in re.finditer(r"```json\s*(\{.*?\})\s*```", content, re.DOTALL):
        try:
            data = json.loads(match.group(1))
        except ValueError:
            continue
        reviewers = data.get("authorized_reviewers")
        if not isinstance(reviewers, list):
            continue
        identities: set[str] = set()
        for entry in reviewers:
            if not isinstance(entry, dict):
                continue
            for key in ("name", "identifier"):
                val = entry.get(key)
                if isinstance(val, str) and val.strip():
                    identities.add(val.strip().casefold())
        return identities
    return set()


def _sha256_file(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _append_audit_event(workspace_root: Path, record: dict[str, Any]) -> None:
    audit_path = workspace_root / "scrum-harness" / "audit" / "tool-events.jsonl"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _extract_mcp_fields(
    tool_name: str, args: dict[str, Any]
) -> tuple[str | None, str | None, dict[str, Any], bool]:
    if tool_name != "call_mcp_tool":
        return None, None, {}, True
    server = args.get("ServerName") or args.get("server_name")
    mcp_tool = args.get("ToolName") or args.get("tool_name")
    has_raw_args = "Arguments" in args or "arguments" in args
    raw_args = args.get("Arguments") if "Arguments" in args else args.get("arguments")
    args_valid = (not has_raw_args) or raw_args is None or isinstance(raw_args, dict)
    return (
        str(server).strip() if server is not None else None,
        str(mcp_tool).strip() if mcp_tool is not None else None,
        raw_args if isinstance(raw_args, dict) else {},
        args_valid,
    )


def _workflow_state_requires_force_ask(
    old_state: dict[str, Any], new_state: dict[str, Any]
) -> tuple[str, str]:
    old_s = old_state.get("state")
    new_s = new_state.get("state")
    if new_s in VALID_WRITE_STATES and old_s not in VALID_WRITE_STATES:
        return "force_ask", f"Transitioning workflow-state.json to '{new_s}' requires HITL approval."
    for key in SENSITIVE_STATE_TOP_KEYS:
        if new_state.get(key) != old_state.get(key):
            return "force_ask", f"Modifying workflow-state.json '{key}' requires HITL approval."
    return "allow", "Routine coordinator state update allowed."


def _sprint_state_requires_force_ask(
    old_state: dict[str, Any], new_state: dict[str, Any]
) -> tuple[str, str]:
    old_s = old_state.get("state")
    new_s = new_state.get("state")
    if new_s in VALID_SPRINT_WRITE_STATES and old_s not in VALID_SPRINT_WRITE_STATES:
        return "force_ask", f"Transitioning sprint-state.json to '{new_s}' requires HITL approval."
    for key in SENSITIVE_SPRINT_STATE_TOP_KEYS:
        if new_state.get(key) != old_state.get(key):
            return "force_ask", f"Modifying sprint-state.json '{key}' requires HITL approval."
    return "allow", "Routine Sprint coordinator state update allowed."


def _parse_new_state_from_file_tool(
    tool_name: str, args: dict[str, Any], state_path: Path, label: str
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, str | None]:
    old_state = _read_json_dict(state_path)
    if old_state is None:
        return None, None, f"Unreadable existing {label} requires HITL approval."

    if tool_name == "write_file":
        raw_content = args.get("Content") if "Content" in args else args.get("content")
        try:
            new_state = json.loads(raw_content) if isinstance(raw_content, str) else None
        except ValueError:
            new_state = None
        if not isinstance(new_state, dict):
            return old_state, None, f"Invalid JSON write to {label} requires human confirmation."
        return old_state, new_state, None

    target_text = args.get("Target") if "Target" in args else args.get("target")
    replacement_text = args.get("Replacement") if "Replacement" in args else args.get("replacement")
    if not isinstance(target_text, str) or not target_text or not isinstance(replacement_text, str):
        return old_state, None, f"Incomplete edit_file patch on {label} requires HITL approval."
    try:
        old_raw = state_path.read_text(encoding="utf-8")
    except OSError:
        return old_state, None, f"Unreadable {label} requires HITL approval."
    if target_text not in old_raw:
        return old_state, None, f"Unmatched edit_file target on {label} requires HITL approval."
    try:
        new_state = json.loads(old_raw.replace(target_text, replacement_text))
    except ValueError:
        new_state = None
    if not isinstance(new_state, dict):
        return old_state, None, f"Non-JSON edit_file result on {label} requires HITL approval."
    return old_state, new_state, None


def _evaluate_file_tool(tool_name: str, args: dict[str, Any], workspace_root: Path) -> tuple[str, str]:
    raw_path = args.get("Path") or args.get("path")
    if not isinstance(raw_path, str) or not raw_path.strip():
        return "allow", "No target path specified."

    target = _resolve_target_path(raw_path, workspace_root)
    protected = {
        _norm_path(workspace_root / ".agents" / "hooks.json"),
        _norm_path(workspace_root / ".agents" / "hooks" / "scrum_guard.py"),
    }
    if target in protected:
        return "deny", "Modifying hook control-plane files (.agents/hooks.json or scrum_guard.py) is prohibited."

    policies_path = workspace_root / "scrum-harness" / "knowledge" / "policies.md"
    if target == _norm_path(policies_path):
        return "force_ask", "Modifying policies.md (authorized_reviewers root of trust) requires HITL approval."

    state_path = workspace_root / "scrum-harness" / "memory" / "workflow-state.json"
    if target == _norm_path(state_path):
        old_s, new_s, err = _parse_new_state_from_file_tool(tool_name, args, state_path, "workflow-state.json")
        if err or old_s is None or new_s is None:
            return "force_ask", err or "workflow-state.json update requires HITL approval."
        return _workflow_state_requires_force_ask(old_s, new_s)

    sprint_state_path = workspace_root / "scrum-harness" / "memory" / "sprint-state.json"
    if target == _norm_path(sprint_state_path):
        old_s, new_s, err = _parse_new_state_from_file_tool(tool_name, args, sprint_state_path, "sprint-state.json")
        if err or old_s is None or new_s is None:
            return "force_ask", err or "sprint-state.json update requires HITL approval."
        return _sprint_state_requires_force_ask(old_s, new_s)

    return "allow", "Non-control-plane workspace write allowed."


def _check_workflow_invariants(workspace_root: Path) -> tuple[bool, str, dict[str, Any]]:
    state_path = workspace_root / "scrum-harness" / "memory" / "workflow-state.json"
    state_data = _read_json_dict(state_path)
    if state_data is None:
        return False, "Missing or unreadable workflow-state.json.", {}

    if state_data.get("state") not in VALID_WRITE_STATES:
        return False, f"workflow-state.json state '{state_data.get('state')}' does not permit OpenProject writes.", state_data

    document = state_data.get("document")
    verification = state_data.get("verification")
    preflight = state_data.get("preflight")
    if not isinstance(document, dict) or not isinstance(verification, dict) or not isinstance(preflight, dict):
        return False, "workflow-state.json is missing document, verification, or preflight objects.", state_data

    doc_ver = str(document.get("version") or "").strip()
    verified_ver = str(verification.get("verified_version") or "").strip()
    if not doc_ver or not verified_ver or doc_ver != verified_ver:
        return False, f"Stale verification: document.version ({doc_ver}) != verified_version ({verified_ver}).", state_data

    doc_rel = str(document.get("path") or "").strip()
    verified_sha = str(verification.get("verified_doc_sha256") or "").strip()
    if not doc_rel or not verified_sha:
        return False, "Missing document.path or verification.verified_doc_sha256.", state_data

    doc_full = Path(doc_rel) if os.path.isabs(doc_rel) else (workspace_root / doc_rel)
    live_sha = _sha256_file(doc_full)
    if live_sha is None or live_sha != verified_sha:
        return False, "Live draft SHA-256 mismatch; draft changed on disk since verification.", state_data

    ba_status = str(verification.get("ba_status") or "").strip().casefold()
    sm_status = str(verification.get("sm_status") or "").strip().casefold()
    if ba_status in BLOCKING_REVIEW_STATUSES or sm_status in BLOCKING_REVIEW_STATUSES:
        return False, "Unresolved reviewer objection (Changes Required / Clarification Required).", state_data
    if ba_status not in VERIFIED_STATUS_VALUES and sm_status not in VERIFIED_STATUS_VALUES:
        return False, "No authorized reviewer has verified the latest version.", state_data

    open_blockers = verification.get("open_blockers")
    if not isinstance(open_blockers, list) or len(open_blockers) > 0:
        return False, "verification.open_blockers must be empty before OpenProject sync.", state_data

    verified_by = str(verification.get("verified_by") or "").strip().casefold()
    authorized = _load_authorized_reviewers(workspace_root / "scrum-harness" / "knowledge" / "policies.md")
    if not verified_by or verified_by not in authorized:
        return False, f"verified_by '{verification.get('verified_by')}' is not in policies.md authorized_reviewers.", state_data

    if preflight.get("passed") is not True:
        return False, "preflight.passed must be true before OpenProject writes.", state_data

    return True, "All Stage 4 workflow-state invariants verified.", state_data


def _check_sprint_invariants(workspace_root: Path) -> tuple[bool, str, dict[str, Any]]:
    state_path = workspace_root / "scrum-harness" / "memory" / "sprint-state.json"
    state_data = _read_json_dict(state_path)
    if state_data is None:
        return False, "Missing or unreadable sprint-state.json.", {}

    if state_data.get("state") not in VALID_SPRINT_WRITE_STATES:
        return False, f"sprint-state.json state '{state_data.get('state')}' does not permit Sprint assignment.", state_data

    sprint_cfg = state_data.get("sprint")
    plan_doc = state_data.get("plan_document")
    approval = state_data.get("approval")
    if not isinstance(sprint_cfg, dict) or not isinstance(plan_doc, dict) or not isinstance(approval, dict):
        return False, "sprint-state.json is missing sprint, plan_document, or approval objects.", state_data

    if not sprint_cfg.get("id") and not sprint_cfg.get("name"):
        return False, "sprint-state.json sprint.id or sprint.name must be set.", state_data

    doc_ver = str(plan_doc.get("version") or "").strip()
    app_ver = str(approval.get("approved_version") or "").strip()
    if not doc_ver or not app_ver or doc_ver != app_ver:
        return False, f"Stale Sprint Plan approval: plan_document.version ({doc_ver}) != approved_version ({app_ver}).", state_data

    doc_rel = str(plan_doc.get("path") or "").strip()
    app_sha = str(approval.get("approved_plan_sha256") or "").strip()
    if not doc_rel or not app_sha:
        return False, "Missing plan_document.path or approval.approved_plan_sha256.", state_data

    doc_full = Path(doc_rel) if os.path.isabs(doc_rel) else (workspace_root / doc_rel)
    live_sha = _sha256_file(doc_full)
    if live_sha is None or live_sha != app_sha:
        return False, "Live Sprint Plan SHA-256 mismatch; plan changed on disk since approval.", state_data

    app_status = str(approval.get("status") or "").strip().casefold()
    if app_status not in SPRINT_APPROVED_STATUS_VALUES:
        return False, "Sprint Plan has not received 'Approved – Sprint Plan' from SM/Team Lead.", state_data

    open_blockers = approval.get("open_blockers")
    if not isinstance(open_blockers, list) or len(open_blockers) > 0:
        return False, "approval.open_blockers must be empty before Sprint assignment.", state_data

    approved_by = str(approval.get("approved_by") or "").strip().casefold()
    authorized = _load_authorized_reviewers(workspace_root / "scrum-harness" / "knowledge" / "policies.md")
    if not approved_by or approved_by not in authorized:
        return False, f"approved_by '{approval.get('approved_by')}' is not in policies.md authorized_reviewers.", state_data

    return True, "All Stage 4.5 Sprint invariants verified.", state_data


def _is_feature_type(type_value: Any) -> bool:
    if type_value is None:
        return False
    return str(type_value).strip().casefold() in {"feature", "4"}


def _is_valid_numeric_id(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value > 0
    return isinstance(value, str) and bool(re.fullmatch(r"\d+", value.strip()))


def _matches_project(project_arg: Any, project_cfg: dict[str, Any]) -> bool:
    if project_arg is None:
        return False
    candidate = str(project_arg).strip().casefold()
    if not candidate:
        return False
    allowed = {
        str(project_cfg[k]).strip().casefold()
        for k in ("id", "identifier", "name")
        if project_cfg.get(k) is not None and str(project_cfg[k]).strip()
    }
    return candidate in allowed


def _matches_target_version(value: Any, target_version: str, preflight_version_id: Any) -> bool:
    if value is None:
        return False
    candidate = str(value).strip().casefold()
    if not candidate:
        return False
    if candidate == target_version.strip().casefold():
        return True
    if preflight_version_id is not None and candidate == str(preflight_version_id).strip().casefold():
        return True
    return False


def _validate_item_versions(
    item: dict[str, Any], target_version: str, preflight_version_id: Any, *, required: bool = False
) -> str | None:
    has_version = item.get("version") is not None
    has_target_versions = item.get("target_versions") is not None
    if has_version and has_target_versions:
        return "Cannot pass both version and target_versions in one OpenProject call."
    if required and not has_version and not has_target_versions:
        return f"Create requires version or target_versions matching '{target_version}'."
    if has_version and not _matches_target_version(item["version"], target_version, preflight_version_id):
        return f"version must match Stage 4 target_version '{target_version}'."
    if has_target_versions:
        tv = item["target_versions"]
        if not isinstance(tv, list) or len(tv) == 0:
            return "target_versions must be a non-empty list matching Stage 4 target_version."
        for entry in tv:
            if not _matches_target_version(entry, target_version, preflight_version_id):
                return f"Every target_versions entry must match Stage 4 target_version '{target_version}'."
    return None


def _validate_item_clear_and_sprint(item: dict[str, Any], *, allow_sprint: bool = False) -> str | None:
    if not allow_sprint and "sprint" in item and item["sprint"] is not None:
        return "Setting 'sprint' is forbidden in Stage 4 Product Backlog sync."
    for field in CLEAR_BLOCKED_FIELDS:
        if field not in item or item[field] is None:
            continue
        val = item[field]
        if isinstance(val, str) and val.strip().casefold() == "none":
            return f"Field clearing via 'none' on '{field}' is blocked."
        if isinstance(val, list) and len(val) == 0:
            return f"Field clearing via [] on '{field}' is blocked."
    if "description" in item and isinstance(item["description"], str) and not item["description"].strip():
        return "Clearing description with blank string is blocked."
    return None


def _load_ledger_by_id(workspace_root: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    ledger = _read_json_dict(workspace_root / "scrum-harness" / "memory" / "ledger.json") or {}
    raw_items = ledger.get("items")
    if not isinstance(raw_items, dict):
        return ledger, {}
    by_id: dict[str, dict[str, Any]] = {}
    for entry in raw_items.values():
        if isinstance(entry, dict) and entry.get("openproject_id") is not None:
            by_id[str(entry["openproject_id"]).strip()] = entry
    return ledger, by_id


def _validate_feature_assignee(item: dict[str, Any], prefix: str) -> str | None:
    if not _is_feature_type(item.get("type")):
        return None
    assignee = item.get("assignee")
    if assignee is None or not str(assignee).strip():
        return f"{prefix}Feature creation requires a non-empty Team Lead assignee (Rule A.4)."
    return None


def _validate_create_type_and_description(item: dict[str, Any], prefix: str) -> str | None:
    wp_type = item.get("type")
    if wp_type is None or str(wp_type).strip().casefold() not in ALLOWED_STAGE4_TYPES:
        return f"{prefix}type '{wp_type}' is invalid; Stage 4 requires Epic, Feature, or 'User story' (never 'Story')."
    desc = item.get("description")
    if not isinstance(desc, str) or not desc.strip():
        return f"{prefix}Create requires a non-empty description (Rule A.5)."
    return None


def _check_protected_ledger_entry(
    wp_id: Any, ledger_by_id: dict[str, dict[str, Any]], ledger_project_id: Any, project_cfg: dict[str, Any], prefix: str
) -> tuple[dict[str, Any] | None, str | None]:
    if not _is_valid_numeric_id(wp_id):
        return None, f"{prefix}work_package_id '{wp_id}' must be a numeric OpenProject ID (display IDs like AGENT-123 are blocked)."
    entry = ledger_by_id.get(str(wp_id).strip())
    if entry is None:
        return None, None
    entry_proj = entry.get("project_id") or ledger_project_id
    if entry_proj is not None and not _matches_project(entry_proj, project_cfg):
        return entry, f"{prefix}work package {wp_id} belongs to project {entry_proj}, not active workflow-state project."
    known_status = str(entry.get("last_known_status") or "").strip().casefold()
    if known_status in PROTECTED_LIVE_STATUSES:
        return entry, f"{prefix}work package {wp_id} is '{entry.get('last_known_status')}' in ledger.json and cannot be modified."
    return entry, None


def _is_sprint_assignment_call(mcp_tool: str, mcp_args: dict[str, Any]) -> bool:
    if mcp_tool not in {"update_work_package", "bulk_update_work_packages"}:
        return False
    items = mcp_args.get("items") if mcp_tool == "bulk_update_work_packages" else [mcp_args]
    if not isinstance(items, list) or len(items) == 0 or not all(isinstance(i, dict) for i in items):
        return False
    return any("sprint" in item and item["sprint"] is not None for item in items)


def _validate_sprint_assignment_args(
    mcp_tool: str,
    mcp_args: dict[str, Any],
    sprint_state: dict[str, Any],
    workspace_root: Path,
) -> tuple[bool, str]:
    project_cfg = sprint_state.get("project") if isinstance(sprint_state.get("project"), dict) else {}
    sprint_cfg = sprint_state.get("sprint") if isinstance(sprint_state.get("sprint"), dict) else {}
    allowed_sprints = {
        str(sprint_cfg[k]).strip().casefold()
        for k in ("id", "name")
        if sprint_cfg.get(k) is not None and str(sprint_cfg[k]).strip()
    }
    ledger, ledger_by_id = _load_ledger_by_id(workspace_root)
    ledger_project_id = ledger.get("project_id")

    items = mcp_args.get("items") if mcp_tool == "bulk_update_work_packages" else [mcp_args]
    for idx, item in enumerate(items):
        err = _validate_item_clear_and_sprint(item, allow_sprint=True)
        if err:
            return False, f"Item {idx}: {err}"
        wp_id = item.get("work_package_id")
        if wp_id is None or not str(wp_id).strip():
            return False, f"Item {idx}: Sprint update requires work_package_id."
        _, entry_err = _check_protected_ledger_entry(
            wp_id, ledger_by_id, ledger_project_id, project_cfg, f"Item {idx}: "
        )
        if entry_err:
            return False, entry_err
        sp_val = item.get("sprint")
        if sp_val is None or str(sp_val).strip().casefold() not in allowed_sprints:
            return False, f"Item {idx}: sprint '{sp_val}' does not match approved sprint-state.json sprint."
        if item.get("status") is not None and str(item["status"]).strip().casefold() in {"closed", "12"}:
            return False, f"Item {idx}: Sprint assignment cannot mark work packages as Closed (§4.5)."

    return True, f"Stage 4.5 Sprint invariants and argument guards passed for {mcp_tool}; requesting HITL confirmation."


def _validate_mutation_args(
    mcp_tool: str,
    mcp_args: dict[str, Any],
    state_data: dict[str, Any],
    workspace_root: Path,
) -> tuple[bool, str]:
    project_cfg = state_data.get("project") if isinstance(state_data.get("project"), dict) else {}
    target_version = str(project_cfg.get("target_version") or "Product Backlog").strip()
    preflight_version_id = (state_data.get("preflight") or {}).get("version_id")
    ledger, ledger_by_id = _load_ledger_by_id(workspace_root)
    ledger_project_id = ledger.get("project_id")

    if mcp_tool in {"bulk_create_work_packages", "bulk_update_work_packages"}:
        items = mcp_args.get("items")
        if not isinstance(items, list) or len(items) == 0 or not all(isinstance(i, dict) for i in items):
            return False, f"{mcp_tool} requires a non-empty items[] list of objects."
    else:
        items = [mcp_args]

    is_create = mcp_tool in {"create_work_package", "bulk_create_work_packages", "create_subtask"}
    for idx, item in enumerate(items):
        for err in (
            _validate_item_clear_and_sprint(item),
            _validate_item_versions(item, target_version, preflight_version_id, required=is_create),
        ):
            if err:
                return False, f"Item {idx}: {err}"

        if mcp_tool in {"create_work_package", "bulk_create_work_packages"}:
            if not _matches_project(item.get("project"), project_cfg):
                return False, f"Item {idx}: project '{item.get('project')}' does not match active workflow-state project."
            for err in (
                _validate_create_type_and_description(item, f"Item {idx}: "),
                _validate_feature_assignee(item, f"Item {idx}: "),
            ):
                if err:
                    return False, err

        elif mcp_tool == "create_subtask":
            parent_id = item.get("parent_work_package_id")
            if parent_id is None:
                parent_id = item.get("parent")
            if not _is_valid_numeric_id(parent_id) or str(parent_id).strip() not in ledger_by_id:
                return False, f"create_subtask parent_work_package_id '{parent_id}' is not tracked in ledger.json."
            _, parent_err = _check_protected_ledger_entry(
                parent_id, ledger_by_id, ledger_project_id, project_cfg, "Parent "
            )
            if parent_err:
                return False, parent_err
            if "project" in item and not _matches_project(item.get("project"), project_cfg):
                return False, f"create_subtask project '{item.get('project')}' does not match active workflow-state project."
            for err in (
                _validate_create_type_and_description(item, ""),
                _validate_feature_assignee(item, ""),
            ):
                if err:
                    return False, err

        elif mcp_tool in {"update_work_package", "bulk_update_work_packages"}:
            wp_id = item.get("work_package_id")
            if wp_id is None or not str(wp_id).strip():
                return False, f"Item {idx}: update requires work_package_id."
            entry, entry_err = _check_protected_ledger_entry(
                wp_id, ledger_by_id, ledger_project_id, project_cfg, f"Item {idx}: "
            )
            if entry_err:
                return False, entry_err
            if item.get("type") is not None and str(item["type"]).strip().casefold() not in ALLOWED_STAGE4_TYPES:
                return False, f"Item {idx}: type '{item['type']}' is invalid in Stage 4."
            if item.get("status") is not None:
                status_norm = str(item["status"]).strip().casefold()
                if status_norm not in ALLOWED_STAGE4_STATUSES:
                    return False, f"Item {idx}: status '{item['status']}' is outside Stage 4 allowed statuses (New/Ready)."
                eff_level = str(item.get("type") or (entry or {}).get("level") or "").strip().casefold()
                if eff_level in {"epic", "user story", "5", "6"} and status_norm not in {"new", "1"}:
                    return False, f"Item {idx}: {eff_level} status must remain 'New' in Stage 4 (Rule A.6)."
            if "assignee" in item:
                eff_is_feature = _is_feature_type(item.get("type")) or _is_feature_type((entry or {}).get("level"))
                if eff_is_feature and (item["assignee"] is None or not str(item["assignee"]).strip()):
                    return False, f"Item {idx}: Feature assignee cannot be cleared or empty (Rule A.4)."

        elif mcp_tool in NON_CONFIRM_MUTATION_TOOLS:
            for id_key in ("work_package_id", "from_id", "to_id", "source_id", "target_id"):
                if item.get(id_key) is not None:
                    _, target_err = _check_protected_ledger_entry(
                        item[id_key], ledger_by_id, ledger_project_id, project_cfg, f"{id_key}: "
                    )
                    if target_err:
                        return False, target_err

    return True, f"Stage 4 invariants and argument guards passed for {mcp_tool}; requesting HITL confirmation."


def _evaluate_openproject_mcp(
    mcp_tool: str, mcp_args: dict[str, Any], args_valid: bool, workspace_root: Path
) -> tuple[str, str]:
    if not args_valid:
        return "deny", f"Malformed non-object Arguments for OpenProject tool '{mcp_tool}' denied fail-closed."
    if mcp_tool.startswith(READ_ONLY_PREFIXES) or mcp_tool in READ_ONLY_EXACT:
        return "allow", f"Read-only OpenProject tool '{mcp_tool}' allowed."
    if mcp_tool.startswith("delete_") or mcp_tool in OUT_OF_SCOPE_WRITES:
        return "deny", f"OpenProject tool '{mcp_tool}' is prohibited in Stage 4."
    if mcp_tool in CONFIRM_MUTATION_TOOLS and mcp_args.get("confirm") is not True:
        return "allow", f"Preview-only OpenProject call '{mcp_tool}' (confirm != true) allowed."
    if mcp_tool not in CONFIRM_MUTATION_TOOLS and mcp_tool not in NON_CONFIRM_MUTATION_TOOLS:
        return "deny", f"Unrecognized OpenProject tool '{mcp_tool}' denied fail-closed."

    if _is_sprint_assignment_call(mcp_tool, mcp_args):
        ok, sprint_reason, sprint_data = _check_sprint_invariants(workspace_root)
        if not ok:
            return "deny", sprint_reason
        args_ok, args_reason = _validate_sprint_assignment_args(mcp_tool, mcp_args, sprint_data, workspace_root)
        return ("force_ask", args_reason) if args_ok else ("deny", args_reason)

    ok, inv_reason, state_data = _check_workflow_invariants(workspace_root)
    if not ok:
        return "deny", inv_reason

    args_ok, args_reason = _validate_mutation_args(mcp_tool, mcp_args, state_data, workspace_root)
    if not args_ok:
        return "deny", args_reason
    return "force_ask", args_reason


def _extract_tool_call(
    payload: dict[str, Any],
) -> tuple[str, dict[str, Any], str | None, str | None, dict[str, Any], bool]:
    tool_call = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    tool_name = str(tool_call.get("name") or "").strip()
    args = tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
    server, mcp_tool, mcp_args, args_valid = _extract_mcp_fields(tool_name, args)
    return tool_name, args, server, mcp_tool, mcp_args, args_valid


def _evaluate_shell_tool(args: dict[str, Any]) -> tuple[str, str]:
    cmd = str(args.get("CommandLine") or args.get("command") or "")
    cmd_norm = cmd.replace("\\", "/").casefold()
    touches_control = any(name in cmd_norm for name in CONTROL_PLANE_FILES)
    touches_state = "workflow-state.json" in cmd_norm or "sprint-state.json" in cmd_norm
    if not touches_control and not touches_state:
        return "allow", "Non-control-plane shell command allowed."

    is_single_read_only = (
        "\n" not in cmd
        and not SHELL_CHAINING_RE.search(cmd)
        and bool(READ_ONLY_SHELL_RE.match(cmd))
    )
    if is_single_read_only:
        return "allow", "Allowlisted read-only or notification adapter shell command allowed."
    if touches_control:
        return "deny", "Non-read-only run_command referencing hook control-plane or policies.md is prohibited."
    return "force_ask", "Modifying workflow-state.json or sprint-state.json via run_command requires HITL approval."


def _resolve_actor(payload: dict[str, Any]) -> str:
    raw = payload.get("user") or os.environ.get("USERNAME") or os.environ.get("USER") or "unknown"
    return str(raw).strip() or "unknown"


def _summarize_tool_action(
    tool_name: str,
    args: dict[str, Any],
    mcp_tool: str | None,
    mcp_args: dict[str, Any],
    workspace_root: Path,
) -> str | None:
    if tool_name == "run_command":
        cmd = str(args.get("CommandLine") or args.get("command") or "").strip()
        summary = " ".join(cmd.split())
    elif tool_name in {"write_file", "edit_file"}:
        raw_path = str(args.get("Path") or args.get("path") or "").strip()
        summary = f"{tool_name}:{raw_path}" if raw_path else tool_name
    elif tool_name == "call_mcp_tool":
        keys = ("project", "work_package_id", "id", "type", "status", "sprint", "version", "target_versions", "confirm")
        parts = [f"{k}={mcp_args[k]!r}" for k in keys if k in mcp_args and mcp_args[k] is not None]
        raw_items = mcp_args.get("items") or mcp_args.get("work_packages")
        if isinstance(raw_items, list):
            sample_ids = [
                str(item.get("work_package_id") or item.get("id"))
                for item in raw_items[:4]
                if isinstance(item, dict) and (item.get("work_package_id") or item.get("id")) is not None
            ]
            items_desc = f"items={len(raw_items)}" + (f"[{','.join(sample_ids)}]" if sample_ids else "")
            parts.insert(0, items_desc)
        prefix = mcp_tool or "mcp"
        summary = f"{prefix}({', '.join(parts)})" if parts else prefix
    else:
        summary = tool_name
    return _redact_text(summary, limit=240, workspace_root=workspace_root)


def evaluate_pre_tool_use(payload: dict[str, Any]) -> dict[str, str]:
    """Evaluate a PreToolUse hook payload, log the decision, and return allow/deny/force_ask."""
    workspace_root = _resolve_workspace_root(payload)
    tool_name, args, server, mcp_tool, mcp_args, args_valid = _extract_tool_call(payload)

    if tool_name in {"write_file", "edit_file"}:
        decision, reason = _evaluate_file_tool(tool_name, args, workspace_root)
    elif tool_name == "run_command":
        decision, reason = _evaluate_shell_tool(args)
    elif tool_name == "call_mcp_tool":
        if (server or "").casefold() != "openproject":
            decision, reason = "allow", f"Non-OpenProject MCP server '{server}' allowed."
        else:
            decision, reason = _evaluate_openproject_mcp(mcp_tool or "", mcp_args, args_valid, workspace_root)
    else:
        decision, reason = "allow", f"Tool '{tool_name}' outside Stage 4 hook guards."

    _append_audit_event(
        workspace_root,
        {
            "timestamp": _utc_now_iso(),
            "event": "PreToolUse",
            "actor": _resolve_actor(payload),
            "tool": tool_name,
            "server": server,
            "mcp_tool": mcp_tool,
            "action_summary": _summarize_tool_action(tool_name, args, mcp_tool, mcp_args, workspace_root),
            "decision": decision,
            "reason": _redact_text(reason, workspace_root=workspace_root),
            "conversation_id": payload.get("conversationId"),
            "step_idx": payload.get("stepIdx"),
        },
    )
    return {"decision": decision, "reason": reason}


def record_post_tool_use(payload: dict[str, Any]) -> dict[str, Any]:
    """Record a PostToolUse hook execution outcome to audit/tool-events.jsonl."""
    workspace_root = _resolve_workspace_root(payload)
    tool_name, args, server, mcp_tool, mcp_args, _ = _extract_tool_call(payload)
    error = payload.get("error")

    _append_audit_event(
        workspace_root,
        {
            "timestamp": _utc_now_iso(),
            "event": "PostToolUse",
            "actor": _resolve_actor(payload),
            "tool": tool_name,
            "server": server,
            "mcp_tool": mcp_tool,
            "action_summary": _summarize_tool_action(tool_name, args, mcp_tool, mcp_args, workspace_root),
            "status": "error" if error else "ok",
            "error": _redact_text(error, workspace_root=workspace_root),
            "conversation_id": payload.get("conversationId"),
            "step_idx": payload.get("stepIdx"),
        },
    )
    return {}


def main() -> int:
    """CLI entrypoint for Antigravity PreToolUse and PostToolUse hook execution."""
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError as exc:
        sys.stdout.write(json.dumps({"decision": "deny", "reason": f"Invalid hook JSON: {exc}"}))
        return 0

    if not isinstance(payload, dict):
        sys.stdout.write(json.dumps({"decision": "deny", "reason": "Hook payload must be a JSON object."}))
        return 0

    event_name = payload.get("hookEventName")
    if event_name == "PostToolUse":
        result = record_post_tool_use(payload)
    else:
        result = evaluate_pre_tool_use(payload)
    sys.stdout.write(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
