# Stage 4 Scrum & Backlog AI Harness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a file-based, zero-extra-LLM-API Stage 4 Scrum & Backlog AI harness for Antigravity IDE with 100% E2E `AGENTS.md` mapping, deterministic `PreToolUse`/`PostToolUse` HITL & audit hooks, Teams webhook notifications, 3 delegated subagents, and verified idempotent sync on OpenProject `Agent Demo`.

**Architecture:** Root `AGENTS.md` acts as the single control-plane index mapping `knowledge/`, `memory/`, `audit/`, `observability/`, `runs/`, `agents/`, `.agents/hooks.json`, and `.agents/skills/scrum-backlog/`. A Python 3.12 stdlib hook (`scrum_guard.py`) enforces state invariants, live draft SHA-256 checks, `force_ask` HITL prompts, and append-only audit/observability logs, while `.agents/skills/scrum-backlog/SKILL.md` orchestrates `backlog-analyst`, `backlog-reviewer`, and `openproject-sync` via native `define_subagent` / `invoke_subagent`.

**Tech Stack:** Antigravity IDE (`AGENTS.md`, Skills, Subagents, `hooks.json`), OpenProject MCP, Python 3.12 (stdlib only: `json`, `hashlib`, `pathlib`, `urllib.request`, `unittest`), Microsoft Teams Workflows Incoming Webhook.

**Spec:** [SPEC.md](./SPEC.md)

## Global Constraints

- **No extra runtime or LLM APIs:** Pure files + Python 3.12 stdlib scripts + Antigravity IDE + OpenProject MCP only.
- **Root `AGENTS.md` size & mapping:** Must stay under 24,000 bytes (Antigravity `rules.md` cap) and explicitly map 100% of Scrum harness files (zero unmapped files, zero duplication).
- **Exact OpenProject live schema & Stage 4 status guard:** `Epic` (`id: 5`), `Feature` (`id: 4`), `User story` (`id: 6` — exact string `"User story"`), `Product Backlog` (`id: 407` on `agent-demo`), `target_versions` (never `version` + `target_versions` together), two-step Feature status (`create_work_package` -> `update_work_package` `status="Ready"`). Read-only OpenProject MCP tools use a strict allowlist; mutating tools inspect `items[]` on `bulk_*` calls, match `project` by ID/identifier/name, block `sprint` (`T12`), block `"none"`/`[]` field clearing, enforce `target_versions`/`version` == `Product Backlog`, block updates to `In progress`/`Closed` items recorded in `ledger.json` (`T09`/`T10`), and restrict `status` updates to Stage 4 values (`New`/`1`, `Ready`/`3`).
- **Hook CWD & Windows paths:** `hooks.json` executes via `cmd /c` with CWD in `.agents/`; `scrum_guard.py` MUST resolve workspace root from `stdin["workspacePaths"][0]` (fallback `stdin["cwd"]`) and normalize case-insensitive Windows paths. `PreToolUse` matches `call_mcp_tool|write_file|edit_file` (leaving shell/read/search tools fast and free of brittle `run_command` regexes) and logs `force_ask` intents before returning so human denials are captured in `audit/tool-events.jsonl`.
- **No `delete_work_package`, no `Always Allow` bypass, single `workflow-state.json` writer:** Unconditional `deny` on `delete_*`, out-of-scope writes (time entries, reminders, wiki links, reactions), `.agents/hooks.json`, and `.agents/hooks/scrum_guard.py`; use `"force_ask"` (never `"ask"`) **only** on `workflow-state.json` edits transitioning to `Verified Latest Version` or modifying `verification.*`/`preflight.passed` (single owner: coordinator `scrum-backlog` skill) and positively verified `confirm=true` OpenProject writes (`verified_by` in `policies.md` `authorized_reviewers`).
- **No fabricated secrets or unsent claims:** Never hardcode or log `TEAMS_WEBHOOK_URL`; return `UNSENT_DRAFT` when missing or `--dry-run`.

## Review Focus

