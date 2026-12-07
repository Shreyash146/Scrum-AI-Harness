# Implementation & Execution Plan: AI-Assisted SDLC Using Claude, Specialized Agents and MCP Integrations

## 1. Objective

To make our six-stage Agentic SDLC workflow operational with AI support, while humans stay in control of every decision.

## The six stages

- 1. Business Discovery

- 2. Scope Discovery

- 3. Solution Design

- 4. Specification & Backlog

- 5. Development

- 6. QA Verification

## What we will use

- One centralized Claude AI environment.

- Seven specialized AI agents, each configured through a Markdown (.md ) file.

- MCP integrations with OpenProject, GitLab, the company shared drive, SonarQube and Zoho Mail.

- A minimum cross-functional team for brainstorming, technical decisions, verification and approvals.

## Guiding principles

- Automate repetitive SDLC activities.

- Retain existing Agile Scrum and ISO 9001 QMS controls.

- Start with human-supervised AI execution, not fully autonomous delivery.

## 2. AI Agent Preparation

This is the first implementation activity. We create seven specialized agents before automating any workflow.

- Each agent has its own .md instruction file.

- All seven run in the same Claude environment.

- No separate AI subscription is needed for each agent.


## 2.1 The seven agents

| # AI Agent | Primary responsibility |
| --- | --- |
| 1 Requirement | Analyzes requirements and consolidates role-wise findings; prepares BRD, SRS |
| Agent | and functional specifications |
| 2 System Design | Architecture analysis; HLD, LLD, SDD and technical design; clickable UI/UX |
| Agent | prototype assistance |
| 3 Scrum Agent Epics, stories and backlog; sprint planning, management and reporting |   |
| 4 Developer Agent Implementation planning, phased coding, unit tests, gap analysis and code- |   |
|   | quality fixes |
| 5 QA Agent | Test plans, test cases, automation scripts, result analysis and defect preparation |
| 6 QMS Agent | Applies approved QMS templates; document versioning; evidence preparation; |
|   | controlled shared-drive updates |
| 7 Zoho Mail Agent Review requests, approval notifications, build and sprint emails, report |   |
|   | distribution |

## 2.2 What each agent's definition file contains

- Responsibility

- Required inputs

- Approved tools

- Expected outputs

- QMS templates to use

- Validation rules

- Human approval checkpoints

- Prohibited actions

## 2.3 Examples of prohibited actions

- The Requirement Agent must not invent business rules.

- The Developer Agent must not merge code without the required human approval.

## 2.4 Validation before use

- Every agent definition is tested with sample project data.

- Only validated agents are used in an actual delivery workflow.


## 3. System Integrations Required

## 3.1 Integration status

| System | Purpose | Current status |
| --- | --- | --- |
| OpenProject MCP Create and maintain approved backlog items, defects, sprint |   | Initial POC |
|   | references and reports | completed |
| GitLab MCP | Repository access, development task context, branches and | In progress |
|   | merge-request information |   |
| Company Shared | Retrieve approved QMS templates and documents; upload | To be configured |
| Drive MCP | drafts and approved evidence |   |
| SonarQube MCP Retrieve quality findings, analysis results and Quality Gate |   | To be configured |
|   | status |   |
| Zoho Mail MCP / API | Send review, approval, sprint, QA and release | To be configured |
| Bridge | communications |   |

## 3.2 Role of each system

- Company shared drive: authoritative location for approved QMS evidence.

- OpenProject: manages the Product Backlog, Sprints, development tasks and defects.

- Existing intake process: initial business requirements continue to come in through it, not through OpenProject.

- GitLab CI/CD: continues to run build and quality processes.

- SonarQube: provides code-quality results.

## 4. Practical Execution of the Six Stages

Every stage follows the same pattern: a human activity, Claude execution through the agents, an output, and a human checkpoint.

## 4.0 Stages at a glance

| Stage | Agents involved Output | Human checkpoint |
| --- | --- | --- |
| 1. Business | Requirement, QMS Reviewed Discovery Brief BA, PO |   |
| Discovery |   |   |
| 2. Scope Discovery Requirement, QMS, | Approved consolidated | BA, Role Leads, PO |
|   | Zoho Mail scope, BRD/SRS |   |
| 3. Solution Design & | System Design, Approved prototype and | PO, independent technical |
| Prototype | QMS, Zoho Mail design documents | reviewer |
| 4. Specification & | Requirement, Scrum, Approved Product | BA/Role Leads, QA, PO |
| Backlog | QA, QMS Backlog in OpenProject |   |


