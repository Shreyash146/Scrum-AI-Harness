---
name: scrum-sprint
description: Orchestrates Stage 4.5 Agentic SDLC Sprint Planning & Management — pre-planning backlog proposal, SM/Team Lead Zoho Mail approval gate, OpenProject Sprint assignment, daily progress/blocker summaries, and Sprint closure reporting.
---

# Stage 4.5 Sprint Planning & Management Coordinator

**Process Authority:** [`AI-DLC/scrum-agent-sprint.md`](../../../AI-DLC/scrum-agent-sprint.md) (Section 4.5)  
**Sprint Mail Adapter:** [`scripts/sprint_notify.py`](scripts/sprint_notify.py)

---

## Coordinator Guardrails
1. **Exclusive `sprint-state.json` Writer:** Only this coordinator updates `scrum-harness/memory/sprint-state.json` (both the active top-level pointer and `projects[<identifier>]` for multi-project tracking).
2. **All-Project Discovery & On-Demand Hydration:** Before prompting for a project, use `openproject-schema.json` (refreshing active projects via `list_projects` if a project is missing or newly created) and verify the target Sprint via `list_sprints` / `get_sprint`. If a selected project has `"project_file": null`, hydrate `scrum-harness/knowledge/projects/<identifier>.json` on demand from live `list_versions` + `list_project_memberships` and update its `"project_file"` pointer in `openproject-schema.json`.
3. **Sprint Creation in UI:** The Scrum Master creates the target Sprint in OpenProject UI first; `sprint-planner` verifies it via `list_sprints` / `get_sprint`.
4. **Approval Gate:** Associating work packages with a Sprint requires `Approved – Sprint Plan` from an authorized `Scrum Master` / `Team Lead` in `scrum-harness/knowledge/policies.md` **and** IDE `force_ask` confirmation.
5. **Limits (§4.5):** Never invent story points, commitments, or assignments; never mark incomplete work as `Closed`.

---

## 4-Phase Orchestration

### Phase 1: Pre-Planning (`Before Sprint Planning`)
1. **HITL Project & Sprint Prompt (`ask_question`):** Ask which OpenProject **Project** (all active projects from `openproject-schema.json`, refreshed from `list_projects` if needed) and which **Sprint** (from live `list_sprints`) to plan.
2. Register `sprint-planner` and `sprint-sync` via `define_subagent` from `scrum-harness/agents/sprint-*.md`.
3. Invoke `sprint-planner` (`mode: "pre_planning"`, passing `project` and `sprint`) to verify the Sprint in OpenProject, read `Ready` Features & `New` stories in `Product Backlog`, and write `scrum-harness/runs/<sprint_run_id>/Sprint-Plan-V1.0.md`.
4. Update `sprint-state.json` (`projects[<identifier>]` and active pointer → `Sent for Sprint Approval`) and run:
   ```powershell
   python .agents/skills/scrum-sprint/scripts/sprint_notify.py --mode sprint-plan --run-id <sprint_run_id> --project "<project>" --sprint "<sprint_name>" --summary-file scrum-harness/runs/<sprint_run_id>/sprint-summary.json
   ```

### Phase 2: Post-Planning (`Sprint Assignment & Kickoff`)
1. **HITL Project & Sprint Confirmation (`ask_question`):** If multiple projects are active in `sprint-state.json`, ask which **Project** and **Sprint** to sync/kick off.
2. Poll replies via `zoho_notify.py --check-replies --run-id <sprint_run_id>` and verify `- **Authorized:** Yes` + `Approved – Sprint Plan` (or handle `Changes Required` -> `V1.1` on the same thread).
3. Update `sprint-state.json` (`projects[<identifier>]` → `Sprint Plan Approved`).
4. Invoke `sprint-sync` to run `confirm: false` preview -> `confirm: true` `bulk_update_work_packages` (`force_ask`) -> live re-read verification -> `sprint-ledger.json` & `sync-reports/<sprint_run_id>.md`.
5. Update `sprint-state.json` (`projects[<identifier>]` → `Sprint Active`) and send `--mode sprint-kickoff` on the same Zoho Mail thread.

### Phase 3: During Sprint (`Daily Progress & Blocker Summary`)
1. **HITL Project, Sprint & Date Prompt (`ask_question`):** Before generating any daily report, always ask the user via `ask_question`:
   - **Project:** Which OpenProject project to report on — list `(Recommended) <active sprint-state project>` first followed by all active projects from `scrum-harness/knowledge/openproject-schema.json` (refresh from `list_projects` if needed; `Other` lets the user specify any other project).
   - **Sprint:** Which Sprint (if the selected project has multiple active/recent sprints in `list_sprints`; otherwise auto-select its single `Active` sprint).
   - **Date:** Which date they want the report for, with options:
     - `(Recommended) Today (<YYYY-MM-DD>)`
     - `Yesterday (<YYYY-MM-DD>)`
     *(The `ask_question` UI automatically provides the "Other" option for a custom `YYYY-MM-DD` date.)*
2. Invoke `sprint-planner` (`mode: "daily_summary"`, passing `project`, `sprint`, and `report_date`) to read live Sprint statuses + date-scoped `updated_at` activity deltas and write `daily-<report_date>.md`.
3. Update `sprint-summary.json` (`date`, `daily_report_path`, `status_counts`, `metrics`, `daily_changes_summary`) and send `--mode sprint-daily` via `sprint_notify.py`.

### Phase 4: At Sprint Completion (`Sprint Closure Report`)
1. **HITL Project & Sprint Prompt (`ask_question`):** Ask which OpenProject **Project** and **Sprint** (from `list_sprints`) to close out.
2. Invoke `sprint-planner` (`mode: "sprint_closure"`, passing `project` and `sprint`) to consolidate completed vs. incomplete work packages into `Sprint-Closure-Report.md` (never closing incomplete work).
3. Update `sprint-state.json` (`projects[<identifier>]` → `Closure Draft Sent`) and send `--mode sprint-closure` on the same Zoho Mail thread.

### Proactive Self-Improvement Check (HITL)
After completing any Sprint phase or handling a `Changes Required` reply, proactively ask the user if they want any workflow, email format, or template adjustment permanently adopted via `.agents/skills/scrum-improve/SKILL.md`.