1. **Windows path normalization & CWD isolation:** `scrum_guard.py` receiving lowercase/forward-slash/UNC paths (`d:\...` vs `D:/...`) when CWD is `.agents/` must still match protected paths (`hooks.json`, `scrum_guard.py`, `workflow-state.json`) and resolve `scrum-harness/` accurately — pinned by `test_windows_path_normalization_and_cwd_independence` in Task 2.
2. **Fail-open verification & `authorized_reviewers` provenance (`T03`/`T04`/`T17`):** `workflow-state.json` with `ba_status="Pending"` or an unrecognized `verified_by` must return `deny` even if `state=="Verified Latest Version"` — pinned by `test_positive_verification_and_authorized_reviewer_required` in Task 2.
3. **Two-step Feature `New -> Ready` update, `bulk_*` `items[]` validation, Stage 4 field/status guards (`T02`/`T09`/`T10`/`T12`):** `update_work_package(work_package_id=..., status="Ready", confirm=True)` has no `project` parameter; `scrum_guard.py` must allow it (with `force_ask`) when the normalized ID is tracked in `ledger.json` with `last_known_status` in `{"New", "Ready"}` and invariants pass, while denying updates to `In progress`/`Closed` items (even when `status` is omitted), denying `sprint`, denying `"none"`/`[]` clearing, denying wrong `target_versions`, inspecting `items[]` on `bulk_*`, denying missing Feature `assignee`, and denying out-of-scope tools (`create_time_entry`) — pinned by `test_two_step_feature_ready_bulk_items_and_stage4_guards` in Task 2.
4. **Disk SHA-256 drift & T06 two-reviewer conflict:** Editing `Product-Backlog-V1.0.md` on disk without updating `workflow-state.json`, OR having `ba_status="Verified – No Changes Required"` while `sm_status="Changes Required"`, must cause `PreToolUse` to return `deny` — pinned by `test_disk_sha_drift_and_reviewer_conflict_deny` in Task 2.
5. **Webhook secret redaction on Teams failure:** `teams_notify.py` encountering an HTTP/URLError when posting must NEVER echo `TEAMS_WEBHOOK_URL` in stdout, stderr, or `runs/<run_id>/` output — pinned by `test_teams_notify_redacts_webhook_on_error` in Task 4.

---

### Task 1: Seed Knowledge Base, Memory State & `AGENTS.md` E2E Map (`knowledge-memory` + `control-plane` docs)

**Files:**
- Create: `scrum-harness/knowledge/policies.md`
- Create: `scrum-harness/knowledge/openproject-schema.json`
- Create: `scrum-harness/knowledge/sources/sample-insurance-agent-brd.md`
- Create: `scrum-harness/memory/workflow-state.json`
- Create: `scrum-harness/memory/ledger.json`
- Create: `scrum-harness/memory/decisions.md`
- Create: `scrum-harness/.env.example`
- Create: `AGENTS.md`

**Interfaces:**
- Produces:
  - `scrum-harness/memory/workflow-state.json` schema (`schema_version`, `run_id`, `project`, `state`, `document.{version,path,sha256}`, `verification.{ba_status,sm_status,verified_by,role,verified_version,verified_doc_sha256,open_blockers}`, `preflight.{passed,project_id,version_id}`)
  - `scrum-harness/memory/ledger.json` schema (`schema_version`, `project_identifier`, `last_hydrated_at`, `items` dict keyed by `doc_ref` with `last_known_status`)
  - `scrum-harness/knowledge/policies.md` (`authorized_reviewers` table + Stage 4 rules + Teams POC substitution)
  - `scrum-harness/knowledge/openproject-schema.json` (live verified snapshot from `Agent Demo`, `VG Skool Edge`, `VG Payment Device - Soundbox S2`)
  - `AGENTS.md` (E2E directory index covering every harness file, strictly < 24,000 bytes)

- [ ] **Step 1: Write `scrum-harness/knowledge/openproject-schema.json`**
  Include the exact live OpenProject MCP metadata observed (`Agent Demo` id `1631`, `VG Skool Edge` id `1627`, `VG Payment Device - Soundbox S2` id `1626`, types `Task=1, Milestone=2, Phase=3, Feature=4, Epic=5, User story=6, Bug=7`, statuses `New=1..ReOpen=15`, `Product Backlog` version `407` on `agent-demo` and `370` on `vg-skool-edge`, member `Onkar Veer` `principal_id=66`, `targetVersions` writable field rule, and two-step `New -> Ready` create+update rule).

