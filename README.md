# Scrum & Backlog AI Harness (Stage 4 & Stage 4.5)

An Antigravity IDE harness for **Stage 4 (Product Backlog preparation, human verification, and idempotent OpenProject sync)** and **Stage 4.5 (Sprint Planning, Daily Progress Summaries, and Sprint Closure)** with deterministic safety guardrails and Zoho Mail / Microsoft Teams notifications.

---

## 1. First-Time Setup (For the Scrum Master)

> **Why Antigravity on your PC already knows this harness:** All rules ([`AGENTS.md`](AGENTS.md)), safety hooks (`.agents/hooks/`), skills (`scrum-backlog`, `scrum-sprint`), and subagent specs (`scrum-harness/agents/`) live inside this repository and load automatically when you open the folder in Antigravity IDE.

### Option A — Guided Setup (Recommended)
Open this cloned folder in **Antigravity IDE**, open a new chat, and paste this prompt so Antigravity checks your PC, installs/configures `openproject-ce-mcp`, and walks you through any missing credentials:

> *"I just cloned this Scrum & Backlog harness on a new PC. Please follow `README.md` Section 1: (1) check Python (`>= 3.12`), (2) check if `scrum-harness/.env` exists and create it from `.env.example` (ask me for Zoho Mail credentials), (3) check if `openproject-ce-mcp` is installed (run `pip install openproject-ce-mcp` if missing) and check if `openproject` is configured in `%USERPROFILE%\.gemini\config\mcp_config.json` — if missing, ask me for my `OPENPROJECT_API_TOKEN` and add the `openproject` entry from `README.md` Option B Step 3 to `mcp_config.json` automatically, (4) check if my name and email are in `scrum-harness/knowledge/policies.md` under `authorized_reviewers`, and (5) run `python -m unittest discover -s scrum-harness/tests -v` to verify everything passes."*

### Option B — Manual Setup Steps
1. **Clone the repository** and open the folder in **Antigravity IDE**:
   ```powershell
   git clone https://github.com/Shreyash146/Scrum-AI-Harness.git
   cd Scrum-AI-Harness
   ```
2. **Configure local credentials** (never commit `.env` — it is gitignored):
   ```powershell
   Copy-Item scrum-harness\.env.example scrum-harness\.env
   ```
   Open `scrum-harness/.env` and fill in:
   - **Zoho Mail (SMTP/IMAP):** `ZOHO_SMTP_USER`, `ZOHO_SMTP_PASS` (use a Zoho App Password if 2FA is enabled), and `ZOHO_NOTIFY_TO` (comma-separated recipients). Default hosts are `smtp.zoho.in:465` and `imap.zoho.in:993`.
   - **Microsoft Teams (optional):** `TEAMS_WEBHOOK_URL` if using Teams cards.
3. **Install & configure OpenProject MCP (`openproject-ce-mcp`):**
   ```powershell
   pip install openproject-ce-mcp
   ```
   Add the `openproject` server to `%USERPROFILE%\.gemini\config\mcp_config.json` (get your API token in OpenProject under **My Account → Access Tokens**, then reload Antigravity):
   ```json
   {
     "mcpServers": {
       "openproject": {
         "command": "openproject-ce-mcp",
         "args": [],
         "env": {
           "OPENPROJECT_BASE_URL": "https://project.techvgi.com",
           "OPENPROJECT_API_TOKEN": "<YOUR_OPENPROJECT_API_TOKEN>",
           "OPENPROJECT_READ_PROJECTS": "*",
           "OPENPROJECT_WRITE_PROJECTS": "*",
           "OPENPROJECT_ENABLE_PROJECT_WRITE": "false",
           "OPENPROJECT_ENABLE_MEMBERSHIP_WRITE": "false",
           "OPENPROJECT_ENABLE_VERSION_WRITE": "false",
           "OPENPROJECT_ENABLE_BOARD_WRITE": "false",
           "OPENPROJECT_ENABLE_MEETING_WRITE": "false"
         }
       }
     }
   }
   ```
   *(If `openproject-ce-mcp` is not on your `PATH`, set `"command"` to the full path of `openproject-ce-mcp.exe`, e.g. `%APPDATA%\Python\Python312\Scripts\openproject-ce-mcp.exe`.)*
4. **Verify your reviewer entry** in [`scrum-harness/knowledge/policies.md`](scrum-harness/knowledge/policies.md):
   - Ensure your **Name**, **Role** (`Scrum Master`), OpenProject **Identifier**, and **Email(s)** are listed in both the `authorized_reviewers` table and JSON block.
   - Only replies from emails listed in `authorized_reviewers` can unlock OpenProject writes.
5. **Run the verification tests** to confirm your environment is healthy:
   ```powershell
   python -m unittest discover -s scrum-harness/tests -v
   ```

---

## 2. Day-to-Day Usage (Prompts for Antigravity Chat)

