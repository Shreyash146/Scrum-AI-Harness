---
name: scrum-improve
description: >-
  Self-improvement workflow for the Scrum & Backlog Harness using Harness²
  (Propose-Probe-Compose + persistent improvement memory). Use when the Scrum
  Master or developer gives feedback, requests a workflow/template/script
  change, or hits a recurring error or friction point.
---

# Scrum Harness Self-Improvement (`Harness²` Loop)

This skill applies the **Harness²** recursive harnessing methodology (**Propose → Probe → Compose** + persistent **Harnessing-level recursion**) to safely adapt this harness to Scrum Master feedback without breaking Stage 4 / Stage 4.5 governance or `scrum_guard.py` invariants.

---

## 1. Map Feedback to the 8 Editable Harness Components

| Harness² Component | Repo Files in This Harness | Edit Policy |
|---|---|---|
| **1. System Prompt** | `AGENTS.md` | Keep `< 24,000` bytes; keep E2E file map 100% synced |
| **2. Guardrails** | `scrum-harness/knowledge/policies.md`, `.agents/hooks/scrum_guard.py` | `policies.md` requires `force_ask`; `scrum_guard.py` / `hooks.json` are hook-denied for automated edits (propose diff for human review) |
| **3. Memory** | `scrum-harness/memory/improvements.md`, `scrum-harness/memory/decisions.md` | Append-only improvement & decision records |
| **4. Skills** | `.agents/skills/scrum-backlog/SKILL.md`, `.agents/skills/scrum-sprint/SKILL.md`, `.agents/skills/scrum-improve/SKILL.md` | Update workflow steps, prompts, or gates |
| **5. Tool Guidance** | `README.md`, `AGENTS.md` | Clarify CLI flags, MCP setup, and user prompts |
| **6. Scripts** | `.agents/skills/scrum-backlog/scripts/*.py`, `.agents/skills/scrum-sprint/scripts/*.py`, `scrum-harness/observability/refresh_latest_run.py` | Add unit tests in `scrum-harness/tests/` for every script change |
| **7. Subagents** | `scrum-harness/agents/*.md` | Update `backlog-analyst`, `backlog-reviewer`, `openproject-sync`, `sprint-planner`, `sprint-sync` contracts |
| **8. Plugins / MCP** | `%USERPROFILE%\.gemini\config\mcp_config.json`, `scrum-harness/knowledge/openproject-schema.json` | Never store secrets in repo; keep schema caches non-authoritative |

---

## 2. Propose → Probe → Compose Workflow

### Step 1: Capture & Diagnose
1. Read the Scrum Master's suggestion or inspect the failure evidence (`scrum-harness/audit/tool-events.jsonl`, `mail-events.jsonl`, `sync-events.jsonl`, or `scrum-harness/runs/<run_id>/`).
2. Check [`scrum-harness/memory/improvements.md`](../../../scrum-harness/memory/improvements.md) and [`scrum-harness/memory/decisions.md`](../../../scrum-harness/memory/decisions.md) to avoid reverting settled governance rules (`Rule A.1` Zero Invention, HITL approval gates, active work protection).

### Step 2: Propose
Identify the minimal set of Harness² components to update:
- **General vs. Domain-specific:** Decide whether the change belongs in global rules (`AGENTS.md`), a specific skill/subagent (`SKILL.md`, `agents/*.md`), a script (`*.py`), or user docs (`README.md`).
- If the change touches `.agents/hooks/scrum_guard.py` or `.agents/hooks.json`, **do not** attempt to edit them automatically — present the exact proposed diff to the user for manual approval.

### Step 3: Probe
Before finalizing:
1. If modifying a script or formatting rule, write or update a targeted `unittest` in `scrum-harness/tests/test_harness.py` or `test_sprint_harness.py` (or run a `--dry-run` check).
2. Run the full harness test suite:
   ```powershell
   python -m unittest discover -s scrum-harness/tests -v
   ```
   Verify all tests pass (including `test_agents_md_maps_all_harness_files` and `AGENTS.md < 24,000 bytes`).

### Step 4: Compose & Retain (Harnessing-Level Recursion)
1. Apply the verified edits cleanly.
2. Append a new `IMP-XXX` row to [`scrum-harness/memory/improvements.md`](../../../scrum-harness/memory/improvements.md) recording:
   - Date, trigger/feedback, target component(s), probe/test evidence, and `Adopted` status.
3. Summarize the change for the user and remind them to `git commit` & `git push` so the improvement is shared across the team.