- [ ] **Step 2: Write `scrum-harness/knowledge/policies.md` and `scrum-harness/knowledge/sources/sample-insurance-agent-brd.md`**
  - `policies.md`: Reference `AI-DLC/scrum-agent-backlog.md` Sections A-M as non-negotiable authority, document the Teams Workflows webhook + `runs/` POC override for Zoho Mail / Shared Drive, and include an editable `authorized_reviewers` table (BA & Scrum Master sample entries).
  - `sample-insurance-agent-brd.md`: Synthesize from live `Agent Demo` work packages `44049`, `44050`, `44051` (calling `get_work_package` on `44050` and `44051` during implementation so every AC, business rule, field validation, role permission, and 8.1-8.10 technical check matches the real approved sample without inventing anything).

- [ ] **Step 3: Write `scrum-harness/memory/workflow-state.json`, `ledger.json`, `decisions.md`, and `scrum-harness/.env.example`, and archive/remove `scrum-harness/session.md`**
  Initialize `workflow-state.json` in `Draft` for `agent-demo`, `ledger.json` with empty `items: {}` (ready for `openproject-sync` live hydration), `decisions.md` recording the POC Teams override & live OpenProject schema decisions, and `.env.example` with `TEAMS_WEBHOOK_URL=`. Remove `scrum-harness/session.md` once Task 1 starts so `AC-001` has zero unmapped pre-build notes.

- [ ] **Step 4: Write root `AGENTS.md`**
  Include concise non-negotiable Stage 4 rules, three-tier Boundaries (`Always` / `Ask First` / `Never`), subagent delegation summary, and a complete E2E file index table mapping every file in `.agents/hooks*`, `.agents/skills/scrum-backlog/`, and `scrum-harness/` + `AI-DLC/scrum-agent-backlog.md`.

- [ ] **Step 5: Verify file validity and `AGENTS.md` size/mapping**
  Run: `python -c "import json, pathlib; [json.loads(p.read_text(encoding='utf-8')) for p in pathlib.Path('scrum-harness').rglob('*.json')]; print('AGENTS bytes:', pathlib.Path('AGENTS.md').stat().st_size)"`
  Expected: All JSON files parse cleanly and `AGENTS bytes:` is `< 24000`.

---

### Task 2: Deterministic Hook Guard & Audit/Observability Logger (`control-plane` + `audit-observability`)

**Files:**
- Create: `.agents/hooks/scrum_guard.py`
- Create: `.agents/hooks.json`
- Create: `scrum-harness/audit/tool-events.jsonl` (empty initialized file)
- Create: `scrum-harness/observability/latest-run.md`
- Create: `scrum-harness/tests/test_harness.py`

**Interfaces:**
- Consumes:
  - `scrum-harness/memory/workflow-state.json`
  - `scrum-harness/memory/ledger.json`
  - `scrum-harness/knowledge/policies.md` (`authorized_reviewers`)
  - Antigravity hook stdin JSON (`hookEventName`, `workspacePaths`, `cwd`, `conversationId`, `stepIdx`, `toolCall.{id,name,args}`, `error`)
- Produces:
  - `evaluate_pre_tool_use(payload: dict) -> dict` returning `{"decision": "allow"|"deny"|"force_ask", "reason": str}` (logging every decision, including `force_ask`, to `audit/tool-events.jsonl` before returning)
  - `record_post_tool_use(payload: dict) -> dict` returning `{}`
  - `main()` CLI entrypoint in `.agents/hooks/scrum_guard.py`
  - `.agents/hooks.json` wiring `PreToolUse` (`matcher: "call_mcp_tool|write_file|edit_file"`) and `PostToolUse` (`matcher: "call_mcp_tool"`)