### Stage 4 — Product Backlog Preparation & OpenProject Sync
1. **Add the approved BRD/PRD** to [`scrum-harness/knowledge/sources/`](scrum-harness/knowledge/sources/).
2. **Draft & send for verification:**
   > *"Run Stage 4 backlog preparation for project `<Project Name>` using `<source-file.md>` and send verification email."*
   - Generates `Product-Backlog-V1.0.md` (`Epic -> Feature -> 5 execution stories: AI-01, DEV-01, DEV-02, REV-01, QA-01`), runs an independent review, and emails the verification request via Zoho Mail.
3. **Human Review (in Zoho Mail):**
   - Reply on the thread with one of the exact keywords:
     - `Verified – No Changes Required` (unlocks OpenProject sync)
     - `Changes Required` (with specific Epic/Feature feedback -> generates `V1.1` on the same thread)
     - `Clarification Required` (lists open questions)
4. **Check replies & sync to OpenProject:**
   > *"Check Zoho Mail verification replies for the latest run and sync to OpenProject."*
   - Runs live OpenProject preflight, shows a `confirm: false` preview, then asks for your confirmation before creating/updating work packages (`New` -> `Ready` for Features).

---

### Stage 4.5 — Sprint Planning, Daily Summaries & Closure
1. **Pre-Planning Proposal:**
   > *"Prepare a Sprint planning proposal for project `<Project Name>` for `<Sprint Name>` and send it for approval."*
   - Proposes candidate `Ready` Features and stories and emails the SM/Team Lead for approval.
2. **Approve & Sync Sprint:**
   - Reply on the Zoho Mail thread with `Approved – Sprint Plan` (or `Changes Required`).
   > *"Check Sprint approval replies and sync `<Sprint Name>` in `<Project Name>` to OpenProject."*
3. **Daily Sprint Summary:**
   > *"Generate and send the daily Sprint progress summary for `<Project Name>` `<Sprint Name>`."*
   - Re-reads live OpenProject Sprint status, counts, blockers, and sends a threaded daily summary email.
4. **Sprint Closure:**
   > *"Prepare the Sprint closure report for `<Project Name>` `<Sprint Name>`."*

---

## 3. Useful Scripts & Utilities

- **Zoho Mail Adapter (Stage 4):** `.agents/skills/scrum-backlog/scripts/zoho_notify.py`
  - Poll replies manually:
    ```powershell
    python .agents/skills/scrum-backlog/scripts/zoho_notify.py --check-replies --run-id <run_id>
    ```
  - Use `--dry-run` on any send command to preview the email locally without sending (`UNSENT_DRAFT`).
- **Zoho Mail Adapter (Stage 4.5):** `.agents/skills/scrum-sprint/scripts/sprint_notify.py`
- **QMS Word (`.docx`) Generator:** `.agents/skills/scrum-backlog/scripts/qms_docx.py` (converts Markdown backlog/sprint deliverables into branded VishwaGuru QMS `.docx` files).
- **Latest Run Scorecard:** [`scrum-harness/observability/latest-run.md`](scrum-harness/observability/latest-run.md)

---

## 4. Built-in Guardrails (What the Harness Enforces)

- **No OpenProject writes without human approval:** `.agents/hooks/scrum_guard.py` blocks `confirm: true` OpenProject mutations unless the latest document SHA-256 matches an authorized reviewer's `Verified – No Changes Required` reply and preflight passes.
- **Zero Invention:** Missing business rules, ACs, or SLOs are flagged as `Pending Clarification` rather than guessed.
- **Active work is protected:** `In progress` and `Closed` work packages are never overwritten, moved, or deleted.
- **Full audit trail:** Tool decisions, OpenProject syncs, and Zoho Mail events are logged in `scrum-harness/audit/`.

---

## 5. Adapting the Harness to Your Feedback (Self-Improving Loop)

You do **not** need to remember any special command: Antigravity is configured to **proactively ask you (HITL)** whenever you correct an output, request a template/email/workflow tweak, or finish a Stage 4 / Stage 4.5 run — and if you approve, it runs the **Harness² (`scrum-improve`)** loop automatically:
1. Proposes the minimal edit across the harness files/scripts.
2. Probes it with `python -m unittest discover -s scrum-harness/tests -v`.
3. Logs the adopted lesson in [`scrum-harness/memory/improvements.md`](scrum-harness/memory/improvements.md) while keeping all Stage 4/4.5 guardrails intact.

*(You can also trigger it directly anytime by saying: `"Adopt this feedback into the harness: <your change>"`.)*

---

## 6. Key Reference Files

- [`AGENTS.md`](AGENTS.md) — Control-plane rules, subagents, and full file map
- [`scrum-harness/knowledge/policies.md`](scrum-harness/knowledge/policies.md) — Authorized reviewers and Stage 4 rules
- [`AI-DLC/scrum-agent-backlog.md`](AI-DLC/scrum-agent-backlog.md) — Stage 4 specification
- [`AI-DLC/scrum-agent-sprint.md`](AI-DLC/scrum-agent-sprint.md) — Stage 4.5 specification

