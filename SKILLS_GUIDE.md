# Skills Guide

Human quick-reference for the **435 skills** installed in this repository ([`.agents/skills/`](.agents/skills)) and globally (`~/.gemini/config/skills/` and `~/.agents/skills/`).

---

## How Skills Work

- **Automatic progressive disclosure:** Agents only load skill names and short descriptions at startup, then read a skill's full `SKILL.md` only when your task matches or you name it (e.g., *"Use `brainstorming`"* or *"Run `systematic-debugging`"*).
- **Precedence:** Project skills in [`.agents/skills/`](.agents/skills) override global copies.
- **Useful commands:** `npx skills ls` (repo), `npx skills ls -g` (global), `npx skills find <query>`, `npx skills update`.
- **Full per-skill details:** Every skill lives at `.agents/skills/<skill-name>/SKILL.md` and is tracked in [skills-lock.json](skills-lock.json).

---

## Installed Packs in This Repo

| Source | Installed Skills | Notes |
| --- | ---: | --- |
| `udaysharmadev/Gravitas` | 4 | `gravitas`, `gravitas-highstakes`, `gravitas-python`, `gravitas-typescript` |
| `vercel-labs/skills@find-skills` | 1 | `find-skills` |
| `obra/superpowers` | 14 (+1 overlapped) | `test-driven-development` was later overwritten by `addyosmani/agent-skills` |
| `mattpocock/skills` | 40 | Full suite installed |
| `garrytan/gstack` | 1 | Installed root `gstack` package (with bundled sub-skills inside) |
| `multica-ai/andrej-karpathy-skills` | 1 | `karpathy-guidelines` |
| `addyosmani/agent-skills` | 26 | Full suite installed (includes `test-driven-development`) |
| `vercel-labs/agent-browser` | 1 | `agent-browser` |
| `0xNyk/council-of-high-intelligence` | 1 | Renamed via `--rename council-of-high-intelligence` to avoid colliding with `affaan-m/ECC`'s `council` skill |
| `NVIDIA/SkillSpector` | 1 | `skill-inspector` (installed without `--full-depth` to exclude test fixtures) |
| `affaan-m/ECC` | 329 | Full suite installed |
| `DietrichGebert/ponytail` | 6 | `ponytail`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `ponytail-review` |
| `Egonex-AI/Understand-Anything` | 9 | `understand` and all 8 `understand-*` skills |
| `Leonxlnx/taste-skill` | 1 | `design-taste-frontend` |

---

## When to Use Which Skill (Workflow Cheat Sheet)

| Stage / Goal | Recommended Skills | What They Help With |
| --- | --- | --- |
| **1. Frame & stress-test ideas** | `brainstorming`, `idea-refine`, `interview-me`, `grill-me`, `grill-with-docs`, `gstack` | Clarify intent before coding; interview you to expose gaps and edge cases |
| **2. Specs, plans & tickets** | `spec-driven-development`, `writing-plans`, `planning-and-task-breakdown`, `to-spec`, `to-tickets`, `wayfinder` | Turn requirements into PRDs, ordered plans, or tracer-bullet tickets |
| **3. Hard decisions & tradeoffs** | `council-of-high-intelligence`, `council`, `council-multi-model`, `doubt-driven-development` | Multi-persona or adversarial deliberation before committing to a path |
| **4. Disciplined coding** | `gravitas` (+ `gravitas-python` / `gravitas-typescript`), `karpathy-guidelines`, `incremental-implementation`, `constraint-driven-development` | Prevent over-engineering, keep diffs surgical, enforce quality bars |
| **5. Lean / fast delivery** | `ponytail`, `ponytail-audit`, `ponytail-debt`, `ponytail-review`, `ponytail-gain` | Ship minimal code and log deferred polish as trackable `shortcut:` debt |
| **6. Test-Driven Development** | `test-driven-development`, `tdd`, `tdd-workflow` | Write failing tests first (red-green-refactor) before implementation |
| **7. Debugging & root cause** | `systematic-debugging`, `diagnosing-bugs`, `debugging-and-error-recovery`, `agent-introspection-debugging` | Reproduce failures and trace root causes instead of guessing fixes |
| **8. Review & refactoring** | `code-review`, `code-review-and-quality`, `requesting-code-review`, `receiving-code-review`, `code-simplification`, `codebase-design`, `pr` | Review diffs against spec/standards, simplify complexity, draft PRs |
| **9. Verify & ship** | `verification-before-completion`, `verification-loop`, `finishing-a-development-branch`, `shipping-and-launch`, `using-git-worktrees` | Require real test/command proof before claiming done; safely merge/launch |
| **10. Understand a codebase** | `understand`, `understand-onboard`, `understand-domain`, `understand-diff`, `understand-explain`, `understand-chat`, `understand-dashboard` | Build interactive knowledge graphs for architecture, diffs, domains, or onboarding |
| **11. Frontend UI & design** | `design-taste-frontend`, `frontend-ui-engineering`, `frontend-patterns`, `design-system`, `make-interfaces-feel-better`, `accessibility-engineering` | High-craft, accessible UIs without generic AI-template bloat |
| **12. Browser & E2E testing** | `agent-browser`, `browser-testing-with-devtools`, `e2e-testing`, `browser-qa`, `ui-demo` | Automate real browsers/Electron apps, inspect DOM/console, run E2E QA |
| **13. Security & high-stakes** | `gravitas-highstakes`, `security-and-hardening`, `security-review`, `security-scan`, `web-perimeter-owasp-2025-audit` | Gate irreversible actions (migrations, auth, prod) and audit vulnerabilities |
| **14. Vet & manage skills** | `skill-inspector`, `find-skills`, `writing-skills`, `using-superpowers`, `using-agent-skills` | Inspect third-party skills for safety (`SkillSpector`), discover/author skills |
| **15. Multi-agent workflows** | `dispatching-parallel-agents`, `subagent-driven-development`, `executing-plans`, `orch-add-feature`, `orch-fix-defect`, `devfleet` | Run parallel subagents or structured end-to-end feature/fix pipelines |

