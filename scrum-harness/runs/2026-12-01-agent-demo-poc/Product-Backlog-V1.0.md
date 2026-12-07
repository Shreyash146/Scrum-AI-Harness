# Product Backlog – Agent Demo – V1.0

## Document Metadata

| Field | Value |
|---|---|
| **Document Title** | Product Backlog – Agent Demo – V1.0 |
| **Document Version** | `V1.0` |
| **Status** | `Draft` |
| **Generated Date** | `2026-12-01` |
| **Target Project** | `Agent Demo` (`identifier: agent-demo`, `id: 1631`) |
| **Target Version** | `Product Backlog` (`id: 407`, `status: open`) |
| **Approved Source(s)** | [`scrum-harness/knowledge/sources/sample-insurance-agent-brd.md`](../../knowledge/sources/sample-insurance-agent-brd.md) (`POC sample data v0.1`, synthesized from verified `Agent Demo` baseline items `44049`, `44050`, `44051`) |
| **Authoritative Process Spec** | [`AI-DLC/scrum-agent-backlog.md`](../../../AI-DLC/scrum-agent-backlog.md) (Sections A–O) |
| **Mapping Ledger Reference** | [`scrum-harness/memory/ledger.json`](../../memory/ledger.json) |

---

## Epic `EP-01`: Insurance Agent

