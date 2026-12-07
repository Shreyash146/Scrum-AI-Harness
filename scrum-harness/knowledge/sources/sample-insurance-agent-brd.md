# Approved Source Baseline (POC Sample): Insurance Agent

**Target Project:** `Agent Demo` (`id: 1631`, `identifier: agent-demo`, Target Version: `Product Backlog`)  
**Source Baseline:** `POC sample data v0.1` (synthesized faithfully from verified `Agent Demo` baseline items `44049`, `44050`, `44051`)  
**Approval Status:** POC sample baseline (no separate BRD/SRS file attached; unresolved items are preserved explicitly as `Pending Clarification`).

---

## Epic Overview (`EP-01`: Insurance Agent)

- **Objective:** Enable the platform to onboard and manage insurance companies and their agents so that insurance products can be offered through the system.
- **Scope Summary:**
  - `FT-01`: Insurance Company Onboarding
  - `FT-02`: Insurance Company Profile Management
- **Source Note:** POC sample data. No approved BRD/SRS attached. Items needing a real source are marked `Pending Clarification` in the Features below.

---

## Feature `FT-01`: Insurance Company Onboarding

- **Parent Epic:** `EP-01 — Insurance Agent`
- **Responsible Team Lead:** `Onkar Veer`
- **Requirement Reference:** POC sample data (no approved BRD/SRS attached)
- **Prototype / Design Reference:** `Pending Clarification`
- **Feature Requirement Baseline:** `POC sample data v0.1`

### 1. Feature Overview
- **Description:** Allows an authorised admin to onboard a new insurance company into the platform by capturing company details, contact details and licence information, and submitting it for approval before it becomes active.
- **Expected Business Outcome:** Insurance companies can be registered in a controlled and approved way so that their products can later be offered through agents.

### 2. Functional Scope
- **In Scope:**
  - Create an insurance company record with basic details
  - Capture licence and contact information
  - Submit for approval and approve/reject
- **Out of Scope:**
  - Product and plan configuration
  - Commission set-up

### 3. User Roles & Functional Workflow
- **Actors Involved:** Platform Admin, Approver
- **Main Workflow:**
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
- **AC-01 — Successful onboarding submission**
  - Given: Admin has entered all mandatory valid fields
  - When: Admin submits the record
  - Then: Record is saved with status Pending Approval
- **AC-02 — Duplicate licence number**
  - Given: A company with the same licence number exists
  - When: Admin tries to save
  - Then: Save is blocked with a duplicate error
- **AC-03 — Approval**
  - Given: A record is in Pending Approval
  - When: Approver approves it
  - Then: Status becomes Active
- **AC-04 — Unauthorised approval**
  - Given: A user without Approver role
  - When: The user tries to approve
  - Then: Action is denied

### 8. Common Technical Standards & Decisions (Source Baseline)
- **8.1 Compliance & Data Privacy:** `Pending Clarification` — Applicable regulations and retention to be confirmed. Expected verification: To be defined after clarification.
- **8.2 Encryption & Data Security:** `Applicable` — Contact data protected in transit and at rest per common platform standard (version `Pending Clarification`). Expected verification: Security review.
- **8.3 Time Zone Handling:** `Pending Clarification` — Applies to created/approved timestamps; policy to be confirmed. Expected verification: To be defined.
- **8.4 Multilanguage Support:** `Not Applicable` — None. Reason: POC sample assumes a single UI language; to be confirmed.
- **8.5 Audit Logging:** `Applicable` — Log create, edit, submit, approve and reject with actor, timestamp and record ID. Expected verification: AC-01, AC-03 audit entries checked.
- **8.6 Global Exception Handling:** `Applicable` — Standard API error format and secure error messages per common platform standard. Expected verification: AC-02 error response check.
- **8.7 Role-Based Access Control (RBAC):** `Applicable` — As per section 6, enforced in UI and API. Expected verification: AC-04.
- **8.8 API & Database Considerations:** `Applicable` — Create, update, submit and approve APIs; unique index on licence number. Details `Pending Clarification`. Expected verification: API tests for AC-01 to AC-03.
- **8.9 Performance & Scalability:** `Pending Clarification` — No approved targets available. Expected verification: To be defined.
- **8.10 Edge Cases & Negative Scenarios:** `Applicable` — Missing or invalid inputs, duplicate submit, approval of an already approved record. Expected verification: AC-02 and negative test cases.

---

## Feature `FT-02`: Insurance Company Profile Management

