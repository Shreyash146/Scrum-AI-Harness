## Agentic SDLC

## Implementation & Execution Overview

## 01 Overview

What this is: Agentic SDLC is our proposed six-stage operating model for taking a business request through discovery, scope, solution design, specification, development and QA verification. AI assists the team with defined tasks; the stages, accountable roles, approvals and QMS records remain governed. The accompanying detailed diagrams explain each activity and decision gate.

Why we are proposing it: Requirement consolidation, design documentation, story creation, code analysis, test preparation and QMS handovers currently demand repeated manual effort. The goal is to shorten these handovers, improve consistency and preserve traceability from requirement to tested build.

How it will operate: A small cross-functional team supplies inputs and makes decisions. One authorized Claude operator invokes seven task-specific agent configurations; controlled integrations connect OpenProject, GitLab, the company shared drive, SonarQube and Zoho Mail. Human validation, independent technical reviews, quality gates and ISO 9001 QMS approvals remain mandatory.

## 02 Six-Stage Lifecycle and Handover

| Stage Purpose and AI-assisted activity Approved output / handover |
| --- |
| 1. Business Discovery Capture and classify the request; clarify the business PO-approved Discovery Brief problem and expected outcome. 2. Scope Discovery Business, technical and QA leads analyze the scope; Validated Scope Document; BRD/SRS Claude consolidates validated findings. updates 3. Solution Design Team develops prototype and architecture; AI helps PO-approved prototype; technical design prepare design artifacts. approval 4. Specification & Backlog Translate approved scope/design into stories, acceptance Approved backlog in OpenProject; QA criteria and initial test coverage. baseline 5. Agentic Development Develop bounded changes with Claude; run unit tests, CI, Reviewed code; QA build SonarQube and code review. 6. QA Verification QA validates scripts and results; AI assists analysis and Test evidence; QA verification closure preparation of verified defects. |

## 03 Seven Specialized Agents (.md)

| Agent Configured responsibility |
| --- |
| Requirement Consolidation, BRD/SRS and specifications System Design Architecture, HLD/LLD/SDD, clickable prototype Scrum Epics, stories, OpenProject backlog and Sprint reporting Developer Implementation plan, code changes and unit-test support QA Test plan/cases, automation scripts and defect analysis QMS Templates, evidence, versions and shared-drive handover Zoho Mail Review requests, approval and status communications |


## 04 Integration Landscape and Readiness

| System Status Purpose |
| --- |
| OpenProject MCP POC completed Approved backlog, Sprint items and verified defects GitLab MCP To configure Repository, branches, merge requests and CI references Company shared drive To configure Approved QMS templates, versions and evidence SonarQube MCP To configure Findings / Quality Gate results; CI enforces gates Zoho Mail MCP/API To configure Review requests and approved communications |

## Execution in Practice | Stages 1-6

| STAGE 1 Team: BA captures the requirement and discusses the initial brief with stakeholders. Claude / tools: Requirement Agent identifies ambiguities; QMS Agent drafts applicable initial records. Business Discovery Gate: BA and PO validate the Discovery Brief. |
| --- |
| STAGE 2 Team: BA and Role Leads complete parallel business, technical and QA analysis. Claude / tools: Requirement Agent consolidates findings and drafts scope/BRD/SRS; QMS and Zoho handle Scope Discovery review and controlled publication. Gate: Role Leads and PO validate before shared-drive handover. |
| STAGE 3 Team: BA, technical and UI/UX team discuss workflows, integrations and design. Claude / tools: System Design Agent assists prototype and HLD/LLD/SDD; QMS and Zoho prepare review Solution Design & handover. Prototype Gate: PO approves prototype; independent technical authority approves architecture. |
| STAGE 4 Team: BA, Role Leads and QA verify stories, criteria and test coverage. Claude / tools: Requirement/Scrum Agents draft backlog; QA Agent drafts test cases; approved items are Specification & Backlog created through OpenProject MCP. Gate: PO approves backlog; QA reviews test records. |
| STAGE 5 Team: Team Lead and developers approve implementation plan and bounded changes. Claude / tools: Developer Agent assists phased coding, unit tests and gap analysis; GitLab CI/SonarQube enforce Agentic Development checks; QMS collects UTR/SCR/CRR/SAR. Gate: Independent code review before merge and QA build. |
| STAGE 6 Team: QA verifies test scripts, executes approved suites and confirms defects. Claude / tools: QA Agent drafts REST Assured/Playwright scripts, analyzes logs and creates QA-confirmed Verification & Validation defects in OpenProject; QMS maintains test evidence. Gate: QA Lead verifies results and exit criteria. |