- [ ] **Step 1: Write failing tests in `scrum-harness/tests/test_harness.py` for AC-002, AC-003, AC-005, Review Focus 1-4 & T02/T09-T13/T17-T18**
  Use isolated `tempfile.TemporaryDirectory` fixtures (never mutating live `scrum-harness/memory/` or `audit/`) to write stdlib `unittest` cases covering:
  - `test_windows_path_normalization_and_cwd_independence` (CWD `.agents/`, lowercase/backslash path to `hooks.json` -> `deny`)
  - `test_workflow_state_selective_force_ask` (`Draft`/`Sent for Verification` edit -> `allow`; `Verified Latest Version` or `verification.*`/`preflight.passed` edit -> `force_ask` and logged in `audit/tool-events.jsonl`)
  - `test_positive_verification_and_authorized_reviewer_required` (`Pending` status or unknown `verified_by` not in `policies.md` `authorized_reviewers` -> `deny`, covering T03/T04/T17)
  - `test_openproject_read_and_preview_allowed` (`list_work_packages` & `create_work_package(..., confirm=False)` & `bulk_create_work_packages(..., confirm=False)` -> `allow`)
  - `test_openproject_delete_and_out_of_scope_denied_always` (`delete_work_package` and `create_time_entry` even when verified -> `deny`)
  - `test_openproject_write_denied_when_draft` (`create_work_package(..., confirm=True)` in `Draft` -> `deny` + logged to `audit/tool-events.jsonl`)
  - `test_two_step_feature_ready_bulk_items_and_stage4_guards` (`update_work_package` `status="Ready"` with `confirm=True` on `New`/`Ready` ledger item when verified -> `force_ask` + logged; `update_work_package` omitting `status` on `In progress` or `Closed` ledger item -> `deny` for T09/T10/T18; `bulk_create_work_packages` with `Feature`/`4` item missing `assignee` -> `deny` for T02; `sprint` or wrong `target_versions` or `assignee="none"` -> `deny` for T12; `bulk_update_work_packages` setting `status="Closed"`/`"In progress"` -> `deny`; `create_subtask` on untracked parent -> `deny`; `add_work_package_comment` when Draft -> `deny`, when Verified -> `force_ask`)
  - `test_disk_sha_drift_and_reviewer_conflict_deny` (draft file edited on disk -> `deny`; `ba_status="Verified – No Changes Required"` + `sm_status="Changes Required"` -> `deny`)

- [ ] **Step 2: Run tests to verify they fail**
  Run: `python -m unittest discover -s scrum-harness/tests -v`
  Expected: FAIL (`ModuleNotFoundError` / `scrum_guard` not yet created).

- [ ] **Step 3: Implement `.agents/hooks/scrum_guard.py` and `.agents/hooks.json`**
  - Resolve `workspace_root` from `payload["workspacePaths"][0]` (fallback `payload["cwd"]`).
  - Normalize paths via `os.path.normcase(os.path.abspath(...))` for Windows case-insensitivity.
  - Implement `evaluate_pre_tool_use(payload)` checking control-plane file protection, selective `force_ask` on `workflow-state.json` verification/preflight edits, strict OpenProject read-only allowlist (`list_*`, `get_*`, `search_*`, `execute_query`), `confirm != true` preview allowance, `delete_*`/out-of-scope write denial, `items[]` inspection on `bulk_create_work_packages`/`bulk_update_work_packages` (matching `project` by `id`/`identifier`/`name`, requiring non-empty `assignee` when `type` is `"Feature"`/`4`), `create_subtask` tracked-parent validation, `sprint`/field-clear/`Product Backlog` guards, `ledger.json` `last_known_status` protection (`In progress`/`Closed` denied even when `status` omitted), Stage-4-only status guard (`"New"`/`1`, `"Ready"`/`3`), positive `authorized_reviewers` provenance from `policies.md`, live disk `sha256` against `verified_doc_sha256`, `ba_status`/`sm_status` conflicts, and `preflight.passed`. Log every `PreToolUse` decision (including `force_ask`) before returning.
  - Implement `record_post_tool_use(payload)` appending compact JSONL records (redacting long descriptions/secrets) to `scrum-harness/audit/tool-events.jsonl`.
  - Create `.agents/hooks.json` invoking `python ./hooks/scrum_guard.py` (relative to `.agents/`, per `hooks.md` Windows `cmd /c` CWD behavior).
  - Initialize empty `audit/tool-events.jsonl` and initial `observability/latest-run.md`.

- [ ] **Step 4: Run tests to verify they pass**
  Run: `python -m unittest discover -s scrum-harness/tests -v`
  Expected: All hook & guard tests PASS.

---

### Task 3: Outbound Microsoft Teams Adapter (`teams-adapter`)

**Files:**
- Create: `.agents/skills/scrum-backlog/scripts/teams_notify.py`
- Modify: `scrum-harness/tests/test_harness.py` (add AC-004 & Review Focus item 5 tests)