---

## What Each Pack Is For

### Core Engineering & Discipline Packs
- **`Gravitas` (4):** Rigorous engineering runtime (`gravitas`), irreversible-change checkpoint (`gravitas-highstakes`), and Python/TS add-ons (`gravitas-python`, `gravitas-typescript`).
- **`andrej-karpathy-skills` (1):** `karpathy-guidelines` — concise rules against overcomplication, unrequested edits, and silent assumptions.
- **`obra/superpowers` (14):** Full SDLC discipline — `brainstorming`, `writing-plans`, `executing-plans`, `subagent-driven-development`, `dispatching-parallel-agents`, `using-git-worktrees`, `systematic-debugging`, `requesting-code-review`, `receiving-code-review`, `verification-before-completion`, `finishing-a-development-branch`, `writing-skills`, `using-superpowers`, `diagnosing-superpowers`.
- **`addyosmani/agent-skills` (26):** Structured lifecycle skills — `spec-driven-development`, `source-driven-development`, `constraint-driven-development`, `incremental-implementation`, `doubt-driven-development`, `idea-refine`, `interview-me`, `planning-and-task-breakdown`, `api-and-interface-design`, `code-review-and-quality`, `code-simplification`, `debugging-and-error-recovery`, `test-driven-development`, `frontend-ui-engineering`, `accessibility-engineering`, `performance-optimization`, `observability-and-instrumentation`, `security-and-hardening`, `documentation-and-adrs`, `deprecation-and-migration`, `git-workflow-and-versioning`, `ci-cd-and-automation`, `browser-testing-with-devtools`, `context-engineering`, `shipping-and-launch`, `using-agent-skills`.
- **`mattpocock/skills` (40):** Pragmatic shaping & TypeScript engineering — `ask-matt` (router), `grill-me`, `grilling`, `grill-with-docs`, `to-spec`, `to-tickets`, `to-questionnaire`, `implement`, `implement-spec`, `wayfinder`, `triage`, `tdd`, `code-review`, `diagnosing-bugs`, `codebase-design`, `domain-modeling`, `improve-codebase-architecture`, `prototype`, `pr`, `retro`, `handoff`, `claude-handoff`, `chief-of-staff`, `research`, `perfect-docs`, `writing-for-agents`, `writing-beats`, `writing-fragments`, `writing-shape`, `setup-matt-pocock-skills`, `setup-ts-deep-modules`, `setup-pre-commit`, `git-guardrails-claude-code`, `migrate-to-shoehorn`, `scaffold-exercises`, `software-factory`, `teach`, `loop-me`, `wait-what`, `wizard`.
- **`garrytan/gstack` (1):** `gstack` router dispatching YC-style workflows (`/office-hours`, `/plan-ceo-review`, `/plan-eng-review`, `/autoplan`, `/review`, `/qa`, `/gstack-ship`, `/browse`, `/retro`) bundled inside [`.agents/skills/gstack/`](.agents/skills/gstack).
- **`DietrichGebert/ponytail` (6):** Minimal-bloat coding (`ponytail`), audits (`ponytail-audit`), `shortcut:` tech-debt ledger (`ponytail-debt`), benchmark stats (`ponytail-gain`), review (`ponytail-review`), and reference (`ponytail-help`).