- **Epic ID:** `EP-01`
- **Type:** `Epic`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New` (project default)
- **Objective:** Enable the platform to onboard and manage insurance companies and their agents so that insurance products can be offered through the system.
- **Scope Summary:**
  - `FT-01`: Insurance Company Onboarding
  - `FT-02`: Insurance Company Profile Management
- **Source Note:** POC sample data (`POC sample data v0.1`). No separate approved BRD/SRS file is attached. Unresolved details are explicitly marked `Pending Clarification` in the Features below and consolidated in the Appendix.

---

## Feature `FT-01`: Insurance Company Onboarding

**Title / subject:** `Insurance Company Onboarding`  
**Feature ID:** `FT-01`  
**Parent Epic:** `EP-01 — Insurance Agent`  
**Responsible Team Lead:** `Onkar Veer` (OpenProject `principal_id: 66`, Role: `Project admin`)  
**Requirement Reference:** `POC sample data v0.1` (`scrum-harness/knowledge/sources/sample-insurance-agent-brd.md`; no separate approved BRD/SRS attached)  
**Prototype / Design Reference:** `Pending Clarification`  

### 1. Feature Overview

**Description:** Allows an authorised admin to onboard a new insurance company into the platform by capturing company details, contact details and licence information, and submitting it for approval before it becomes active.

**Expected Business Outcome:** Insurance companies can be registered in a controlled and approved way so that their products can later be offered through agents.

### 2. Functional Scope

**In Scope:**
- Create an insurance company record with basic details
- Capture licence and contact information
- Submit for approval and approve/reject

**Out of Scope:**
- Product and plan configuration
- Commission set-up

### 3. User Roles & Functional Workflow

**Actors Involved:**
- Platform Admin
- Approver

**Main Workflow:**
1. Admin opens the Insurance Company Onboarding form and enters the details.
2. System validates mandatory fields and duplicate licence number.
3. Admin submits the record for approval.
4. Approver approves or rejects; an approved company becomes Active.

### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 | Licence number must be unique per insurance company | Block save and show a duplicate message |
| BR-02 | Only an approved company can be set Active | Status stays Pending until approval |
| BR-03 | Rejection requires a reason | Reject action is blocked without a reason |

### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| Company Name | Text | Yes | Max length `Pending Clarification` | Inline error on empty value |
| Licence Number | Text | Yes | Unique | Duplicate error message |
| Contact Email | Email | Yes | Valid email format | Invalid email message |
| Contact Phone | Text | No | Format `Pending Clarification` | Inline error on invalid format |

### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Platform Admin | Yes | Yes | Yes (before approval) | No | No | — |
| Approver | Yes | No | No | Yes | No | Cannot approve own submission |

### 7. Acceptance Criteria

**AC-01 — Successful onboarding submission**
- Given: Admin has entered all mandatory valid fields
- When: Admin submits the record
- Then: Record is saved with status Pending Approval

**AC-02 — Duplicate licence number**
- Given: A company with the same licence number exists
- When: Admin tries to save
- Then: Save is blocked with a duplicate error

**AC-03 — Approval**
- Given: A record is in Pending Approval
- When: Approver approves it
- Then: Status becomes Active

**AC-04 — Unauthorised approval**
- Given: A user without Approver role
- When: The user tries to approve
- Then: Action is denied

### 8. Common Technical Standards & Requirements

#### 8.1 Compliance & Data Privacy

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** Applicable regulations and retention to be confirmed (`Pending Clarification`).  
**Expected Verification:** To be defined after clarification.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending compliance confirmation).

#### 8.2 Encryption & Data Security

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Contact data protected in transit and at rest per common platform standard (version `Pending Clarification`).  
**Expected Verification:** Security review.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.3 Time Zone Handling

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** Applies to created/approved timestamps; policy to be confirmed (`Pending Clarification`).  
**Expected Verification:** To be defined.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending timestamp policy confirmation).

#### 8.4 Multilanguage Support

**Applicability:** `Not Applicable`  
**Requirements / Design Decisions:** None.  
**Expected Verification:** None (to be confirmed if multilanguage requirements are introduced).  
**If Not Applicable — Reason:** POC sample assumes a single UI language; to be confirmed.

#### 8.5 Audit Logging

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Log create, edit, submit, approve and reject with actor, timestamp and record ID.  
**Expected Verification:** AC-01, AC-03 audit entries checked.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.6 Global Exception Handling

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Standard API error format and secure error messages per common platform standard.  
**Expected Verification:** AC-02 error response check.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.7 Role-Based Access Control (RBAC)

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** As per section 6, enforced in UI and API.  
**Expected Verification:** AC-04.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.8 API & Database Considerations

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Create, update, submit and approve APIs; unique index on licence number. Details `Pending Clarification`.  
**Expected Verification:** API tests for AC-01 to AC-03.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.9 Performance & Scalability

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** No approved targets available (`Pending Clarification`).  
**Expected Verification:** To be defined.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending approved targets).

#### 8.10 Edge Cases & Negative Scenarios

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Missing or invalid inputs, duplicate submit, approval of an already approved record.  
**Expected Verification:** AC-02 and negative test cases.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

### 11. Feature Definition of Done

The Feature may be marked **Closed** only when:
- [ ] All applicable acceptance criteria are satisfied.
- [ ] Required AI-assisted execution stories are completed.
- [ ] Required code changes are reviewed and approved.
- [ ] Applicable unit tests and quality checks pass.
- [ ] The configured SonarQube Quality Gate passes (where required by the project).
- [ ] QA verification and applicable regression testing are complete.
- [ ] Linked defects are closed according to the approved Feature closure policy.
- [ ] Required QMS documentation and evidence are maintained.
- [ ] Final Feature completion is verified by responsible roles.

**Feature Requirement Baseline:** `POC sample data v0.1`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

---

### Execution Stories for `FT-01`: Insurance Company Onboarding

#### `AI-01`: `AI-Assisted Implementation — Insurance Company Onboarding`
- **Story Code:** `AI-01`
- **Parent Feature:** `FT-01 — Insurance Company Onboarding`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** `Onkar Veer` (confirmed Team Lead)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
- **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

#### `DEV-01`: `AC Verification & Gap Analysis — Insurance Company Onboarding`
- **Story Code:** `DEV-01`
- **Parent Feature:** `FT-01 — Insurance Company Onboarding`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
- **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

#### `DEV-02`: `Gap Fixes & Unit Testing — Insurance Company Onboarding`
- **Story Code:** `DEV-02`
- **Parent Feature:** `FT-01 — Insurance Company Onboarding`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
- **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

#### `REV-01`: `Code Review & Quality Checks — Insurance Company Onboarding`
- **Story Code:** `REV-01`
- **Parent Feature:** `FT-01 — Insurance Company Onboarding`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (independent reviewer to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
- **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

#### `QA-01`: `QA Verification — Insurance Company Onboarding`
- **Story Code:** `QA-01`
- **Parent Feature:** `FT-01 — Insurance Company Onboarding`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (QA Engineer to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
- **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Feature `FT-02`: Insurance Company Profile Management

**Title / subject:** `Insurance Company Profile Management`  
**Feature ID:** `FT-02`  
**Parent Epic:** `EP-01 — Insurance Agent`  
**Responsible Team Lead:** `Onkar Veer` (OpenProject `principal_id: 66`, Role: `Project admin`)  
**Requirement Reference:** `POC sample data v0.1` (`scrum-harness/knowledge/sources/sample-insurance-agent-brd.md`; no separate approved BRD/SRS attached)  
**Prototype / Design Reference:** `Pending Clarification`  

### 1. Feature Overview

**Description:** Allows an authorised admin to view and update the profile of an already onboarded insurance company, including contact details, address and status (Active/Inactive).

**Expected Business Outcome:** Insurance company information stays accurate and up to date after onboarding.

### 2. Functional Scope

**In Scope:**
- View insurance company profile
- Edit contact and address details
- Activate / deactivate a company

**Out of Scope:**
- Initial onboarding and approval (FT-01)
- Product and plan configuration

### 3. User Roles & Functional Workflow

**Actors Involved:**
- Platform Admin

**Main Workflow:**
1. Admin searches for and opens an insurance company profile.
2. Admin edits the allowed fields.
3. System validates the changes and saves them.
4. System records the change in the audit log.

### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 | Licence number cannot be edited after approval | Field is read-only |
| BR-02 | A company with active agents cannot be deactivated | Block deactivation and show a message (`Pending Clarification`) |

### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| Contact Email | Email | Yes | Valid email format | Invalid email message |
| Address | Text | No | Max length `Pending Clarification` | Inline error |
| Status | Dropdown (Active/Inactive) | Yes | Per BR-02 | Block with message |

### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Platform Admin | Yes | N/A | Yes | N/A | No | Licence number read-only (Create/Approve are N/A here; onboarding and approval are covered in FT-01) |
| Approver | Yes | N/A | No | N/A | No | — (Create/Approve are N/A here; onboarding and approval are covered in FT-01) |

### 7. Acceptance Criteria

**AC-01 — Update contact details**
- Given: An active insurance company profile
- When: Admin edits contact email with a valid value and saves
- Then: Change is saved and shown on the profile

**AC-02 — Invalid email**
- Given: Admin edits a profile
- When: An invalid email is entered
- Then: Save is blocked with a validation error

**AC-03 — Licence number read-only**
- Given: An approved company
- When: Admin opens the profile
- Then: Licence number cannot be edited

**AC-04 — Unauthorised edit**
- Given: A user without edit permission
- When: The user tries to edit
- Then: Action is denied

### 8. Common Technical Standards & Requirements

#### 8.1 Compliance & Data Privacy

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** Applicable regulations and retention to be confirmed (`Pending Clarification`).  
**Expected Verification:** To be defined after clarification.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending compliance confirmation).

#### 8.2 Encryption & Data Security

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Contact data protected in transit and at rest per common platform standard (version `Pending Clarification`).  
**Expected Verification:** Security review.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.3 Time Zone Handling

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** Applies to last-updated timestamps; policy to be confirmed (`Pending Clarification`).  
**Expected Verification:** To be defined.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending timestamp policy confirmation).

#### 8.4 Multilanguage Support

**Applicability:** `Not Applicable`  
**Requirements / Design Decisions:** None.  
**Expected Verification:** None (to be confirmed if multilanguage requirements are introduced).  
**If Not Applicable — Reason:** POC sample assumes a single UI language; to be confirmed.

#### 8.5 Audit Logging

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Log every profile change with old/new value, actor, timestamp and record ID.  
**Expected Verification:** AC-01 audit entry checked.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.6 Global Exception Handling

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Standard API error format and secure error messages per common platform standard.  
**Expected Verification:** AC-02 error response check.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.7 Role-Based Access Control (RBAC)

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** As per section 6, enforced in UI and API.  
**Expected Verification:** AC-04.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.8 API & Database Considerations

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Get and update profile APIs; optimistic locking on update. Details `Pending Clarification`.  
**Expected Verification:** API tests for AC-01 to AC-03.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

#### 8.9 Performance & Scalability

**Applicability:** `Pending Clarification`  
**Requirements / Design Decisions:** No approved targets available (`Pending Clarification`).  
**Expected Verification:** To be defined.  
**If Not Applicable — Reason:** N/A (Applicability is `Pending Clarification` pending approved targets).

#### 8.10 Edge Cases & Negative Scenarios

**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Concurrent edits by two admins, invalid inputs, editing an inactive company.  
**Expected Verification:** AC-02 and negative test cases.  
**If Not Applicable — Reason:** N/A (Check is `Applicable`).

### 11. Feature Definition of Done

The Feature may be marked **Closed** only when:
- [ ] All applicable acceptance criteria are satisfied.
- [ ] Required AI-assisted execution stories are completed.
- [ ] Required code changes are reviewed and approved.
- [ ] Applicable unit tests and quality checks pass.
- [ ] The configured SonarQube Quality Gate passes (where required by the project).
- [ ] QA verification and applicable regression testing are complete.
- [ ] Linked defects are closed according to the approved Feature closure policy.
- [ ] Required QMS documentation and evidence are maintained.
- [ ] Final Feature completion is verified by responsible roles.

**Feature Requirement Baseline:** `POC sample data v0.1`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

---

### Execution Stories for `FT-02`: Insurance Company Profile Management

#### `AI-01`: `AI-Assisted Implementation — Insurance Company Profile Management`
- **Story Code:** `AI-01`
- **Parent Feature:** `FT-02 — Insurance Company Profile Management`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** `Onkar Veer` (confirmed Team Lead)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
- **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

#### `DEV-01`: `AC Verification & Gap Analysis — Insurance Company Profile Management`
- **Story Code:** `DEV-01`
- **Parent Feature:** `FT-02 — Insurance Company Profile Management`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
- **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

#### `DEV-02`: `Gap Fixes & Unit Testing — Insurance Company Profile Management`
- **Story Code:** `DEV-02`
- **Parent Feature:** `FT-02 — Insurance Company Profile Management`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
- **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

#### `REV-01`: `Code Review & Quality Checks — Insurance Company Profile Management`
- **Story Code:** `REV-01`
- **Parent Feature:** `FT-02 — Insurance Company Profile Management`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (independent reviewer to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
- **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

#### `QA-01`: `QA Verification — Insurance Company Profile Management`
- **Story Code:** `QA-01`
- **Parent Feature:** `FT-02 — Insurance Company Profile Management`
- **Type:** `User story`
- **Target Version:** `Product Backlog`
- **Initial Status:** `New`
- **Suggested Assignee:** Unassigned (QA Engineer to be assigned during Stage 5 allocation)
- **Common Reference:** Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
- **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
- **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Appendix

### A.1 Source Index & Live OpenProject Verification

| Source / System | Reference | Version / ID | Verification Status |
|---|---|---|---|
| Approved Source Baseline | `scrum-harness/knowledge/sources/sample-insurance-agent-brd.md` | `POC sample data v0.1` | Verified (synthesized from live `Agent Demo` items `44049`–`44051`) |
| OpenProject Target Project | `Agent Demo` (`agent-demo`) | `id: 1631` | Verified via read-only OpenProject MCP (`get_project_work_package_context`) |
| OpenProject Target Version | `Product Backlog` | `id: 407` (`status: open`) | Verified via read-only OpenProject MCP (`list_versions`) |
| Confirmed Team Lead | `Onkar Veer` | `principal_id: 66` (`Project admin`) | Verified eligible assignee via `list_project_memberships` |
| Live Baseline Work Packages | `Agent Demo` existing backlog | `44049`–`44061` (13 items) | Verified via `list_work_packages` (1 Epic, 2 Features, 10 User stories) |

### A.2 Open `Pending Clarification` Register

All items below reflect explicit gaps in `POC sample data v0.1` and were **not** invented or filled with assumptions (Rule A.1 / Test T15). None are `critical` infrastructure/Team-Lead blockers for POC draft validation, as `Agent Demo` (`1631`), `Product Backlog` (`407`), and Team Lead `Onkar Veer` (`66`) are verified; however, all `non_critical` items should be clarified by the BA/Product Owner prior to Stage 5 implementation where applicable.

| Clarification ID | Scope / Ref | Section | Pending Clarification Item | Severity | Owner to Resolve |
|---|---|---|---|---|---|
| PC-01 | `FT-01`, `FT-02` | Header | Approved Prototype / Design Reference link and version not yet attached | `non_critical` | BA / Design Lead |
| PC-02 | `FT-01` | Section 5 | `Company Name` field max length | `non_critical` | BA |
| PC-03 | `FT-01` | Section 5 | `Contact Phone` field format validation rule | `non_critical` | BA |
| PC-04 | `FT-02` | Section 5 | `Address` field max length | `non_critical` | BA |
| PC-05 | `FT-02` | Section 4 (`BR-02`) | Exact user-facing error message when blocking deactivation of a company with active agents | `non_critical` | BA |
| PC-06 | `FT-01`, `FT-02` | Section `8.1` | Compliance & Data Privacy applicability, applicable regulations, retention policy, and verification method | `non_critical` | BA / Compliance |
| PC-07 | `FT-01`, `FT-02` | Section `8.2` | Common platform encryption/security standard version reference | `non_critical` | Tech Lead / Security |
| PC-08 | `FT-01`, `FT-02` | Section `8.3` | Time Zone Handling applicability, timestamp policy, and verification method | `non_critical` | Tech Lead / BA |
| PC-09 | `FT-01`, `FT-02` | Section `8.4` | Confirmation of single UI language assumption (`Not Applicable` rationale) | `non_critical` | BA |
| PC-10 | `FT-01`, `FT-02` | Section `8.8` | Detailed API request/response contracts and database specifications | `non_critical` | Tech Lead |
| PC-11 | `FT-01`, `FT-02` | Section `8.9` | Approved performance & scalability targets and verification method | `non_critical` | Tech Lead / BA |

### A.3 Verification & Synchronization Status

- **Document State:** `Draft` (`V1.0`)
- **BA / Scrum Master Verification:** `Pending` (awaiting Stage 4 review and `Verified – No Changes Required` decision)
- **OpenProject Preflight & Sync:** `Not Started` (gated by human verification and `scrum_guard.py`)
- **Mapping Ledger Reference:** [`scrum-harness/memory/ledger.json`](../../memory/ledger.json)