**Interfaces:**
- Consumes:
  - Compact summary JSON (`run_id`, `project`, `doc_version`, `draft_path`, `epics`, `features`, `story_count`, `pending_clarifications`, `authorized_reviewers`, `sync_counts`)
  - `TEAMS_WEBHOOK_URL` from `os.environ` or `scrum-harness/.env`
- Produces:
  - `build_card_payload(mode: str, summary: dict) -> dict` (compact MessageCard / AdaptiveCard JSON with inline Epic/Feature/Story summary, blockers, `run_id`, `doc_version`, local draft path, and valid reply keywords)
  - `send_teams_notification(mode: str, summary_path: Path, dry_run: bool, workspace_root: Path) -> dict` returning `{"status": "SENT"|"UNSENT_DRAFT"|"FAILED", "artifact_path": str, "error": str|None}`
  - CLI entrypoint matching `SPEC.md` §4.6

- [ ] **Step 1: Add failing tests for `teams_notify.py` in `scrum-harness/tests/test_harness.py`**
  Add `test_teams_dry_run_and_missing_url_returns_unsent_draft` (AC-004: writes `runs/<run_id>/teams-verification-V1.0.json`, includes `run_id` + `doc_version` + inline feature summary, exits `0` with `UNSENT_DRAFT`) and `test_teams_notify_redacts_webhook_on_error` (Review Focus #5: mocked `urlopen` raising `URLError` with URL string returns `FAILED` and zero occurrence of webhook URL in returned dict or stdout).

- [ ] **Step 2: Run tests to verify new tests fail**
  Run: `python -m unittest discover -s scrum-harness/tests -v`
  Expected: FAIL on new Teams tests.

- [ ] **Step 3: Implement `.agents/skills/scrum-backlog/scripts/teams_notify.py`**
  Use Python 3.12 stdlib (`argparse`, `json`, `os`, `pathlib`, `urllib.request`, `urllib.error`). Load `.env` safely if `TEAMS_WEBHOOK_URL` is not in env, build compact Teams card payload, always save rendered JSON to `scrum-harness/runs/<run_id>/teams-<mode>-<version>.json`, handle `--dry-run` or missing URL with `UNSENT_DRAFT`, and sanitize any exception message so the webhook URL is never leaked.

- [ ] **Step 4: Run tests to verify all tests pass**
  Run: `python -m unittest discover -s scrum-harness/tests -v`
  Expected: All tests PASS.

---

### Task 4: Subagent Specs & Coordinator Skill (`subagent-orchestration`)

**Files:**
- Create: `scrum-harness/agents/backlog-analyst.md`
- Create: `scrum-harness/agents/backlog-reviewer.md`
- Create: `scrum-harness/agents/openproject-sync.md`
- Create: `.agents/skills/scrum-backlog/SKILL.md`
- Modify: `scrum-harness/tests/test_harness.py` (add AC-001 E2E `AGENTS.md` completeness check)

**Interfaces:**
- Consumes: `scrum-harness/knowledge/*`, `scrum-harness/memory/*`, `AI-DLC/scrum-agent-backlog.md`, `.agents/skills/scrum-backlog/scripts/teams_notify.py`
- Produces:
  - 3 self-contained Antigravity `define_subagent` specs (`Name`, `Description`, `EnableWriteTools`, `EnableMCPTools`, `EnableSubagentTools`, `SystemPrompt`)
  - `.agents/skills/scrum-backlog/SKILL.md` coordinator runbook (Step-by-step Stage 4 orchestration: register subagents -> analyst draft -> reviewer gate -> update `workflow-state.json` -> `teams_notify.py` -> reply capture into `runs/<run_id>/teams-reply.md` + authorized reviewer check -> `openproject-sync` live hydration -> `confirm=false` preview -> HITL `confirm=true` two-step sync -> immediate `ledger.json` write -> re-read verify -> sync report + `latest-run.md` + Teams sync card)
  - `test_agents_md_maps_all_harness_files` (AC-001)

- [ ] **Step 1: Add failing `test_agents_md_maps_all_harness_files` to `scrum-harness/tests/test_harness.py`**
  Walk `scrum-harness/` (excluding runtime/local artifacts `scrum-harness/runs/*`, `scrum-harness/audit/sync-reports/*`, `scrum-harness/.env`, and `**/__pycache__/*`), `.agents/hooks*`, `.agents/skills/scrum-backlog/`, and assert every static harness file is referenced in root `AGENTS.md` and `AGENTS.md` is `< 24000` bytes.

- [ ] **Step 2: Create the 3 subagent specs in `scrum-harness/agents/`**
  - `backlog-analyst.md`: Exact `define_subagent` metadata (`EnableWriteTools: true`, `EnableMCPTools: true`, `EnableSubagentTools: false`), read-only OpenProject rules, Section D/E templates (all 10 checks 8.1-8.10, no 8.11, Section 11 DoD, 5 exact stories `AI-01`..`QA-01`), zero invented requirements.
  - `backlog-reviewer.md`: (`EnableWriteTools: false`, `EnableMCPTools: false`, `EnableSubagentTools: false`), independent Section F checklist, Rule A.1 traceability check, `PASS` / `BLOCKED` JSON verdict.
  - `openproject-sync.md`: (`EnableWriteTools: true`, `EnableMCPTools: true`, `EnableSubagentTools: false`), Section I preflight, live OpenProject hydration & human-edit diff (Meadows drift rule, updating `last_known_status` in `ledger.json`), `confirm=false` preview, level-batched `bulk_create_work_packages` / `bulk_update_work_packages` (Epic batch -> immediate `ledger.json` save -> Feature batch -> immediate `ledger.json` save -> Story batch -> immediate `ledger.json` save -> Feature `status="Ready"` batch) with mandatory `list_work_packages` live re-hydration before retrying any interrupted/partially failed batch (T13), post-write re-read verification, `audit/sync-reports/<run_id>.md`, `observability/latest-run.md` (derived from `audit/tool-events.jsonl`), and `teams_notify.py`.

- [ ] **Step 3: Create `.agents/skills/scrum-backlog/SKILL.md`**
  Document the exact E2E workflow including Teams reply capture (`runs/<run_id>/teams-reply.md`), authorized verifier validation (`ba_status`/`sm_status`, T06 conflict blocking, T07 stale version rejection), and exact `define_subagent` + `invoke_subagent` orchestration.

- [ ] **Step 4: Reconcile `AGENTS.md` and run the full test suite**
  Verify every new file is mapped in `AGENTS.md` and run `python -m unittest discover -s scrum-harness/tests -v`.
  Expected: All unit/contract tests (`AC-001`..`AC-005`) PASS.

---

### Task 5: End-to-End POC Verification on Live `Agent Demo` (`AC-006`, `AC-007`, `AC-008`)

**Files:**
- Create (runtime run artifact): `scrum-harness/runs/2026-12-01-agent-demo-poc/`
- Create (runtime report): `scrum-harness/audit/sync-reports/2026-12-01-agent-demo-poc.md`
- Update: `scrum-harness/observability/latest-run.md`

**Interfaces:**
- Exercises the full `scrum-backlog` skill end-to-end against `sample-insurance-agent-brd.md` and live OpenProject `Agent Demo` (`1631`, `44049`–`44061`).

- [ ] **Step 1: Run `backlog-analyst` + `backlog-reviewer` on `sample-insurance-agent-brd.md` (`AC-006`)**
  Verify generated `Product-Backlog-V1.0.md` passes `backlog-reviewer` with all 10 technical checks, no 8.11, Section 11 DoD, and 5 exact stories per Feature.

- [ ] **Step 2: Run `teams_notify.py --mode verification --dry-run` (`AC-004`)**
  Verify compact verification card is generated under `scrum-harness/runs/2026-12-01-agent-demo-poc/` with `UNSENT_DRAFT` status.

- [ ] **Step 3: Simulate BA verification reply (`Verified – No Changes Required`) and run `openproject-sync` preflight + live hydration + `confirm=false` preview against `Agent Demo` (`AC-007`, `AC-008`)**
  Verify `openproject-sync` hydrates `44049`–`44061`, matches all 13 existing items cleanly, proposes **0 duplicate creates**, writes `audit/sync-reports/2026-12-01-agent-demo-poc.md`, updates `memory/ledger.json`, and updates `observability/latest-run.md` from `audit/tool-events.jsonl`.

- [ ] **Step 4: Run final `unittest` suite & `AGENTS.md` audit**
  Run: `python -m unittest discover -s scrum-harness/tests -v`
  Expected: PASS with zero unmapped files and zero errors.