| Stage | Agents involved Output | Human checkpoint |
| --- | --- | --- |
| 5. Development Developer, QMS, | Reviewed code, evidence, | Developer, Team Lead, |
|   | QA-ready build Zoho Mail | technical reviewer, DevOps |
| 6. Verification & | QA, QMS, Zoho Mail Verified QA evidence and | QA Engineer / QA Lead |
| Validation | tracked defects |   |

## 4.1 Stage 1: Business Discovery

## Human activity

- The BA receives the business requirement and discusses it with stakeholders.

- The BA prepares the initial Scope/Discovery Brief: business objectives, expected outcomes and key requirements.

## Claude execution

- The Requirement Agent analyzes the brief.

- It identifies missing points, assumptions and questions for further discussion.

- The QMS Agent supports preparation of the initial requirement records.

## Output

- Reviewed Discovery Brief, which is the main input for Stage 2.

## Human checkpoint

- BA and PO validation.

## 4.2 Stage 2: AI-Assisted Scope Discovery

## Human activity

- The BA and each Role Lead (Team Lead, Development Lead, QA Lead and others) do their own analysis in parallel.

- They brainstorm and prepare functional analysis, technical findings, dependencies, risks, assumptions and QA considerations.

## Claude execution

- 1. All role-wise findings go to the Requirement Agent, which consolidates them.

- 2. It flags duplicates, missing requirements, conflicting decisions and open questions.

- 3. The team resolves the gaps and validates the consolidated analysis.

- 4. The Requirement Agent prepares the Scope Discovery Document and the BRD/SRS drafts or updates.

- 5. The QMS Agent places them in approved company templates as review versions.

- 6. The Zoho Mail Agent sends them to the reviewers.

- 7. After approval is verified, the QMS Agent publishes the approved versions to the shared drive.

## Output

- Approved consolidated scope and updated requirement documents for the next stage.

## Human checkpoint

- BA, respective Role Leads and PO, per the defined approval workflow.


## 4.3 Stage 3: Solution Design & Prototype

## Human activity

- The BA, each Role Lead (Team Lead and others) and the UI/UX team do their own analysis in parallel, then hold solution-design sessions together.

- Topics: module workflows, user roles, business rules, integration points and architecture.

## Claude execution

- 1. The System Design Agent reads the approved scope and requirement documents.

- 2. The team works with Claude to prepare and refine a clickable prototype, revising it after feedback.

- 3. The agent helps prepare architecture diagrams, HLD, LLD, SDD and technical design details.

- 4. The QMS Agent prepares the documents using controlled templates.

- 5. The Zoho Mail Agent sends the prototype and design documents for approval.

- 6. After approval is verified, the QMS Agent stores the approved artifacts on the shared drive.

## Output

- Approved clickable prototype, architecture documents and technical standards.

- These form the design baseline for Stage 4 and development.

## Human checkpoint

- PO approval of the solution/prototype.

- Independent technical design approval.

## 4.4 Stage 4: Specification & Product Backlog Preparation

## Human activity

- BA and Role Leads validate detailed requirements, prototype, business rules and technical specifications.

## Claude execution: Requirement and Scrum Agents

- 1. The Requirement Agent turns approved requirements and design references into implementation-ready specifications.

- 2. The Scrum Agent prepares epics, user stories, acceptance criteria, dependencies and task breakdowns.

- 3. BA, Team Lead and QA review the stories and criteria.

- 4. The PO approves the scope and backlog baseline.

- 5. The Scrum Agent creates the approved backlog items in OpenProject through MCP.

- 6. The generated OpenProject IDs are linked back to the approved specifications.

## Claude execution in parallel: QA Agent

- 1. The QA Agent receives approved requirements, acceptance criteria and design.

- 2. It prepares the Test Plan, test cases and initial scenarios in approved QMS formats.

- 3. QA Engineer / QA Lead reviews and corrects the drafts.