### Specialist Packs
- **`Understand-Anything` (9):** Interactive knowledge graphs for codebases (`understand`, `understand-chat`, `understand-dashboard`), diffs (`understand-diff`), domain flows (`understand-domain`), modules (`understand-explain`), onboarding (`understand-onboard`), Figma (`understand-figma`), and LLM wikis (`understand-knowledge`).
- **`vercel-labs/agent-browser` (1):** `agent-browser` — CLI browser/Electron automation for testing, screenshots, and web interactions.
- **`Leonxlnx/taste-skill` (1):** `design-taste-frontend` — anti-AI-slop web design rules with browser verification.
- **`0xNyk/council-of-high-intelligence` (1):** `council-of-high-intelligence` — multi-persona deliberation using historical thinkers for deep tradeoffs.
- **`NVIDIA/SkillSpector` (1):** `skill-inspector` — security and permission audit for third-party skills before installation.
- **`vercel-labs/skills` (1):** `find-skills` — discovers and installs new skills via `npx skills`.

### `affaan-m/ECC` (329 Skills by Domain)
Use `ecc-guide` or `ecc-recipes` to browse ECC live, or `agent-sort` to trim ECC to just what a project needs. Major groups inside `.agents/skills/`:
- **Agent Harnesses & Orchestration (~69):** `agentic-engineering`, `agent-harness-construction`, `agent-architecture-audit`, `agent-eval`, `eval-harness`, `continuous-agent-loop`, `continuous-learning-v2`, `council`, `council-multi-model`, `context-budget`, `cost-aware-llm-pipeline`, `devfleet`, `dmux-workflows`, `mcp-server-patterns`, `mcp-dependency-review`, `parallel-execution-optimizer`, `prompt-optimizer`, `skill-comply`, `skill-stocktake`, `strategic-compact`, `team-agent-orchestration`, `unified-memory`.
- **Lifecycle, Planning & Review (~47):** `blueprint`, `architecture-decision-records`, `codebase-onboarding`, `codehealth-mcp`, `conventional-commit-review`, `delivery-gate`, `git-workflow`, `github-ops`, `orch-add-feature`, `orch-change-feature`, `orch-fix-defect`, `orch-refine-code`, `orch-pipeline`, `plan-canvas`, `plan-orchestrate`, `plankton-code-quality`, `production-audit`, `search-first`, `tdd-workflow`, `verification-loop`.
- **Languages & Backend (~39):** Python (`python-patterns`, `fastapi-patterns`, `django-patterns`, `django-celery`), TypeScript/Node (`typescript-patterns`, `nestjs-patterns`, `bun-runtime`), Go (`golang-patterns`), Rust (`rust-patterns`), Java/Kotlin (`java-coding-standards`, `springboot-patterns`, `quarkus-patterns`, `kotlin-patterns`, `android-clean-architecture`), Swift (`swiftui-patterns`, `swift-concurrency-6-2`), C++ (`cpp-coding-standards`), .NET (`dotnet-patterns`), PHP (`laravel-patterns`), Ruby (`rails-patterns`), Dart/Flutter, Perl, Godot.
- **Testing & QA (~29):** `e2e-testing`, `browser-qa`, `ai-regression-testing`, `benchmark`, `windows-desktop-e2e`, plus language suites (`python-testing`, `django-tdd`, `react-testing`, `golang-testing`, `rust-testing`, `springboot-tdd`, `kotlin-testing`, `cpp-testing`, `csharp-testing`, `laravel-tdd`, `godot-testing`).
- **Frontend, UI & Video (~36):** `react-patterns`, `react-performance`, `nextjs-turbopack`, `vue-patterns`, `nuxt4-patterns`, `angular-developer`, `vite-patterns`, `react-native-patterns`, `frontend-patterns`, `frontend-design-direction`, `design-system`, `make-interfaces-feel-better`, `accessibility`, `manim-video`, `remotion-video-creation`, `ui-demo`, `ui-canvas`.
- **Data, ML & Databases (~12):** `postgres-patterns`, `mysql-patterns`, `clickhouse-io`, `redis-patterns`, `prisma-patterns`, `database-migrations`, `pytorch-patterns`, `mle-workflow`, `recsys-pipeline-architect`.
- **Infra, Cloud & Networking (~19):** `docker-patterns`, `kubernetes-patterns`, `terraform-patterns`, `deployment-patterns`, `canary-watch`, `dashboard-builder`, `uncloud`, plus Cisco/BGP/homelab networking skills.
- **Security & Compliance (~17):** `security-review`, `security-scan`, `web-perimeter-owasp-2025-audit`, `safety-guard`, `hipaa-compliance`, `defi-amm-security`, `leanrea`, plus framework security (`django-security`, `springboot-security`, `laravel-security`, `rails-security`).
- **Research, Content & Ops (~61):** `deep-research`, `research-ops`, `exa-search`, `article-writing`, `brand-voice`, `content-engine`, `seo`, `google-workspace-ops`, `jira-integration`, `email-ops`, `messages-ops`, `finance-billing-ops`, `investor-outreach`, and scientific DB tools (`scientific-db-pubmed-database`, `scientific-db-openalex-database`).
