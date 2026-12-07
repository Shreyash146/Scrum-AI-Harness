# Settled Harness Decisions

## 1. V1 POC Channel Override: Microsoft Teams Webhook + Local `runs/` Artifacts
- **Decision:** Replace Zoho Mail and Company Shared Drive with a Microsoft Teams Workflows Incoming Webhook (`.agents/skills/scrum-backlog/scripts/teams_notify.py`) and local versioned run directories (`scrum-harness/runs/<run_id>/`).
- **Rationale:** Enables immediate V1 POC execution inside Antigravity IDE without external Zoho/Drive MCP dependencies, while keeping a clean seam for V2 connectors.
- **Constraint:** Stage 4 Rule A.12 still applies strictly — if `TEAMS_WEBHOOK_URL` is absent or `--dry-run` is passed, `teams_notify.py` must write the staged card JSON and report `UNSENT_DRAFT`, never claiming a message was sent.

## 2. Live OpenProject Schema & Write Contract Quirks (`agent-demo` / CE MCP)
- **Decision:** Pin live OpenProject MCP behavior in `scrum-harness/knowledge/openproject-schema.json` (global index pointing to per-project caches at `scrum-harness/knowledge/projects/<identifier>.json`) rather than guessing field names or IDs.
- **Settled Quirks:**
  - **User Story Type Name:** Exact type string is `"User story"` (`id: 6`), **not** `"Story"`.
  - **Version Field:** Use `target_versions: ["Product Backlog"]` (`schema_key: targetVersions`, `id: 407` on `agent-demo`), and never pass both `version` and `target_versions` in a single write call.
  - **Two-Step Feature Creation:** `create_work_package` and `bulk_create_work_packages` do not accept `status` (new items start as `New`). New Features must be created first with `confirm: true`, persisted to `ledger.json`, and then transitioned to `status: "Ready"` via `update_work_package` / `bulk_update_work_packages`.
  - **Preview Before Write:** Always run `confirm: false` preview before any `confirm: true` write.

## 3. `ledger.json` Is an Index Cache Only (Meadows Drift Rule)
- **Decision:** Treat `scrum-harness/memory/ledger.json` strictly as a mapping cache (`doc_ref <-> openproject_id`), never as the source of truth for current OpenProject work-package status or ownership.
- **Rationale:** Humans can edit work packages directly in OpenProject (`In progress`, `Closed`, renamed subjects, reassigned leads, sprint assignments).
- **Constraint:** `openproject-sync` must re-hydrate live OpenProject items via `list_work_packages` / `get_work_package` before diffing, syncing, or retrying any partial batch, updating `last_known_status` in `ledger.json` so `scrum_guard.py` blocks overwrites of `In progress` or `Closed` items (`T09`/`T10`/`T18`).

## 4. Deterministic HITL `force_ask` Gate & Single `workflow-state.json` Writer
- **Decision:** Enforce Stage 4 readiness invariants deterministically in `.agents/hooks/scrum_guard.py` (`PreToolUse` / `PostToolUse`) outside LLM memory, and restrict `scrum-harness/memory/workflow-state.json` writes exclusively to the coordinator (`scrum-backlog` skill).
- **Rationale:** Prevents stale approvals, unauthorized reviewers, silent self-bypass, and unverified OpenProject writes.
- **Constraint:** `scrum_guard.py` emits `"force_ask"` (never `"ask"`) on `workflow-state.json` edits transitioning to `Verified Latest Version` or modifying `verification.*` / `preflight.passed`, and on positively verified `confirm: true` OpenProject mutations (`authorized_reviewers` verified + live disk SHA-256 matched + `preflight.passed == true`). `delete_*`, out-of-scope tools, and hook self-edits are unconditionally denied.

## 5. Stage 4 Feature Template Boundaries
- **Decision:** Retain exact Section E structure (`8.1`–`8.10` + `11. Feature Definition of Done`) and D2/D4 5-story standard (`AI-01`, `DEV-01`, `DEV-02`, `REV-01`, `QA-01`).
- **Constraint:** Never add an `8.11` section (`T14`) and never invent sections `9` or `10`.

## 6. 12-Project Schema Split & Active-Run `ledger.json` Convention
- **Decision:** Store global OpenProject metadata in `scrum-harness/knowledge/openproject-schema.json` and per-project versions/memberships across 12 projects in `scrum-harness/knowledge/projects/<identifier>.json`. Keep `scrum-harness/memory/ledger.json` as the single active-run index cache read directly by `.agents/hooks/scrum_guard.py`.
- **Rationale:** Splitting per-project caches prevents context bloat when supporting all 12 OpenProject projects, while keeping `ledger.json` as a single active-run file preserves hook compatibility without `scrum_guard.py` churn.
- **Constraint:** Both `openproject-schema.json` and `scrum-harness/knowledge/projects/<identifier>.json` are caches only and must be re-verified live during Section I preflight; switching target projects must re-hydrate `ledger.json` from live OpenProject.

## 7. Dual Audit Trail & Deterministic Observability
- **Decision:** Separate per-tool hook logging from per-run sync summaries and derive human-readable observability deterministically:
  - `scrum-harness/audit/tool-events.jsonl` logs every tool call with `actor` and redacted `action_summary` (including `bulk_*` item counts/IDs).
  - `scrum-harness/audit/sync-events.jsonl` appends 1 structured JSONL summary per preflight/sync run linked to `scrum-harness/audit/sync-reports/<run_id>.md`.
  - `scrum-harness/observability/refresh_latest_run.py` deterministically regenerates `scrum-harness/observability/latest-run.md`.
- **Rationale:** Preserves low-level hook accountability alongside high-level run reconciliation without manual markdown drift.

## 8. Stage 4.5 Multi-Project Sprint Management, Zoho Mail & QMS `.docx` Deliverables
- **Decision:** Support all `30` active OpenProject projects (hydrated under `scrum-harness/knowledge/projects/<identifier>.json`) in Stage 4.5 (`scrum-sprint`), tracking per-project Sprint state under `scrum-harness/memory/sprint-state.json` (`projects[<identifier>]`) alongside the top-level active pointer.
- **HITL Prompts:** Phases 1–4 prompt via `ask_question` for **Project** and **Sprint** (from live `list_sprints`), and Phase 3 (`Daily Progress & Blocker Summary`) additionally prompts for **Date** (`Today`, `Yesterday`, or custom `YYYY-MM-DD` via `Other`) and includes a date-scoped `Changes on <date>` activity delta.
- **Channel & Deliverable Format:** Deliver Stage 4.5 notifications over Zoho Mail (`sprint_notify.py` -> `zoho_notify.py`) with per-date daily artifacts (`email-sprint-daily-<date>.json`), cross-day/cross-run thread anchoring (`In-Reply-To`), `https://www.project.techvgi.com` URLs, and VishwaGuru QMS `.docx` attachments (`qms_docx.py`) using `Vishwaguru Infotech Logo.png` and status-badge styling.
- **Observability:** `scrum-harness/observability/refresh_latest_run.py` includes a `Stage 4.5 Multi-Project Sprint Status` section in `latest-run.md`.