- 4. The QMS Agent stores the approved records on the shared drive.

## Output

- Approved Product Backlog in OpenProject, linked to specifications and test documentation.


## Human checkpoint

- BA / Role Lead verification, QA review and PO approval of backlog scope.

## 4.5 Sprint Planning and Management (Scrum Agent)

Once the Product Backlog is available, the Scrum Agent supports the two-week Sprint cycle.

## Before Sprint Planning

- Retrieve development-ready user stories from OpenProject.

- Analyze dependencies, priorities and available capacity.

- Prepare a proposed Sprint Backlog and planning summary.

## After the team completes Sprint Planning

- Create the Sprint in OpenProject through the supported integration.

- Associate the agreed user stories with the Sprint.

- Prepare the Sprint Goal, kickoff summary and notifications.

- Distribute the approved communication through the Zoho Mail Agent.

## During the Sprint

- Retrieve actual work-package status.

- Prepare daily progress, blocker and dependency summaries.

- Track story completion and carryover risks.

- Assist the Scrum Master with reporting.

## At Sprint completion

- Consolidate completed and incomplete stories, GitLab activity and QA results.

- Prepare the Sprint Review report, retrospective inputs and QMS evidence references.

- Send the draft closure report for Scrum Master / Team review.

- After required checks and human decisions, update the Sprint status and archive the final report.

## Limits of the Scrum Agent

- It supports Sprint coordination only.

- It does not decide Sprint commitments.

- It does not approve incomplete work as done.

## 4.6 Stage 5: Agentic Development

## Human activity

- The Team Lead and Developer select approved Sprint stories.

- They work with Claude on implementation.

## Claude execution: Developer Agent

- 1. Retrieve the assigned story and acceptance criteria from OpenProject.

- 2. Retrieve approved architecture, specifications and prototype references from the shared drive.

- 3. Analyze the existing GitLab codebase.

- 4. Prepare an implementation plan covering affected frontend, backend, database, API and integration components.


- 5. Present the plan for human review.

- 6. After approval, implement the changes in controlled, module-wise phases.

- 7. Assist with developer gap analysis and unit-test preparation.

- 8. Run or assist with authorized local checks.

- 9. Use GitLab CI and SonarQube to get build, static-analysis and quality results.

- 10. Support resolution of the findings.

- 11. Prepare changes for human code review and merge approval.

## QMS automation

- The QMS Agent collects or prepares the development records, as applicable: Unit Test Report (UTR), Source Code Repository Log (SCR), Code Review Record (CRR/CRC) and Static Analysis Report (SAR).

- After the responsible person verifies the evidence, the records are published to the shared drive.

- The Zoho Mail Agent prepares the build-ready or QA handover communication.

## Output

- Reviewed code, required development evidence and a build ready for QA verification.

## Human checkpoint

- Developer, Team Lead, independent technical reviewer and applicable DevOps controls.

## 4.7 Stage 6: Automated Verification & Validation

## Human activity

- QA reviews the approved test cases, build readiness and automation requirements.

## Claude execution: QA Agent

- 1. Retrieve approved test cases and acceptance criteria.

- 2. Prepare or update REST Assured API and Playwright UI automation scripts.

- 3. Give the scripts to the QA Engineer / QA Lead for review.

- 4. After validation, run the approved suites in the configured test environment.

- 5. Read execution results, logs and failure evidence.

- 6. Analyze failed scenarios and prepare possible defect findings.

- 7. QA confirms which findings are real application defects.

- 8. The QA Agent creates the verified defects in OpenProject through MCP, with steps to reproduce, expected and actual results, and evidence links.

- 9. The Developer fixes and QA retests, using the normal Stage 5 to Stage 6 feedback loop.

- 10. The QA Agent helps prepare the final test execution and summary reports.

## QMS automation

- The QMS Agent prepares and maintains the QA records: ATP, TC, RTM, TER, DFR, TSR and conditional RRA.

- Approved evidence is published to the shared drive.

- The Zoho Mail Agent prepares the QA verification and closure communications.

## Output


- Verified QA evidence, tracked defects and completed QA verification per the exit criteria.

## Human checkpoint

- QA Engineer / QA Lead verification and approval.