- **Parent Epic:** `EP-01 — Insurance Agent`
- **Responsible Team Lead:** `Onkar Veer`
- **Requirement Reference:** POC sample data (no approved BRD/SRS attached)
- **Prototype / Design Reference:** `Pending Clarification`
- **Feature Requirement Baseline:** `POC sample data v0.1`

### 1. Feature Overview
- **Description:** Allows an authorised admin to view and update the profile of an already onboarded insurance company, including contact details, address and status (Active/Inactive).
- **Expected Business Outcome:** Insurance company information stays accurate and up to date after onboarding.

### 2. Functional Scope
- **In Scope:**
  - View insurance company profile
  - Edit contact and address details
  - Activate / deactivate a company
- **Out of Scope:**
  - Initial onboarding and approval (FT-01)
  - Product and plan configuration

### 3. User Roles & Functional Workflow
- **Actors Involved:** Platform Admin
- **Main Workflow:**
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
| Platform Admin | Yes | N/A | Yes | N/A | No | Licence number read-only |
| Approver | Yes | N/A | No | N/A | No | — |

### 7. Acceptance Criteria
- **AC-01 — Update contact details**
  - Given: An active insurance company profile
  - When: Admin edits contact email with a valid value and saves
  - Then: Change is saved and shown on the profile
- **AC-02 — Invalid email**
  - Given: Admin edits a profile
  - When: An invalid email is entered
  - Then: Save is blocked with a validation error
- **AC-03 — Licence number read-only**
  - Given: An approved company
  - When: Admin opens the profile
  - Then: Licence number cannot be edited
- **AC-04 — Unauthorised edit**
  - Given: A user without edit permission
  - When: The user tries to edit
  - Then: Action is denied

### 8. Common Technical Standards & Decisions (Source Baseline)
- **8.1 Compliance & Data Privacy:** `Pending Clarification` — Applicable regulations and retention to be confirmed. Expected verification: To be defined after clarification.
- **8.2 Encryption & Data Security:** `Applicable` — Contact data protected in transit and at rest per common platform standard (version `Pending Clarification`). Expected verification: Security review.
- **8.3 Time Zone Handling:** `Pending Clarification` — Applies to last-updated timestamps; policy to be confirmed. Expected verification: To be defined.
- **8.4 Multilanguage Support:** `Not Applicable` — None. Reason: POC sample assumes a single UI language; to be confirmed.
- **8.5 Audit Logging:** `Applicable` — Log every profile change with old/new value, actor, timestamp and record ID. Expected verification: AC-01 audit entry checked.
- **8.6 Global Exception Handling:** `Applicable` — Standard API error format and secure error messages per common platform standard. Expected verification: AC-02 error response check.
- **8.7 Role-Based Access Control (RBAC):** `Applicable` — As per section 6, enforced in UI and API. Expected verification: AC-04.
- **8.8 API & Database Considerations:** `Applicable` — Get and update profile APIs; optimistic locking on update. Details `Pending Clarification`. Expected verification: API tests for AC-01 to AC-03.
- **8.9 Performance & Scalability:** `Pending Clarification` — No approved targets available. Expected verification: To be defined.
- **8.10 Edge Cases & Negative Scenarios:** `Applicable` — Concurrent edits by two admins, invalid inputs, editing an inactive company. Expected verification: AC-02 and negative test cases.

---

## Consolidated `Pending Clarification` Register (Do Not Invent)

1. **Prototype / Design Reference (`FT-01`, `FT-02`):** Approved prototype or design link/version not yet attached.
2. **Field Limits & Formats:**
   - `FT-01` `Company Name` max length (`Pending Clarification`)
   - `FT-01` `Contact Phone` format (`Pending Clarification`)
   - `FT-02` `Address` max length (`Pending Clarification`)
3. **Error Message (`FT-02` `BR-02`):** Exact user-facing message when blocking deactivation of a company with active agents (`Pending Clarification`).
4. **Technical Standards:**
   - `8.1` Compliance & Data Privacy applicability, regulations, retention, and verification (`Pending Clarification`)
   - `8.2` Common platform security standard version (`Pending Clarification`)
   - `8.3` Time Zone Handling applicability, timestamp policy, and verification (`Pending Clarification`)
   - `8.4` Single-language assumption confirmation (`to be confirmed`)
   - `8.8` Detailed API/DB specifications (`Pending Clarification`)
   - `8.9` Approved performance & scalability targets (`Pending Clarification`)

