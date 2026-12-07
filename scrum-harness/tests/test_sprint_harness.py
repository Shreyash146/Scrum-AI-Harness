"""Contract and adapter tests for Stage 4.5 Sprint Planning & Management."""

from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]


class SprintHarnessTests(unittest.TestCase):
    def _load_sprint_notify(self):
        script_path = REPO_ROOT / ".agents" / "skills" / "scrum-sprint" / "scripts" / "sprint_notify.py"
        self.assertTrue(script_path.is_file(), "Missing sprint_notify.py")
        spec = importlib.util.spec_from_file_location("sprint_notify", script_path)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_sprint_artifacts_and_state_schema_exist(self) -> None:
        self.assertTrue((REPO_ROOT / "AI-DLC" / "scrum-agent-sprint.md").is_file())
        skill_text = (REPO_ROOT / ".agents" / "skills" / "scrum-sprint" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("ask_question", skill_text)
        self.assertIn("Project", skill_text)
        self.assertIn("Today", skill_text)
        self.assertIn("Yesterday", skill_text)
        self.assertTrue((REPO_ROOT / "scrum-harness" / "agents" / "sprint-planner.md").is_file())
        self.assertTrue((REPO_ROOT / "scrum-harness" / "agents" / "sprint-sync.md").is_file())
        state = json.loads((REPO_ROOT / "scrum-harness" / "memory" / "sprint-state.json").read_text(encoding="utf-8"))
        self.assertIn(state["state"], state["allowed_states"])
        self.assertIn("Sprint Plan Approved", state["allowed_states"])
        ledger = json.loads((REPO_ROOT / "scrum-harness" / "memory" / "sprint-ledger.json").read_text(encoding="utf-8"))
        self.assertIn("committed_work_packages", ledger)

    def test_sprint_notify_dry_run_and_same_thread_lifecycle(self) -> None:
        sn = self._load_sprint_notify()
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            run_id = "2026-12-04-sprint-1"
            run_dir = ws / "scrum-harness" / "runs" / run_id
            run_dir.mkdir(parents=True)
            summary_path = run_dir / "sprint-summary.json"
            summary_path.write_text(
                json.dumps({
                    "candidate_items": ["44092: FT-01 (5 stories)"],
                    "plan_path": f"scrum-harness/runs/{run_id}/Sprint-Plan-V1.0.md",
                    "sprint_goal": "Complete Travel Agent Onboarding",
                    "committed_features": 1,
                    "committed_stories": 5,
                    "status_counts": {"New": 2, "In progress": 2, "Closed": 1},
                    "blockers": ["None"],
                    "completed_count": 4,
                    "incomplete_items": ["44122: QA-01"],
                    "closure_report_path": f"scrum-harness/runs/{run_id}/Sprint-Closure-Report.md",
                }),
                encoding="utf-8",
            )

            with mock.patch.dict(os.environ, {}, clear=True):
                dry = sn.send_sprint_notification(
                    mode="sprint-plan",
                    summary_path=summary_path,
                    dry_run=True,
                    workspace_root=ws,
                    run_id=run_id,
                    project="Agent Demo",
                    sprint_name="Sprint 1",
                )
            self.assertEqual(dry["status"], "UNSENT_DRAFT")

            (ws / "scrum-harness" / ".env").write_text(
                "ZOHO_SMTP_HOST=smtp.zoho.in\n"
                "ZOHO_SMTP_PORT=465\n"
                "ZOHO_SMTP_USER=bot@techvishwaguru.com\n"
                "ZOHO_SMTP_PASS=secret_pw\n"
                "ZOHO_NOTIFY_TO=shreyashj@techvgi.com\n",
                encoding="utf-8",
            )
            fake_smtp = mock.MagicMock()
            with mock.patch("smtplib.SMTP_SSL") as smtp_cls:
                smtp_cls.return_value.__enter__.return_value = fake_smtp
                p_res = sn.send_sprint_notification(
                    mode="sprint-plan",
                    summary_path=summary_path,
                    dry_run=False,
                    workspace_root=ws,
                    run_id=run_id,
                    project="Agent Demo",
                    sprint_name="Sprint 1",
                )
                self.assertEqual(p_res["status"], "SENT")
                root_mid = p_res["message_id"]

                for mode in ("sprint-kickoff", "sprint-daily", "sprint-closure"):
                    res = sn.send_sprint_notification(
                        mode=mode,
                        summary_path=summary_path,
                        dry_run=False,
                        workspace_root=ws,
                        run_id=run_id,
                        project="Agent Demo",
                        sprint_name="Sprint 1",
                    )
                    self.assertEqual(res["status"], "SENT")
                    msg = fake_smtp.send_message.call_args.args[0]
                    self.assertEqual(msg["In-Reply-To"], root_mid)
                    self.assertTrue(msg["Subject"].startswith("Re: Action Required: Sprint Planning Proposal"))

    def test_qms_docx_generates_valid_company_branded_docx(self) -> None:
        import zipfile
        qms_path = REPO_ROOT / ".agents" / "skills" / "scrum-backlog" / "scripts" / "qms_docx.py"
        self.assertTrue(qms_path.is_file(), "Missing qms_docx.py")
        spec = importlib.util.spec_from_file_location("qms_docx", qms_path)
        assert spec and spec.loader
        qms = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(qms)

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            md = ws / "Sprint-Plan-V1.0.md"
            md.write_text("# Sprint 1 Plan\n\n| ID | Status |\n|---|---|\n| 44092 | Closed |\n| 44093 | On hold |\n\n> Carryover note\n\n- [ ] Ready\n", encoding="utf-8")
            out = qms.convert_markdown_to_qms_docx(
                md_path=md,
                doc_type="sprint-plan",
                project="Agent Demo",
                version="V1.0",
                status="Sent for Sprint Approval",
                workspace_root=REPO_ROOT,
            )
            self.assertTrue(out.is_file())
            with zipfile.ZipFile(out) as zf:
                names = set(zf.namelist())
                self.assertIn("word/document.xml", names)
                self.assertIn("word/header1.xml", names)
                self.assertIn("word/footer1.xml", names)
                self.assertIn("word/media/image1.png", names)
                doc_text = zf.read("word/document.xml").decode("utf-8")
                self.assertIn("QMS-WP-SC-002-SP", doc_text)
                self.assertIn("VishwaGuru Infotech Pvt. Ltd.", doc_text)
                self.assertIn("DCFCE7", doc_text)
                self.assertIn("FEE2E2", doc_text)
                ftr_text = zf.read("word/footer1.xml").decode("utf-8")
                self.assertIn("CONFIDENTIAL", ftr_text)

    def test_multi_project_state_schema_and_daily_email_formatting(self) -> None:
        state = json.loads((REPO_ROOT / "scrum-harness" / "memory" / "sprint-state.json").read_text(encoding="utf-8"))
        self.assertIn("projects", state)
        self.assertIn("agent-demo", state["projects"])
        self.assertIn("vgcares-global", state["projects"])

        schema = json.loads((REPO_ROOT / "scrum-harness" / "knowledge" / "openproject-schema.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(schema.get("projects", {})), 30)
        for ident, entry in schema.get("projects", {}).items():
            self.assertTrue(entry.get("project_file"), f"Missing project_file for {ident}")
            self.assertTrue((REPO_ROOT / entry["project_file"]).is_file(), f"Missing file for {ident}")

        planner_text = (REPO_ROOT / "scrum-harness" / "agents" / "sprint-planner.md").read_text(encoding="utf-8")
        self.assertIn("get_work_package_activities", planner_text)
        self.assertIn("Changes on", planner_text)

        sn = self._load_sprint_notify()
        subj, body = sn._format_sprint_email(
            mode="sprint-daily",
            run_id="2026-12-03-vgcares-global-sprint-34",
            project="VGCares Global",
            sprint_name="Sprint 34",
            version="V1.0",
            summary={
                "date": "2026-12-03",
                "openproject_url": "https://www.project.techvgi.com/projects/vgcares-global",
                "status_counts": {"New": 23, "Closed": 5},
                "metrics": {"Story Points": 10, "Done": "23%"},
                "daily_changes_summary": ["#43844 created"],
                "blockers": ["#41975 On hold"],
            },
        )
        self.assertIn("VGCares Global | Sprint 34", subj)
        self.assertIn("Status Breakdown:", body)
        self.assertIn("  - New: 23", body)
        self.assertIn("OpenProject Sprint: https://www.project.techvgi.com/projects/vgcares-global", body)
        self.assertIn("Sprint Metrics: Story Points: 10, Done: 23%", body)
        self.assertIn("Changes on 2026-12-03 (1):", body)

    def test_per_date_daily_artifact_cross_day_threading_and_scorecard(self) -> None:
        sn = self._load_sprint_notify()
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            run1 = ws / "scrum-harness" / "runs" / "2026-12-03-vgcares-sprint-34"
            run2 = ws / "scrum-harness" / "runs" / "2026-12-04-vgcares-sprint-34"
            run1.mkdir(parents=True)
            run2.mkdir(parents=True)
            (ws / "scrum-harness" / ".env").write_text(
                "ZOHO_SMTP_HOST=smtp.zoho.in\n"
                "ZOHO_SMTP_PORT=465\n"
                "ZOHO_SMTP_USER=bot@techvishwaguru.com\n"
                "ZOHO_SMTP_PASS=secret_pw\n"
                "ZOHO_NOTIFY_TO=shreyashj@techvgi.com\n",
                encoding="utf-8",
            )
            (run1 / "sprint-summary.json").write_text(
                json.dumps({"project": "VGCares Global", "sprint": "Sprint 34", "date": "2026-12-03", "status_counts": {"New": 1}}),
                encoding="utf-8",
            )
            (run2 / "sprint-summary.json").write_text(
                json.dumps({"project": "VGCares Global", "sprint": "Sprint 34", "date": "2026-12-04", "status_counts": {"Closed": 1}}),
                encoding="utf-8",
            )
            fake_smtp = mock.MagicMock()
            with mock.patch("smtplib.SMTP_SSL") as smtp_cls:
                smtp_cls.return_value.__enter__.return_value = fake_smtp
                res1 = sn.send_sprint_notification(
                    mode="sprint-daily",
                    summary_path=run1 / "sprint-summary.json",
                    dry_run=False,
                    workspace_root=ws,
                    run_id="2026-12-03-vgcares-sprint-34",
                    project="VGCares Global",
                    sprint_name="Sprint 34",
                )
                self.assertTrue(res1["artifact_path"].endswith("email-sprint-daily-2026-12-03.json"))
                res2 = sn.send_sprint_notification(
                    mode="sprint-daily",
                    summary_path=run2 / "sprint-summary.json",
                    dry_run=False,
                    workspace_root=ws,
                    run_id="2026-12-04-vgcares-sprint-34",
                    project="VGCares Global",
                    sprint_name="Sprint 34",
                )
                self.assertTrue(res2["artifact_path"].endswith("email-sprint-daily-2026-12-04.json"))
                msg2 = fake_smtp.send_message.call_args.args[0]
                self.assertEqual(msg2["In-Reply-To"], res1["message_id"])

        latest_mod_path = REPO_ROOT / "scrum-harness" / "observability" / "refresh_latest_run.py"
        spec = importlib.util.spec_from_file_location("refresh_latest_run", latest_mod_path)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out = mod.generate_latest_run(REPO_ROOT)
        text = out.read_text(encoding="utf-8")
        self.assertIn("Stage 4.5 Multi-Project Sprint Status", text)
        self.assertIn("vgcares-global", text)


if __name__ == "__main__":
    unittest.main()

