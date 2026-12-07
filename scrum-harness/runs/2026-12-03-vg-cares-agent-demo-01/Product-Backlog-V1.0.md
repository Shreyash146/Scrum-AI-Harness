# Product Backlog – Agent Demo – V1.0

## Document Metadata

| Field | Value |
|---|---|
| **Document Title** | Product Backlog – Agent Demo – V1.0 |
| **Target Project** | Agent Demo (`identifier`: `agent-demo`, `id`: `1631`) |
| **Target Version** | `Product Backlog` (`version_id`: `407`, `status`: `open`) |
| **Approved Source** | `scrum-harness/knowledge/sources/VG_Cares_Global_Travel_Agent_Developer_BRD_Email_Link_2026-11-19.md` (`VGCG-TA-BRD-2026-11-19`, Version `1.0`, Prepared `19 November 2026`) |
| **Generated Date** | `2026-12-03` |
| **Document Status** | `Draft` |
| **Responsible Team Lead** | `Onkar Veer` (`principal_id`: `66`, verified live in `Agent Demo` memberships) |
| **Scope Note** | Covers confirmed V7 baseline + 19 November 2026 Email-Link Authentication Amendment (`FR-001`–`FR-102`, `TA-US-001`–`TA-US-043`, `S01`–`S67`, `UAC-01`–`UAC-18`). Proposed Incident Recovery (`FR-P-001`–`FR-P-008`, `TA-US-044`–`055`, `INC-01`–`08`) is excluded from V1.0 sprint scope and logged in the Appendix for change control. |

---

## Epic EP-01: Travel Agent Onboarding & Email-Link Authentication

**Epic Description:** Enables prospective Travel Agents (Individual Agents and Agencies) to begin registration via email-link verification and a separate emailed secure login link (explicitly excluding email/mobile OTP), select dynamic travel-service capabilities with directional geography pairs, upload conditional legal/business evidence, and submit versioned applications for Super Admin review without losing draft or historical submission data.

---

### Feature FT-01: Email-Link Verification, Secure Login & Applicant Registration Entry

**Title / subject:** `Email-Link Verification, Secure Login & Applicant Registration Entry`  
**Feature ID:** `FT-01`  
**Parent Epic:** `EP-01 — Travel Agent Onboarding & Email-Link Authentication`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-001..FR-013; TA-US-001, TA-US-002 (Appendix B 19 Nov 2026 Amendment); WF-01; S01–S03; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S01–S03 referenced in BRD Section 8 (S03 redesigned for email-link; wireframe/prototype URL not provided in approved sources)`

#### 1. Feature Overview

**Description:** Provides the public Travel Agent entry point where an applicant submits a syntactically valid email address and registration acknowledgement, receives a single-use expiry-controlled email verification URL, redeems it to verify email ownership, and then receives a separate single-use, purpose-scoped emailed login URL. Redeeming the login URL creates an authenticated applicant session that opens Step 1 (Account/Business Details) with conditional Individual vs. Agency fields, supports cross-device draft save/resume, and enforces strict exclusion of email OTP, mobile OTP, and OTP resend controls.

**Expected Business Outcome:** Prospective Travel Agents can securely verify email ownership and access onboarding without OTP friction or unverified-email data exposure, while preventing duplicate applicant identities and account enumeration.

#### 2. Functional Scope

**In Scope:**
- Public Join as Travel Partner page (`S01`) accepting email address, policy acknowledgement, and anti-abuse protection without Super Admin invitation.
- Server-side issuance and redemption of single-use, expiry-controlled, one-way-hashed email verification URLs (`S03`).
- Automatic issuance of a separate single-use, purpose-scoped secure login URL after email verification succeeds.
- Rate-limited reissue of verification and login URLs with anti-enumeration public responses.
- Authenticated Step 1 Account/Business Details (`S02`) distinguishing Individual Agent vs. Agency (showing agency-name fields only for Agency), collecting mobile number as an unverified contact field, and supporting draft save/resume across devices.

**Out of Scope:**
- Email OTP, mobile OTP, OTP timers, OTP input fields, or OTP resend controls (explicitly forbidden by 19 Nov 2026 amendment).
- Compulsory bank details, logo, biography, or unrelated service forms during initial entry.
- Patient discovery or case assignment for draft/unapproved applicants.
- Exact token validity durations, resend rate-limit thresholds, and subsequent sign-in link policy (`Pending Clarification` per `OD-01`, `OD-02`, `OD-03`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Travel Agent Applicant (unauthenticated -> authenticated applicant session)
- Identity / Email Sender Service (system)

**Main Workflow:**
1. Applicant opens the public Join as Travel Partner page (`S01`), enters an email address, accepts the registration acknowledgement, and submits.
2. System validates email syntax, creates or recovers one pending applicant intent without revealing account existence, and sends a single-use email verification URL.
3. Applicant clicks the verification URL (`S03`); backend validates token hash, purpose, expiry, nonce, and single-use state, marks `verified_at` UTC with method `EMAIL_LINK`, and issues a separate single-use login URL to the verified email.
4. Applicant clicks the login URL; backend validates the token, creates an authenticated applicant session, and routes to the last authorized onboarding draft step (`S02`), displaying Individual/Agency conditional fields and saving drafts across devices.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`BR-001`) | Email-link verification precedes secure login-link access; no OTP is displayed or required. | System sends verification URL first; only after redemption sends separate login URL; UI renders zero OTP fields/timers. |
| BR-02 (`FR-007`, `A-04`) | Mobile number is collected as an unverified contact field. | System validates international mobile format, stores it, and never displays it as phone-verified. |
| BR-03 (`FR-008`, `FR-010`) | Unverified emails and expired/superseded/redeemed tokens cannot access protected onboarding data. | Backend rejects invalid/expired/reused tokens and blocks access to `S02`–`S07` until login-link session is established. |
| BR-04 (`FR-009`, `TA-US-001-AC04`) | Anti-enumeration and duplicate identity prevention. | Public confirmation and link-reissue responses never disclose whether an unrelated account exists; concurrent registrations do not create duplicate identities. |
| BR-05 (`TA-US-002-AC11`) | Changing verified email revokes prior tokens. | Updating primary email revokes outstanding verification/login tokens and triggers fresh verification. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `email` | String (normalized) | Yes | Valid email syntax; normalized for uniqueness; disposable-domain policy per approved auth config | Inline validation error on malformed email; no verification link created. |
| `registration_acknowledgement` | Boolean | Yes | Must be `true` on initial public submit | Block submit with inline prompt to accept policy acknowledgement. |
| `verification_token` / `login_token` | String (hashed) | System | Server-side check: purpose-bound, unexpired, unused, bound to applicant identity | Reject expired/superseded/redeemed token with safe message and rate-limited reissue option. |
| `account_type` | Enum (`INDIVIDUAL`, `AGENCY`) | Yes (Step 1) | Must be one of allowed enum values | Required selection; dynamically toggles `agency_name` visibility. |
| `agency_name` | String | Conditional (`AGENCY`) | Required only when `account_type == AGENCY`; hidden/non-mandatory for `INDIVIDUAL` | Inline error if missing for Agency; omitted for Individual. |
| `mobile_number` | String | Yes (Step 1) | Valid international mobile format; stored unverified | Inline error on invalid international format; never marked verified. |
| `country` / `city` | ISO String / Normalized | Yes (Step 1) | Valid ISO country and city combination | Reject invalid country/city combination with field error. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Travel Agent Applicant (Unauthenticated) | Yes (`S01` public join) | Yes (registration intent) | No | N/A | No | Cannot view `S02`–`S07` or any protected profile/patient data. |
| Travel Agent Applicant (Authenticated via Login Link) | Yes (own draft) | Yes (own draft) | Yes (own Step 1 draft) | N/A | No | Cannot approve agency/service, access other applicants, or view patient data. |
| Super Admin | Yes (submitted applications) | N/A | N/A | N/A (handled in `FT-04`) | No | Cannot view raw auth tokens or secret URLs in logs/audit. |
| Patient | No | No | No | N/A | No | Draft applicants are never publicly discoverable. |

#### 7. Acceptance Criteria

**AC-01 — Public Join & Verification Link Issuance (`TA-US-001-AC01..AC06`, `FR-001`, `FR-002`)**
- Given an unauthenticated user on the public Join as Travel Partner page (`S01`)
- When they submit a syntactically valid email address and policy acknowledgement
- Then the system creates or recovers one pending applicant intent without duplicating identities, sends a single-use expiry-controlled verification URL, and displays a neutral confirmation that does not reveal unrelated account existence.

**AC-02 — Invalid Email & Duplicate Prevention (`TA-US-001-AC05`, `TA-US-001-AC06`)**
- Given an unauthenticated user on `S01`
- When they submit a malformed email or send simultaneous repeated registration requests
- Then malformed input triggers actionable inline validation without creating a link, and concurrent valid requests produce at most one applicant identity.

**AC-03 — Email Verification & Separate Login Link Issuance (`TA-US-002-AC01..AC05`, `FR-003`, `FR-004`)**
- Given a pending applicant with an unexpired, unused verification URL
- When the applicant redeems the verification URL
- Then the server records `verified_at` UTC once with method `EMAIL_LINK`, creates an audit event, and immediately sends a separate purpose-scoped, single-use login URL to the verified email.

**AC-04 — Secure Login Link Redemption & No-OTP Enforcement (`TA-US-002-AC06..AC12`, `FR-005`, `FR-006`)**
- Given a verified applicant with a valid, unexpired, unused login URL
- When they redeem the login URL
- Then an authenticated session is created, the applicant is routed to their saved onboarding step (`S02`), and zero email OTP, mobile OTP, or OTP timers/fields are displayed anywhere in the flow.

**AC-05 — Token Rejection, Rate-Limited Reissue & Cross-Device Draft Resume (`TA-US-002-AC02`, `TA-US-002-AC08..AC10`, `TA-US-002-AC17`, `FR-009`–`FR-013`)**
- Given an expired, superseded, or already-redeemed verification/login token, or an authenticated applicant resuming on another device
- When token redemption is attempted or the applicant logs in on another device
- Then invalid tokens are rejected without opening protected screens, rate-limited reissue is offered with anti-enumeration messaging, and valid authenticated sessions restore the saved Step 1 Individual/Agency draft.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Collect only email, policy acknowledgement, and Step 1 contact/location details; no raw tokens or secret URLs in logs (`NFR-005`, `UAC-04`). Retention/DPDP/GDPR applicability subject to approved compliance matrix (`NFR-029`, `OD-14`).  
**Expected Verification:** Privacy/audit inspection confirming no token leakage and anti-enumeration public responses.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ (1.3 preferred) for all transport (`NFR-001`); tokens must be random, purpose-scoped, single-use, and stored as one-way hashes (`NFR-003`, `UAC-06`).  
**Expected Verification:** Security tests verifying hashed token storage, HTTPS enforcement, and rejection of replayed/forged tokens.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Token `expires_at`, `consumed_at`, `verified_at`, and session timestamps stored as UTC ISO-8601 (`UAC-01`, `FR-097`).  
**Expected Verification:** Automated tests verifying server-side UTC expiry calculation regardless of client timezone.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** UI labels, validation messages, and verification/login email templates use versioned locale resources with English fallback (`NFR-017`, `UAC-03`). Launch language matrix is `Pending Clarification` (`OD-17`).  
**Expected Verification:** Locale resource test confirming English fallback and Unicode name/address support (`TA-US-036-AC11`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** All registration, email verification, login-link issuance/redemption, and email-change revocation events produce append-only audit records with actor, UTC time, and correlation ID without logging raw tokens (`NFR-010`, `TA-US-001-AC14`).  
**Expected Verification:** Audit log inspection for correlated auth events with zero raw token strings.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Deterministic HTTP/error codes (`400`, `401`, `409`, `429`), localized safe messages, and no stack traces or account-existence leaks (`TA-US-037-AC07..08`, `UAC-09`).  
**Expected Verification:** Negative tests for expired/reused tokens, rate-limit `429`, and email delivery failure recovery.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Enforce `PUBLIC_APPLICANT` vs. authenticated applicant session on API and DB (`FR-008`, `NFR-006`, `UAC-07`); unverified email cannot access `S02`–`S07`.  
**Expected Verification:** Direct API access tests attempting to read/write `S02` without a valid login-link session.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `User`, `EmailToken`, `Session`, and `Agency` entities (`Section 9`); atomic single-use token consumption (`TA-US-002-AC10`). Auth provider implementation and token expiry/rate-limit config are `Pending Clarification` (`OD-01`, `OD-02`, `OD-03`, `OD-09`).  
**Expected Verification:** Concurrency test confirming at most one successful redemption per token and schema constraint checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Rate-limit verification and login URL issuance per email and risk signal (`NFR-004`). Numeric SLOs (`NFR-019`–`022`) are proposed planning targets only (`OD-13` `Pending Clarification`).  
**Expected Verification:** Rate-limit enforcement test and auth endpoint latency measurement.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Expired/reused/superseded tokens, concurrent link clicks, link opened on different device, email delivery failure, email change revoking pending tokens, and invalid international phone/country combinations (`Section 13`, `TA-US-002-AC16`).  
**Expected Verification:** End-to-end negative test suite covering all scenarios in `TA-US-001`/`TA-US-002`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-01

1. **`AI-Assisted Implementation — Email-Link Verification, Secure Login & Applicant Registration Entry`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Email-Link Verification, Secure Login & Applicant Registration Entry`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Email-Link Verification, Secure Login & Applicant Registration Entry`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Email-Link Verification, Secure Login & Applicant Registration Entry`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Email-Link Verification, Secure Login & Applicant Registration Entry`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-02: Dynamic Service Selection & Eligibility Configuration

**Title / subject:** `Dynamic Service Selection & Eligibility Configuration`  
**Feature ID:** `FT-02`  
**Parent Epic:** `EP-01 — Travel Agent Onboarding & Email-Link Authentication`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-014..FR-017; TA-US-003; WF-01; S04–S05; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S04–S05 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Implements Step 2 of the three-stage onboarding flow (`S04`–`S05`), allowing authenticated applicants to select one or more approved travel-service capabilities (`FLIGHT`, `VISA`, `ACCOMMODATION`, `GROUND_TRANSPORT`, `MEDICAL_TRAVEL_SUPPORT`) and complete only the dynamic service-specific core fields, directional country pairs (for flights and visas), city/airport codes, and jurisdiction-triggered evidence requirements. Responses are persisted as typed, schema-versioned data with autosave per card and non-destructive locale switching.

**Expected Business Outcome:** Applicants configure only the services and exact geographies they genuinely support, preventing inferred HQ-country eligibility, duplicate routes, or premature exposure of unapproved capabilities.

#### 2. Functional Scope

**In Scope:**
- Three-stage onboarding progress UI structure (Account/Business Details, Services, Evidence & Submit).
- Service capability selector (`S04`) for `FLIGHT`, `VISA`, `ACCOMMODATION`, `GROUND_TRANSPORT`, `MEDICAL_TRAVEL_SUPPORT`.
- Dynamic per-service configuration cards (`S05`) rendering only selected service core fields and jurisdiction-triggered evidence.
- Directional route-pair management (flight origin/destination pairs; visa passport-country/destination pairs) with deduplication and ISO validation.
- Schema-versioned typed persistence, per-card autosave, and `CHANGE_PENDING` versioning for edits to previously approved coverage.

**Out of Scope:**
- Inferring service geography from agency headquarters country or cross-product route inference.
- Collecting patient-specific booking fields (actual driver/vehicle IDs, room availability, flight classes) during onboarding.
- Claiming clinical activity by ordinary Travel Agents.
- Geo/country catalogue provider selection (`Pending Clarification` per Section 10).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Travel Agent Applicant (authenticated)
- Service Catalog & Configuration Engine (system)

**Main Workflow:**
1. Authenticated applicant enters Step 2 (`S04`) and selects one or more travel-service capabilities.
2. System renders only the dynamic configuration cards (`S05`) corresponding to the selected services, hiding unrelated fields.
3. Applicant enters service-specific core fields (directional flight pairs, visa passport/destination pairs, accommodation cities/types, transport airport/city codes, non-clinical medical support locations) and supported languages.
4. System validates ISO geo codes, rejects duplicate or invalid directional pairs server-side, autosaves each card as schema-versioned typed data, and advances to Step 3 once at least one service is configured.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-015`, `TA-US-003-AC02`) | At least one service must be selected before submission. | Drafts may temporarily have zero selected services; submission is blocked until >= 1 service is selected. |
| BR-02 (`FR-016`, `TA-US-003-AC03`) | Render only selected service core fields and conditional evidence. | Unrelated fields remain hidden and never mandatory; unanswered optional fields remain `unknown`. |
| BR-03 (`FR-017`, `BR-005`, `TA-US-003-AC09`) | Directional route pairs are stored independently per service. | Reverse routes must be selected separately; geography is never inferred from agency HQ or another service. |
| BR-04 (`TA-US-003-AC12`) | Edits to already-approved capability/coverage create `CHANGE_PENDING`. | Previous approved coverage remains published until admin decision unless unsafe/expired. |
| BR-05 (`TA-US-003-AC13`, `AC16`) | Unapproved services are never discoverable; locale changes preserve data. | Free-text profile claims never surface unapproved services; stored enum/ISO codes are unaffected by UI language switch. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `selected_service_types` | Array of Enum | Yes (at submit) | Non-empty subset of `FLIGHT`, `VISA`, `ACCOMMODATION`, `GROUND_TRANSPORT`, `MEDICAL_TRAVEL_SUPPORT` | Draft allowed empty; submit blocked if empty. |
| `directional_route_pairs` (Flight/Visa) | Array of `{origin_iso, dest_iso}` | Conditional (`FLIGHT`/`VISA`) | Valid ISO country codes; no duplicate pairs; reverse pair separate; domestic same-country allowed where relevant | Server rejects invalid geo codes, empty selections, or duplicates with field error. |
| `cities` / `airport_codes` | Array of Normalized Codes | Conditional (`ACCOMMODATION`/`GROUND_TRANSPORT`/`MEDICAL_TRAVEL_SUPPORT`) | Normalized city/ISO/airport codes (airport codes only for airport pickup/drop) | Reject invalid codes or oversized payloads server-side. |
| `supported_languages` | Array of ISO Language Codes | Yes | At least one supported language captured once (separate from UI locale) | Inline validation if none selected. |
| `schema_version` | String / Integer | System | Typed schema version attached to saved responses | Future schema changes migrate compatible values without losing prior answers. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Travel Agent Applicant | Yes (own draft/cards) | Yes (own service selections) | Yes (own draft cards) | No | Yes (draft removal with warning) | Removing a draft service must not delete submitted/approved historical evidence. |
| Super Admin | Yes (submitted cards) | No | No | Yes (in `FT-04`) | No | Reviews `CHANGE_PENDING` coverage changes separately. |
| Patient | No | No | No | No | No | Sees only approved, active, eligible capabilities in `FT-08`. |

#### 7. Acceptance Criteria

**AC-01 — Service Selection & Dynamic Card Rendering (`TA-US-003-AC01..AC03`, `FR-014`–`FR-016`)**
- Given an authenticated applicant on Step 2 (`S04`–`S05`)
- When they select one or more of the five approved capabilities
- Then only the corresponding service cards render, unrelated fields are hidden and non-mandatory, and submission requires at least one selected service.

**AC-02 — Service-Specific Core Fields & Directional Pairs (`TA-US-003-AC04..AC09`, `TA-US-003-AC17`, `FR-017`)**
- Given an applicant configuring Flight, Visa, Accommodation, Ground Transport, or Medical Travel Support
- When they enter directional country pairs, passport/destination pairs, cities/airport codes, or non-clinical activities
- Then reverse routes are stored independently, geography is not inferred from HQ country, and clinical activity is excluded from Medical Travel Support.

**AC-03 — Server-Side Validation & Draft Removal Protection (`TA-US-003-AC11`, `TA-US-003-AC14`)**
- Given an applicant submitting service configuration data
- When invalid geo codes, duplicate route pairs, empty country selections, or oversized payloads are sent, or a draft capability is removed
- Then invalid payloads are rejected server-side, and removing a draft capability warns the user without deleting previously submitted or approved historical evidence.

**AC-04 — Autosave, Schema Versioning & Locale Preservation (`TA-US-003-AC15`, `TA-US-003-AC16`, `TA-US-003-AC18`, `AC19`)**
- Given an applicant editing multiple service cards and switching interface language
- When one card fails to save or the UI locale changes
- Then each card autosaves independently with retry without resetting other cards, stored enum/ISO values remain intact across locale switches, and schema upgrades preserve prior answers.

**AC-05 — Approved Coverage Change Versioning (`TA-US-003-AC12`, `TA-US-003-AC13`)**
- Given an agency with already-approved service coverage
- When the agency modifies approved capability/coverage
- Then a `CHANGE_PENDING` version is created while previous approved coverage remains published until decision, and unapproved services are never surfaced in search.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Collect only service-specific eligibility metadata; no patient or clinical data (`UAC-04`).  
**Expected Verification:** Schema and payload review confirming no unnecessary personal/clinical fields.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted database at rest (`NFR-001`, `NFR-002`).  
**Expected Verification:** Transport and storage encryption check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Card save/update timestamps persisted in UTC (`UAC-01`).  
**Expected Verification:** Timestamp persistence check in UTC.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Translatable enum labels must not be used as stored enum values; changing UI language must not reset saved form responses (`TA-US-003-AC16`, `TA-US-036-AC08`). Launch languages `Pending Clarification` (`OD-17`).  
**Expected Verification:** Automated test switching locale mid-form and verifying stored ISO/enum integrity.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Coverage changes and `CHANGE_PENDING` creations emit append-only audit events (`NFR-010`).  
**Expected Verification:** Audit record check on coverage version creation.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Field-level `400`/`422` validation errors for invalid geo codes, duplicates, and oversized payloads; per-card retry on transient failure (`TA-US-003-AC18`).  
**Expected Verification:** Negative API tests for malformed geo codes and partial card save failure.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only the owning authenticated applicant/agency principal may modify their own service cards (`NFR-006`).  
**Expected Verification:** Cross-agency IDOR test on service-card endpoints.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ServiceCapability` and `ServiceCoverage` entities (`Section 9`) with `schema_version` and backward-compatible migrations (`TA-US-003-AC15`, `AC19`). Geo/country catalogue provider selection is `Pending Clarification` (`Section 10`).  
**Expected Verification:** Migration compatibility test and server-side deduplication constraint check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Enforce list limits, payload size caps, and picklist search pagination (`TA-US-003-AC14`, `NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Oversized payload rejection test and picklist pagination test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Unsupported route, duplicate route pairs, empty service selection on submit, partial card save failure, locale switch mid-draft, and removing a draft service with existing approved history (`TA-US-003`).  
**Expected Verification:** Negative test matrix covering all listed edge cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-02

1. **`AI-Assisted Implementation — Dynamic Service Selection & Eligibility Configuration`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Dynamic Service Selection & Eligibility Configuration`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Dynamic Service Selection & Eligibility Configuration`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Dynamic Service Selection & Eligibility Configuration`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Dynamic Service Selection & Eligibility Configuration`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-03: Agency Business Profile, Document Upload & Application Submission

**Title / subject:** `Agency Business Profile, Document Upload & Application Submission`  
**Feature ID:** `FT-03`  
**Parent Epic:** `EP-01 — Travel Agent Onboarding & Email-Link Authentication`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-018..FR-020; TA-US-004; WF-01; S06–S07; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S06–S07 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Implements Step 3 of Travel Agent onboarding (`S06`–`S07`), prefilling verified legal name/location/contact details, generating a dynamic evidence checklist by country, entity type, service, and claimed authority, enforcing secure private upload with MIME sniffing and malware scanning (quarantining pending/failed files), capturing Razorpay payment responsibility disclosure and partner agreement acceptance, producing an immutable versioned submission snapshot (`SUBMITTED` -> `UNDER_REVIEW`), and supporting `INFO_REQUESTED` -> `RESUBMITTED` correction cycles without losing prior evidence history.

**Expected Business Outcome:** Applicants submit complete, verifiable, malware-scanned agency and service evidence with immutable version history and transparent post-submission readiness tracking.

#### 2. Functional Scope

**In Scope:**
- Prefilled legal business profile confirmation and conditional legal identifiers (`S06`).
- Dynamic document checklist generation by country, entity, service, activity, and authority claim (no universal IATA, GST, or tourism certificate assumption).
- Secure file upload (PDF/JPG/PNG within configured size), MIME/content sniffing, checksum, malware scan, quarantine until clean, and private object storage.
- Partner agreement and in-platform Razorpay payment responsibility disclosure acceptance.
- Immutable submission snapshot (`SUBMITTED` -> `UNDER_REVIEW`), status timeline (`S07`), per-service readiness checklist, and `INFO_REQUESTED` -> `RESUBMITTED` correction handling.

**Out of Scope:**
- Collecting bank account details during initial signup (linked-account KYC occurs in readiness/`FT-06`).
- Approving applications via applicant APIs or frontend state manipulation.
- Country-by-country mandatory legal document list configuration (`Pending Clarification` per `OD-04`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Travel Agent Applicant (authenticated)
- Malware Scanner & Private File Store (system)

**Main Workflow:**
1. Applicant enters Step 3 (`S06`), confirms prefilled legal name/address and conditional entity identifiers, and reviews the dynamic document checklist.
2. Applicant uploads required PDF/JPG/PNG documents; system runs MIME/content sniffing, size/checksum validation, and malware scanning, keeping files quarantined until scan passes.
3. Applicant reviews the summary (account/services/documents), accepts the current partner agreement and Razorpay disclosure, and submits.
4. System validates all mandatory fields and clean evidence, creates an immutable versioned snapshot (`SUBMITTED` -> `UNDER_REVIEW`), notifies Super Admin once per version, and displays the status timeline (`S07`) plus `INFO_REQUESTED` correction flows.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-018`, `TA-US-004-AC04..05`) | Only configured valid, malware-scanned documents are accepted. | Files failing MIME/size/scan checks are quarantined/rejected; no download URL is issued before scan passes. |
| BR-02 (`FR-019`, `TA-US-004-AC07..08`) | Submission creates an immutable snapshot. | Applicant cannot silently overwrite submitted fields during `UNDER_REVIEW`. |
| BR-03 (`FR-020`, `TA-US-004-AC09`, `AC17`) | Corrections preserve full evidence history. | `INFO_REQUESTED` allows editing only requested fields/docs; resubmit creates `RESUBMITTED` and a new immutable version retaining old file IDs. |
| BR-04 (`TA-US-004-AC06`, `AC20`) | Readiness and optional profile fields never block initial submission. | Submission requires verified contacts, legal name/address, core cards, clean mandatory evidence, and agreement; readiness gates listing later. |
| BR-05 (`TA-US-004-AC12`) | Applicant cannot self-approve. | Backend/DB authorization blocks any applicant-side approval transition. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `legal_name` / `legal_address` | String | Yes | Non-empty; valid length/Unicode | Inline error if missing; blocks submit. |
| `entity_identifiers` | Object | Conditional | Required only if applicable to entity subtype/country | Hidden/optional if not applicable. |
| `evidence_files` | File (PDF/JPG/PNG) | Conditional (per checklist) | Allowed MIME + magic bytes, configured max size, checksum, passing malware scan, non-expired | Quarantined until scan pass; expired/infected/missing required file blocks submit with field-specific message. |
| `partner_agreement_accepted` | Boolean + Version | Yes | Must accept current partner agreement version | Blocks submit until accepted. |
| `readiness_fields` (IANA TZ, hours, capacity, support contact, policies) | Structured | No (at submit) / Yes (before listing) | Valid IANA timezone, positive capacity, valid contact | Deferred from initial submit; required for activation. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Travel Agent Applicant | Yes (own profile, docs, timeline) | Yes (drafts, uploads, resubmissions) | Yes (drafts & `INFO_REQUESTED` fields only) | No | No (cannot delete submitted history) | Cannot download quarantined files or view other agencies' submissions. |
| Super Admin | Yes (submitted snapshots & docs) | No | No | Yes (in `FT-04`) | No | Reviews submitted evidence; cannot alter applicant's submitted snapshot. |
| Patient | No | No | No | No | No | Zero access to applicant KYC/business documents. |

#### 7. Acceptance Criteria

**AC-01 — Dynamic Checklist & Conditional Profile (`TA-US-004-AC01..AC03`)**
- Given an authenticated applicant on Step 3 (`S06`)
- When the form loads
- Then legal name/location/contact are prefilled, Razorpay payment responsibility is disclosed without collecting bank details, and the checklist reflects only country/entity/service/activity rules without universal IATA/GST assumptions.

**AC-02 — Secure Upload, Malware Quarantine & Validation (`TA-US-004-AC04..AC05`, `AC15..AC16`, `FR-018`)**
- Given an applicant uploading a business/identity/permit document
- When the file is uploaded
- Then the server validates PDF/JPG/PNG magic bytes, size, checksum, and malware scan; quarantined/pending/infected/expired files never receive a download URL and block submission with a field-specific error.

**AC-03 — Immutable Submission & Readiness Separation (`TA-US-004-AC06..AC08`, `AC19..AC20`, `FR-019`)**
- Given all mandatory Step 3 fields, clean required evidence, and partner agreement acceptance are complete
- When the applicant submits (including concurrent double-submit attempts)
- Then one immutable `SUBMITTED` -> `UNDER_REVIEW` snapshot with `submitted_at` UTC and application version is created, Super Admin is notified once, and optional/readiness fields do not block submission.

**AC-04 — Correction Request & Resubmission History (`TA-US-004-AC09..AC11`, `AC17`, `FR-020`)**
- Given an application in `INFO_REQUESTED` state
- When the applicant updates only the requested corrections/documents and resubmits
- Then a new immutable `RESUBMITTED` application/document version is created while preserving prior versions and audit history without public download access.

**AC-05 — Self-Approval Prevention & Notification Resilience (`TA-US-004-AC12..AC14`)**
- Given an applicant attempting to call approval endpoints or submitting during a notification queue outage
- When the action executes
- Then applicant-side approval is denied at API and DB levels, and a notification queue outage does not roll back a valid submission.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Scoped private storage for business/identity documents; retention and archive notice policy per jurisdiction (`TA-US-004-AC11`, `AC14`, `NFR-029`). Country document matrix `Pending Clarification` (`OD-04`).  
**Expected Verification:** Retention/quarantine policy check and access-control test on old document versions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Private encrypted object storage (`NFR-002`), short-lived authorization-checked download URLs (`NFR-007`), quarantine until malware scan passes (`NFR-008`), MIME/magic-byte validation (`TA-US-004-AC04`). Security scan stack to be confirmed (`Section 10`).  
**Expected Verification:** Security tests for polyglot/infected files, public bucket denial, and pre-scan download blocking.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `submitted_at` and timeline events stored in UTC; readiness captures confirmed IANA timezone (`TA-US-004-AC07`, `AC20`).  
**Expected Verification:** UTC submission timestamp check and IANA timezone validation in readiness.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Checklist labels, partner agreement, and error messages localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S06`–`S07`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Submission, document replacement, and resubmission events logged with actor, UTC timestamp, and version (`NFR-010`).  
**Expected Verification:** Audit trail inspection for `SUBMITTED` and `RESUBMITTED` versions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Field-specific error messages for corrupt/infected/expired files; retry upload without re-uploading already-clean files (`TA-US-004-AC18`).  
**Expected Verification:** Corrupt file and interrupted upload retry tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Applicant cannot approve own application (`TA-US-004-AC12`); files scoped to owning applicant and authorized Super Admin reviewers (`NFR-006`).  
**Expected Verification:** Authorization tests for self-approval denial and cross-tenant file access denial.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `AgencyApplication` and `AgencyEvidence` entities (`Section 9`); atomic submission snapshot; outbox notification decoupled from submission transaction (`TA-US-004-AC13`).  
**Expected Verification:** Simultaneous double-submit idempotency test and outbox decoupling test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Configurable file-size limits, upload progress/cancellation, and no duplicate metadata entry (`TA-US-004-AC18`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Large-file rejection and concurrent upload handling tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Corrupt/infected file, missing consent, two simultaneous submissions, expired document, and `INFO_REQUESTED` resubmission (`TA-US-004`).  
**Expected Verification:** Negative test suite covering all listed failure paths.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-03

1. **`AI-Assisted Implementation — Agency Business Profile, Document Upload & Application Submission`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Agency Business Profile, Document Upload & Application Submission`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Agency Business Profile, Document Upload & Application Submission`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Agency Business Profile, Document Upload & Application Submission`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Agency Business Profile, Document Upload & Application Submission`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-02: Agency Verification, Approval, Razorpay Mapping & Activation

**Epic Description:** Enables Super Admins to review submitted Travel Agent applications with separate decisions for agency identity and each requested service, manage agency/service suspensions, reactivations, and versioned coverage amendments without deleting existing patient obligations, onboard and verify Razorpay linked accounts, and enforce fail-closed operational activation gates before any agent becomes discoverable to patients.

---

### Feature FT-04: Super Admin Application Queue, Review & Correction Workflow

**Title / subject:** `Super Admin Application Queue, Review & Correction Workflow`  
**Feature ID:** `FT-04`  
**Parent Epic:** `EP-02 — Agency Verification, Approval, Razorpay Mapping & Activation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-021..FR-024; TA-US-005; WF-02; S08–S10; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S08–S10 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Provides Super Admin with a searchable, cursor-paginated application review queue (`S08`), a detailed review workspace (`S09`) showing immutable submission snapshots, verified contacts, legal identity, and per-service submissions, and a correction/resubmission workflow (`S10`). Super Admin records separate `APPROVED`/`REJECTED` decisions for agency identity and each requested capability, attaching structured reasons, verification method, and reviewer identity, while keeping unapproved/rejected services undiscoverable and preserving prior versions for audit.

**Expected Business Outcome:** Ensures only verified agencies and individually approved capabilities progress toward activation, with auditable reviewer decisions and zero leakage of private investigation notes or unapproved services.

#### 2. Functional Scope

**In Scope:**
- Searchable Super Admin application queue (`S08`) with status, service, submission date, country filters, and stable cursor pagination.
- Independent review decisions (`S09`) for agency identity (`APPROVED`/`REJECTED`) and each service capability (`APPROVED`/`REJECTED`/`PENDING_REVIEW`).
- Structured reason codes, agent-facing notes (excluding private investigation data), verification method, and UTC timestamp on every decision.
- `INFO_REQUESTED` -> `RESUBMITTED` -> `UNDER_REVIEW` correction loop (`S10`) returning only affected items without clearing unrelated approvals.
- Optimistic concurrency (`409 VERSION_CONFLICT`) preventing stale or duplicate simultaneous reviews.

**Out of Scope:**
- Approving Razorpay linked accounts or toggling final operational listing (handled in `FT-06`).
- Exporting private applicant attachments in normal analytics exports.
- Approving an agency or service when mandatory country/service evidence is missing or expired.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Super Admin
- Travel Agent Applicant (receives localized decision/correction notifications)

**Main Workflow:**
1. Super Admin opens the application queue (`S08`), filters by status/service/country/date, and selects an application.
2. Super Admin inspects the immutable snapshot, documents, contact verification, and prior review history (`S09`).
3. Super Admin records separate decisions for agency identity and each requested capability with structured reason codes and verification method, or requests corrections (`S10`).
4. System validates mandatory evidence completeness and optimistic version (`409 VERSION_CONFLICT` on stale edit), appends an immutable audit event, and queues a localized notification to the applicant.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-022`, `TA-US-005-AC03`) | Agency identity and each service capability are decided separately. | Approving agency identity does not auto-approve any service; rejecting one document returns only that item without clearing unrelated service approvals. |
| BR-02 (`FR-023`, `TA-US-005-AC04`, `AC15`) | Every decision requires reason, reviewer identity, verification method, and UTC timestamp. | Backend rejects approval/rejection/clarification without structured reason code and reviewer note. |
| BR-03 (`FR-024`, `TA-US-005-AC07`) | Rejected or unapproved services are never publicly discoverable. | Agency with approved identity but zero approved services remains ineligible for patient search; approval alone does not bypass readiness/Razorpay gates. |
| BR-04 (`TA-US-005-AC06`, `AC12`) | Concurrent or incomplete reviews are blocked. | Missing/expired mandatory evidence blocks approval; concurrent reviewer modification returns `409 VERSION_CONFLICT`. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `decision` | Enum (`APPROVED`, `REJECTED`, `INFO_REQUESTED`) | Yes | Valid transition for current application/capability state | `409` on invalid state transition or stale `application_version`. |
| `reason_code` | Enum / String | Yes | Required for all approval, rejection, and info-request decisions | Inline and server validation error if omitted. |
| `public_note` | String | Yes (for rejection / info request) | Safe agent-facing text; must exclude private investigation data | Required when requesting corrections or rejecting. |
| `verification_method` | String / Enum | Yes (for approval) | Must record actual verification method performed | Blocks marking verified/approved without method and evidence refs. |
| `application_version` | Integer / ETag | Yes | Must match current persisted version | Returns `409 VERSION_CONFLICT` if modified by another reviewer. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Super Admin | Yes (queue, snapshots, docs) | Yes (review decisions) | Yes (request corrections) | Yes (agency & services) | No | Cannot delete prior review history; cannot mark verified without required evidence. |
| Travel Agent Applicant | Yes (own status & public notes) | No | Yes (`INFO_REQUESTED` corrections only in `FT-03`) | No | No | Cannot call admin review endpoints (`403`) or see private investigation notes. |
| Patient | No | No | No | No | No | Zero access to application queue or applicant documents. |

#### 7. Acceptance Criteria

**AC-01 — Searchable Queue & Review Detail (`TA-US-005-AC01..AC02`, `FR-021`)**
- Given an authenticated Super Admin on `S08`–`S09`
- When they filter by status, service, submission date, or country and open an application
- Then results use stable cursor pagination without leaking applicant data to other roles, and the detail view shows the immutable snapshot, documents, contact verification, and prior reviews.

**AC-02 — Independent Agency & Service Decisions (`TA-US-005-AC03..AC04`, `AC15..AC18`, `FR-022`–`FR-024`)**
- Given a Super Admin reviewing an application
- When they record separate decisions for agency identity and each requested service with reason code, public note, verification method, and UTC timestamp
- Then each decision is saved transactionally, rejected documents return only the affected item, and unapproved/rejected services remain hidden from patient discovery.

**AC-03 — Incomplete Evidence & Concurrency Guard (`TA-US-005-AC06`, `AC08`, `AC12`)**
- Given an application with missing/expired mandatory country evidence or a concurrent edit by another reviewer
- When Super Admin attempts to approve
- Then approval is blocked with missing-criteria details or `409 VERSION_CONFLICT`, and concurrent approve/reject calls produce at most one consistent outcome.

**AC-04 — Correction Loop & Notification Resilience (`TA-US-005-AC05`, `AC11`)**
- Given Super Admin issues `INFO_REQUESTED`
- When the applicant resubmits (`RESUBMITTED` -> `UNDER_REVIEW`)
- Then prior application and document versions are preserved for audit, and the applicant receives a localized notification (retried independently on queue failure).

**AC-05 — Admin Authorization & Privacy (`TA-US-005-AC09`, `AC14`)**
- Given a Travel Agent or unauthorized user attempting to call review APIs or export analytics
- When the request executes
- Then API and database authorization deny access, and application search/attachments remain excluded from normal analytics exports.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Reviewed evidence remains confidential; private investigation notes excluded from agent-facing reasons; attachments excluded from normal analytics exports (`TA-US-005-AC04`, `AC14`, `AC17`).  
**Expected Verification:** Export and response payload checks confirming zero private note/attachment leakage.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage and short-lived authorized download URLs for Super Admin document inspection (`NFR-001`, `NFR-007`).  
**Expected Verification:** Signed URL expiry and authorization test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `reviewed_at` and `submitted_at` persisted in UTC and displayed in reviewer local timezone (`UAC-01`).  
**Expected Verification:** UTC timestamp verification in audit and review records.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Outcome notifications to applicants use localized templates with English fallback (`TA-US-005-AC11`, `NFR-017`).  
**Expected Verification:** Notification template localization test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Every decision transactionally appends an immutable audit event with actor, UTC timestamp, old/new status, reason, and snapshot version (`TA-US-005-AC10`).  
**Expected Verification:** Audit log inspection after approve/reject/info-request.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Return `409 VERSION_CONFLICT` on stale concurrent reviews; clear validation messages for missing/expired country documents (`TA-US-005-AC06`, `AC08`).  
**Expected Verification:** Concurrency conflict and missing-evidence negative tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Admin privilege enforced at both API and database/RLS layers (`TA-US-005-AC09`, `NFR-006`).  
**Expected Verification:** Non-admin (Agent/Patient) privilege escalation tests against review endpoints.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Transactional update of `AgencyApplication`/`ServiceCapability` + audit + notification outbox; cursor pagination (`TA-US-005-AC01`, `AC10`).  
**Expected Verification:** Transaction atomicity and cursor pagination tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Indexed queue queries with stable cursor pagination (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Pagination stability and filter query test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Stale approval, duplicate simultaneous reviewers, wrong service evidence, expired country document, and non-admin review attempt (`TA-US-005`).  
**Expected Verification:** Negative test suite covering all listed edge cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-04

1. **`AI-Assisted Implementation — Super Admin Application Queue, Review & Correction Workflow`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Super Admin Application Queue, Review & Correction Workflow`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Super Admin Application Queue, Review & Correction Workflow`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Super Admin Application Queue, Review & Correction Workflow`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Super Admin Application Queue, Review & Correction Workflow`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-05: Agency & Service Suspension, Reactivation & Coverage Amendments

**Title / subject:** `Agency & Service Suspension, Reactivation & Coverage Amendments`  
**Feature ID:** `FT-05`  
**Parent Epic:** `EP-02 — Agency Verification, Approval, Razorpay Mapping & Activation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-025..FR-026; TA-US-006; WF-02; S11–S12; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S11–S12 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Super Admin to suspend, deactivate, or reactivate an agency or individual service (`S11`), handle automatic fail-closed eligibility on document expiry, and review versioned coverage/legal profile amendments (`S12`) while preserving the prior approved coverage version until the new version is approved. Suspension immediately removes the agency/service from patient discovery and blocks new invoices/checkout while preserving existing bookings, refund obligations, disputes, and audit history.

**Expected Business Outcome:** Protects new patients from ineligible or expired agencies without erasing active patient records, financial obligations, or refund remediation paths.

#### 2. Functional Scope

**In Scope:**
- Agency-level and service-level `SUSPEND` / `DEACTIVATE` / `REACTIVATE` actions by Super Admin (`S11`) with reason, actor identity, and UTC effective date.
- Immediate removal from patient discovery, blocking of new requests/quotes/invoices/checkout, and `CHAT_RESTRICTED` transition with controlled support path.
- Preservation of existing requests, bookings, refund obligations, and audit history; flagging open cases for operations review and notifying patients without silent agent reassignment.
- Reactivation re-evaluation of document expiry, capability approval, and Razorpay mapping state.
- Versioned coverage/legal change review (`S12`) preserving prior approved coverage during review.

**Out of Scope:**
- Silent reassignment of a new Travel Agent to an affected patient by Super Admin.
- Erasing documented refund obligations or historical records upon suspension.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Super Admin
- Travel Agent (suspended/amended)
- Patient (receives neutral notice on active cases; chooses replacement)

**Main Workflow:**
1. Super Admin initiates agency or service suspension/deactivation (`S11`) with reason and effective UTC date (or system triggers fail-closed expiry).
2. System immediately removes affected agency/service from patient discovery, invalidates search caches, blocks new invoices/checkout, and transitions active chats to `CHAT_RESTRICTED` while preserving authorized refund remediation.
3. Open cases are flagged for operations review and affected patients receive a neutral notification with replacement choice.
4. For coverage amendments (`S12`) or reactivation, system preserves prior approved data during review (when safe) and requires full re-evaluation of documents, capabilities, and Razorpay mapping before reactivation.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-025`, `TA-US-006-AC07`) | Prior approved coverage is preserved during amendment review. | Material legal/coverage changes create a versioned review request; old approved data remains active only while safe. |
| BR-02 (`FR-026`, `BR-026`, `TA-US-006-AC03`, `AC16`) | Suspension blocks new operations while preserving existing obligations. | New listing/requests/quotes/invoices/checkout are blocked; existing bookings, refunds, disputes, and audit history remain intact and actionable. |
| BR-03 (`TA-US-006-AC04`, `AC09`) | No silent patient reassignment. | Admin can record a contingency owner for unresolved work, but patient must explicitly choose any replacement agent. |
| BR-04 (`TA-US-006-AC06`, `AC10`) | Fail-closed expiry and full reactivation check. | Expired verification evidence triggers fail-closed eligibility; reactivation re-evaluates docs, capabilities, and Razorpay state. |
| BR-05 (`TA-US-006-AC13`) | Deactivation requires resolved obligations or contingency plan. | Deactivation is blocked while unresolved obligations remain unless a reviewed contingency plan is attached. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `action_type` | Enum (`SUSPEND`, `DEACTIVATE`, `REACTIVATE`) | Yes | Valid transition for current agency/capability status | Invalid transitions return `409`; duplicate suspension is idempotent. |
| `suspension_reason` | String / Code | Yes | Non-empty structured reason | Blocks action if missing. |
| `effective_at` | UTC Timestamp | Yes | Valid UTC timestamp | Recorded in audit and lifecycle timeline. |
| `contingency_record` | Object / Reference | Conditional (on `DEACTIVATE` with open work) | Required when unresolved obligations exist | Blocks deactivation without attached contingency plan. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Super Admin | Yes (lifecycle, open cases) | Yes (suspension/contingency) | Yes (reactivation/amendment review) | Yes (amendments/reactivation) | No | Cannot silently assign a new Travel Agent to a patient. |
| Travel Agent | Yes (own status & refund remediation) | Yes (coverage amendment request) | No (cannot send messages in `CHAT_RESTRICTED`) | No | No | Retains restricted access only for authorized refund remediation. |
| Patient | Yes (neutral status notice) | No | No | No | No | Retains access to documents/history and can choose replacement agent. |

#### 7. Acceptance Criteria

**AC-01 — Agency & Service Suspension (`TA-US-006-AC01..AC05`, `AC08`, `AC16`, `FR-026`)**
- Given an active agency or service
- When Super Admin suspends the agency or a single service with reason and UTC effective date
- Then the suspended scope is immediately removed from discovery, new requests/quotes/invoices/checkout are blocked, existing bookings/refunds/audit remain intact, open cases are flagged, and service-level suspension leaves unrelated approved services eligible.

**AC-02 — Patient Continuity & No Silent Reassignment (`TA-US-006-AC04`, `AC09`, `AC14`)**
- Given an agency suspended with active patient cases
- When suspension takes effect
- Then existing chats enter `CHAT_RESTRICTED` (blocking agent sends), patients receive a neutral notification with replacement choice, and Super Admin can assign a contingency owner without silently assigning a new Travel Agent.

**AC-03 — Document Expiry & Reactivation Gate (`TA-US-006-AC06`, `AC10`, `AC13`)**
- Given expired verification evidence or a reactivation/deactivation request
- When evidence expires or Super Admin attempts reactivation/deactivation
- Then expiry triggers fail-closed eligibility and alerts operations/agent, reactivation re-evaluates docs, capabilities, and Razorpay state, and deactivation is blocked without a contingency plan if obligations remain.

**AC-04 — Versioned Coverage Amendments (`TA-US-006-AC07`, `AC15`, `FR-025`)**
- Given an approved agency adding a service or amending sensitive legal/geographic scope
- When the change is submitted
- Then approved common details/valid evidence are reused, a versioned review request is created, and prior approved coverage remains published until decision unless unsafe.

**AC-05 — Idempotency, Cache Invalidation & Audit (`TA-US-006-AC11..AC12`)**
- Given duplicate suspension requests or invalid state transitions
- When API calls execute
- Then invalid transitions return `409`, duplicate suspensions are idempotent, all changes are audited, and search caches invalidate before the next request.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Existing patients retain documents and history per permissions and legal retention rules (`TA-US-006-AC14`, `NFR-029`).  
**Expected Verification:** Verify patient document access continuity post-suspension.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Revoke unauthorized future agent access while preserving lawful refund remediation (`TA-US-006-AC16`, `NFR-006`).  
**Expected Verification:** Test that suspended agent cannot send chat messages or create new invoices.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `effective_at` and document expiry checks evaluated in UTC (`UAC-01`).  
**Expected Verification:** UTC expiry boundary test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Neutral patient suspension notices localized with English fallback (`NFR-017`).  
**Expected Verification:** Notification localization check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** All suspension, deactivation, reactivation, and amendment events logged in agency lifecycle timeline (`TA-US-006-AC12`).  
**Expected Verification:** Audit timeline verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Return `409` on invalid state transitions; idempotent handling of duplicate suspension calls (`TA-US-006-AC11`).  
**Expected Verification:** Invalid transition and duplicate call tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only Super Admin may `SUSPEND`/`DEACTIVATE`/`REACTIVATE` (`TA-US-006-AC01`); suspended agent blocked from operational endpoints (`FR-026`).  
**Expected Verification:** Non-admin suspension denial and suspended-agent API block tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Preserve historical `Agency`, `ServiceCapability`, `ServiceCoverage`, and `RazorpayLinkedAccount` mappings; invalidate search cache (`TA-US-006-AC12`, `AC16`).  
**Expected Verification:** Cache invalidation and historical mapping preservation checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Eligibility cache invalidation must propagate before next request acceptance (`TA-US-008-AC12`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Post-suspension search and request submission revalidation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Document expiry during active booking, deactivation with open refunds, provider suspension, and suspended agent attempting new invoice/chat (`TA-US-006`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-05

1. **`AI-Assisted Implementation — Agency & Service Suspension, Reactivation & Coverage Amendments`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Agency & Service Suspension, Reactivation & Coverage Amendments`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Agency & Service Suspension, Reactivation & Coverage Amendments`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Agency & Service Suspension, Reactivation & Coverage Amendments`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Agency & Service Suspension, Reactivation & Coverage Amendments`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-06: Razorpay Linked-Account Onboarding & Provider Eligibility Activation

**Title / subject:** `Razorpay Linked-Account Onboarding & Provider Eligibility Activation`  
**Feature ID:** `FT-06`  
**Parent Epic:** `EP-02 — Agency Verification, Approval, Razorpay Mapping & Activation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-027..FR-029; TA-US-007, TA-US-008; WF-02; S13–S14; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S13–S14 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Super Admin to map and verify each eligible agency's Razorpay linked account (`S13`) with strict `LIVE`/`TEST` environment partitioning, legal-entity consistency checks, and versioned mapping history, and provides the Activation & Operating Readiness Checklist (`S14`) that separates agency approval, service approval, payment/KYC readiness, and operational activation. Enforces fail-closed listing eligibility so no paid service activates until all business, service, linked-account, and policy readiness gates pass.

**Expected Business Outcome:** Prevents unverified, `TEST`-mode, or financially unready agencies from appearing in patient search or collecting payments, while isolating Razorpay secrets and KYC payloads from unauthorized users and logs.

#### 2. Functional Scope

**In Scope:**
- Razorpay linked-account mapping workflow (`S13`): `RZP_NOT_STARTED` -> `RZP_MAPPED` -> `RZP_VERIFIED` -> `RZP_ACTIVE` (or `RZP_ACTION_REQUIRED` / `RZP_SUSPENDED`).
- Unique per-environment (`LIVE`/`TEST`) account ID mapping, legal-entity consistency verification, activation evidence binding, and step-up/four-eye admin authorization where supported.
- Masked Account ID display for permitted admins only; strict exclusion from patient/agent public UI, chat, and logs.
- Readiness & Activation Checklist (`S14`) keeping agency approval, service approval, linked-account activation, payment enablement, and refund capability as separate non-collapsed states.
- Fail-closed `listing_eligible` computation and server-side revalidation before request submission.

**Out of Scope:**
- Agents entering Razorpay API keys or platform credentials.
- Collapsing separate approval/payment/readiness flags into a single boolean override.
- Commercial/legal approval of cross-border Razorpay Route recipient eligibility (`Pending Clarification` per `OD-05`, Section `10.1`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Super Admin
- Razorpay Provider / Integration (external system)
- Travel Agent (toggles `accepting_requests` only after all other gates pass)

**Main Workflow:**
1. Super Admin opens Razorpay Linked-Account Onboarding (`S13`) for an approved agency, enters `razorpay_account_id`, `LIVE`/`TEST` mode, verification source, and evidence reference.
2. Backend validates format, enforces DB uniqueness per environment, verifies legal-entity/environment match, and transitions `RZP_MAPPED` -> `RZP_VERIFIED` -> `RZP_ACTIVE` only with required evidence.
3. Super Admin reviews the Readiness Checklist (`S14`) showing separate gates (agency, service, operational readiness, linked account, payment/refund readiness).
4. Once all gates pass and the agent enables `accepting_requests`, the service becomes `listing_eligible` in `LIVE` mode; any expiry, revocation, or `RZP_SUSPENDED` event fails closed immediately.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-027`, `TA-US-007-AC04`, `AC08`) | One verified Razorpay linked account per agency/environment with history. | DB unique constraint prevents duplicate `account_id` per environment; reassignment requires reviewed support process preserving history. |
| BR-02 (`TA-US-007-AC06`, `AC17`) | Manual Account ID entry alone never marks `RZP_VERIFIED` or `RZP_ACTIVE`. | Requires provider identity/environment match and activation evidence; mismatches set `RZP_ACTION_REQUIRED`. |
| BR-03 (`FR-028`, `TA-US-008-AC05`) | Separate tracking of agency, service, payment/KYC, and activation states. | States are never collapsed into a single `Active` flag; `accepting_requests` defaults `false`. |
| BR-04 (`FR-029`, `TA-US-008-AC01..AC03`) | Fail-closed activation and listing eligibility. | Missing/stale/suspended inputs fail closed; `TEST` accounts never appear in `LIVE` patient search. |
| BR-05 (`TA-US-007-AC10..AC11`) | Strict secret and Account ID masking. | Account IDs masked for permitted admins only; Razorpay API keys in KMS/secret store; no raw KYC/bank details in logs. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `razorpay_account_id` | String (masked on display) | Yes | Plausible provider format + DB uniqueness per `environment` + independent/evidence verification | Reject duplicate/invalid ID; regex alone never marks verified. |
| `environment` | Enum (`LIVE`, `TEST`) | Yes | Must match provider account environment | Mismatch sets `RZP_ACTION_REQUIRED`; `TEST` partitioned from `LIVE` search. |
| `activation_evidence_id` | Reference | Yes (for `RZP_VERIFIED`/`RZP_ACTIVE`) | Valid clean evidence bound to mapping version | Blocks `RZP_VERIFIED`/`RZP_ACTIVE` if missing/stale. |
| `listing_eligible` | Boolean (server-computed) | System | Computed from agency + service + geo + readiness + `accepting_requests` + `LIVE` `RZP_ACTIVE` | Never client-writable; fails closed if any gate is false/stale. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Super Admin | Yes (masked ID, separate gates) | Yes (mapping record) | Yes (state transitions with evidence) | Yes (activation check) | No | Cannot override legal/provider eligibility gates (`TA-US-008-AC11`). |
| Travel Agent | Yes (own readiness status) | No | Yes (`accepting_requests` toggle only after gates pass) | No | No | Never enters Razorpay API keys or sees unmasked platform secrets. |
| Patient | No (never sees Account ID) | No | No | No | No | Sees only `LIVE` eligible agents in discovery. |

#### 7. Acceptance Criteria

**AC-01 — Linked-Account Mapping & Uniqueness (`TA-US-007-AC01..AC08`, `AC17`, `FR-027`)**
- Given a Super Admin onboarding an agency's Razorpay linked account (`S13`)
- When they submit `account_id`, `LIVE`/`TEST` mode, and verification evidence
- Then DB uniqueness per environment is enforced, legal-entity/environment mismatch sets `RZP_ACTION_REQUIRED`, and `RZP_VERIFIED`/`RZP_ACTIVE` cannot be set from a manual Account ID alone.

**AC-02 — Secret Hygiene & Masking (`TA-US-007-AC10..AC11`, `AC18`)**
- Given a mapped Razorpay linked account
- When viewed in admin UI, patient/agent UI, chat, analytics, or logs
- Then Account ID is masked for permitted admins only, hidden from patients/public profiles/chat/logs, and raw KYC payloads/API keys never enter logs or notifications.

**AC-03 — Separate Readiness Gates & Fail-Closed Listing (`TA-US-008-AC01..AC05`, `AC10`, `AC15`, `FR-028`–`FR-029`)**
- Given an agency with multiple services on `S14`
- When eligibility is evaluated
- Then agency approval, service approval, operational readiness, linked-account activation, payment enablement, and refund capability are displayed separately per service, `TEST` accounts never appear in `LIVE` search, and missing/stale gates fail closed.

**AC-04 — Provider Suspension & Continuity (`TA-US-008-AC06..AC08`, `AC12..AC14`)**
- Given an active agency whose Razorpay state becomes `RZP_SUSPENDED` or evidence expires
- When the state changes
- Then the agency is removed from listings, caches invalidate before the next request, new checkout is blocked, existing bookings/payments/refunds remain accessible, and no automated patient reassignment occurs.

**AC-05 — Provider Outage & Exception Alerts (`TA-US-007-AC12`, `AC16`, `TA-US-008-AC09`)**
- Given a Razorpay verification outage, expiry, or duplicate/mismatch attempt
- When verification runs
- Then mapping remains pending without falsely marking verified, retries avoid duplicate provider accounts, and Super Admin receives an exception alert.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Commercial/geographic Razorpay Route eligibility and cross-border recipient rules must be signed off by Finance/Legal before production (`Section 10.1`, `OD-05` `Pending Clarification`). No raw KYC/bank details in logs (`TA-US-007-AC11`).  
**Expected Verification:** Feature flag / jurisdiction gate check and log redaction audit.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Razorpay API keys in KMS/secret manager; Account IDs masked; step-up/four-eye admin authorization where supported (`TA-US-007-AC09..AC11`, `NFR-002`).  
**Expected Verification:** Secret-manager isolation check and masked-ID response verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `verified_at` and `provider_last_checked_at` stored in UTC (`TA-US-008-AC05`).  
**Expected Verification:** UTC timestamp verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Admin checklist labels and patient-safe ineligible/no-match errors localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale fallback check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** All mapping creations, versioned changes, and state transitions audited without tokens/secrets/full KYC docs (`TA-US-007-AC18`, `NFR-010`).  
**Expected Verification:** Audit log inspection confirming masked/redacted payloads.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Provider outage leaves mapping pending with safe retry; duplicate/mismatched Account IDs return safe errors (`TA-US-007-AC12`).  
**Expected Verification:** Provider timeout and duplicate-mapping tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only authorized Super Admin may map/verify linked accounts; `listing_eligible` is never client-writable (`TA-US-008-AC15`, `NFR-006`).  
**Expected Verification:** Client-tampering and non-admin API denial tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `RazorpayLinkedAccount` entity (`Section 9`); unique DB constraint on `(account_id, environment)`; historical invoices retain original mapping version (`TA-US-007-AC19`).  
**Expected Verification:** Unique constraint test and mapping-version preservation check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Eligibility cache invalidation propagates before next request (`TA-US-008-AC12`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Cache invalidation latency/correctness test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Duplicate Account ID, `TEST`/`LIVE` confusion, provider outage, wrong legal entity, unsupported country, stale cached list, and `RZP_SUSPENDED` (`TA-US-007`, `TA-US-008`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-06

1. **`AI-Assisted Implementation — Razorpay Linked-Account Onboarding & Provider Eligibility Activation`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Razorpay Linked-Account Onboarding & Provider Eligibility Activation`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Razorpay Linked-Account Onboarding & Provider Eligibility Activation`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Razorpay Linked-Account Onboarding & Provider Eligibility Activation`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Razorpay Linked-Account Onboarding & Provider Eligibility Activation`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-03: Patient Travel Case Creation, Agent Discovery & Request Management

**Epic Description:** Enables Patients to create Travel Assistance Cases with service-specific itinerary/accessibility needs (without exposing clinical diagnoses), discover eligibility-filtered Travel Agents, manually select one agent per service with explicit per-agent disclosure consent, withdraw or replace agents safely, and allows Travel Agents to manage incoming requests, missing-information tasks, dependencies, service-scoped chat, private document exchange, and evidence-backed status provenance.

---

### Feature FT-07: Patient Travel Assistance Case Creation & Service Selection

**Title / subject:** `Patient Travel Assistance Case Creation & Service Selection`  
**Feature ID:** `FT-07`  
**Parent Epic:** `EP-03 — Patient Travel Case Creation, Agent Discovery & Request Management`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-030..FR-031; TA-US-009; WF-03; S15–S16; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S15–S16 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Provides authenticated patients linked to an appropriate medical journey with the Travel Assistance Home (`S15`) and Travel Request Wizard (`S16`) to create a `CASE_DRAFT` (even when hospital admission dates are tentative), select any non-empty subset of the five approved travel-service types, capture minimal service-relevant itinerary, traveller, attendant, and accessibility data (excluding clinical diagnosis by default), autosave versioned drafts across refresh/network loss, and atomically submit `CASE_ACTIVE` with child `PENDING_AGENT` service requests.

**Expected Business Outcome:** Patients can initiate modular, service-specific travel assistance requests tailored to their medical journey without bundled-service lock-in or unnecessary clinical data exposure.

#### 2. Functional Scope

**In Scope:**
- Travel Assistance Home (`S15`) and Request Wizard (`S16`) for authenticated eligible patients.
- Selection of any non-empty subset of `FLIGHT`, `VISA`, `ACCOMMODATION`, `GROUND_TRANSPORT`, `MEDICAL_TRAVEL_SUPPORT`.
- Common case form (origin/destination country, hospital linkage, tentative/confirmed journey window, travellers, attendants, preferred language, special assistance) plus dynamic Annex A service fields.
- Validation of traveller vs. attendant counts, normalized geography, tentative hospital date indicators, and stale-data refresh prompts.
- Versioned draft autosave, non-destructive service removal from draft, and clear disclosure that VG Cares coordinates agents only without guaranteeing supplier outcomes.

**Out of Scope:**
- Requiring bundled services or exposing patient clinical diagnosis to Travel Agents by default.
- Automatic agent pairing or sending requests without per-agent disclosure consent (handled in `FT-08`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Travel Case & Service Request Engine (system)

**Main Workflow:**
1. Authenticated patient opens Travel Assistance Home (`S15`) and starts a `CASE_DRAFT` (`S16`), even if admission dates are tentative.
2. Patient selects one or more travel-service types and enters common trip details (origin/destination, travellers, attendants, preferred language) plus dynamic service-specific fields.
3. System validates normalized geography, traveller/attendant constraints, and required conditional fields on both client and server, autosaving versioned drafts.
4. Patient reviews the coordination disclaimer and proceeds to agent discovery and per-agent consent (`FT-08`), which atomically submits `CASE_ACTIVE` and child `PENDING_AGENT` requests.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-030`, `TA-US-009-AC03`, `AC06`) | A case supports any non-empty subset of services, independently tracked. | No bundled-service requirement; max one active selected agency per service at submission. |
| BR-02 (`FR-031`, `TA-US-009-AC10`) | Minimal service-relevant data only; no default diagnosis sharing. | Medical accommodation/accessibility fields capture functional travel needs only, never revealing diagnosis to agents by default. |
| BR-03 (`TA-US-009-AC02`, `AC12`) | Tentative admission dates allowed with clear labeling. | `CASE_DRAFT` permitted without confirmed admission; if hospital date changes before submit, show stale-data indicator and require reconfirmation. |
| BR-04 (`TA-US-009-AC08`) | Coordination-only disclaimer. | UI clearly informs patient that VG Cares coordinates agents only and does not guarantee flights, visas, rooms, or approvals. |
| BR-05 (`TA-US-009-AC11`) | Traveller and attendant count consistency. | Attendant count cannot exceed traveller limits or conflict with passenger rules. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `selected_services` | Array of Enum | Yes | Non-empty subset of the 5 approved service types | Submit blocked if empty. |
| `origin_country` / `destination_country` | ISO Country Code | Yes | Normalized ISO geography | Reject invalid geo codes. |
| `travel_window` | Date Range (local + TZ) | Yes | Valid dates for service, not earlier than allowed horizon; tentative flag if unconfirmed | Inline error on invalid/past dates; tentative label shown when unconfirmed. |
| `passenger_count` / `attendant_count` | Integer | Yes | Positive integer within configured limits; attendants <= valid limit relative to travellers | Inline validation error if conflicting or out of bounds. |
| `accessibility_needs` | Structured / String | No | Functional travel needs only (no diagnosis) | Stored minimally; scoped to relevant service. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own cases/drafts) | Yes (own `CASE_DRAFT`) | Yes (own `CASE_DRAFT`) | N/A | Yes (remove service from draft) | Cannot view other patients' cases (`403`/`404`). |
| Travel Agent | No (until submitted with consent) | No | No | No | No | Never sees `CASE_DRAFT` or unconsented services. |
| Hospital Coordinator | Yes (linked hospital reference) | No | No | No | No | Publishes schedule events (`FT-18`), not travel drafts. |

#### 7. Acceptance Criteria

**AC-01 — Case Creation & Modular Service Selection (`TA-US-009-AC01..AC04`, `AC08`, `FR-030`)**
- Given an authenticated eligible patient linked to a medical journey
- When they start a Travel Assistance Case (`S15`–`S16`)
- Then they can create a `CASE_DRAFT` even with tentative admission dates, select any non-empty subset of the 5 service types, view the coordination-only disclaimer, and enter common trip/traveller/attendant details.

**AC-02 — Dynamic Service Fields & Data Minimization (`TA-US-009-AC05`, `AC10..AC11`, `FR-031`)**
- Given selected services in the request wizard
- When the patient fills dynamic Annex A fields
- Then required/conditional fields are validated on client and server, attendant/passenger conflicts are rejected, and clinical diagnoses are never collected or exposed to agents by default.

**AC-03 — Normalized Geography & Timezone Display (`TA-US-009-AC07`)**
- Given origin/destination and journey dates
- When entered and saved
- Then countries/cities use normalized ISO/geo identifiers, dates display in relevant locale/timezone, and timestamps use UTC instants.

**AC-04 — Versioned Autosave & Hospital Date Change Indicator (`TA-US-009-AC09`, `AC12..AC13`)**
- Given an interrupted draft, refresh, hospital date update, or service removal
- When the patient resumes, refreshes, or deletes a draft service
- Then autosave prevents duplicate cases or lost forms, hospital date shifts show a stale-data reconfirmation prompt, and removing a draft service deletes only its unsent data.

**AC-05 — Atomic Submission (`TA-US-009-AC14..AC15`)**
- Given a complete draft with per-service agent selection and consent
- When submitted
- Then `CASE_ACTIVE` and child `PENDING_AGENT` requests are created atomically, or the full submission aborts safely if any agency/service validation fails.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Collect only service-relevant travel/accessibility needs; never expose clinical diagnosis by default (`FR-031`, `UAC-04`).  
**Expected Verification:** Payload inspection confirming no clinical diagnosis fields sent to agents.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted database at rest (`NFR-001`, `NFR-002`).  
**Expected Verification:** Transport and storage encryption check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Draft/case timestamps stored in UTC; travel window displayed in relevant locale and timezone (`TA-US-009-AC07`, `UAC-01`).  
**Expected Verification:** UTC storage and local display check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Wizard labels, disclaimers, and validation errors localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale resource check on `S15`–`S16`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Case creation, draft submission, and service removal events logged with actor, UTC time, and correlation ID (`NFR-010`).  
**Expected Verification:** Audit log check on case submission.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Atomic submission rollback on invalid agency/service with safe retry; field-level `400`/`422` validation errors (`TA-US-009-AC15`, `UAC-09`).  
**Expected Verification:** Failed-submission rollback and retry test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Case creation/editing restricted to owning `PATIENT` (`TA-US-033-AC03`, `NFR-006`).  
**Expected Verification:** Cross-patient IDOR access denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `TravelCase` and `ServiceRequest` entities (`Section 9`); atomic transaction for `CASE_ACTIVE` + child `PENDING_AGENT` requests (`TA-US-009-AC15`).  
**Expected Verification:** Transaction atomicity and FK constraint checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Versioned autosave without duplicate case creation on network retry (`TA-US-009-AC09`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Autosave idempotency test under simulated network loss.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** No confirmed hospital date, same-day travel, attendants > travellers, interrupted draft, and hospital date change mid-draft (`TA-US-009`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-07

1. **`AI-Assisted Implementation — Patient Travel Assistance Case Creation & Service Selection`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Patient Travel Assistance Case Creation & Service Selection`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Patient Travel Assistance Case Creation & Service Selection`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Patient Travel Assistance Case Creation & Service Selection`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Patient Travel Assistance Case Creation & Service Selection`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-08: Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent

**Title / subject:** `Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`  
**Feature ID:** `FT-08`  
**Parent Epic:** `EP-03 — Patient Travel Case Creation, Agent Discovery & Request Management`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-032..FR-035; TA-US-010, TA-US-011; WF-03; S17–S19; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S17–S19 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Patients to search and compare only currently eligible Travel Agents (`S17`–`S18`) filtered server-side by approved service, exact directional geography/city, active operational/Razorpay eligibility, language, and verified capability, with safe empty-result handling (zero fabricated matches or auto-assignment). Patients manually select exactly one active agent per requested service (`S19`), review each agency's terms and data categories to be shared, grant explicit per-agent disclosure consent, and atomically send `PENDING_AGENT` requests with idempotent retry and isolated per-request chat thread creation.

**Expected Business Outcome:** Patients retain full control over who receives their travel information, while ensuring zero unapproved or ineligible agencies are ever surfaced or assigned.

#### 2. Functional Scope

**In Scope:**
- Server-filtered agent discovery (`S17`) with deterministic sorting and cursor pagination (default 20, max 50).
- Public agency eligibility profile (`S18`) displaying approved name, exact coverage, confirmed languages/availability/policies, and authentic feedback only (no live ticket/hotel prices, guaranteed visa approvals, or invented ratings).
- Empty-result safe state offering filter revision and support guidance without auto-assignment.
- Manual one-agent-per-service selection (`S19`) with no default preselected agent, per-service disclosure review, explicit consent capture (`ConsentRecord`), and atomic backend revalidation of all gates on send.
- Creation of one isolated service-bound chat thread and one idempotent notification per sent request.

**Out of Scope:**
- Auto-pairing or silent agent assignment without patient selection.
- Broadcasting patient identity/attachments to multiple agencies or sharing sensitive passport/medical data in search logs.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Eligibility & Matching Engine (system)
- Consent & Notification Services (system)

**Main Workflow:**
1. Patient opens Eligible Agent Search (`S17`) for a selected service; backend filters agencies by approved capability, exact geography, `LIVE` Razorpay readiness, and `accepting_requests`.
2. If zero agents match, system displays safe empty-state guidance; otherwise patient compares public profiles (`S18`) and manually selects one agent per service (`S19`).
3. On review (`S19`), patient inspects each service, chosen agency, data categories to be shared, and agency terms, and checks each consent box separately.
4. On send, backend revalidates all eligibility gates, consent version, and patient ownership in one transaction, creates immutable `PENDING_AGENT` `ServiceRequest` records, creates one isolated chat thread per request, and queues one notification per send.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-032`, `TA-US-010-AC01`, `AC04`) | Discovery filters strictly by approved service, exact geography, and live eligibility. | Unapproved agents never leak via URL, cache, image, or API; unknown optional capabilities never satisfy positive filters. |
| BR-02 (`FR-035`, `TA-US-010-AC08`) | Safe empty-result handling. | Zero-match searches display filter-revision and support guidance without fabricating agencies or auto-assigning. |
| BR-03 (`FR-033`, `BR-003`, `TA-US-011-AC01..AC03`) | Manual one-agent-per-service selection; no preselection. | Patient may pick different agents for different services or the same agent across services; no default preselection or broadcast. |
| BR-04 (`FR-034`, `BR-004`, `TA-US-011-AC04..AC06`) | Explicit per-agent consent before disclosure. | No agent receives patient identity/attachments until patient confirms sharing and sends the request. |
| BR-05 (`TA-US-011-AC07`, `AC11`, `AC14`) | Transactional revalidation and idempotent send. | If a chosen agency becomes ineligible before send, return `AGENT_NO_LONGER_ELIGIBLE` without partial inconsistent send; same idempotency key returns identical result. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `service_type` | Enum | Yes | One of 5 approved capabilities | Required filter parameter. |
| `origin_country` / `destination_country` / `city` | Normalized ISO/Code | Yes | Exact directional match (for Flight/Visa) or local city (Accommodation/Transport/Medical Support) | Reject invalid geo codes. |
| `result_cursor` / `limit` | String / Integer | No | Stable cursor; default 20, max 50 | Cap page size at 50. |
| `selected_agency_id_by_service` | Map (`service -> agency_id`) | Yes (at send) | Exactly one active eligible `agency_id` per requested service | Revalidated transactionally on send; `AGENT_NO_LONGER_ELIGIBLE` if stale. |
| `consent_snapshot` | Object (`purpose`, `agency_id`, `service_type`, `data_categories`, `notice_version`, `locale`, `granted_at_utc`) | Yes (per service) | Explicit unchecked-by-default checkbox per service/agency | Blocks send until all selected services have explicit consent. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (eligible public profiles, own consent) | Yes (agent selections, consent, requests) | Yes (before send) | N/A | No | Cannot view private KYC/bank data of agencies. |
| Travel Agent | Yes (own public profile) | No | No | No | No | Receives request data only after patient consent and send. |
| Super Admin | Yes (eligibility & consent audit) | No | No | No | No | Cannot silently assign an agent to a patient (`TA-US-006-AC09`). |

#### 7. Acceptance Criteria

**AC-01 — Eligibility-Filtered Discovery & Public Profile (`TA-US-010-AC01..AC07`, `FR-032`)**
- Given a patient searching for agents for a requested service (`S17`–`S18`)
- When the search API executes
- Then only agencies passing current admin, exact directional geography, readiness, and `LIVE` Razorpay gates are returned with cursor pagination (default 20, max 50), no live prices/guaranteed visas/invented ratings are shown, and unapproved agents never leak via direct URL or cache.

**AC-02 — Empty Results & Stale Eligibility Revalidation (`TA-US-010-AC08..AC09`, `FR-035`)**
- Given a search with zero matching agents or an agent losing eligibility after profile view
- When results render or the patient submits
- Then empty results show filter-revision/support guidance without auto-assignment, and stale selections fail safely with `AGENT_NO_LONGER_ELIGIBLE`.

**AC-03 — Manual Selection & Per-Service Disclosure Consent (`TA-US-011-AC01..AC06`, `FR-033`–`FR-034`)**
- Given a patient on the assignment screen (`S19`)
- When they select one agent per service
- Then no agent is preselected by default, each service/agency displays its data categories, terms, and separate consent checkbox, and no agent sees patient identity/attachments prior to send.

**AC-04 — Atomic Send, Thread Isolation & Idempotency (`TA-US-011-AC07..AC11`, `AC13..AC14`)**
- Given explicit consent and valid selections
- When the patient sends the request (including idempotent retries)
- Then backend revalidates all gates atomically, creates immutable `PENDING_AGENT` `ServiceRequest` records, creates one isolated chat thread per request, emits one notification per send, and avoids partial inconsistent sends if one agency became ineligible.

**AC-05 — Search Privacy & Non-Latin Localization (`TA-US-010-AC10..AC11`, `AC13`, `TA-US-011-AC12`)**
- Given non-Latin search text, search analytics logging, or post-send consent withdrawal
- When executed
- Then non-Latin queries do not corrupt stored identifiers, search logs exclude passport/medical details, and consent withdrawal halts future optional disclosures.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Explicit `ConsentRecord` per agency/service (`TA-US-011-AC05`); search analytics exclude passport/medical details (`TA-US-010-AC13`); public profile excludes KYC/bank data (`TA-US-010-AC10`).  
**Expected Verification:** Consent record inspection and search-log privacy audit.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage; direct URL/API access to unapproved profiles fails closed (`TA-US-010-AC07`, `NFR-001`).  
**Expected Verification:** Direct URL probing test for unapproved agency profiles.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `granted_at_utc` and request `created_at` stored in UTC (`TA-US-011-AC05`, `UAC-01`).  
**Expected Verification:** UTC timestamp verification on consent and request records.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Localized labels, agency terms, consent notices, and non-Latin search text support without corrupting ISO/enum codes (`TA-US-010-AC11`, `NFR-017`).  
**Expected Verification:** Non-Latin search query and localized consent notice test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Consent grants/withdrawals and request submissions produce append-only audit events (`TA-US-032-AC05`, `NFR-010`).  
**Expected Verification:** Audit log verification on request send and consent grant.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Safe `AGENT_NO_LONGER_ELIGIBLE` error without partial inconsistent send (`TA-US-010-AC09`, `TA-US-011-AC11`).  
**Expected Verification:** Mid-checkout eligibility loss simulation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only owning `PATIENT` can assign agents or grant consent (`TA-US-011-AC07`, `NFR-006`).  
**Expected Verification:** Cross-patient assignment denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ServiceRequest`, `ConsentRecord`, and `ChatMessage` thread initialization in one transaction; `Idempotency-Key` support (`TA-US-011-AC14`, `TA-US-037-AC05`).  
**Expected Verification:** Idempotent retry test and unique active assignment constraint check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Indexed geographic capability search; deterministic cursor pagination (default 20, max 50) (`TA-US-010-AC05`, `TA-US-038-AC05`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Cursor pagination and indexed filter query test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Zero search results, stale cached eligibility, agency loses eligibility mid-send, one service fails in multi-service case, and duplicate send click (`TA-US-010`, `TA-US-011`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-08

1. **`AI-Assisted Implementation — Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Eligibility-Filtered Agent Discovery & Manual Agent Assignment with Consent`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-09: Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox

**Title / subject:** `Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`  
**Feature ID:** `FT-09`  
**Parent Epic:** `EP-03 — Patient Travel Case Creation, Agent Discovery & Request Management`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-036..FR-040; TA-US-012, TA-US-013, TA-US-014; WF-03; S20–S24; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S20–S24 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Patients to withdraw `PENDING_AGENT` requests or manually replace declined/timed-out/withdrawn agents (`S20`) with renewed consent and strict revocation of the prior agent's new access (while preserving historical obligations, invoices, and bookings). Simultaneously provides Approved Travel Agents with a cursor-paginated Request Inbox (`S21`) and Request Detail (`S22`) to accept, decline, or mark requests `IN_PROGRESS`, issue structured Missing Information Requests (`S23`) without demanding unrestricted medical records, and track service dependency milestones (`S24`) without prematurely confirming bookings.

**Expected Business Outcome:** Ensures timely, accountable request handling with automatic 12h reminder / 24h timeout recovery, zero silent agent reassignment, and strict cross-agency data isolation.

#### 2. Functional Scope

**In Scope:**
- Patient withdrawal of `PENDING_AGENT` requests and manual replacement (`S20`) linked by `replacement_of_id` with renewed consent.
- Automatic 12-hour agent reminder and 24-hour unanswered `PENDING_AGENT` timeout guarded by optimistic state/version checks.
- Revocation of prior agent's new access (read-only chat, blocked old quotes) while surfacing existing supplier bookings, invoices, and unsettled refunds.
- Travel Agent Request Inbox (`S21`) and Detail (`S22`) with cursor pagination, filters, optimistic `accept`/`decline`/`IN_PROGRESS` transitions (`expected_version`).
- Structured Missing Information Request (`S23`) and Case Dependency Milestone tracker (`S24`) referencing authorized hospital records rather than agent-authored clinical claims.

**Out of Scope:**
- Automatic selection of a replacement agent on decline/timeout or silent payment redirection to a replacement agent.
- Cross-agent visibility into another agent's chat or attachments.
- Satisfying mandatory status-transition evidence rules via chat text or closing a missing-info task.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Approved Travel Agent
- Timeout / Reminder Scheduler (system)

**Main Workflow:**
1. Patient submits a `PENDING_AGENT` request; Travel Agent views it in their scoped Request Inbox (`S21`) and Detail (`S22`) with minimum itinerary needs and consented attachments.
2. Agent either accepts (`ACCEPTED` -> `IN_PROGRESS`), declines with reason (`DECLINED`), or requests missing information (`S23`) with specific fields/document categories and due date.
3. If unanswered at 12h, system sends a reminder; at 24h (or upon patient withdrawal/agent decline), patient uses `S20` to manually choose a replacement agent with renewed consent.
4. System creates a new `ServiceRequest` (`replacement_of_id`), sets old chat read-only, invalidates old quotes, surfaces any existing financial/booking obligations, and tracks service dependencies (`S24`).

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-036`, `TA-US-012-AC05`) | Withdrawal and replacement are patient-controlled under state restrictions. | Neither decline nor 24h timeout auto-selects a replacement; patient opens eligible list and chooses manually. |
| BR-02 (`FR-037`, `TA-US-012-AC08`, `AC12`, `AC14`) | Replacement revokes prior agent's new access while preserving obligations. | Old chat becomes read-only, old quotes fail acceptance, and existing invoices/captures remain with original issuer (never silently redirected). |
| BR-03 (`FR-038`, `TA-US-013-AC01`, `AC07`) | Agents receive only requests assigned to their approved agency/service. | Inbox and actions enforce agency/service scope; cross-agency accept/decline returns `403`/`404`. |
| BR-04 (`FR-039`, `TA-US-013-AC06`, `AC10`) | Optimistic concurrency on accept/decline/timeout. | Expired, withdrawn, suspended, or concurrently modified requests return `409`; timeout job checks version so simultaneous accept is not overwritten. |
| BR-05 (`FR-040`, `TA-US-014-AC03`, `AC10`, `AC14`) | Dependencies and info requests do not alter unrelated services or fabricate hospital records. | Info requests cannot demand full medical records; closing a task never marks external booking `CONFIRMED`; visa/flight dependencies reference authorized hospital records. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `expected_version` | Integer / ETag | Yes (on transitions) | Must match persisted `ServiceRequest` version | Returns `409` on concurrent accept/decline/withdraw/timeout. |
| `declined_reason` | String / Code | Yes (on `DECLINE`) | Non-empty; must exclude sensitive third-party info | Blocks decline if empty. |
| `replacement_of_id` | UUID / Reference | Conditional (on replacement) | Links new `ServiceRequest` to superseded request | Preserves immutable history of old request. |
| `requested_fields` / `due_at` | Structured / UTC Timestamp | Yes (on `S23`) | Service-specific fields; valid future due date | Rejects demands for broad clinical records by default. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own requests, tasks, dependencies) | Yes (withdraw, replace, upload info) | No | N/A | No | Cannot review/overwrite historical obligations on replacement. |
| Travel Agent | Yes (assigned requests only) | Yes (info requests `S23`) | Yes (accept, decline, `IN_PROGRESS`) | No | No | Cannot view other agencies' requests, chat, or attachments. |
| Super Admin | Yes (audit & dispute oversight) | No | No | No | No | Cannot silently assign replacement agent. |

#### 7. Acceptance Criteria

**AC-01 — Patient Withdrawal, Timeout & Manual Replacement (`TA-US-012-AC01..AC07`, `FR-036`)**
- Given a `PENDING_AGENT` or `DECLINED` service request
- When the patient withdraws before acceptance, or the 12h reminder / 24h timeout triggers, or the patient replaces the agent (`S20`)
- Then withdrawal marks `WITHDRAWN` (blocking late accept), timeout checks `expected_version` against concurrent acceptance, no auto-reassignment occurs, and replacement creates a linked request (`replacement_of_id`) with renewed consent.

**AC-02 — Prior Agent Access Revocation & Obligation Continuity (`TA-US-012-AC08..AC14`, `FR-037`)**
- Given a replaced service request
- When replacement completes
- Then the prior agent's chat becomes read-only, old quotes fail acceptance, existing supplier bookings/invoices/unsettled refunds are surfaced without silent payment redirection, and historical superseded requests remain in audit.

**AC-03 — Scoped Agent Inbox & Concurrent Transitions (`TA-US-013-AC01..AC13`, `FR-038`–`FR-039`)**
- Given an Approved Travel Agent on `S21`–`S22`
- When viewing requests or executing `ACCEPT`, `DECLINE`, or `IN_PROGRESS`
- Then only requests for their approved agency/service appear with cursor pagination and UTC-backed local deadlines, invalid/late/suspended/concurrent attempts return `409`, and `IN_PROGRESS` remains independent of supplier booking.

**AC-04 — Structured Missing Information Requests (`TA-US-014-AC01..AC06`, `AC09..AC13`)**
- Given an accepted request needing additional details (`S23`)
- When the agent sends a structured info request and the patient uploads via the document center
- Then broad medical records are disallowed, invalid uploads retain the task with correction guidance, and closing the info task never falsely marks an external booking `CONFIRMED`.

**AC-05 — Dependency Tracking & Pre-Commitment Gates (`TA-US-014-AC07..AC08`, `AC14..AC15`, `FR-040`)**
- Given a multi-service case with hospital/visa/flight dependencies (`S24`)
- When dependencies are viewed or paid commitments are checked
- Then unrelated services are not auto-changed, separate agents cannot read each other's files, hospital records cannot be authored by agents, and final non-refundable bookings require captured invoice, funding readiness, quote, and travel/hospital gates.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Info requests cannot demand full medical records (`TA-US-014-AC03`); replaced agent loses access to new documents/messages (`FR-037`).  
**Expected Verification:** Access revocation test post-replacement and info-request field restriction check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage; private document center uploads (`NFR-001`, `NFR-002`, `NFR-008`).  
**Expected Verification:** Upload security and signed-URL check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** 12h/24h deadlines and `due_at` calculated server-side in UTC and displayed in agent/patient local timezone (`TA-US-013-AC11`, `TA-US-031-AC11`).  
**Expected Verification:** Server-side UTC timeout boundary test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Decline reasons, info request prompts, and reminder notifications localized with English fallback (`TA-US-013-AC12`, `NFR-017`).  
**Expected Verification:** Localized notification and UI check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Accept, decline, withdraw, timeout, replacement, and info-request due-date changes audited with actor, UTC time, and correlation ID (`NFR-010`).  
**Expected Verification:** Audit log verification on state transitions and replacements.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `409` on stale `expected_version` or invalid state (expired/withdrawn/suspended); email queue failure does not revert accepted request (`TA-US-013-AC06`, `AC09`).  
**Expected Verification:** Concurrency `409` and notification-failure resilience tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Agency/service scope enforced on inbox, detail, accept/decline, and info-request endpoints (`TA-US-013-AC07`, `NFR-006`).  
**Expected Verification:** Cross-agency accept/read IDOR tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Transactional state update + audit + outbox; cursor pagination on inbox (`TA-US-013-AC02`, `AC09`); `replacement_of_id` linkage (`TA-US-012-AC06`).  
**Expected Verification:** Transaction atomicity and cursor pagination tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Indexed inbox queries (`scope`, `status`, `created_at`) and deduplicated reminder/timeout outbox workers (`TA-US-014-AC11`, `NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Inbox pagination and duplicate-reminder suppression tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Concurrent accept vs. 24h timeout, late acceptance after withdrawal, suspended agent accept attempt, replacement with existing bookings/invoices, and agent replaced mid-upload (`TA-US-012`–`TA-US-014`).  
**Expected Verification:** Negative test suite covering all listed edge cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-09

1. **`AI-Assisted Implementation — Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Patient Agent Withdrawal, Replacement & Travel Agent Request Inbox`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-10: Service-Scoped Secure Chat, Document Center & Evidence Provenance

**Title / subject:** `Service-Scoped Secure Chat, Document Center & Evidence Provenance`  
**Feature ID:** `FT-10`  
**Parent Epic:** `EP-03 — Patient Travel Case Creation, Agent Discovery & Request Management`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-041..FR-044, FR-101..FR-102; TA-US-015, TA-US-016, TA-US-040; UAC-16..UAC-18; S25–S26, S67; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S25–S26, S67 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Provides a one-to-one service-bound realtime chat (`S25`) and private Service Document Center (`S26`) for the owning Patient and assigned Travel Agent, enforcing strict websocket/API/storage authorization, malware quarantine, short-lived signed URLs, and post-replacement/suspension access revocation. Integrates the Evidence Provenance & Status Transition engine (`S67`, `TA-US-040`) with `E0`/`E1`/`E2` evidence levels, keeping evidence lifecycle (`EVIDENCE_PENDING_UPLOAD`..`EVIDENCE_SUPERSEDED`) distinct from business statuses, distinguishing `Agent-Reported / Evidence Attached` from `Source-Verified`, and preserving prior substantiated states when evidence is invalid, expired, or disputed.

**Expected Business Outcome:** Enables secure, auditable patient–agent communication and file exchange while ensuring critical external milestones are backed by verified provenance and never forged via chat text or unscanned uploads.

#### 2. Functional Scope

**In Scope:**
- One-to-one service-bound chat (`S25`) with `1–4000` char trimmed messages, HTML/script sanitization, `client_message_id` idempotency, cursor pagination (50 default / 100 max), and system event markers.
- Private Service Document Center (`S26`) supporting PDF/JPG/JPEG/PNG (10 MB chat / 20 MB document center Phase 1 config), magic-byte/MIME validation, malware quarantine, checksums, short-lived signed URLs, and explicit patient selection of hospital invitation letters where permitted.
- Evidence Provenance & Status Transition framework (`S67`) defining `E0` (Operational Note), `E1` (Conditional/Structured), and `E2` (Mandatory Issuer/Transaction) checks, preserving `Agent-Reported` vs. `Source-Verified` labels and freezing disputed evidence versions.
- Revocation of future access upon agent replacement, suspension, or consent withdrawal.

**Out of Scope:**
- Unsolicited directory-wide messaging or cross-agency chat/file access.
- Treating chat messages or raw file uploads as automatic quotation acceptance, booking confirmation, cancellation approval, or payment/refund completion.
- Exact evidence sufficiency rules where supplier API is absent beyond Annex C (`Pending Clarification` per `OD-16`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Assigned Travel Agent
- Super Admin (controlled, audited support/review access only)
- Malware Scanner & Evidence Verification Engine (system)

**Main Workflow:**
1. Patient and assigned agent exchange messages in their service-bound thread (`S25`) with `client_message_id` deduplication and UTC timestamps.
2. User uploads PDF/JPG/JPEG/PNG to chat or Document Center (`S26`); backend validates magic bytes, size, and malware scan, keeping files quarantined until clean and issuing short-lived authorized download URLs.
3. When advancing an `E1`/`E2` milestone (`S67`), user links a clean document or configured official reference; backend atomically validates evidence scope, subject match, and version before committing the transition and labeling it `Agent-Reported / Evidence Attached` (or `Source-Verified` only with independent proof).
4. If evidence is invalid, expired, quarantined, or disputed, the system rejects the transition, preserves the last substantiated business status, and freezes disputed versions.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-041`, `TA-US-015-AC01`, `AC07`) | One-to-one service-bound chat with idempotent delivery. | Separate thread per `ServiceRequest`; `client_message_id` deduplicates retries; websocket/send/history all check authorization. |
| BR-02 (`TA-US-015-AC11`, `AC17`) | Chat messages and uploads never auto-advance regulated statuses. | Typing confirmation or uploading a file in chat cannot accept a quote, confirm a booking, cancel a service, or complete a refund. |
| BR-03 (`FR-042`, `TA-US-016-AC02..AC05`) | Strict file validation, quarantine, and private signed URLs. | Quarantined/infected/polyglot files never get download URLs or enable status transitions; public buckets forbidden. |
| BR-04 (`FR-043`, `TA-US-016-AC11`) | Revocation on replacement, suspension, or consent withdrawal. | Removed/replaced/suspended agent loses access to new documents and private messages; `CHAT_RESTRICTED` or read-only enforced. |
| BR-05 (`FR-044`, `FR-101`–`FR-102`, `TA-US-040-AC01..AC10`) | Evidence-backed transitions (`E0`/`E1`/`E2`) and provenance preservation. | `E2` transitions reject missing/unscanned/wrong-subject evidence; invalid/expired evidence preserves prior substantiated state; financial completion requires trusted Razorpay data (`TA-US-040-AC25`). |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `body` (chat) | String | Yes (for text msg) | 1–4000 chars after trim; reject blank or HTML/script injection | Inline error; sanitized rendering. |
| `client_message_id` | UUID / String | Yes | Unique per thread/sender for idempotency | Deduplicates offline/reconnect retries. |
| `file` | Binary (PDF/JPG/JPEG/PNG) | Yes (on upload) | Magic bytes + MIME sniff, <=10 MB (chat) / <=20 MB (doc center), checksum, malware scan pass | Quarantined until scan pass; infected/SVG/polyglot rejected safely. |
| `evidence_level` / `source_type` | Enum (`E0`/`E1`/`E2`, `Agent-Reported`/`Source-Verified`) | Yes (on status event) | `E2` requires clean doc or configured official ref matching subject/request; `Source-Verified` requires independent verifier | Rejects transition with `EVIDENCE_REQUIRED`/`EVIDENCE_INVALID`/`EVIDENCE_PENDING`. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own thread, docs, evidence) | Yes (messages, uploads, disputes) | No (append-only history) | N/A | No (versioned retention) | Can choose permitted hospital invitation letter explicitly. |
| Assigned Travel Agent | Yes (assigned service thread/docs) | Yes (messages, uploads, evidence links) | No | No | No | Zero access to other agents' threads/passports or unrestricted clinical records. |
| Super Admin | Yes (audited support access only) | Yes (evidence review decision) | No (cannot mutate issuer data) | Yes (`Accept as Record Evidence` / `Source-Verified` with proof) | No | Support access to sensitive chat/docs requires justification and audit. |

#### 7. Acceptance Criteria

**AC-01 — Service-Bound Chat & Idempotent Delivery (`TA-US-015-AC01..AC10`, `AC15..AC16`, `FR-041`)**
- Given an active `ServiceRequest` (`S25`)
- When Patient and assigned agent exchange `1–4000` char messages (including offline/reconnect retries)
- Then messages are sanitized, deduplicated by `client_message_id`, cursor-paginated (50/100 max), and access-checked on websocket subscription, send, and history read.

**AC-02 — Chat Non-Authority & Post-Replacement/Suspension Restriction (`TA-US-015-AC11..AC12`, `AC17..AC18`, `FR-043`)**
- Given a chat message or attachment in a service thread, or a declined/replaced/suspended request
- When a user attempts to confirm a booking via chat text or access a replaced/suspended thread
- Then chat text never triggers regulated transitions, replaced threads become read-only (`CHAT_RESTRICTED` on suspension), and reused attachments must pass full evidence checks.

**AC-03 — Secure Document Center, Malware Quarantine & Signed URLs (`TA-US-016-AC01..AC18`, `FR-042`)**
- Given a user uploading PDF/JPG/JPEG/PNG (10 MB chat / 20 MB doc center) or requesting a download (`S26`)
- When uploaded or downloaded
- Then magic-byte/MIME, size, checksum, and malware scans run server-side, quarantined/infected/polyglot/path-traversal attempts fail closed without download URLs, and authorized downloads use short-lived encrypted URLs with masked previews/logs.

**AC-04 — Evidence Levels (`E0`/`E1`/`E2`), Provenance & Preserved State (`TA-US-040-AC01..AC14`, `AC25`, `FR-044`, `FR-101`–`FR-102`)**
- Given a critical milestone transition (`S67`)
- When evidence is attached or submitted
- Then `E2` transitions reject missing/unscanned/wrong-subject/expired proof, `Agent-Reported` remains distinct from `Source-Verified`, invalid evidence preserves the last substantiated state, and financial completion accepts only trusted Razorpay data.

**AC-05 — Evidence Disputes, Versioning & Retention (`TA-US-040-AC15..AC24`)**
- Given a disputed evidence version or replacement upload
- When disputed or replaced
- Then disputed versions are frozen (blocking case closure if blocking), replacements create immutable new versions without deleting history, and access/download/review events are audited.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Mask passport/ID numbers in thumbnails, notifications, and logs (`TA-US-016-AC08`, `NFR-009`); consent withdrawal revokes future download access (`TA-US-016-AC11`); retention schedule `Pending Clarification` (`OD-14`).  
**Expected Verification:** Notification/log redaction test and post-withdrawal download denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Private encrypted object storage, short-lived signed URLs, malware quarantine, XSS/SQLi/SSRF/path-traversal/SVG/polyglot rejection (`NFR-001`, `NFR-002`, `NFR-007`, `NFR-008`, `NFR-025`).  
**Expected Verification:** Security regression suite for polyglot/SVG/path-traversal/forged-ID attacks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Message `sent_at_utc`, `read_at_utc`, and evidence `created_at_utc` stored in UTC; optional issuer local time + IANA TZ preserved (`TA-US-040-AC21`).  
**Expected Verification:** UTC storage and issuer-time preservation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Evidence descriptors, errors, and system chat markers localized with English fallback; verbatim user chat and official source documents are never auto-translated (`TA-US-036-AC09`, `TA-US-040-AC22`).  
**Expected Verification:** Locale test confirming official docs/chat remain untranslated.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Document views/downloads, failed accesses, evidence reviews, and Super Admin support chat access audited with immutable `evidence_id` and no raw file contents (`TA-US-016-AC13`, `TA-US-032-AC15`).  
**Expected Verification:** Audit log verification on download, denial, and evidence review.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Return `EVIDENCE_REQUIRED`/`EVIDENCE_INVALID`/`EVIDENCE_PENDING` without mutating business state; websocket reconnect recovery (`TA-US-015-AC16`, `TA-US-037-AC17`).  
**Expected Verification:** Failed upload/scan and websocket disconnect recovery tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Enforced at websocket subscription, message send, history read, upload, and signed-URL issuance (`TA-US-015-AC15`, `TA-US-033-AC15..AC16`).  
**Expected Verification:** Cross-tenant websocket and storage URL escalation tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ChatMessage`, `EvidenceFile`, and additive versioned evidence/status-event linkage tables (`TA-US-037-AC16..AC18`); idempotent upload finalization (`TA-US-016-AC09`).  
**Expected Verification:** Additive migration compatibility and idempotent finalization tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Cursor-paginated chat/evidence history (`50`/`100` max); rate-limited chat send and document downloads (`NFR-021`, `TA-US-035-AC11`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Concurrent upload and paginated evidence history tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Malware/MIME spoofing, expired signed link, offline reconnect duplicates, HTML/script injection, wrong-passenger evidence reuse, scan outage, and disputed evidence freeze (`TA-US-015`, `TA-US-016`, `TA-US-040`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-10

1. **`AI-Assisted Implementation — Service-Scoped Secure Chat, Document Center & Evidence Provenance`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Service-Scoped Secure Chat, Document Center & Evidence Provenance`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Service-Scoped Secure Chat, Document Center & Evidence Provenance`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Service-Scoped Secure Chat, Document Center & Evidence Provenance`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Service-Scoped Secure Chat, Document Center & Evidence Provenance`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-04: Quotations, Travel Invoices & Razorpay Payment Processing

**Epic Description:** Enables Approved Travel Agents to create versioned, itemized quotations in integer minor currency units and Patients to accept, reject, or request revisions; allows agents to issue immutable travel-service invoices exclusively against accepted quotations; enforces full-payment-only in-platform Razorpay Checkout (forbidding cash, personal UPI, external links, or instalments); and tracks Razorpay Route transfers and bank settlements independently from payment capture and supplier booking.

---

### Feature FT-11: Itemized Travel Quotation Creation & Patient Negotiation

**Title / subject:** `Itemized Travel Quotation Creation & Patient Negotiation`  
**Feature ID:** `FT-11`  
**Parent Epic:** `EP-04 — Quotations, Travel Invoices & Razorpay Payment Processing`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-045..FR-048; TA-US-017, TA-US-018; WF-04; S27–S29; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S27–S29 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables an assigned Travel Agent to create and send versioned, itemized quotations (`S27`) for an `ACCEPTED` or `IN_PROGRESS` service request—distinguishing supplier charges, agency charges, applicable taxes, single ISO currency, validity expiry (default 24h, bounded 1h–30d), and cancellation/refund terms—while storing all monetary values in integer minor units computed server-side. Patients review (`S28`) and accept, reject, or request revisions (`S29`) on only the current, non-superseded, unexpired `QUOTE_SENT` version, with atomic version checks and clear separation between quote acceptance and supplier booking/payment.

**Expected Business Outcome:** Establishes transparent, auditable commercial terms before invoice issuance and prevents stale-price acceptance, client-side total tampering, or false assumptions of confirmed travel bookings.

#### 2. Functional Scope

**In Scope:**
- Itemized quotation creation (`S27`) for `ACCEPTED`/`IN_PROGRESS` requests owned by the agent (max 30 line items, integer minor units, server-computed total).
- Explicit disclosure of supplier charges, agency charges, taxes, expiry, accepted policy version, cancellation/refund terms, and VG Cares-only Razorpay payment/refund rules.
- Versioned quote lifecycle: `QUOTE_DRAFT` -> `QUOTE_SENT` -> `QUOTE_ACCEPTED` / `QUOTE_REJECTED` / `QUOTE_REVISION_REQUESTED` / `QUOTE_EXPIRED` / `QUOTE_SUPERSEDED`.
- Patient review (`S28`) and revision negotiation (`S29`) with optimistic concurrency and server UTC expiry enforcement.

**Out of Scope:**
- Issuing external supplier bookings or Razorpay payment orders upon quote creation or acceptance.
- Advertising direct patient-to-agent payment or claiming fare/hotel inventory is guaranteed by sending a quote.
- Allowing patients to edit quote line-item amounts directly.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent
- Patient

**Main Workflow:**
1. Assigned agent opens an `ACCEPTED`/`IN_PROGRESS` request and creates a `QUOTE_DRAFT` (`S27`) with <= 30 line items, supplier/agency charges, taxes, currency, terms, and expiry.
2. Agent sends the quote; backend computes totals in minor units, locks an immutable `QUOTE_SENT` snapshot, supersedes any prior version (`QUOTE_SUPERSEDED`), and notifies the patient once.
3. Patient reviews the quote (`S28`) and selects `ACCEPT`, `REJECT`, or `REQUEST_REVISION` (`S29`).
4. Backend atomically validates patient ownership, current non-superseded version, server UTC expiry, and terms acknowledgement; on `ACCEPT`, transitions to `QUOTE_ACCEPTED` (enabling invoice issuance in `FT-12`) without confirming bookings or initiating payment.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-045`–`FR-046`, `TA-US-017-AC03..04`) | Itemized quotes use integer minor units and server-computed totals. | Max 30 line items; client-supplied total is ignored; negative/invalid amounts rejected. |
| BR-02 (`FR-047`, `TA-US-017-AC11`, `TA-US-018-AC05..06`) | Versioned quotes; superseded/expired quotes cannot be accepted. | Sending a new revision marks prior `QUOTE_SUPERSEDED`; expired quotes become `QUOTE_EXPIRED` per server UTC clock. |
| BR-03 (`BR-006`, `TA-US-017-AC15`, `TA-US-018-AC08..09`) | Quote acceptance is neither payment nor supplier booking confirmation. | UI shows `Awaiting Invoice` / `Payment Pending`; never marks ticket/visa/hotel confirmed. |
| BR-04 (`TA-US-017-AC08`) | No off-platform payment/refund advertisement. | Quote terms must state VG Cares-only Razorpay payment/refund rules. |
| BR-05 (`TA-US-018-AC10`, `AC14`) | Atomic single acceptance; isolated per service. | Simultaneous accept calls yield one canonical decision; rejecting/revising one quote does not cancel unrelated case services. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `line_items_minor` | Array (max 30) | Yes | Non-negative minor integer amounts (per allowed discount rules); valid category | Reject >30 items or invalid/negative amounts with field error. |
| `currency` | ISO 4217 Code | Yes | One permitted ISO currency per quote | Field error on invalid/unsupported currency. |
| `expires_at_utc` | UTC Timestamp | Yes | Future UTC timestamp; default 24h, bounded 1h–30d | Reject past expiry or out-of-bounds duration. |
| `expected_version` / `terms_version` | Integer / String | Yes (on send/accept) | Must match current `QUOTE_SENT` version and terms | Out-of-date UI reloads latest quote; `409` on conflict. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Travel Agent | Yes (own service quotes) | Yes (drafts/revisions) | Yes (`QUOTE_DRAFT` only) | No | No (sent quotes immutable) | Cannot accept quotes on behalf of patient or view other agencies' quotes. |
| Patient | Yes (sent quotes for own case) | No | No | Yes (`ACCEPT` / `REJECT` / `REQUEST_REVISION`) | No | Cannot edit amounts; wrong-patient access returns `403`/`404` without exposing amounts. |
| Super Admin | Yes (dispute/audit) | No | No | No | No | Read-only audit/dispute oversight. |

#### 7. Acceptance Criteria

**AC-01 — Itemized Quotation Creation & Server Total (`TA-US-017-AC01..AC08`, `FR-045`–`FR-046`)**
- Given an `ACCEPTED`/`IN_PROGRESS` request owned by the agent (`S27`)
- When the agent creates and sends a quote with <= 30 line items, supplier/agency charges, taxes, ISO currency, terms, and expiry (1h–30d, default 24h)
- Then totals are computed server-side in minor units, the sent quote becomes an immutable versioned snapshot (`QUOTE_SENT`), and VG Cares Razorpay rules are disclosed.

**AC-02 — Superseding Revisions & Non-Booking Guarantee (`TA-US-017-AC09..AC17`, `FR-047`)**
- Given a new quote revision sent by the agent
- When sent (including concurrent create/send calls)
- Then `expected_version`/idempotency preserves one canonical revision, prior versions become `QUOTE_SUPERSEDED` (preserving their linked evidence snapshots), and no booking or Razorpay order is created.

**AC-03 — Patient Review, Acceptance & UTC Expiry (`TA-US-018-AC01..AC07`, `FR-048`)**
- Given a current, non-superseded, unexpired `QUOTE_SENT` (`S28`–`S29`)
- When the patient selects `ACCEPT`, `REJECT`, or `REQUEST_REVISION`
- Then acceptance checks quote ID, revision, amount, terms acknowledgement, ownership, and server UTC expiry atomically; expired quotes become `QUOTE_EXPIRED` and cannot be accepted.

**AC-04 — Post-Acceptance State & Concurrency (`TA-US-018-AC08..AC15`)**
- Given a patient accepting a quote (including simultaneous dual-device clicks or stale UI)
- When executed
- Then duplicate acceptance returns the same canonical outcome, stale UI reloads the latest quote, unrelated services are unaffected, and status shows `Awaiting Invoice` rather than confirmed travel.

**AC-05 — Cross-Tenant & Unauthorized Access Denial (`TA-US-018-AC11`)**
- Given another patient or an unauthorized agent attempting to view or act on a quote
- When the endpoint is called
- Then the system returns `403`/`404` without exposing quote amounts.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Wrong-patient/agent `403`/`404` responses must not leak quote amounts (`TA-US-018-AC11`).  
**Expected Verification:** Cross-tenant quote access test verifying zero amount leakage.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage; quote attachments validated via malware scan and scoped signed URLs (`TA-US-017-AC07`, `NFR-001`, `NFR-008`).  
**Expected Verification:** Attachment scan and signed URL authorization test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Quote expiry evaluated strictly server-side in UTC; client clock changes cannot extend deadline; displayed in user local timezone (`TA-US-018-AC04`, `UAC-01`).  
**Expected Verification:** Server UTC expiry boundary test with skewed client clock.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Quote labels, PDF summary, and decision notifications localized with English fallback without altering stored ISO/amount values (`TA-US-017-AC14`, `TA-US-036-AC15`).  
**Expected Verification:** Locale switch test confirming immutable accepted terms/amounts.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Quote send, supersede, accept, reject, and revision-request events logged with actor, UTC time, and version (`NFR-010`).  
**Expected Verification:** Audit trail inspection for quote lifecycle events.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Field-specific `400`/`422` errors for invalid currency/past expiry/oversized amount; `409` on concurrent version conflict (`TA-US-017-AC12`, `AC13`).  
**Expected Verification:** Negative validation and concurrent revision tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned agent creates/sends quotes; only owning patient accepts/rejects/requests revision (`NFR-006`).  
**Expected Verification:** Role-reversal and cross-agency quote mutation tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `Quotation` and `QuotationLine` entities (`Section 9`) storing integer minor units (`BR-021`); idempotency key and optimistic `expected_version` (`TA-US-017-AC13`).  
**Expected Verification:** Minor-unit arithmetic and idempotency tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Max 30 line items per quote (`TA-US-017-AC03`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Line-item cap enforcement test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Invalid currency, negative amount, expired quote during acceptance, two devices accepting simultaneously, and agent sending revision while patient accepts (`TA-US-017`, `TA-US-018`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-11

1. **`AI-Assisted Implementation — Itemized Travel Quotation Creation & Patient Negotiation`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Itemized Travel Quotation Creation & Patient Negotiation`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Itemized Travel Quotation Creation & Patient Negotiation`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Itemized Travel Quotation Creation & Patient Negotiation`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Itemized Travel Quotation Creation & Patient Negotiation`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-12: Travel-Service Invoice Issuance & Razorpay Checkout Payment

**Title / subject:** `Travel-Service Invoice Issuance & Razorpay Checkout Payment`  
**Feature ID:** `FT-12`  
**Parent Epic:** `EP-04 — Quotations, Travel Invoices & Razorpay Payment Processing`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-049..FR-055, FR-058..FR-059; TA-US-041, TA-US-019; WF-04, WF-10; S30–S34; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S30–S34 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables an assigned, payment-ready Travel Agent to issue one immutable, read-only `TravelInvoice` (`S30`–`S31`) exclusively against a current `QUOTE_ACCEPTED` quotation (using separate linked incremental invoices for post-payment price increases, with no instalments or multi-agent combined checkout). Patients pay eligible invoices exclusively through VG Cares' server-orchestrated Razorpay Checkout (`S32`), with cross-device payment locking, idempotent order/capture handling, raw-body webhook signature verification, provider API reconciliation on timeout/abandoned checkout (`S34`), and receipt issuance (`S33`) only upon verified provider capture.

**Expected Business Outcome:** Guarantees financial integrity with zero off-platform payment channels, zero duplicate captures/credits, and strict isolation from hospital treatment, insurance, VGPay, and subscription billing.

#### 2. Functional Scope

**In Scope:**
- Immutable `TravelInvoice` issuance (`S30`–`S31`) linked to one accepted quote/service/agent obligation (`Draft`, `Issued/Unpaid`, `Processing`, `Paid`, `Void`, `Expired`).
- Incremental linked invoice support for accepted post-payment price increases (never editing a `Paid` invoice).
- Razorpay Checkout initiation (`S32`) validating patient ownership, quote/invoice validity, currency, and `LIVE` account mapping; server-side minor-unit amount calculation.
- Cross-device payment locking, idempotent capture & webhook verification (raw-body signature, deduplicated event + business operation), receipt generation (`S33`), and safe retry/reconciliation (`S34`) on failed/abandoned/timeout outcomes.
- Quarantine and financial exception routing (`FT-22`) for amount/currency/mapping mismatches, late captures, or duplicate captures.

**Out of Scope:**
- Personal UPI IDs, cash, off-platform bank transfer instructions, or external payment links.
- Instalment/advance-balance payment schedules or combined multi-agent checkout (`FR-059`).
- Collecting or storing raw card numbers, CVV, or bank credentials in VG Cares.
- Tax invoice/credit-note schema and recipient-of-record rules (`Pending Clarification` per `OD-08`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (issues invoice)
- Patient (views invoice and pays via Razorpay Checkout)
- Razorpay Checkout & Webhook Service (external/system)

**Main Workflow:**
1. Agent issues an invoice (`S30`) against a `QUOTE_ACCEPTED` quote; backend verifies eligibility, calculates minor-unit totals, and generates a read-only `Issued/Unpaid` invoice (`S31`).
2. Patient clicks `Pay Now` (`S32`); backend locks invoice initiation across devices, verifies eligibility/expiry, creates or reuses an unresolved Razorpay order, and launches Checkout.
3. On completion or webhook callback, backend verifies Razorpay signature, order/payment ID, captured amount, and currency server-side, atomically marks the invoice `Paid` once, issues a receipt (`S33`), and notifies patient and agent (without marking travel booked).
4. On timeout/unknown/failure (`S34`), system displays `Payment Processing`, reconciles with Razorpay API before allowing retry, and routes mismatches/late/duplicate captures to financial exceptions.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-049`–`FR-050`, `BR-007`) | One immutable invoice per accepted quote; price increases use separate incremental invoice. | Never edit a `Paid` invoice; voiding an unpaid invoice requires confirming no unresolved provider attempt. |
| BR-02 (`FR-051`–`FR-052`, `BR-008`–`009`) | VG Cares Razorpay Checkout only; full payment only. | No cash/UPI/external links; no instalments or combined multi-agent checkout in MVP. |
| BR-03 (`FR-053`, `BR-013`, `TA-US-019-AC07..08`) | Authoritative provider capture required for `Paid`. | Client success callback, authorization without capture, or screenshot never marks invoice `Paid`. |
| BR-04 (`FR-054`–`FR-055`, `BR-024`) | Idempotent initiation/capture and reconciliation before retry. | Concurrent clicks cannot create duplicate payable obligations; unknown outcomes reconcile via provider API before retry. |
| BR-05 (`TA-US-019-AC12..13`, `AC17`) | Isolation from hospital/VGPay billing and quarantine of anomalies. | Late/duplicate/mismatched captures are recorded honestly, quarantined from fulfilment, and routed to `TA-US-043` exceptions. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `accepted_quote_id` | UUID / Reference | Yes | Must be `QUOTE_ACCEPTED`, non-expired, owned by issuing agent | Rejects invoice issuance for draft/superseded/expired/other-agency quotes. |
| `total_minor` / `currency` | Integer / ISO 4217 | Yes | Server-computed from accepted quote; cannot exceed accepted amount | Patient/client cannot supply or edit amount. |
| `idempotency_key` | String | Yes (on issue/pay) | Deduplicates invoice creation and payment initiation | Returns canonical record; prevents double charge. |
| `razorpay_signature` / `event_id` | String | Yes (on callback/webhook) | Raw-body HMAC signature verification + unique `provider_event_id` | Invalid signature rejected and audited; duplicate webhook ignored idempotently. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Travel Agent | Yes (own invoice & paid status) | Yes (issue invoice, void unpaid) | No (issued invoice read-only) | No | No | Cannot mark invoice `Paid` or alter captured payment state. |
| Patient | Yes (own invoice, receipt, status) | Yes (initiate Razorpay Checkout) | No | N/A | No | Cannot edit invoice amounts or pay expired/voided/paid invoices. |
| Super Admin / Finance Ops | Yes (permitted reconciliation) | No | No (append-only adjustments only) | No | No | Cannot manually alter provider-confirmed payment statuses (`Section 3`). |

#### 7. Acceptance Criteria

**AC-01 — Immutable Invoice Issuance (`TA-US-041-AC01..AC08`, `AC13`, `FR-049`–`FR-050`, `FR-058`–`FR-059`)**
- Given a `QUOTE_ACCEPTED` quote and payment-ready agent (`S30`–`S31`)
- When the agent issues an invoice (including duplicate issue clicks)
- Then one canonical read-only invoice is created in minor units, no instalments or multi-agent checkout are offered, no external payment channels are shown, and post-payment price increases use a separate incremental invoice.

**AC-02 — Razorpay Checkout Initiation & Cross-Device Lock (`TA-US-019-AC01..AC06`, `FR-051`–`FR-052`)**
- Given an `Issued/Unpaid` invoice and eligible agent (`S32`)
- When the patient selects `Pay Now` (including concurrent clicks across devices)
- Then the server validates ownership, quote/invoice expiry, currency, and `LIVE` mapping, locks initiation to prevent duplicate obligations, and displays only Razorpay-enabled methods without collecting raw card/CVV data.

**AC-03 — Verified Capture, Receipt & Isolation (`TA-US-019-AC07..AC08`, `AC16..AC17`, `FR-053`)**
- Given a completed checkout or webhook event
- When backend verifies the signature, order/payment ID, amount, and currency
- Then the invoice is atomically marked `Paid` once, a receipt (`S33`) is issued, patient/agent are notified, hospital/VGPay records remain untouched, and no travel booking is marked confirmed.

**AC-04 — Webhook Deduplication & Timeout Reconciliation (`TA-US-019-AC09..AC10`, `AC14`, `FR-054`–`FR-055`)**
- Given a lost callback, provider timeout, or replayed/out-of-order webhook (`S34`)
- When reconciliation or webhook processing runs
- Then raw-body signatures are verified, duplicate/out-of-order events do not regress `Paid` state or double-credit, and unknown outcomes show `Payment Processing` and reconcile with Razorpay API before retry.

**AC-05 — Mismatch, Late Capture & Duplicate Capture Quarantine (`TA-US-019-AC11..AC13`)**
- Given an amount/currency/mapping mismatch, capture after expiry/cancellation, or confirmed duplicate capture
- When detected
- Then the capture is recorded honestly without hiding it, unsafe fulfilment is blocked, and a linked financial exception (`FT-22`) is created for agent-initiated refund or operations review.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** No raw card details, CVV, or bank credentials stored (`TA-US-019-AC16`); tax invoice/credit-note schema and recipient-of-record rules `Pending Clarification` (`OD-08`, `Section 10.1`).  
**Expected Verification:** Schema/log inspection confirming zero raw card/CVV storage.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; Razorpay keys in secret manager; raw-body webhook signature verification (`TA-US-019-AC09`, `NFR-001`, `NFR-005`).  
**Expected Verification:** Invalid webhook signature rejection test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Invoice `issued_at`, `due_date`, and payment `captured_at` stored in UTC and displayed in user local timezone (`UAC-01`).  
**Expected Verification:** UTC expiry boundary check during checkout.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Invoice labels, receipt, and payment failure/retry guidance localized with English fallback (`NFR-017`).  
**Expected Verification:** Localized invoice/receipt rendering test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Every invoice issue/void and payment attempt/capture/webhook/exception produces append-only audit events with correlation ID (`NFR-010`).  
**Expected Verification:** Audit log verification on payment lifecycle.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Safe retry guidance without sensitive provider messages on declined/failed checkout; `Payment Processing` on unknown timeout (`TA-US-019-AC10`, `AC14`).  
**Expected Verification:** Declined payment and timeout reconciliation tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned agent issues own invoice; only owning patient pays; agent cannot mark invoice `Paid` (`TA-US-041-AC02`, `AC12`, `NFR-006`).  
**Expected Verification:** Cross-tenant invoice pay/issue denial tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `TravelInvoice` and `Payment` entities (`Section 9`); unique `provider_event_id` and idempotency keys (`NFR-011`, `NFR-012`); isolated from hospital/VGPay tables (`TA-US-019-AC17`).  
**Expected Verification:** Duplicate webhook and concurrent click idempotency tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** At-most-one provider command per idempotency key (`NFR-011`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Concurrent checkout lock test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Authorization without capture, failed payment, timeout, lost callback, duplicate click, wrong amount, invalid signature, late capture after expiry/cancel, repeated webhook, out-of-order event, and simultaneous payment/cancellation (`TA-US-019-AC19`, `TA-US-041-AC14`).  
**Expected Verification:** Full financial negative test matrix.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-12

1. **`AI-Assisted Implementation — Travel-Service Invoice Issuance & Razorpay Checkout Payment`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Travel-Service Invoice Issuance & Razorpay Checkout Payment`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Travel-Service Invoice Issuance & Razorpay Checkout Payment`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Travel-Service Invoice Issuance & Razorpay Checkout Payment`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Travel-Service Invoice Issuance & Razorpay Checkout Payment`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-13: Razorpay Route Transfer Allocation & Settlement Monitoring

**Title / subject:** `Razorpay Route Transfer Allocation & Settlement Monitoring`  
**Feature ID:** `FT-13`  
**Parent Epic:** `EP-04 — Quotations, Travel Invoices & Razorpay Payment Processing`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-056..FR-057; TA-US-042; WF-04, WF-10; S35, S55; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S35, S55 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Manages Razorpay Route transfer allocations (`ProviderTransfer`) and bank settlement tracking (`Settlement`) following verified patient payment captures (`S35`), keeping payment capture, Route transfer, bank settlement, invoice, and booking states strictly independent. Ensures server-calculated allocations with idempotent transfer keys, blocks unsafe transfers on restricted/suspended/mismatched accounts, and routes failed transfers or delayed settlements into actionable financial exceptions (`S55`) without ever reversing a valid patient capture.

**Expected Business Outcome:** Provides end-to-end financial traceability from patient capture to agent settlement without making VG Cares the travel-service merchant of record by assumption or risking duplicate payouts.

#### 2. Functional Scope

**In Scope:**
- Independent state tracking for `Payment` (captured), `ProviderTransfer`, `Settlement`, `TravelInvoice`, and `BookingRecord` (`S35`).
- Server-calculated Route allocation to the immutable mapped recipient with atomic uniqueness and provider idempotency.
- Pre-transfer checks: payment authenticity, recipient/environment match, permitted holds, and pending refunds.
- Financial exception creation (`S55`) and operations alerting for failed/pending transfers, delayed settlements, or restricted accounts without changing patient capture to `Failed`.
- Scoped visibility: Agent views own gross payments, fees, transfers, settlements, holds, and refund obligations; Super Admin views reconciled status and exceptions.

**Out of Scope:**
- Deducting platform commission by default without approved commercial and tax rules (`TA-US-042-AC04`).
- Silently reassigning funds to a replacement agent mapping (`TA-US-042-AC06`).
- Unsupported cross-border settlement or off-platform fallback (`Pending Clarification` per `OD-05`, `A-09`, Section `10.1`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Razorpay Route Integration (external/system)
- Travel Agent (views own transfer/settlement console `S35`)
- Super Admin / Finance Operations (monitors reconciliation & exceptions `S55`)

**Main Workflow:**
1. Upon verified patient capture, backend checks payment authenticity, `LIVE` linked-account mapping version, holds, and pending refunds.
2. Backend computes server-side allocation in minor units (no default commission unless approved) and submits an idempotent Razorpay Route transfer to the immutable recipient.
3. System records `ProviderTransfer` and `Settlement` states independently as verified provider responses/events arrive (`Paid` invoice can coexist with `Pending` transfer or `Unsettled` bank status).
4. If transfer fails, settlement delays, or account is restricted, system creates an actionable `FinanceException` (`S55`), alerts operations, and preserves the valid patient capture.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-056`, `BR-010`, `TA-US-042-AC03`, `AC07`) | Capture, transfer, settlement, invoice, and booking states are independent. | Successful transfer does not prove bank settlement; `Paid` invoice does not require completed settlement. |
| BR-02 (`FR-057`, `TA-US-042-AC08`) | Transfer/settlement failure creates exception without reversing capture. | Failed transfer or delayed settlement creates `FinanceException` and never marks patient capture `Failed`. |
| BR-03 (`TA-US-042-AC04..05`) | Server-calculated allocations and idempotent transfers. | No default commission deduction without approved commercial/tax rules; immutable allocation ID prevents duplicate transfers. |
| BR-04 (`TA-US-042-AC06`, `AC10`) | No silent money reassignment. | Funds remain tied to original transaction/mapping; post-capture suspension freezes unsafe transfers without reassigning funds. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `allocation_id` / `idempotency_key` | UUID / String | Yes | Atomic uniqueness per payment allocation | Prevents duplicate Route transfer attempts. |
| `allocated_amount_minor` | Integer | Yes | Server-calculated; `<=` available capture minus fees/holds | Rejects over-allocation. |
| `recipient_id` / `mapping_version` | String / Integer | Yes | Must match `LIVE` verified mapping at transaction | Blocks transfer if `TEST`/mismatched/restricted; creates exception. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Approved Travel Agent | Yes (own transfers, settlements, holds) | No | No | No | No | Cannot trigger or forge transfer/settlement completion. |
| Super Admin / Finance Ops | Yes (reconciled status & exceptions) | No | No (exception resolution in `FT-22`) | No | No | Cannot access full bank/card data or take ownership of routine refunds. |
| Patient | No (sees payment/refund status only) | No | No | No | No | Never sees agent banking or Route transfer internals. |

#### 7. Acceptance Criteria

**AC-01 — Idempotent Route Allocation & Pre-Transfer Checks (`TA-US-042-AC01..AC02`, `AC04..AC06`)**
- Given a verified capture and valid `LIVE` linked-account mapping (`S35`)
- When Route allocation runs
- Then backend verifies payment authenticity, recipient/environment, holds, and pending refunds, computes allocation in minor units without unapproved commission deductions, and executes at most one transfer per immutable allocation ID.

**AC-02 — Independent Lifecycle States (`TA-US-042-AC03`, `AC07`, `FR-056`)**
- Given an active payment, transfer, and settlement
- When provider events update transfer or settlement
- Then capture, transfer, settlement, invoice, and booking remain distinct states on agent and admin dashboards, and transfer completion does not mark bank settlement complete.

**AC-03 — Transfer/Settlement Failure & Exception Creation (`TA-US-042-AC08`, `FR-057`)**
- Given a failed transfer, restricted account, insufficient balance, or delayed settlement
- When detected
- Then an actionable `FinanceException` (`S55`) is created and operations are alerted, while the patient's verified capture remains intact.

**AC-04 — Post-Capture Suspension & Scoped Visibility (`TA-US-042-AC09..AC11`)**
- Given an agent suspended after capture or an agent/admin viewing `S35`
- When accessed
- Then unsafe new transfers are frozen without silently reassigning funds, agents see only their own financials, and Super Admin sees reconciled status/exceptions without full bank/card data.

**AC-05 — Negative & Recovery Matrix (`TA-US-042-AC12`)**
- Given wrong linked ID, `TEST`/`LIVE` mismatch, provider timeout, or refund before transfer / after settlement
- When tested
- Then unknown outcomes reconcile before retry, mismatches fail closed into exceptions, and zero duplicate transfers occur.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Commercial/tax/cross-border Route eligibility must be signed off by Finance/Legal before production (`Section 10.1`, `OD-05`, `OD-07` `Pending Clarification`). No full bank/card data exposed (`TA-US-042-AC11`).  
**Expected Verification:** Feature-flag gate check and payload redaction audit.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; Razorpay secrets in KMS/secret manager; signed webhooks (`NFR-001`, `NFR-005`).  
**Expected Verification:** Secret-store and webhook signature checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Provider transfer and settlement timestamps stored in UTC (`UAC-01`).  
**Expected Verification:** UTC timestamp verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Dashboard labels and exception notices localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S35`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** All allocation, transfer, settlement, and exception events logged immutably with correlation ID (`NFR-010`).  
**Expected Verification:** Audit log verification on transfer lifecycle.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Provider timeout reconciles before retry; failures route to `FinanceException` (`TA-US-042-AC05`, `AC08`).  
**Expected Verification:** Provider timeout reconciliation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Agent sees only own agency financials; Super Admin cannot alter provider-confirmed statuses (`NFR-006`).  
**Expected Verification:** Cross-agency transfer view denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ProviderTransfer` and `Settlement` entities (`Section 9`) with unique allocation constraint and integer minor units (`BR-021`).  
**Expected Verification:** Unique allocation constraint and minor-unit checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated transfer/settlement console (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Pagination test on `S35`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Wrong linked ID, `TEST`/`LIVE` mismatch, duplicate transfer, provider timeout, transfer failure, delayed settlement, restricted account, refund before transfer, and refund after settlement (`TA-US-042-AC12`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-13

1. **`AI-Assisted Implementation — Razorpay Route Transfer Allocation & Settlement Monitoring`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Razorpay Route Transfer Allocation & Settlement Monitoring`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Razorpay Route Transfer Allocation & Settlement Monitoring`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Razorpay Route Transfer Allocation & Settlement Monitoring`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Razorpay Route Transfer Allocation & Settlement Monitoring`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-05: Externally Executed Travel Fulfilment & Hospital Schedule Propagation

**Epic Description:** Enables Approved Travel Agents to coordinate external flight bookings (with PNR/e-ticket evidence), visa assistance (with independent patient/attendant readiness and official authority proof), hotel/accommodation stays (preserving property-local calendar dates), airport pickup/ground transport (with independent legs, driver assignment, and no-show incident paths), and non-clinical medical travel support—while propagating Hospital Coordinator treatment/admission schedule changes to dependent travel services without automatic cancellations or clinical data exposure.

---

### Feature FT-14: External Flight Booking Coordination & Issued Ticket Evidence

**Title / subject:** `External Flight Booking Coordination & Issued Ticket Evidence`  
**Feature ID:** `FT-14`  
**Parent Epic:** `EP-05 — Externally Executed Travel Fulfilment & Hospital Schedule Propagation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-060..FR-061; TA-US-020; WF-05; S36–S37; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S36–S37 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables the assigned flight Travel Agent to review pre-booking safety gates (`S36`: captured payment, approved funding readiness, valid accepted price, confirmed hospital dates, and visa/travel authorization), optionally record a `RESERVATION_HELD` provisional itinerary for visa support with hold expiry, and record `TICKET_ISSUED` (`S37`) only when structured airline, passenger manifest, segment, PNR, e-ticket number, IANA timezone/UTC times, and an issued e-ticket document are validated by the backend.

**Expected Business Outcome:** Prevents provisional PNR holds or unverified booking references from being misrepresented to patients as issued flight tickets, while keeping VG Cares free of airline inventory/GDS ticketing liability.

#### 2. Functional Scope

**In Scope:**
- Pre-booking safety checklist (`S36`) verifying payment capture, funding readiness, accepted quote, hospital dates, and visa readiness.
- State machine: `BOOKING_NOT_STARTED` -> `BOOKING_PENDING` -> `RESERVATION_HELD` / `TICKET_ISSUED` (`S37`).
- Structured flight segment capture with local wall time, IANA timezone, offset, and UTC instant.
- Mandatory backend evidence validation for `TICKET_ISSUED` (airline, passenger correspondence, route, PNR, e-ticket number, clean issued-ticket document).
- Manual recording of airline schedule changes/cancellations with supplier notice/reference and new immutable booking version.

**Out of Scope:**
- Built-in flight search inventory, GDS purchase, or automated airline ticket issuance APIs.
- Automatic cancellation or alteration of hotel/visa records when a flight changes.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (Flight)
- Patient (views masked ticket details and downloads authorized ticket)
- Hospital Coordinator (receives minimal arrival facts only with patient consent)

**Main Workflow:**
1. Agent checks pre-booking safety gates (`S36`) and books externally on their own supplier system.
2. If holding a provisional itinerary for visa purposes, agent records `RESERVATION_HELD` with provider reservation ID and hold expiry (explicitly labeled provisional).
3. Once ticketed externally, agent enters airline, passenger manifest, flight segments (local wall time + IANA TZ + UTC), PNR, e-ticket number, and uploads issued e-ticket evidence (`S37`).
4. Backend validates all structured fields and clean scanned evidence before transitioning to `TICKET_ISSUED`, masking ticket/passport numbers outside authorized document view.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-060`, `TA-US-020-AC08`, `AC18`) | `TICKET_ISSUED` requires structured fields AND issued-ticket evidence. | Booking reference/PNR alone or generic itinerary is rejected; status remains `BOOKING_PENDING`/`RESERVATION_HELD`. |
| BR-02 (`TA-US-020-AC05`, `AC17`) | Provisional holds are labeled provisional. | `RESERVATION_HELD` requires reservation ID and hold expiry (or explicit no-expiry designation); never displayed as `TICKET_ISSUED`. |
| BR-03 (`FR-061`, `TA-US-020-AC09`) | Dual time representation for flight segments. | Departure/arrival store local wall time, IANA timezone, offset, and UTC instant. |
| BR-04 (`TA-US-020-AC13`) | Masking and scoped visibility. | Ticket numbers/passport IDs masked outside authorized document view; hospital receives minimal arrival facts only with consent. |
| BR-05 (`TA-US-020-AC16`, `AC20`) | Airline changes/cancellations require proof and create dependency alerts. | Confirmed airline reissue/cancel requires supplier notice/ref + new immutable version; dependent hotel/visa owners get alerts without auto-change. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `airline` / `issuer` | String | Yes (for `TICKET_ISSUED`) | Non-empty valid issuer | Rejects transition if missing. |
| `pnr` / `eticket_number` | String | Yes (for `TICKET_ISSUED`) | Valid non-empty PNR and e-ticket number; masked outside authorized view | PNR alone cannot mark `TICKET_ISSUED`. |
| `passenger_manifest` | Array | Yes (for `TICKET_ISSUED`) | Must correspond to case travellers | Rejects if evidence belongs to another passenger (`AC19`). |
| `flight_segments` | Array (`local_time`, `iana_tz`, `offset`, `utc`) | Yes | Valid IANA timezone and unambiguous UTC instant | Rejects contradictory dates. |
| `ticket_document_id` | Evidence Reference | Yes (for `TICKET_ISSUED`) | Clean malware-scanned issued e-ticket document | Pending/infected/missing doc retains `BOOKING_PENDING`/`RESERVATION_HELD`. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Flight Agent | Yes (own flight booking) | Yes (booking versions & ticket evidence) | Yes (via new immutable version) | No | No | Cannot edit other agents' bookings or author hospital records. |
| Patient | Yes (itinerary, masked ref, authorized ticket download) | No | No | N/A | No | Can dispute evidence or request reschedule/cancel (`FT-19`/`FT-20`). |
| Hospital Coordinator | Yes (minimal arrival facts with consent) | No | No | No | No | Cannot view full ticket/financials. |

#### 7. Acceptance Criteria

**AC-01 — Pre-Booking Safety Gates & Provisional Hold (`TA-US-020-AC01..AC06`, `AC17`, `FR-060`)**
- Given an accepted flight request (`S36`)
- When the agent checks readiness or records `RESERVATION_HELD`
- Then pre-booking checks verify capture, funding readiness, accepted price, hospital dates, and visa readiness, and `RESERVATION_HELD` requires a provider reservation ID and hold expiry while remaining labeled provisional.

**AC-02 — Issued Ticket Evidence Validation (`TA-US-020-AC07..AC08`, `AC18..AC19`, `FR-060`–`FR-061`)**
- Given an agent attempting to mark `TICKET_ISSUED` (`S37`)
- When submitted with or without complete evidence
- Then `TICKET_ISSUED` succeeds only when airline, passenger correspondence, route, UTC+local segment times, PNR, e-ticket number, and clean issued-ticket document all pass; missing/unscanned/wrong-passenger/contradictory evidence keeps `BOOKING_PENDING`/`RESERVATION_HELD` with an actionable error.

**AC-03 — Timezone & Masking Controls (`TA-US-020-AC09`, `AC12..AC13`)**
- Given a confirmed flight booking
- When displayed to patient, agent, or consented hospital coordinator
- Then departure/arrival preserve local wall time, IANA timezone, offset, and UTC instant, ticket/passport IDs are masked outside authorized document view, and hospital receives only minimal arrival facts with consent.

**AC-04 — Airline Modification, Cancellation & Dependency Alerts (`TA-US-020-AC10..AC11`, `AC16`, `AC20`)**
- Given an airline modification, reissue, or cancellation
- When recorded by the agent
- Then confirmed status requires supplier notice/verifiable reference and a new immutable booking version (preserving prior substantiated ticket if proof is missing), notifies the patient, and alerts dependent hotel/visa owners without auto-altering their records.

**AC-05 — Completion Gate (`TA-US-020-AC14..AC15`)**
- Given payment/ticketing failure, PNR expiry, or missing issued-ticket evidence
- When completion is attempted
- Then the system displays pending/failure state and blocks marking the flight request `COMPLETED`.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Ticket numbers and passport IDs masked outside authorized document view (`TA-US-020-AC13`); hospital receives minimal arrival facts only with consent (`TA-US-020-AC12`).  
**Expected Verification:** Masking and consent-scope tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Issued ticket documents stored privately, encrypted at rest, malware-scanned, and served via short-lived signed URLs (`NFR-002`, `NFR-007`, `NFR-008`).  
**Expected Verification:** Malware quarantine and signed URL access tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Flight departure/arrival store local wall time, IANA timezone, offset, and UTC instant (`BR-022`, `TA-US-020-AC09`).  
**Expected Verification:** Cross-timezone/midnight/DST itinerary test (`UAC-02`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Checklist labels, status labels, and patient notifications localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S36`–`S37`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** All booking transitions (`BOOKING_PENDING`, `RESERVATION_HELD`, `TICKET_ISSUED`, airline change/cancel) audited with actor, UTC time, and evidence ID (`NFR-010`).  
**Expected Verification:** Audit log verification on booking version transitions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Actionable evidence errors on missing/wrong-passenger/unscanned ticket without corrupting prior substantiated state (`TA-US-020-AC19`).  
**Expected Verification:** Invalid-ticket-evidence negative tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned flight agent updates flight booking; only owning patient and assigned agent view ticket document (`TA-US-020-AC12`, `NFR-006`).  
**Expected Verification:** Cross-agent ticket download denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `BookingRecord` entity (`Section 9`) with immutable version history on airline reissue/cancel (`TA-US-020-AC20`).  
**Expected Verification:** Versioned booking record preservation check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated booking/evidence history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Booking history pagination check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Ticket not issued, PNR held only, airline cancel, wrong passenger name, contradictory dates, and timezone shift (`TA-US-020`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-14

1. **`AI-Assisted Implementation — External Flight Booking Coordination & Issued Ticket Evidence`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — External Flight Booking Coordination & Issued Ticket Evidence`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — External Flight Booking Coordination & Issued Ticket Evidence`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — External Flight Booking Coordination & Issued Ticket Evidence`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — External Flight Booking Coordination & Issued Ticket Evidence`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-15: Visa Assistance Guidance & Authority Outcome Tracking

**Title / subject:** `Visa Assistance Guidance & Authority Outcome Tracking`  
**Feature ID:** `FT-15`  
**Parent Epic:** `EP-05 — Externally Executed Travel Fulfilment & Hospital Schedule Propagation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-062..FR-064; TA-US-021; WF-06; S38–S39; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S38–S39 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables an approved `VISA` Travel Agent to provide country-configured document checklists (`S38`), link authorized hospital-issued medical invitation letters (without blanket hospital access), track per-traveller `VisaAttempt` milestones (`DOCUMENTS_PENDING` -> `DOCUMENTS_RECEIVED` -> `APPLICATION_PREPARED` -> `VISA_SUBMITTED` -> `UNDER_REVIEW` -> `VISA_APPROVED`/`VISA_DENIED`/`ADDITIONAL_INFO`/`DELAYED` on `S39`), enforce official submission receipts and authority decision proof per traveller (evaluating patient and attendant readiness independently), and handle reapplications as new versioned attempts without overwriting denial history.

**Expected Business Outcome:** Ensures honest visa-status reporting that distinguishes agent-reported delays from authority-confirmed outcomes, protects sensitive passport/visa documents, and prevents premature flight/hotel commitments.

#### 2. Functional Scope

**In Scope:**
- Country-configured visa document checklist (`S38`) and authorized hospital invitation-letter linkage.
- Per-traveller `VisaAttempt` lifecycle (`S39`) evaluating patient and attendant visa readiness independently.
- Mandatory official submission receipt/reference for `VISA_SUBMITTED` and official authority decision proof/reference for `VISA_APPROVED` / `VISA_DENIED` (rejecting agent-written PDFs alone).
- Reapplication versioning preserving prior denial history.
- Dependency alerts to linked flight/accommodation tasks on `VISA_APPROVED`, and change/cancel review prompts on `VISA_DENIED`/`DELAYED` without automatic cancellation.

**Out of Scope:**
- Visa issuance, government decision automation, or claiming an agent can grant a visa.
- Reusing patient visa approval evidence for an attendant or sharing raw passport/visa scans with other service agents.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (`VISA` capability)
- Patient & Attendant(s)
- Hospital Coordinator (authorized invitation-letter source)

**Main Workflow:**
1. Agent opens `S38`, reviews passport country, destination, and purpose, and issues a country-configured checklist (linking hospital invitation letter via authorized linkage if needed).
2. Agent prepares application and marks `VISA_SUBMITTED` (`S39`) only after attaching the official application receipt/reference, issuing channel, traveller identity, and submission date.
3. Agent records authority updates (`UNDER_REVIEW`, `DELAYED`, `ADDITIONAL_INFO`, `VISA_APPROVED`, `VISA_DENIED`) per traveller; `VISA_APPROVED`/`VISA_DENIED` require official authority proof/reference for that specific traveller and attempt.
4. `VISA_APPROVED` alerts linked flight/accommodation tasks; `VISA_DENIED`/`DELAYED` triggers change/cancel review and eligible `FT-21` refund evaluation (distinguishing non-refundable government fees from unused amounts).

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-062`, `TA-US-021-AC17`) | `VISA_SUBMITTED` requires official receipt/reference. | Agent statement without official receipt/reference, issuing channel, traveller ID, and date remains `Preparation / Evidence Pending`. |
| BR-02 (`FR-063`, `TA-US-021-AC07`, `AC18..AC19`) | `VISA_APPROVED`/`VISA_DENIED` require official authority proof. | Never accept an agent-written PDF alone; unverified delay/review claims display `Agent-Reported` rather than `Authority-Confirmed`. |
| BR-03 (`FR-064`, `TA-US-021-AC20`) | Independent per-traveller evaluation. | Patient visa approval cannot be reused as attendant approval; each traveller has independent `VisaAttempt` readiness. |
| BR-04 (`TA-US-021-AC12`, `AC21`) | Strict passport/visa document privacy. | Only owning patient and selected visa agent view original passport/visa docs; other agents receive minimal readiness flags only. |
| BR-05 (`TA-US-021-AC16`, `AC23`) | Reapplication versioning & non-guaranteed denial refund. | Reapplication creates a new attempt version preserving denial history; denial/withdrawal distinguishes non-refundable government fees from unused amounts. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `traveller_id` | UUID | Yes | Must match specific patient or attendant on case | Blocks cross-traveller evidence reuse. |
| `application_ref` | String | Yes (for `VISA_SUBMITTED`) | Official application receipt/reference + issuing channel + submitted date | Blocks `VISA_SUBMITTED` if missing. |
| `authority_evidence` | Evidence Ref / Official Ref | Yes (for `VISA_APPROVED`/`DENIED`) | Official decision evidence or verifiable official ref for specific traveller/attempt | Rejects agent-authored PDF alone. |
| `visa_validity_dates` | Date-only | Conditional | Preserved as date-only without timezone day-shift (`TA-US-040-AC21`) | Stored as calendar date. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Visa Agent | Yes (own visa requests & docs) | Yes (checklist, `VisaAttempt` updates) | No (history immutable; reapplication creates new version) | No (only authority grants visas) | No | Cannot author/falsify hospital invitation letters. |
| Patient | Yes (own & attendant statuses, docs) | Yes (uploads, consent withdrawal) | No | N/A | No | Consent withdrawal stops further downloads except lawful retention. |
| Other Service Agents (Flight/Hotel) | Yes (minimal travel-readiness flags only) | No | No | No | No | Never see original passport/visa scans (`AC21`). |

#### 7. Acceptance Criteria

**AC-01 — Country Checklist & Authorized Hospital Linkage (`TA-US-021-AC01..AC04`, `AC13`)**
- Given an approved `VISA` agent for the destination (`S38`)
- When they open a visa request
- Then they see country-configured checklist items, access hospital invitation letters only through authorized linkage, and mismatched names/expired passports/unsupported jurisdictions produce actionable tasks rather than fabricated legal advice.

**AC-02 — Submission Proof Gate (`TA-US-021-AC05..AC06`, `AC17`, `FR-062`)**
- Given a prepared visa application (`S39`)
- When the agent marks `VISA_SUBMITTED`
- Then the system requires official application receipt/reference, issuing channel, traveller identity, and submission date; without them, status remains `Preparation / Evidence Pending`.

**AC-03 — Official Authority Outcome & Independent Traveller Readiness (`TA-US-021-AC07..AC08`, `AC18..AC20`, `FR-063`–`FR-064`)**
- Given an authority outcome (`VISA_APPROVED` / `VISA_DENIED`) or delay update
- When recorded
- Then `VISA_APPROVED`/`VISA_DENIED` require official decision evidence/reference for that specific traveller and attempt (rejecting agent-written PDFs), unverified updates show `Agent-Reported`, and patient/attendant readiness are evaluated independently.

**AC-04 — Reapplication Versioning, Dependency Alerts & Privacy (`TA-US-021-AC09..AC12`, `AC14..AC16`, `AC21..AC22`)**
- Given an approved/denied/delayed/reapplied visa
- When updated
- Then `VISA_APPROVED` alerts flight/stay tasks without auto-buying tickets, `VISA_DENIED`/`DELAYED` triggers change/cancel review without auto-cancelling, reapplication creates a new version preserving denial history, and other agents receive readiness flags only (never passport/visa scans).

**AC-05 — Visa Fee & Refund Evaluation (`TA-US-021-AC23`)**
- Given a paid visa service facing denial or withdrawal
- When refund eligibility is evaluated
- Then permitted non-refundable government fees are distinguished from unused/undelivered amounts and routed to `FT-21` as eligible.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Passport/visa scans have stricter retention/scope, omitted from generic notifications, and hidden from other service agents (`TA-US-021-AC12`, `AC21`, `NFR-009`).  
**Expected Verification:** Cross-agent visibility and notification redaction tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Encrypted private storage, field-level protection for passport/visa refs, short-lived signed URLs, and consent withdrawal download revocation (`TA-US-021-AC11`, `TA-US-035-AC03`).  
**Expected Verification:** Post-withdrawal download denial and signed URL tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `submission_at` and audit logs stored in UTC; date-only visa validity fields remain date-only without timezone shift (`TA-US-040-AC21`).  
**Expected Verification:** Date-only preservation test across timezones.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Checklist items, status labels, and milestones localized with English fallback without auto-translating official documents (`TA-US-040-AC22`).  
**Expected Verification:** Locale rendering check on `S38`–`S39`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Visa status changes log source, UTC recorded time, authority decision date, note, and agent identity (`TA-US-021-AC08`).  
**Expected Verification:** Audit log verification on `VisaAttempt` transitions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Missing official receipt/decision proof blocks terminal transition with safe actionable error (`UAC-09`).  
**Expected Verification:** Negative tests for agent-authored PDF and missing receipt.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only approved `VISA` agent for destination may accept; only owning patient and visa agent view original visa/passport files (`TA-US-021-AC02`, `AC21`).  
**Expected Verification:** Cross-service agent file access denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `VisaAttempt` entity (`Section 9`) keyed by `(request_id, traveller_id, attempt_version)` (`TA-US-021-AC16`, `AC20`).  
**Expected Verification:** Per-traveller attempt versioning check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated attempt/evidence history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** History pagination check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Denied/delayed visa, invalid/expired passport, mismatched name, missing hospital invitation letter, attendant vs. patient evidence reuse, and consent withdrawal (`TA-US-021`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-15

1. **`AI-Assisted Implementation — Visa Assistance Guidance & Authority Outcome Tracking`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Visa Assistance Guidance & Authority Outcome Tracking`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Visa Assistance Guidance & Authority Outcome Tracking`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Visa Assistance Guidance & Authority Outcome Tracking`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Visa Assistance Guidance & Authority Outcome Tracking`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-16: External Accommodation Coordination & Confirmation Vouchers

**Title / subject:** `External Accommodation Coordination & Confirmation Vouchers`  
**Feature ID:** `FT-16`  
**Parent Epic:** `EP-05 — Externally Executed Travel Fulfilment & Hospital Schedule Propagation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-065..FR-066; TA-US-022; WF-06; S40; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S40 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables an assigned Travel Agent to coordinate hotels, guesthouses, or apartments externally (`S40`) for patients and attendants (independently within the same service request), requiring verified payment capture, funding readiness, hospital dates, and travel permission before committing paid/non-refundable stays. Enforces `ACCOMMODATION_CONFIRMED` only when matching property, guest, local calendar check-in/check-out dates (in property IANA timezone without UTC day-shift), supplier booking reference, and supplier voucher/confirmation evidence are recorded, while handling extensions or price/date mismatches through revised patient approval without erasing prior confirmations.

**Expected Business Outcome:** Ensures accommodation bookings are backed by real supplier vouchers and accurate local calendar dates, preventing phantom confirmations or silent date shifts across time zones.

#### 2. Functional Scope

**In Scope:**
- Accommodation request details: destination city, hospital ref, expected dates, guests, attendants, budget, accessibility (without diagnosis), and preferred type.
- `ACCOMMODATION_CONFIRMED` validation (`S40`) requiring property legal/display name, address, local check-in/check-out calendar dates, property IANA timezone, guest count, supplier ref, and voucher/confirmation document.
- Independent management of attendant accommodation within the same service request.
- Overlapping duplicate confirmed-stay warning (without silent cancellation).
- Stay extension, room unavailability, or voucher-vs-quote price/date mismatch workflows requiring revised quote and patient approval.

**Out of Scope:**
- Live hotel inventory/API booking inside VG Cares.
- Marking hotel options, enquiries, quotes, or agent-only assertions as `ACCOMMODATION_CONFIRMED`.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (Accommodation)
- Patient

**Main Workflow:**
1. Agent reviews stay requirements and coordinates externally with hotels/guesthouses; before paid commitment, verifies payment capture, funding readiness, hospital dates, and travel permission.
2. Agent records `ACCOMMODATION_CONFIRMED` (`S40`) by entering property name, address, local check-in/check-out dates, property IANA timezone, guest count, supplier reference, and uploading the supplier voucher/confirmation.
3. Backend validates that voucher/details match the accepted quote and guests (triggering correction or renewed patient approval on mismatch) and warns on overlapping confirmed stays.
4. For extensions or price changes, system preserves prior confirmation evidence and routes extra charges through revised quote/patient approval (`FT-11`/`FT-12`).

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-065`, `TA-US-022-AC04`, `AC15..AC16`) | `ACCOMMODATION_CONFIRMED` requires matching voucher/proof. | Options, enquiries, quotes, or agent-only assertions remain `Pending`. |
| BR-02 (`BR-022`, `NFR-016`, `TA-US-022-AC05`) | Local calendar dates without UTC day-shift. | Check-in/out stored as local calendar dates with property IANA timezone; naive UTC conversion forbidden. |
| BR-03 (`FR-066`, `TA-US-022-AC06`, `AC18`) | Extensions and voucher mismatches require patient approval. | Extra charges create revised quote; voucher price/date mismatch blocks accepted status until corrected or re-approved. |
| BR-04 (`TA-US-022-AC08`) | Overlapping stay warning without silent cancel. | System warns patient on overlapping confirmed stays without silently cancelling either booking. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `property_name` / `property_address` | String | Yes (for Confirmed) | Non-empty legal/display name and address | Blocks confirmation if missing. |
| `checkin_local_date` / `checkout_local_date` | Local Date (`YYYY-MM-DD`) | Yes | Valid local dates; `checkout > checkin`; no UTC day-shift | Inline error if invalid range. |
| `property_timezone` | IANA Timezone | Yes | Valid IANA timezone ID | Rejects invalid timezone string. |
| `confirmation_document` / `ref` | Evidence Ref / String | Yes (for Confirmed) | Clean scanned supplier voucher/confirmation matching property/guest/dates | Mismatch triggers correction/re-approval; missing doc keeps `Pending`. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Accommodation Agent | Yes (own stay bookings) | Yes (confirmations, extensions) | No (history preserved; new version on change) | No | No | Cannot disclose patient diagnosis to property (`AC07`). |
| Patient | Yes (confirmations, vouchers) | No | No | Yes (revised quote/extension charges) | No | Can download permitted hotel confirmation (`AC14`). |
| Super Admin | Yes (dispute/audit) | No | No | No | No | Read-only oversight. |

#### 7. Acceptance Criteria

**AC-01 — Pre-Commitment & Confirmation Evidence (`TA-US-022-AC01..AC04`, `AC15..AC16`, `FR-065`)**
- Given an accepted accommodation request (`S40`)
- When the agent records `ACCOMMODATION_CONFIRMED`
- Then property name, address, local check-in/out dates, property IANA timezone, guest count, supplier ref, and clean voucher evidence are required; options/enquiries/quotes/agent-only assertions remain `Pending`.

**AC-02 — Local Date Preservation & Attendant Stays (`TA-US-022-AC05`, `AC07`, `AC13`)**
- Given international timezones or separate attendant accommodation
- When check-in/out dates are saved or attendant stays are managed
- Then local calendar dates never shift due to UTC conversion, attendant stays are managed independently within the request, and accessibility needs exclude diagnosis.

**AC-03 — Extension, Price/Date Mismatch & No-Room Recovery (`TA-US-022-AC06`, `AC09`, `AC18`, `FR-066`)**
- Given an extension, unavailable room after quote acceptance, or voucher-vs-quote price/date mismatch
- When recorded
- Then prior confirmation evidence is preserved, extra charges or mismatches require a revised quote and explicit patient approval, and replacement options are sought rather than claiming booked.

**AC-04 — Overlapping Stay Warning & Hospital Date Impact (`TA-US-022-AC08`, `AC11`)**
- Given overlapping confirmed stays or a hospital treatment date change
- When detected
- Then the patient receives an overlap warning or accommodation review task without silent cancellation or automatic rescheduling.

**AC-05 — Supplier Modification/Cancellation Proof (`TA-US-022-AC10`, `AC12`, `AC14`, `AC17`)**
- Given a supplier cancellation, modification, or check-in/out update
- When recorded
- Then completed modification/cancellation requires external confirmation evidence against the correct booking version, and patients can view/download permitted confirmations.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Accessibility needs captured minimally without disclosing clinical diagnosis (`TA-US-022-AC07`, `UAC-04`).  
**Expected Verification:** Payload check confirming no diagnosis fields.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Hotel vouchers stored privately, encrypted, malware-scanned, and served via short-lived signed URLs (`NFR-002`, `NFR-007`, `NFR-008`).  
**Expected Verification:** Malware quarantine and signed URL tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `checkin_local_date` / `checkout_local_date` stored as date-only with `property_timezone` (IANA), never shifted by naive UTC conversion (`NFR-016`, `TA-US-022-AC05`).  
**Expected Verification:** Cross-timezone date-only preservation test (`UAC-02`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Stay status labels and mismatch/overlap warnings localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S40`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Confirmations, extensions, mismatches, and cancellations logged with actor, UTC time, and booking version (`NFR-010`).  
**Expected Verification:** Audit log verification on accommodation transitions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Voucher mismatch or missing evidence blocks confirmed status with clear correction prompt (`TA-US-022-AC18`).  
**Expected Verification:** Mismatch negative test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned accommodation agent updates stay; only owning patient and assigned agent access vouchers (`NFR-006`).  
**Expected Verification:** Cross-agent voucher access denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `BookingRecord` entity (`Section 9`) with local date fields, IANA TZ, and versioned confirmation snapshots (`TA-US-022-AC06`, `AC17`).  
**Expected Verification:** Date-only schema and version preservation checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated stay/evidence history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** History pagination check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** No room after quote accepted, shortened/extended treatment, wrong check-in date across UTC boundary, overlapping stays, and voucher-vs-quote mismatch (`TA-US-022`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-16

1. **`AI-Assisted Implementation — External Accommodation Coordination & Confirmation Vouchers`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — External Accommodation Coordination & Confirmation Vouchers`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — External Accommodation Coordination & Confirmation Vouchers`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — External Accommodation Coordination & Confirmation Vouchers`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — External Accommodation Coordination & Confirmation Vouchers`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-17: Airport Pickup, Ground Transport & Non-Clinical Medical Support

**Title / subject:** `Airport Pickup, Ground Transport & Non-Clinical Medical Support`  
**Feature ID:** `FT-17`  
**Parent Epic:** `EP-05 — Externally Executed Travel Fulfilment & Hospital Schedule Propagation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-067..FR-071; TA-US-023, TA-US-024; WF-07; S41–S42; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S41–S42 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables assigned Travel Agents to coordinate multi-leg airport pickups and local ground transportation (`S41`)—requiring provider, route, local pickup time (tied to airport IANA timezone + UTC), and confirmation reference for `TRANSPORT_CONFIRMED`, structured driver/vehicle details from the authorized provider for `DRIVER_ASSIGNED`, patient acknowledgement or verifiable completion evidence for `PICKUP_COMPLETED` (defaulting to `Agent-Reported` with dispute option if absent), and structured incident/change records for delays or no-shows. Also supports non-clinical medical travel assistance (`S42`: wheelchair logistics, extra baggage, boarding assistance, non-clinical escort) with strict exclusion of unapproved clinical claims, broad diagnoses, or clinical billing.

**Expected Business Outcome:** Delivers reliable, timezone-accurate pickup coordination and safe accessibility support without false trip completions, clinical liability overreach, or unnecessary driver-ID/clinical-record exposure.

#### 2. Functional Scope

**In Scope:**
- Independent `GroundTransportLeg` records (`S41`) with statuses `REQUESTED`, `ARRANGING`, `CONFIRMED`, `DRIVER_ASSIGNED`, `EN_ROUTE`, `COMPLETED`, `FAILED/CANCELLED`.
- `TRANSPORT_CONFIRMED` validation (vendor, date/time, pickup/drop-off, vehicle/accessibility features, confirmation ref) and `DRIVER_ASSIGNED` structured driver/vehicle details (with time-limited contact disclosure).
- Completion evidence distinction: `PICKUP_COMPLETED` (patient acknowledgement or provider trip-completion record) vs. `Agent-Reported` with dispute option; structured no-show/delay incident path.
- Non-clinical medical travel support coordination (`S42`) capturing functional accessibility needs only, requiring external provider ref/contact/contingency plan for confirmation, and distinct consent for limited health-adjacent support disclosure.

**Out of Scope:**
- Live driver dispatch APIs, mandatory driver identity-document upload, or continuous live GPS history by default (`TA-US-023-AC16`).
- Clinical assessment, medical treatment, emergency clinical service, or billing regulated clinical services under travel invoices (`TA-US-024-AC01`, `AC16`).
- Sharing hospital clinical documents or VG Cares chat history with drivers/partners.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (Ground Transport / Medical Travel Support)
- Patient

**Main Workflow:**
1. Agent receives transport leg(s) (`S41`) or non-clinical support needs (`S42`), verifies captured invoice and funding readiness, and coordinates externally with the provider.
2. Agent records `TRANSPORT_CONFIRMED` with vendor, pickup/drop-off, local time + airport IANA timezone + UTC, accessibility features, and confirmation reference; upon dispatch, records `DRIVER_ASSIGNED` with structured driver/vehicle details.
3. On trip completion, patient acknowledgement or provider completion record marks `PICKUP_COMPLETED`; otherwise status remains `Agent-Reported` with dispute option. No-shows/delays create structured incident/change records.
4. For non-clinical support (`S42`), agent records external provider ref, responsible contact, evidence, and contingency plan without collecting diagnoses or claiming clinical coverage.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-067`–`FR-068`, `TA-US-023-AC04`, `AC15..AC16`) | `TRANSPORT_CONFIRMED` and `DRIVER_ASSIGNED` require structured provider data. | `CONFIRMED` requires provider/route/local time/ref; `DRIVER_ASSIGNED` requires structured driver/vehicle details without forcing driver ID-doc upload. |
| BR-02 (`FR-069`–`FR-070`, `TA-US-023-AC17..AC18`) | Honest completion and no-show handling. | `PICKUP_COMPLETED` requires patient ack or provider proof (else `Agent-Reported` + dispute); no-show/vendor cancel cannot be marked completed. |
| BR-03 (`TA-US-023-AC06`, `AC12`) | Airport IANA timezone and driver data minimization. | Pickup local time tied to airport IANA TZ + UTC; driver/partner never receives hospital clinical docs or chat history. |
| BR-04 (`FR-071`, `BR-018`, `TA-US-024-AC01`, `AC04..AC05`, `AC15..AC16`) | Non-clinical support only; no clinical claims or broad diagnoses. | Collects functional accessibility needs only; regulated clinical services cannot be invoiced under this entitlement. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `pickup_airport` / `terminal` / `dropoff` | String | Yes | Non-empty pickup/dropoff details | Required for leg confirmation. |
| `pickup_at_utc` / `pickup_tz` | UTC + IANA TZ | Yes | Valid IANA timezone; flight delay recalculates local display without altering history | Rejects invalid TZ. |
| `external_ref` | String | Yes (for `CONFIRMED`) | Provider confirmation reference | Blocks `TRANSPORT_CONFIRMED` if missing. |
| `driver_contact` / `vehicle` | Structured | Yes (for `DRIVER_ASSIGNED`) | Structured driver/vehicle details; time-limited disclosure to patient | Required for `DRIVER_ASSIGNED`. |
| `support_type` / `accessibility_needs` | Enum / String | Yes (for `S42`) | Functional travel needs only; no diagnosis/photos/clinical records | Rejects/forbids clinical service claims. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Agent | Yes (own legs/support) | Yes (legs, driver assignment, notes) | Yes (state transitions with proof) | No | No | Cannot mark `PICKUP_COMPLETED` as independently verified without proof/ack. |
| Patient | Yes (leg status, meeting point, time-limited driver contact) | Yes (dispute/no-show report, support consent) | No | Yes (completion ack, revised pickup cost) | No | Controls alternate agent selection (`TA-US-024-AC13`). |
| Driver / External Partner | No direct VG Cares access | No | No | No | No | Never receives clinical docs or chat history. |

#### 7. Acceptance Criteria

**AC-01 — Transport Confirmation & Driver Assignment (`TA-US-023-AC01..AC05`, `AC14..AC16`, `FR-067`–`FR-068`)**
- Given an accepted transport request (`S41`)
- When the agent records `TRANSPORT_CONFIRMED` or `DRIVER_ASSIGNED` across one or more independent legs
- Then `TRANSPORT_CONFIRMED` requires vendor, route, local time, passenger/accessibility capacity, and confirmation ref, `DRIVER_ASSIGNED` requires structured driver/vehicle details (without mandatory driver ID upload), and driver contact is shared only when permitted for a time-limited period.

**AC-02 — Airport Timezone, Flight Delay & Honest Completion (`TA-US-023-AC06..AC11`, `AC17..AC19`, `FR-069`–`FR-070`)**
- Given a pickup leg tied to airport IANA timezone and UTC
- When flight arrival shifts, a no-show occurs, or completion is recorded
- Then local display recalculates without erasing history, flight-cost changes route through `FT-19`, no-shows create structured incident/change records (never `COMPLETED`), and `PICKUP_COMPLETED` without patient ack or provider proof remains `Agent-Reported` with a dispute option.

**AC-03 — Non-Clinical Medical Travel Support Boundaries (`TA-US-024-AC01..AC06`, `AC15..AC16`, `FR-071`)**
- Given a non-clinical support request (`S42`)
- When created, quoted, or invoiced
- Then only functional accessibility needs are collected (no broad diagnoses/photos/clinical records), quotes state exclusions and safety limitations, and regulated clinical services cannot be claimed or invoiced under this entitlement.

**AC-04 — Support Confirmation, Distinct Consent & Privacy (`TA-US-024-AC07..AC14`)**
- Given a confirmed non-clinical support arrangement
- When confirmed or viewed
- Then external provider ref, responsible contact, service date/route, required credentials/proof, and contingency plan are recorded, limited health-adjacent consent is captured distinctly, and sensitive support fields are excluded from public profiles, push previews, and general exports.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Distinct consent for limited health-adjacent support disclosure (`TA-US-024-AC11`); sensitive support fields excluded from push previews/public profiles/exports (`TA-US-024-AC12`); drivers receive zero clinical/chat data (`TA-US-023-AC12`).  
**Expected Verification:** Consent record and notification/export redaction tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage for driver contact and support evidence; time-limited contact disclosure (`TA-US-023-AC05`, `NFR-002`).  
**Expected Verification:** Time-limited driver contact visibility and signed URL checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Pickup local time tied to airport IANA timezone + UTC instant (`TA-US-023-AC06`, `BR-022`).  
**Expected Verification:** Airport timezone recalculation test on delayed flight.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Meeting-point directions, status labels, and support notices localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S41`–`S42`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Leg transitions, driver assignments, completion source (`Agent-Reported` vs. verified), and no-show notes audited with UTC timestamps (`NFR-010`).  
**Expected Verification:** Audit log verification on transport/support transitions.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** No-show, wrong terminal, vehicle failure, or unavailable assistance triggers structured incident/change path and patient notice (`TA-US-023-AC08`, `TA-US-024-AC09`).  
**Expected Verification:** No-show and unavailable-support negative tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned agent updates leg/support records; patient controls acknowledgement and alternate agent selection (`TA-US-024-AC13`, `NFR-006`).  
**Expected Verification:** Cross-agent leg update denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `GroundTransportLeg` entity (`Section 9`) supporting multiple independent legs per `ServiceRequest` (`TA-US-023-AC14`).  
**Expected Verification:** Multi-leg CRUD and state-transition tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated leg/evidence history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Multi-leg pagination check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Delayed flight, vehicle no-show, terminal mismatch, duplicate leg, patient declines revised pickup charge, and unverified clinical service claim (`TA-US-023`, `TA-US-024`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-17

1. **`AI-Assisted Implementation — Airport Pickup, Ground Transport & Non-Clinical Medical Support`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Airport Pickup, Ground Transport & Non-Clinical Medical Support`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Airport Pickup, Ground Transport & Non-Clinical Medical Support`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Airport Pickup, Ground Transport & Non-Clinical Medical Support`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Airport Pickup, Ground Transport & Non-Clinical Medical Support`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-18: Hospital Treatment & Admission Schedule Change Propagation

**Title / subject:** `Hospital Treatment & Admission Schedule Change Propagation`  
**Feature ID:** `FT-18`  
**Parent Epic:** `EP-05 — Externally Executed Travel Fulfilment & Hospital Schedule Propagation`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-072; TA-US-025; WF-08; S43; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S43 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Consumes authenticated Hospital Coordinator admission/treatment date-change events (`HospitalEvent`, `S43`), deduplicates/versions out-of-order events, identifies only the dependent travel services within consented linked Travel Assistance Cases, creates targeted review tasks for the patient and relevant selected agents (providing minimum date-change context without exposing diagnosis, treatment notes, or prescriptions), and ensures zero automatic booking changes or cancellations occur without explicit authorized patient/agent decisions.

**Expected Business Outcome:** Keeps flights, visas, accommodation, and pickups synchronized with hospital schedule shifts while protecting clinical privacy and preventing unwanted automatic cancellations or penalties.

#### 2. Functional Scope

**In Scope:**
- Authenticated `HospitalEvent` ingestion (`S43`) from existing authorized VG Cares hospital scheduling workflow (with `event_id`, `source_case_id`, old/new date, tentative/confirmed flag, UTC `recorded_at`).
- Versioned deduplication preventing older/out-of-order events from overwriting newer confirmed dates.
- Creation of targeted dependency review tasks for affected travel services without automatic rebooking or cancellation.
- Scoped notification to patient and only the relevant selected agents (minimum date-change context; zero diagnosis/treatment notes/prescriptions).
- Outbox retry resilience so committed hospital schedule changes are not lost if agent notifications fail.

**Out of Scope:**
- Travel Agents authoring or editing authoritative hospital treatment/admission dates (`TA-US-025-AC14`).
- Automatic supplier booking modification or cancellation upon hospital schedule change.
- Unconsented sharing of hospital clinical records with Travel Agents.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Hospital Coordinator (publishes authenticated schedule change)
- Patient (views affected services and financial impacts; decides rebook/cancel)
- Affected Travel Agents (assess supplier reschedule/refund terms)

**Main Workflow:**
1. Hospital Coordinator publishes an authenticated admission/treatment schedule change event (`S43`).
2. Backend deduplicates/validates event version and identifies dependent travel services in consented linked cases.
3. System creates targeted dependency review tasks (labeling tentative dates clearly) and notifies the patient and only relevant selected agents with minimum date-change context (no diagnosis/notes/prescriptions).
4. Agents assess supplier reschedule/refund terms and prepare revised quotes (`FT-19`) or cancellation previews (`FT-20`), waiting for explicit patient decision.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-072`, `BR-016`, `TA-US-025-AC03`, `AC15`) | Hospital date change creates review tasks, never automatic cancellation. | No external booking is cancelled or rebooked automatically on notification alone. |
| BR-02 (`TA-US-025-AC01`, `AC14`) | Authoritative hospital source only. | Travel Agents may report concerns but cannot author or mutate authoritative hospital dates. |
| BR-03 (`TA-US-025-AC05`, `AC11`) | Strict clinical privacy and per-service scoping. | Agents receive minimum change context only for their selected service; diagnosis, treatment notes, and prescriptions are never exposed. |
| BR-04 (`TA-US-025-AC08`) | Versioned deduplication. | Out-of-order or duplicate hospital events are deduplicated; older events cannot overwrite newer confirmed dates. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `hospital_event_id` | UUID / String | Yes | Unique per event; deduplicated on replay | Duplicate events ignored idempotently. |
| `source_case_id` | UUID / Reference | Yes | Must link to consented/authorized Travel Assistance Case | Rejects unauthorized/wrong hospital case linkage. |
| `old_date` / `new_date` | Date / UTC + TZ | Yes | Versioned ordering; tentative flag supported | Older event version rejected from overwriting newer confirmed date. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Hospital Coordinator | Yes (own hospital schedule event) | Yes (authenticated schedule change) | No (append-only versioned events) | No | No | No default access to Travel Agent finances or unrestricted patient records. |
| Patient | Yes (affected services & financial impacts) | No | No | Yes (decides rebook/cancel in `FT-19`/`FT-20`) | No | Views unified impact overview (`AC10`). |
| Assigned Travel Agent | Yes (minimum date-change context for own service) | No (cannot author hospital dates) | No | No | No | Unrelated agents receive zero notice. |

#### 7. Acceptance Criteria

**AC-01 — Authenticated Hospital Event & Privacy Scoping (`TA-US-025-AC01..AC02`, `AC05`, `AC11`, `AC14`, `FR-072`)**
- Given an authenticated Hospital Coordinator publishing a treatment/admission date change (`S43`)
- When the event is processed
- Then only dependent travel services in consented linked cases receive review tasks, relevant agents receive minimum date-change context without diagnosis/treatment notes/prescriptions, unrelated agents receive nothing, and Travel Agents cannot author authoritative hospital dates.

**AC-02 — Non-Automatic Cancellation & Tentative Labeling (`TA-US-025-AC03`, `AC06..AC07`, `AC12`, `AC15`)**
- Given affected flight, accommodation, or transport bookings
- When the hospital event arrives
- Then no booking is automatically cancelled or rebooked, tentative dates are clearly labeled tentative, and patients can review affected services and financial impacts (`AC10`) to choose rebook or cancel.

**AC-03 — Deduplication, Out-of-Order Guard & Outbox Resilience (`TA-US-025-AC08..AC09`, `AC13`)**
- Given duplicate, out-of-order, or notification-failing hospital events
- When processed
- Then duplicate/older events do not overwrite newer confirmed dates, committed hospital changes are preserved even if agent notification fails (retried via outbox), and all changes retain event ID, source version, and audit links.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Never expose diagnosis, treatment notes, or prescriptions to Travel Agents (`TA-US-025-AC11`, `A-15`).  
**Expected Verification:** Payload inspection of agent-facing hospital event notifications.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; authenticated service-to-service/role-checked hospital event ingestion (`NFR-001`, `NFR-006`).  
**Expected Verification:** Unauthenticated/agent-forged hospital event rejection test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `recorded_at` stored in UTC; date shifts across DST boundaries handled without unintended day errors (`TA-US-025` negative paths, `UAC-02`).  
**Expected Verification:** DST boundary date-change test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Schedule-change alerts and review task labels localized with English fallback (`NFR-017`).  
**Expected Verification:** Localized alert template test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Record source version, `hospital_event_id`, affected request IDs, notifications, and audit links (`TA-US-025-AC13`).  
**Expected Verification:** Audit log verification on hospital event ingestion.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Outbox retry on notification failure without rolling back committed hospital change (`TA-US-025-AC09`, `NFR-014`).  
**Expected Verification:** Notification outage simulation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Restricted `HOSPITAL` integration scope (`TA-US-033-AC05`); Travel Agents blocked from mutating hospital events (`TA-US-025-AC14`).  
**Expected Verification:** Travel Agent attempt to post hospital date change denied (`403`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `HospitalEvent` entity (`Section 9`); existing hospital integration contract verified without altering existing hospital workflows (`Section 10`, `TA-US-037-AC12`).  
**Expected Verification:** Hospital integration contract and idempotency tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Asynchronous outbox fan-out to affected service requests (`NFR-014`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Outbox retry and fan-out test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Repeated event, out-of-order older event, wrong hospital case, DST date shift, and late notice (`TA-US-025`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-18

1. **`AI-Assisted Implementation — Hospital Treatment & Admission Schedule Change Propagation`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Hospital Treatment & Admission Schedule Change Propagation`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Hospital Treatment & Admission Schedule Change Propagation`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Hospital Treatment & Admission Schedule Change Propagation`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Hospital Treatment & Admission Schedule Change Propagation`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-06: Service Changes, Cancellations, Agent-Owned Refunds & Case Closure

**Epic Description:** Enables Patients to request rescheduling and approve itemized reschedule costs before supplier changes; cancel individual services with full financial-impact disclosure and supplier cancellation evidence; allows assigned Travel Agents to calculate, fund, authorize, and initiate full or partial Razorpay refunds inside VG Cares (separating Route transfer reversals and tracking `Awaiting Agent Funding` without VG Cares underwriting routine refunds); and supports patient complaints, financial exception reconciliation, and evidence-backed case closure with feedback.

---

### Feature FT-19: Patient Reschedule Requests & Cost Approval

**Title / subject:** `Patient Reschedule Requests & Cost Approval`  
**Feature ID:** `FT-19`  
**Parent Epic:** `EP-06 — Service Changes, Cancellations, Agent-Owned Refunds & Case Closure`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-073..FR-075; TA-US-026; WF-08; S44–S45; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S44–S45 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Patients to initiate structured reschedule requests (`S44`) against a specific current service booking version (or respond to agent-proposed changes after supplier/hospital events), requires Travel Agents to itemize additional reschedule fees/fare differences (`S45`) and obtain explicit patient approval before changing any supplier booking (routing higher costs to incremental invoices and reductions to agent-initiated partial refunds), and keeps the reschedule `Pending` until supplier reissue/rebooking evidence is attached to the accepted revision while preserving the prior booking version.

**Expected Business Outcome:** Protects patients from unauthorized reschedule charges or unverified date-change claims, while preventing concurrent double-reschedules and DST ambiguity errors.

#### 2. Functional Scope

**In Scope:**
- Structured `ChangeRequest` against a specific booking/quote version (`S44`) with optimistic version/state lock (`409` on overlapping requests).
- Itemized reschedule quote & patient consent (`S45`): positive price difference -> revised accepted quote + incremental invoice; negative difference -> Travel Agent-initiated partial Razorpay refund (`FT-21`).
- Preservation of prior booking version if patient declines or supplier rebooking fails (`Change Pending / Supplier Unconfirmed`).
- Mandatory supplier reissue/rebooking evidence before marking revised booking externally confirmed.
- DST ambiguity handling and localized milestone notices showing original vs. new dates.

**Out of Scope:**
- Automatic credits or off-platform reimbursement for fare reductions.
- Auto-changing unrelated services in the parent case without explicit dependency review.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Assigned Travel Agent

**Main Workflow:**
1. Patient submits a structured reschedule request (`S44`) against a current booking version with requested dates/reason (or agent proposes a change after supplier/hospital event).
2. Agent checks external supplier availability, fees, and dependencies, and submits an itemized reschedule quote (`S45`) in original currency.
3. Patient accepts, rejects, or requests revision; higher cost generates an incremental invoice (`FT-12`), while agreed reduction routes to an agent-initiated partial refund (`FT-21`).
4. Agent executes external rebooking and uploads supplier reissue evidence; backend marks the revised booking confirmed only after evidence passes, preserving prior booking version and blocking closure if refund/charge disputes remain.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-073`, `TA-US-026-AC01`, `AC10`) | Reschedule targets a specific booking version with optimistic lock. | Overlapping change requests return `409` rather than double-rescheduling. |
| BR-02 (`FR-074`, `TA-US-026-AC02`, `AC05`) | Explicit patient approval required before supplier change on paid terms. | Higher cost requires revised accepted quote + incremental invoice; reduction uses agent-initiated partial Razorpay refund. |
| BR-03 (`FR-075`, `TA-US-026-AC15..AC16`) | Reschedule remains `Pending` until supplier reissue proof is attached. | Without proof, preserve prior booking state and show `Change Pending / Supplier Unconfirmed`. |
| BR-04 (`TA-US-026-AC09`, `AC14`) | Unrelated services unchanged; closure blocked on open dispute. | Change request cannot close while a refund/charge dispute is unresolved. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `original_booking_version` | Integer / UUID | Yes | Must match current active booking version | Returns `409` on stale/overlapping request. |
| `proposed_datetime` / `tz` | Local + IANA TZ + UTC | Yes | Valid future date; DST gap/overlap resolved explicitly | Prompts user if DST local time is ambiguous (`AC11`). |
| `fee_minor` | Integer | Yes (if cost changes) | Non-negative minor units in original currency | Requires revised quote & patient approval before supplier change. |
| `supplier_ref` / reissue proof | String / Evidence Ref | Yes (for confirmation) | Clean scanned reissue/rebooking evidence | Missing proof keeps `Change Pending / Supplier Unconfirmed`. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own change requests) | Yes (request reschedule) | No | Yes (accept/reject/revise cost) | No | Declining increased cost preserves current booking (`Section 13`). |
| Assigned Travel Agent | Yes (assigned request changes) | Yes (propose change & fee quote) | Yes (attach reissue proof) | No | No | Cannot change supplier booking with unapproved additional charges. |
| Super Admin | Yes (dispute/audit) | No | No | No | No | Read-only oversight. |

#### 7. Acceptance Criteria

**AC-01 — Structured Change Request & Optimistic Lock (`TA-US-026-AC01`, `AC03`, `AC10`, `FR-073`)**
- Given a current service booking (`S44`)
- When the patient initiates a reschedule (or concurrent requests occur)
- Then the request snapshots the original booking, local dates/timezone, reason, and UTC timestamp, and overlapping requests return `409` instead of double-rescheduling.

**AC-02 — Itemized Reschedule Quote & Payment/Refund Routing (`TA-US-026-AC02`, `AC04..AC06`, `AC13`, `FR-074`)**
- Given an agent-assessed reschedule with fee/price difference (`S45`)
- When submitted to the patient
- Then penalties/fees are itemized in original currency, higher costs require patient acceptance and an incremental VG Cares invoice, reductions route to an agent-initiated partial Razorpay refund, and timed-out quotes must be renewed.

**AC-03 — Reissue Evidence Gate & Failure Preservation (`TA-US-026-AC07..AC08`, `AC15..AC17`, `FR-075`)**
- Given an approved reschedule
- When the agent records supplier completion or fails to obtain confirmation
- Then confirmed status requires clean supplier reissue/rebooking evidence linked to the accepted revision (preserving prior version), and failure preserves the prior booking state with `Change Pending / Supplier Unconfirmed`.

**AC-04 — DST Handling, Service Isolation & Closure Guard (`TA-US-026-AC09`, `AC11..AC12`, `AC14`)**
- Given a reschedule across DST boundaries or a multi-service case
- When processed
- Then DST gaps/overlaps are validated, localized notices differentiate original vs. new dates, unrelated services remain unchanged, and the change request cannot close with an unresolved refund/charge dispute.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Scoped to assigned service/agent; explicit patient consent on revised commercial terms (`TA-US-026-AC02`, `UAC-04`).  
**Expected Verification:** Consent snapshot verification on reschedule approval.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; supplier reissue evidence stored privately, encrypted, malware-scanned, and served via signed URLs (`NFR-002`, `NFR-008`).  
**Expected Verification:** Malware quarantine and signed URL tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Preserve local wall time, IANA timezone, and true UTC instant across DST; offer ambiguous-time choice on DST overlap (`TA-US-026-AC11`, `UAC-02`).  
**Expected Verification:** DST gap/overlap test (`Europe` summer/winter DST).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Reschedule notices and original/new date comparisons localized with English fallback (`TA-US-026-AC12`, `NFR-017`).  
**Expected Verification:** Localized milestone notice check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Change requests, quote approvals, supplier failures, and reissue confirmations logged immutably with UTC timestamps (`NFR-010`).  
**Expected Verification:** Audit log verification on `ChangeRequest` lifecycle.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `409` on overlapping change requests; supplier failure preserves prior booking state and surfaces unresolved exception (`TA-US-026-AC08`, `AC10`).  
**Expected Verification:** Concurrent change `409` and supplier failure tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only owning patient requests/approves cost; only assigned agent attaches supplier reissue proof (`NFR-006`).  
**Expected Verification:** Cross-tenant change request denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ChangeRequest` entity (`Section 9`) with optimistic version lock and linkage to `BookingRecord` version (`TA-US-026-AC10`, `AC15`).  
**Expected Verification:** Optimistic lock and versioned booking linkage tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated change history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Change history pagination check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Rejected revised quote, supplier refuses change, DST ambiguity, two simultaneous change requests, and expired reschedule quote (`TA-US-026`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-19

1. **`AI-Assisted Implementation — Patient Reschedule Requests & Cost Approval`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Patient Reschedule Requests & Cost Approval`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Patient Reschedule Requests & Cost Approval`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Patient Reschedule Requests & Cost Approval`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Patient Reschedule Requests & Cost Approval`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-20: Individual Service Cancellation & Supplier Proof

**Title / subject:** `Individual Service Cancellation & Supplier Proof`  
**Feature ID:** `FT-20`  
**Parent Epic:** `EP-06 — Service Changes, Cancellations, Agent-Owned Refunds & Case Closure`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-076..FR-078; TA-US-027; WF-09; S46–S48; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S46–S48 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Patients to initiate structured cancellation (`S46`) independently for a single service within a multi-service Travel Assistance Case, review a full Cancellation Impact Preview (`S47`: paid amount, booking status, itemized supplier and permitted agent deductions, estimated net refund, timing, and dependent-service warnings) before confirming, and requires the assigned Travel Agent to execute the external supplier cancellation and upload supplier cancellation acknowledgment/evidence (`S48`) before the service is marked externally `Cancelled` (keeping unresponsive suppliers in `Supplier Cancellation Pending`).

**Expected Business Outcome:** Gives patients transparent financial-impact visibility before cancelling, isolates cancellations to the selected service, and prevents agents from claiming external cancellation or imposing unsupported penalties without supplier proof.

#### 2. Functional Scope

**In Scope:**
- Per-service structured cancellation initiation (`S46`; free-text chat never cancels a booking).
- Pre-confirmation Cancellation Impact Preview (`S47`) showing paid amount, booking status, itemized supplier/agent deductions per accepted policy, estimated net refund, and dependent-service warnings.
- `Cancellation Pending` -> `Cancelled` workflow requiring supplier cancellation acknowledgment, booking reference, dated terms, and penalty evidence (`S48`)—or no-booking attestation if no supplier commitment occurred.
- `Supplier Cancellation Pending` state when supplier is unresponsive, and `Under Review` + complaint path if cancellation proof is rejected/contradicted.
- Concurrent cancellation + checkout blocking (routing late captures to `FT-22`).

**Out of Scope:**
- Automatically cancelling flight, visa, hotel, or transport services belonging to other requests in the same case.
- Entering unsupported supplier penalties when supplier confirms zero cancellation charge, or imposing cancellation penalties for agent-caused non-delivery.
- Marking a service `Cancelled` based solely on free-text chat or unsubstantiated agent claims.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Assigned Travel Agent

**Main Workflow:**
1. Patient selects an individual service to cancel (`S46`) and reviews the Cancellation Impact Preview (`S47`) showing accepted policy, itemized deductions, estimated refundable amount, and dependency warnings.
2. Patient confirms cancellation; service transitions to `Cancellation Pending` (leaving unrelated services untouched).
3. Assigned Travel Agent cancels with the external supplier and uploads supplier cancellation acknowledgment, booking reference, dated terms, and penalty proof (`S48`), or records no-booking attestation if uncommitted.
4. Backend validates clean evidence, transitions the service to `Cancelled` (preserving prior quote/booking history with cancelled overlay), and enables refund evaluation (`FT-21`) or unpaid-invoice voiding (after reconciling pending captures).

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-076`, `TA-US-027-AC01`, `AC03`) | Per-service structured cancellation only. | Free-text chat never cancels; cancelling one service never auto-cancels other services in the case. |
| BR-02 (`FR-077`, `TA-US-027-AC02`) | Impact disclosure before confirmation. | UI displays paid amount, booking status, itemized supplier/agent deductions, estimated net refund, and dependency warnings before confirm. |
| BR-03 (`FR-078`, `TA-US-027-AC05`, `AC15..AC16`) | Supplier proof required for `Cancelled`. | Without supplier acknowledgment/proof (or no-booking attestation), status stays `Cancellation Pending` / `Supplier Cancellation Pending`. |
| BR-04 (`TA-US-027-AC19`, `AC23`) | No unsupported penalties. | If supplier confirms zero charge or agent failed to deliver, unsupported cancellation penalties are disallowed; full refund proposed by default (except lawful disclosed work charges). |
| BR-05 (`TA-US-027-AC21`) | Concurrent cancel + checkout guard. | Block further payment initiation on cancel; reconcile any capture and route late capture to `TA-US-043`. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `service_request_id` | UUID | Yes | Must belong to owning patient and cancellable state | Expired/closed/unauthorized returns safe error + audit (`AC11`). |
| `policy_snapshot` | Object | Yes | Linked to accepted quotation policy version | Prevents arbitrary deduction changes. |
| `cancellation_evidence` / `supplier_ref` | Evidence Ref / String | Yes (for `Cancelled` on booked service) | Clean scanned supplier acknowledgment + booking ref + dated penalty terms | Contradicted/rejected proof keeps cancellation under review (`AC18`). |
| `reason` | String | Yes | Structured/text cancellation reason | Required on patient confirmation. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (impact preview, status, proof) | Yes (request cancel, withdraw if pending & permitted) | No | Yes (confirm cancellation impact) | No | Cannot close parent case while triggered refund/dispute is unresolved (`AC14`). |
| Assigned Travel Agent | Yes (assigned service cancel) | Yes (supplier-initiated cancel notice, proof upload) | No (history immutable) | No (cannot falsely imply patient consent on supplier cancel) | No | Owns actual external cancellation and evidence upload. |
| Super Admin | Yes (disputed cancellations) | No | No | No | No | Reviews disputes without rewriting original external events. |

#### 7. Acceptance Criteria

**AC-01 — Single-Service Cancellation & Impact Preview (`TA-US-027-AC01..AC03`, `FR-076`–`FR-077`)**
- Given an active service request in a multi-service case (`S46`–`S47`)
- When the patient initiates cancellation
- Then free-text chat does not cancel, the preview displays paid amount, booking status, itemized supplier/agent deductions, estimated net refund, timing, and dependency warnings, and unrelated services remain untouched.

**AC-02 — Supplier Cancellation Proof & Pending States (`TA-US-027-AC04..AC06`, `AC15..AC18`, `AC22`, `FR-078`)**
- Given a confirmed cancellation (`Cancellation Pending`) (`S48`)
- When the agent records supplier cancellation, no-booking attestation, or supplier unresponsiveness
- Then `Cancelled` requires supplier acknowledgment, booking ref, dated terms, and penalty proof (or no-booking attestation), unresponsive suppliers stay `Supplier Cancellation Pending`, and contradicted proof remains under review with complaint escalation.

**AC-03 — Fair Deduction & Non-Delivery Rules (`TA-US-027-AC19`, `AC23`)**
- Given a captured payment with no booking/billable work or zero supplier cancellation fee
- When the refund breakdown is prepared
- Then unsupported supplier penalties are blocked, full refund is proposed by default (barring lawful disclosed work charges), and any disclosed service fee is separately identified.

**AC-04 — Concurrent Cancel/Checkout, Hospital Notice & Withdrawal (`TA-US-027-AC07..AC14`, `AC20..AC21`, `AC24`)**
- Given concurrent cancellation and checkout, time-sensitive supplier deadlines, hospital date changes, or pending withdrawal
- When executed
- Then further payment initiation is blocked and late captures route to `FT-22`, deadlines display in local time without silent auto-cancel, unpaid invoices void only after capture reconciliation, and parent case closure is blocked until triggered refunds/disputes resolve.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Cancellation proof scoped to affected service only; refund/dispute channel preserved even as chat access adjusts (`TA-US-027-AC13`, `AC17`).  
**Expected Verification:** Scoped evidence visibility and dispute-channel continuity checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; supplier cancellation proof stored privately, encrypted, malware-scanned, and served via signed URLs (`NFR-002`, `NFR-008`).  
**Expected Verification:** Malware quarantine and signed URL tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Cancellation timestamp stored in UTC; time-sensitive supplier deadlines displayed in patient local timezone (`TA-US-027-AC07`, `AC20`).  
**Expected Verification:** UTC storage and local deadline display test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Impact disclosure, dependency warnings, and cancellation notices localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S46`–`S48`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Cancellation timestamp UTC, actor, reason, acknowledgement, supplier ref, and unauthorized cancel attempts audited (`TA-US-027-AC07`, `AC11`).  
**Expected Verification:** Audit log verification on cancellation and failed unauthorized cancel.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Expired/closed/unauthorized cancellation returns safe error preserving state; contradicted proof routes to review/complaint (`TA-US-027-AC11`, `AC18`).  
**Expected Verification:** Unauthorized/closed cancel and contradicted proof tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only owning patient requests/confirms patient cancellation; only assigned agent uploads supplier cancellation proof (`NFR-006`).  
**Expected Verification:** Cross-tenant cancellation denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `Cancellation` entity (`Section 9`) preserving prior quote/booking as history with cancelled overlay (`TA-US-027-AC09`).  
**Expected Verification:** Historical quote/booking preservation check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Idempotent cancellation command handling (`UAC-09`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Double-cancel idempotency test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Nonrefundable fare disclosure, double cancel, unresponsive supplier, concurrent cancel + checkout, and zero supplier penalty (`TA-US-027`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-20

1. **`AI-Assisted Implementation — Individual Service Cancellation & Supplier Proof`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Individual Service Cancellation & Supplier Proof`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Individual Service Cancellation & Supplier Proof`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Individual Service Cancellation & Supplier Proof`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Individual Service Cancellation & Supplier Proof`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-21: Agent-Owned Full & Partial Razorpay Refund Management

**Title / subject:** `Agent-Owned Full & Partial Razorpay Refund Management`  
**Feature ID:** `FT-21`  
**Parent Epic:** `EP-06 — Service Changes, Cancellations, Agent-Owned Refunds & Case Closure`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-079..FR-088; TA-US-028; WF-09, WF-10; S49–S52; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S49–S52 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables the assigned, authorized Travel Agent to calculate (`S49`), fund, authorize (`S50`), and initiate full or partial Razorpay refunds inside VG Cares against an original verified captured payment (for cancellations, rate reductions, duplicate charges, undelivered services, or goodwill adjustments)—without requiring routine Super Admin approval. Backend enforces the remaining refundable balance ceiling in minor units, separates linked-account transfer reversal from the patient-facing Razorpay refund (`S51`), records `AWAITING_AGENT_FUNDING` when agent funds are insufficient (never auto-charging VG Cares), reconciles provider timeouts before retry, and marks a refund `COMPLETED` (`S52`) only upon verified Razorpay webhook/API confirmation.

**Expected Business Outcome:** Preserves Travel Agent commercial ownership of refunds, prevents over-refunds and duplicate payouts, and gives patients honest, real-time refund status tracking without VG Cares underwriting routine agent liabilities.

#### 2. Functional Scope

**In Scope:**
- Scoped refund case linked to original service, accepted quote, invoice, captured payment, booking, and cancellation/change event (`S49`).
- Breakdown display: captured amount, supplier/agent deductions, previous refunds, reserved refunds, and proposed patient refund.
- Backend ceiling check (`> 0` and `<= captured - completed - reserved` in minor units) with transactional reservation and concurrency lock.
- Explicit agent funding-responsibility acknowledgement and authorization (`S50`) with no routine Super Admin approval gate.
- Independent `TransferReversal` and `Refund` lifecycles (`REQUESTED`, `AGENT_AUTHORIZED`, `AWAITING_AGENT_FUNDING`, `REVERSAL_PENDING`, `SUBMITTED`, `PROCESSING`, `COMPLETED`, `FAILED_ACTION_REQUIRED`, `REJECTED_OR_NO_REFUND_DUE`, `DISPUTED`) (`S51`–`S52`).
- Idempotent Razorpay submission, provider-reconciled completion only, and duplicate/out-of-order webhook deduplication.

**Out of Scope:**
- Routine Super Admin approval of normal refunds or Super Admin initiating/forging gateway refunds on an agent's behalf (`FR-088`).
- External cash, direct bank transfer, personal UPI, or off-platform refund links.
- Automatically debiting an agent bank account without authorization or funding routine agent liabilities from VG Cares funds (`FR-085`).
- Commercial/provider rules for how settled agents fund refunds and authorize transfer reversal/replenishment (`Pending Clarification` per `OD-06`, `OD-07`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Assigned Travel Agent (calculates, funds, authorizes, initiates refund)
- Patient (views breakdown, status, Razorpay ref; can contest deductions)
- Super Admin (monitors disputed/blocked/overdue exceptions only)
- Razorpay Refund & Route Reversal APIs (external/system)

**Main Workflow:**
1. Assigned agent opens Refund (`S49`) on a captured payment (denied for unpaid invoices or other agencies), enters itemized deductions and supporting evidence, and reviews the remaining refundable ceiling.
2. Backend validates remaining balance in minor units, checks agent funding/reversal readiness, and displays the authorization confirmation (`S50`); agent confirms funding responsibility.
3. Backend transactionally reserves the refund amount, executes linked-account transfer reversal if required (`S51`), and if funds are insufficient sets `AWAITING_AGENT_FUNDING` with agent as accountable owner (escalating overdue obligations to `FT-22`).
4. Otherwise, VG Cares backend submits the refund to Razorpay against the original capture, handles timeouts via provider reconciliation before retry, and marks `COMPLETED` (`S52`) only upon verified Razorpay confirmation.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-079`, `FR-088`, `BR-012`) | Only assigned authorized Travel Agent initiates routine refunds. | No routine Super Admin approval; suspended agents retain restricted refund remediation path (`TA-US-028-AC26`). |
| BR-02 (`FR-080`–`FR-081`, `BR-015`) | Refund cannot exceed remaining verified refundable balance. | Backend computes `captured - completed - reserved` in minor units; rejects `<= 0`, excess, or concurrent double-refund. |
| BR-03 (`FR-082`–`FR-083`) | Agent acknowledges funding; backend calls Razorpay on original capture. | External cash/UPI/off-platform refunds rejected; agent never calls Razorpay directly. |
| BR-04 (`FR-084`–`FR-085`, `BR-014`) | Transfer reversal is separate from patient refund; insufficient funds -> `AWAITING_AGENT_FUNDING`. | VG Cares does not automatically pay routine refunds; reversal does not prove customer refund. |
| BR-05 (`FR-086`–`FR-087`, `BR-013`, `BR-025`) | Only verified Razorpay outcome marks `COMPLETED`. | Screenshots, agent text, or reversal alone never mark `COMPLETED`; duplicate/out-of-order webhooks deduplicated. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `proposed_amount_minor` | Integer | Yes | `> 0` and `<= (captured_minor - completed_refunds_minor - reserved_refunds_minor)` | Backend rejects `<= 0`, over-refund, or wrong currency (`FR-081`). |
| `reason` / `deductions` | Enum / Structured | Yes | Supporting evidence/explanation required for claimed deductions | Unsupported deduction blocked pending review without erasing request (`AC32`). |
| `agent_funding_ack` | Boolean | Yes (at `S50`) | Explicit agent confirmation of funding responsibility | Clicking Cancel creates no provider refund (`AC24`). |
| `idempotency_key` | String | Yes | Unique per refund command | Prevents duplicate Razorpay refund on repeated clicks (`FR-087`). |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Assigned Travel Agent | Yes (own agency refund cases) | Yes (initiate refund & breakdown) | No (attempts immutable) | Yes (authorizes own refund `S50`) | No | Cross-agency guessed IDs denied (`403`/`404`) with zero financial exposure (`AC23`). |
| Patient | Yes (breakdown, status, Razorpay ref) | Yes (contest deduction / complaint) | No | Yes (acknowledge revised deductions if required) | No | Never sees guaranteed refund date or agent banking credentials (`AC16`). |
| Super Admin | Yes (disputed/blocked/overdue cases) | No (exception oversight only) | No (cannot alter gateway status or amount) | No (no routine refund approval) | No | Cannot silently create/change/mark gateway refund (`AC28`). |

#### 7. Acceptance Criteria

**AC-01 — Scoped Refund Form & Ceiling Enforcement (`TA-US-028-AC01..AC05`, `AC23`, `AC29`, `AC32`, `FR-079`–`FR-081`)**
- Given a verified captured payment (`S49`)
- When the assigned agent opens Refund (including multiple partials) or an unauthorized agency probes a guessed ID
- Then cross-agency access is denied with zero data leak, the form displays captured, prior, reserved, deductions, and proposed amounts, backend rejects `<= 0`/excess/concurrent over-refunds in minor units, and unsupported deductions are blocked pending review.

**AC-02 — Agent Authorization & In-Platform Razorpay Execution (`TA-US-028-AC06..AC08`, `AC11`, `AC24..AC26`, `AC30`, `FR-082`–`FR-083`)**
- Given a valid refund breakdown (`S50`)
- When the assigned (or restricted suspended) agent confirms funding responsibility (or cancels)
- Then no routine Super Admin approval is required, Cancel creates zero provider commands, external cash/UPI refund completion claims are rejected, and backend transactionally reserves the amount and submits one idempotent Razorpay refund on the original capture.

**AC-03 — Transfer Reversal Separation & `AWAITING_AGENT_FUNDING` (`TA-US-028-AC09..AC10`, `AC18..AC19`, `FR-084`–`FR-085`)**
- Given a refund requiring Route transfer reversal or lacking sufficient agent funds (`S51`)
- When processed
- Then `TransferReversal` and `Refund` remain separate records, insufficient funds/settled transfers record `AWAITING_AGENT_FUNDING` with agent as accountable owner (never auto-charging VG Cares), and replenishment allows reconciled retry (`AC27`).

**AC-04 — Provider-Verified Completion & Webhook Deduplication (`TA-US-028-AC12..AC15`, `AC17`, `AC31`, `FR-086`–`FR-087`)**
- Given provider timeouts, delayed/duplicate/out-of-order webhooks, or failures (`S52`)
- When processed
- Then `COMPLETED` is set only after verified Razorpay confirmation, timeouts reconcile before retry, duplicate/out-of-order webhooks update balance and notify once, and original invoice/capture remain immutable.

**AC-05 — Patient Visibility, Disputes & Admin Oversight (`TA-US-028-AC16`, `AC20..AC22`, `AC28`)**
- Given a patient viewing refund progress or disputing deductions
- When viewed or reviewed by Super Admin
- Then patient sees honest provider status and Razorpay ref (no guaranteed date or agent bank details), Super Admin can request evidence/apply holds without forging gateway status, and parent case closure remains blocked while open.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Do not expose agent banking credentials to patients (`TA-US-028-AC16`); commercial/chargeback liability and settled-agent funding rules `Pending Clarification` (`OD-06`, `OD-07`).  
**Expected Verification:** Patient-facing response inspection confirming zero agent bank credentials.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; Razorpay secrets in KMS; signed webhooks; agent cannot call Razorpay directly (`TA-US-028-AC07`, `NFR-001`, `NFR-005`).  
**Expected Verification:** Webhook signature verification and secret-isolation checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Refund initiation, authorization, and provider completion timestamps stored in UTC and displayed in user local timezone (`UAC-01`).  
**Expected Verification:** UTC timestamp verification on refund lifecycle.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Refund breakdown labels, funding notices, and patient status alerts localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S49`–`S52`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Immutable `agent_id`, `agency_id`, permission context, UI action, amount, reason, UTC time, correlation, and idempotency key logged on every attempt (`TA-US-028-AC12`, `NFR-010`).  
**Expected Verification:** Audit log verification across full/partial/failed refunds.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Timeout/unknown outcome reconciles before retry; insufficient funds/provider outage keeps obligation open with honest pending/failed status (`TA-US-028-AC12`, `AC15`).  
**Expected Verification:** Provider timeout and insufficient-funds tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only assigned agent initiates routine refund; Super Admin has no ordinary Refund action (`TA-US-028-AC06`, `AC23`, `AC28`).  
**Expected Verification:** Cross-agency IDOR and Super Admin routine-refund denial tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `Refund` and `TransferReversal` entities (`Section 9`) with transactional balance reservation lock and integer minor units (`TA-US-028-AC04`, `AC08`, `BR-021`).  
**Expected Verification:** Concurrent partial-refund lock test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** At-most-one provider refund command per idempotency key (`NFR-011`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Duplicate click idempotency test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Concurrent/multiple partials, over-refund, wrong owner, duplicate click/webhook, insufficient funds, settled transfer, blocked reversal, missing supplier evidence, fee dispute, late capture, failed provider refund, delayed callback, agent suspension, chargeback, and expired permission (`TA-US-028-AC22`).  
**Expected Verification:** Full refund negative test matrix (`AC22`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-21

1. **`AI-Assisted Implementation — Agent-Owned Full & Partial Razorpay Refund Management`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Agent-Owned Full & Partial Razorpay Refund Management`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Agent-Owned Full & Partial Razorpay Refund Management`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Agent-Owned Full & Partial Razorpay Refund Management`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Agent-Owned Full & Partial Razorpay Refund Management`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-22: Patient Complaints, Financial Reconciliation & Case Closure

**Title / subject:** `Patient Complaints, Financial Reconciliation & Case Closure`  
**Feature ID:** `FT-22`  
**Parent Epic:** `EP-06 — Service Changes, Cancellations, Agent-Owned Refunds & Case Closure`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-089..FR-090; TA-US-029, TA-US-030, TA-US-043; WF-10, WF-11; S53–S56; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S53–S56 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enables Patients to raise documented service, cancellation, evidence, privacy, or refund complaints (`S53`), provides Super Admin / Operations with a Dispute & Escalation Workbench (`S54`) and Financial Reconciliation Console (`S55`) to investigate discrepancies (late/duplicate captures, amount mismatches, failed transfers, insufficient refund funds, chargebacks) using Razorpay APIs/reports without overwriting original history or shifting routine refund ownership to VG Cares, and governs server-derived Travel Assistance Case closure and feedback (`S56`) so `CASE_CLOSED` is permitted only when all child requests are terminal and zero blocking refunds, financial exceptions, or disputes remain.

**Expected Business Outcome:** Ensures disputes and financial anomalies are transparently reconciled and resolved before case closure, preserving immutable audit trails and authentic service ratings.

#### 2. Functional Scope

**In Scope:**
- Patient complaint submission (`S53`) with category, severity, and optional evidence (`OPEN` -> `IN_REVIEW` -> `WAITING_ON_AGENT`/`WAITING_ON_PATIENT` -> `RESOLVED`/`CLOSED`), freezing disputed evidence versions.
- Super Admin Dispute Workbench (`S54`) with justified/audited support access, duplicate complaint linking, and recorded resolution without altering gateway statuses.
- Financial Reconciliation & Exception Console (`S55`) comparing Razorpay orders, captures, transfers, settlements, reversals, refunds, and chargebacks against internal records, with append-only adjustment entries and overdue-obligation restrictions.
- Server-derived Case Roll-up & Closure (`S56`) blocking `CASE_CLOSED` while any child request, refund, settlement/reversal exception, chargeback, or blocking dispute is open; post-closure summary, read-only chat, and one moderated review per completed service/agency.

**Out of Scope:**
- Silenced/automatic deletion of resolved complaints or historical evidence on case closure.
- Super Admin manually marking a Razorpay payment/refund complete or funding routine agent refunds from VG Cares funds.
- Combining hospital, insurance, VGPay, and subscription reporting with travel finance reconciliation (`TA-US-043-AC11`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Travel Agent (views own service complaints/exceptions; resolves agent-owned funding obligations)
- Super Admin / Platform Finance Operations

**Main Workflow:**
1. Patient submits a complaint (`S53`) against a specific service/quote/booking/refund/evidence; system freezes any disputed evidence version and routes to `S54` without altering underlying bookings/payments.
2. Finance Operations / Super Admin reconciles Razorpay APIs/reports (`S55`) against internal records, tracking late/duplicate captures, insufficient refund funds (`Awaiting Agent Funding`), chargebacks, and overdue SLAs with append-only adjustments.
3. Once every current service request is terminal and zero blocking refunds, financial exceptions, or disputes remain, backend computes `CASE_CLOSED` (`S56`).
4. Patient receives a completed-case summary and may submit one review per completed service/agency while chat transitions to read-only per retention policy.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-089`, `TA-US-029-AC02`, `AC14`) | Complaints do not auto-mutate bookings/payments; disputed evidence freezes. | Disputed evidence version is frozen and terminal status claims restricted while review is open. |
| BR-02 (`FR-090`, `BR-019`, `TA-US-030-AC01..AC03`, `AC17`) | Server-derived closure blocked by any open obligation. | `CASE_CLOSED` requires every current service terminal, all captures reconciled, and zero open refunds/exceptions/chargebacks/disputes. |
| BR-03 (`TA-US-043-AC06..AC09`) | Reconciliation uses verified provider data; adjustments are append-only. | Original capture/transfer/refund history is never overwritten; VG Cares does not auto-fund routine agent shortfalls. |
| BR-04 (`TA-US-030-AC05`, `AC08`) | Honest unfulfilled roll-up and authentic ratings. | All-withdrawn/declined cases roll up as unfulfilled/cancelled; max one review per completed eligible service/agency. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `related_object_id` / `category` | UUID / Enum | Yes (on `S53`) | Must reference valid case/service/quote/booking/refund | Links complaint without mutating target record. |
| `expected_vs_observed` | Structured | Yes (on `S55`) | Minor units + currency + provider reference | Append-only reconciliation record with source and UTC time. |
| `case_rollup_status` | Enum (server-derived) | System | Computed from child requests + financial/dispute obligations | Never client-writable (`TA-US-030-AC01`). |
| `feedback_rating` | Integer / Text | No | Allowed only after `CASE_CLOSED` with completed eligible service; 1 per service/agency | Rejects duplicate or unrelated-agency ratings. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own complaints, closure summary) | Yes (submit complaint, close eligible case, rate) | No | N/A | No | Cannot close case with pending refund/exception/dispute. |
| Travel Agent | Yes (complaints/exceptions for own service) | No | No | No | No | Cannot view other agencies' complaint records (`TA-US-029-AC05`). |
| Super Admin / Finance Ops | Yes (disputes `S54`, reconciliation `S55`) | Yes (append-only adjustments, reopen with reason) | Yes (complaint status/resolution) | Yes (exceptional intervention only with documented authority) | No | Cannot alter Razorpay status or export passports/medical docs in reports. |

#### 7. Acceptance Criteria

**AC-01 — Patient Complaints & Disputed Evidence Freeze (`TA-US-029-AC01..AC08`, `AC10`, `AC13..AC15`, `FR-089`)**
- Given a patient submitting a complaint (`S53`)
- When created, linked to duplicates, or reviewed by Super Admin (`S54`)
- Then underlying bookings/payments remain untouched, disputed evidence versions freeze, agents see only own-service complaints, support access to sensitive chat is audited, and unresolved outcomes are recorded honestly without fabricating refunds.

**AC-02 — Financial Reconciliation & Exception Handling (`TA-US-043-AC01..AC19`)**
- Given payment/transfer/settlement/refund/chargeback anomalies (`S55`)
- When scheduled, event-driven, or on-demand reconciliation runs
- Then exceptions track expected vs. observed amounts, agent funding obligations, overdue SLA restrictions, and chargeback holds without overwriting history, keeping travel reporting isolated from hospital/VGPay, and requiring documented authority for any exceptional platform intervention.

**AC-03 — Server-Derived Case Closure Guard (`TA-US-030-AC01..AC06`, `AC13`, `AC15`, `AC17`, `FR-090`)**
- Given a Travel Assistance Case (`S56`)
- When closure is evaluated (including concurrent refund creation)
- Then `CASE_CLOSED` is blocked if any child request is non-terminal, evidence is disputed/pending, or any refund, settlement/reversal exception, chargeback, or blocking complaint is open; superseded historical requests do not block if resolved; all-withdrawn/declined cases roll up as unfulfilled/cancelled.

**AC-04 — Post-Closure Summary, Ratings & Reopen Audit (`TA-US-030-AC07..AC12`, `AC14`, `AC16`)**
- Given an eligible `CASE_CLOSED` case
- When closed, rated, or reopened by authorized admin
- Then patient receives a summary, chat becomes read-only, at most one review per completed eligible service/agency is permitted, evidence is retained per policy, and admin reopen requires reason, owner, and audit event.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Operational reports exclude passports/medical/raw KYC data (`TA-US-029-AC12`, `TA-US-043-AC02`); abuse/threats routed safely without exposing private patient identity (`TA-US-029-AC09`).  
**Expected Verification:** Export/report redaction audit.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted storage; Razorpay API reconciliation via server-side secrets (`NFR-001`, `NFR-002`).  
**Expected Verification:** Secret-isolation and transport encryption checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Complaint due dates, reconciliation timestamps, and closure times stored in UTC and displayed in recipient local timezone (`TA-US-029-AC11`).  
**Expected Verification:** UTC storage and local due-date display check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Complaint statuses, closure summaries, and exception alerts localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S53`–`S56`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Complaint resolution, admin support chat access, append-only financial adjustments, and case reopen logged with actor, UTC time, reason, and correlation (`NFR-010`).  
**Expected Verification:** Audit log verification on dispute/adjustment/reopen.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Closure worker resists concurrent refund opening; notification failures never roll back `CASE_CLOSED` (`TA-US-030-AC13..AC14`).  
**Expected Verification:** Concurrent refund + closure race test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `case_rollup_status` not client-writable (`TA-US-030-AC01`); agents see only own-service complaints (`TA-US-029-AC05`).  
**Expected Verification:** Client roll-up tampering and cross-agency complaint denial tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `Complaint` and `FinanceException` entities (`Section 9`); append-only adjustment ledger (`TA-US-043-AC09`); idempotent closure workers (`TA-US-030-AC13`).  
**Expected Verification:** Append-only adjustment and idempotent closure tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated exception and complaint queues (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Queue pagination test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Pending refund at closure, no completed services, duplicate rating, out-of-order reconciliation events, settlement mismatch, reversal failure, chargeback, and concurrent resolution (`TA-US-029`, `TA-US-030`, `TA-US-043`).  
**Expected Verification:** Negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-22

1. **`AI-Assisted Implementation — Patient Complaints, Financial Reconciliation & Case Closure`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Patient Complaints, Financial Reconciliation & Case Closure`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Patient Complaints, Financial Reconciliation & Case Closure`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Patient Complaints, Financial Reconciliation & Case Closure`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Patient Complaints, Financial Reconciliation & Case Closure`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Epic EP-07: Platform Security, Privacy, Globalization, Reliability & Operations

**Epic Description:** Establishes cross-cutting platform controls for the Travel Agent Module: tenant- and service-scoped RBAC/RLS across API, database, realtime, and storage; transport/at-rest encryption and secret management; privacy notices, consent ledger, retention, and individual rights; event-driven notifications, localization, and IANA/UTC globalization; and operational dashboards, append-only audit trails, versioned APIs, outbox reliability, and end-to-end QA release verification.

---

### Feature FT-23: Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption

**Title / subject:** `Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`  
**Feature ID:** `FT-23`  
**Parent Epic:** `EP-07 — Platform Security, Privacy, Globalization, Reliability & Operations`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-094, FR-096; TA-US-033, TA-US-035; UAC-06, UAC-07; S60, S62; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S60, S62 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Enforces defense-in-depth authorization (`S60`) across frontend, backend API, PostgreSQL/Supabase RLS, realtime websocket channels, and private object storage (`S62`) for `PUBLIC_APPLICANT`, `AGENT`, `PATIENT`, `SUPER_ADMIN`, and restricted `HOSPITAL` roles—re-checking role, agency, request, and consent scope on every action and immediately revoking access on suspension, replacement, or consent withdrawal. Protects all data in transit (TLS 1.2+/1.3) and at rest (KMS-managed keys, field-level protection for high-risk passport/tax/mapping data), enforces private non-predictable object keys with short-lived signed URLs, and validates security controls against IDOR, XSS, SQLi, CSRF, SSRF, and path traversal.

**Expected Business Outcome:** Eliminates cross-tenant/cross-agency data leaks, unauthorized document downloads, and privilege escalation across all travel workflows.

#### 2. Functional Scope

**In Scope:**
- Role and per-service authorization enforcement (`S60`) across API, DB/RLS, websocket, and storage.
- Safe `403`/`404` non-existence-leaking denial on cross-tenant guessed IDs and filter/sort injection attempts.
- Audited, task-permissioned Super Admin support access (no blanket admin browse of private chat/docs).
- Short-lived signed URL generation (`S62`) with request-time authorization, non-predictable object keys, malware quarantine, and immediate revocation on suspension/consent withdrawal.
- TLS 1.2+/1.3, KMS secret management, field-level encryption/tokenization where threat assessment calls for it, and security regression tests.

**Out of Scope:**
- Blanket access by Travel Agents to unrestricted hospital clinical records, insurer data, VGPay, or HMS records.
- Public storage buckets or unredacted secrets/passports in logs or notifications.
- Specific agency sub-account / `Agency Operator` permission model (`Pending Clarification` per `OD-18`, `A-07`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Platform Security Owner / Engineer
- All Module Roles (`PUBLIC_APPLICANT`, `AGENT`, `PATIENT`, `SUPER_ADMIN`, `HOSPITAL`)

**Main Workflow:**
1. Every API, websocket, DB query, and storage request presents a short-lived validated token.
2. Backend and RLS policies jointly verify actor role, agency membership, patient ownership, active service assignment, and consent/suspension state (`S60`).
3. Document downloads (`S62`) verify current authorization at request time, confirm malware-scan clearance, and issue a short-lived signed URL for a non-predictable private object key.
4. Any unauthorized, cross-tenant, expired, or revoked access attempt fails closed (`403`/`404`) and writes an access-denial audit event without exposing existence or raw file contents.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-094`, `BR-020`, `TA-US-033-AC06..AC09`) | Enforce actor + tenant + request + service scope at every layer. | RLS matches backend; guessed IDs return `403`/`404` without leaking existence; two agents on one case cannot see each other's data. |
| BR-02 (`TA-US-033-AC04`, `AC13`) | Scoped admin support access and clinical isolation. | Super Admin sensitive chat/doc access requires justification + audit; agents never access clinical/insurer/VGPay/HMS records. |
| BR-03 (`FR-096`, `TA-US-035-AC05`, `AC08`, `AC12`) | Private encrypted storage with short-lived authorized URLs. | Public buckets forbidden; quarantined/rejected files blocked; suspension/withdrawal revokes future signed URLs. |
| BR-04 (`TA-US-035-AC02`, `AC04`, `AC10`) | Secret and log hygiene. | Credentials/keys in KMS/secret manager; passwords/tokens never plaintext; error pages/logs mask secrets and print no stack traces. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `jwt_token` | Bearer Token | Yes | Short-lived, valid signature, audience, and non-revoked session | `401` on missing/expired/wrong-audience token. |
| `signed_link_ttl` | Duration (config) | System | Short-lived expiry; bound to authorized actor/request | Expired or unauthorized link fails closed (`403`). |
| `object_key` | String (UUID/opaque) | System | Non-predictable private storage key; path traversal rejected | Rejects `..`/traversal and forged object IDs. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| `PATIENT` | Yes (own case/docs) | Yes (own case/uploads) | Yes (own drafts) | N/A | No | Scoped by `patient_id`. |
| `AGENT` | Yes (assigned service only) | Yes (own quotes/bookings/evidence) | Yes (own active requests) | No | No | Scoped by `agency_id` + `service_request_id`; no provider financial completion. |
| `SUPER_ADMIN` | Yes (task-permissioned) | Yes (reviews/mappings) | Yes (suspensions/disputes) | Yes (agency/service/mapping) | No | Sensitive chat/doc access requires justification + audit. |
| `HOSPITAL` | Yes (consented linked ref) | Yes (schedule events) | No | No | No | Minimal dates/invitation letters only. |

#### 7. Acceptance Criteria

**AC-01 — Multi-Layer RBAC/RLS & Cross-Tenant Denial (`TA-US-033-AC01..AC16`, `FR-094`)**
- Given `PUBLIC_APPLICANT`, `AGENT`, `PATIENT`, `SUPER_ADMIN`, and `HOSPITAL` roles (`S60`)
- When direct HTTP, database/RLS, websocket, or storage requests target another tenant/service or attempt privilege escalation
- Then unauthorized requests fail closed (`403`/`404`) with zero existence leak, agents on the same case are isolated per service, and Super Admin support access is justified and audited.

**AC-02 — Transport, At-Rest & Field-Level Encryption (`TA-US-035-AC01..AC04`, `AC09`)**
- Given sensitive documents, passport/tax references, backups, and provider secrets
- When transmitted, stored, backed up, or logged
- Then TLS 1.2+/1.3 is enforced, storage/backups use KMS-managed encryption with tested restore, secrets stay in KMS/secret store, and logs/notifications mask sensitive fields.

**AC-03 — Private Signed URLs, Quarantine & Revocation (`TA-US-035-AC05`, `AC08`, `AC12`, `AC15..AC17`, `FR-096`)**
- Given uploaded evidence and document download requests (`S62`)
- When uploaded, scanned, or requested
- Then files stay in private encrypted storage with non-predictable keys, pending/rejected uploads remain quarantined, authorized downloads use short-lived signed URLs, and suspension/withdrawal revokes future access.

**AC-04 — Injection, Traversal & Rate-Limit Defense (`TA-US-035-AC06`, `AC10..AC11`, `AC13`)**
- Given security regression tests for XSS, SQLi, CSRF, SSRF, path traversal, polyglot files, replay, and log poisoning
- When executed
- Then all attack vectors fail closed, sensitive endpoints enforce threat-model rate limits, and generic error pages never expose stack traces.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Mask passport/bank/ticket/national-ID in previews, logs, and notifications; residency/transfer compliance once regional hosting policy is defined (`TA-US-035-AC14`, `AC16`).  
**Expected Verification:** Log/notification masking audit.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core security control feature: TLS 1.2+/1.3, KMS-managed encryption at rest, field-level encryption where threat assessment requires, malware scan quarantine, and short-lived signed URLs (`NFR-001`–`NFR-008`, `NFR-025`).  
**Expected Verification:** Automated security regression suite (`TA-US-035-AC13`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Signed URL expiries, token expiries, and security audit timestamps evaluated in UTC (`TA-US-033-AC14`).  
**Expected Verification:** UTC expiry check on signed URLs and JWTs.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Access-denied (`403`/`404`) and blocked-document UI messages (`S60`, `S62`) localized with English fallback (`NFR-017`).  
**Expected Verification:** Localized error message check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Access denials, privilege elevations, support chat views, and document downloads audited with UTC time and correlation ID (`TA-US-033-AC10`, `AC14`).  
**Expected Verification:** Security audit log inspection.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Generic safe error responses (`401`/`403`/`404`/`429`) with correlation ID and zero stack traces (`TA-US-035-AC10`).  
**Expected Verification:** Error-response inspection under attack/fault tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core RBAC/RLS enforcement feature (`TA-US-033`); `Agency Operator` sub-account model `Pending Clarification` (`OD-18`).  
**Expected Verification:** Direct HTTP, DB/RLS, websocket, and storage privilege escalation suite (`TA-US-033-AC12`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Supabase RLS policies aligned with backend authorization (`Section 10`, `TA-US-033-AC06`).  
**Expected Verification:** RLS policy parity test against backend API rules.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Rate-limiting on auth, chat, search, quote, download, and admin mapping (`TA-US-035-AC11`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Rate-limit enforcement test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** IDOR, forged JWT scope, suspended agent, cross-case access, leaked signed URL, malicious/polyglot attachment, secret in logs, and compromised admin session (`TA-US-033`, `TA-US-035`).  
**Expected Verification:** Security negative test suite covering all listed scenarios.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-23

1. **`AI-Assisted Implementation — Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Role-Based & Per-Service Access Control (RBAC/RLS) & Data Encryption`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-24: Privacy Notices, Consent Ledger, Retention & Individual Rights

**Title / subject:** `Privacy Notices, Consent Ledger, Retention & Individual Rights`  
**Feature ID:** `FT-24`  
**Parent Epic:** `EP-07 — Platform Security, Privacy, Globalization, Reliability & Operations`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-095; TA-US-034; UAC-04, UAC-05; S61; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S61 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Provides Patients and Privacy Officers with the Privacy, Consent & Rights Centre (`S61`), maintaining an immutable `ConsentRecord` ledger (notice version, locale, actor, agency, service, purpose, data categories, `granted_at` UTC, withdrawal history), enabling patients to inspect where their data was shared and submit withdrawal, access, correction, or deletion requests routed to responsible teams with identity verification and statutory deadline tracking. Enforces fail-closed retention before legal configuration, preserves mandatory financial/complaint records during anonymization/erasure, and evaluates India DPDP phased commencement and GDPR (where applicable) strictly against approved jurisdiction rules without fabricating fixed retention durations or universal 72h breach deadlines.

**Expected Business Outcome:** Protects patient privacy rights and regulatory compliance readiness across jurisdictions without breaking mandatory financial/audit retention or making unsupported compliance claims.

#### 2. Functional Scope

**In Scope:**
- Patient-facing Privacy, Consent & Rights Centre (`S61`) displaying per-agency/service disclosure history, notice versions, and consent withdrawal controls.
- Individual rights request intake (withdrawal, access, correction, erasure) routed with identity verification, statutory deadline tracking, and outcome audit.
- Immediate halt of future optional disclosures upon consent withdrawal while handling contractual/legal retention via policy.
- Sensitivity-class retention schedules for identity docs, visa evidence, health-adjacent details, and chat attachments (fail-closed before configuration—no uncontrolled auto-purge).
- Jurisdiction-driven breach escalation and phased DPDP / GDPR Art. 6 & 9 compliance configuration.

**Out of Scope:**
- Hardcoding fixed universal retention durations or universal 72-hour breach deadlines (`TA-US-034-AC11`, `AC15`).
- Silently deleting immutable finance/complaint evidence required by law (`TA-US-034-AC13`).
- Declaring legal compliance without Legal/Privacy sign-off (`Section 11.1`, `OD-14` `Pending Clarification`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient
- Privacy Officer / Legal & Compliance Team

**Main Workflow:**
1. Patient opens the Privacy, Consent & Rights Centre (`S61`) to review active/historical `ConsentRecord` entries by agency, service, purpose, and notice version.
2. Patient submits a consent withdrawal or data-rights request (access, correction, deletion).
3. System immediately halts future optional disclosures on consent withdrawal, logs the request with UTC timestamp, and routes rights requests to the Privacy/Compliance team with identity verification and jurisdiction-specific statutory deadline tracking.
4. Authorized Privacy Officer executes approved retention/anonymization/erasure actions, preserving immutable financial/complaint evidence where legally mandated and recording an audit trail.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-095`, `TA-US-034-AC01..AC04`) | Explicit purpose-bound consent and immediate withdrawal effect. | Withdrawal halts future optional disclosure immediately; existing legal/contractual retention follows policy, never silent deletion. |
| BR-02 (`TA-US-034-AC06..AC09`, `NFR-029`) | Jurisdiction-specific compliance; no fabricated universal rules. | India DPDP evaluated per phased effective date; GDPR Art. 6/9 applied only where relevant; international transfers require safeguards. |
| BR-03 (`TA-US-034-AC11..AC13`) | Fail-closed retention until legally configured. | No fixed retention number is fabricated; before config, prevent uncontrolled auto-purge; erasure preserves lawful immutable finance/complaint evidence. |
| BR-04 (`TA-US-034-AC15`) | Region-specific breach notification deadlines. | Breach escalation uses approved jurisdiction-specific procedure, not a hardcoded 72h rule for all laws. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `consent_id` / `notice_version` | UUID / String | Yes | Immutable snapshot of purpose, agency, service, categories, locale, UTC timestamp | Cannot be retroactively overwritten. |
| `request_type` | Enum (`WITHDRAWAL`, `ACCESS`, `CORRECTION`, `ERASURE`) | Yes (on rights request) | Validated against identity verification & active legal holds | Erasure of legally held financial/dispute records routed to partial anonymization/hold notice. |
| `retention_class` / `jurisdiction` | Enum / ISO Code | Yes | Must map to legal-approved privacy matrix | Fail-closed if unconfigured. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient | Yes (own consent ledger & rights status) | Yes (withdrawal & rights requests) | No | N/A | No | Cannot directly purge immutable financial/audit records. |
| Privacy Officer | Yes (rights queue & privacy matrix) | Yes (retention/erasure disposition) | Yes (rights request status) | Yes (rights fulfilment) | No (audit preserved) | Restricted record access is logged (`AC13`). |
| Travel Agent | No (no access to privacy rights queue) | No | No | No | No | Loses future disclosure access on withdrawal. |

#### 7. Acceptance Criteria

**AC-01 — Consent Ledger & Rights Centre (`TA-US-034-AC01..AC03`, `FR-095`)**
- Given an authenticated patient on `S61`
- When they view their consent history
- Then every disclosure lists purpose, selected agency, service, data categories, notice version, locale, `granted_at` UTC, and withdrawal history, and the patient can submit withdrawal, access, correction, or deletion requests.

**AC-02 — Immediate Withdrawal & Legal Retention Preservation (`TA-US-034-AC04`, `AC13`, `AC17`)**
- Given a patient withdrawing consent during an active or closed case
- When withdrawal executes
- Then future optional disclosures stop immediately, original passport/visa/financial docs are never sent to unrelated agents, and anonymization/erasure preserves lawful immutable financial/complaint evidence.

**AC-03 — Fail-Closed Retention & Jurisdiction Matrix (`TA-US-034-AC05..AC12`, `AC15`)**
- Given sensitivity classes (identity, visa, health-adjacent, chat) and jurisdiction rules
- When retention or breach handling is evaluated
- Then unconfigured retention fails closed (no uncontrolled auto-purge), no fixed retention duration or universal 72h breach rule is fabricated, and DPDP phased commencement / GDPR Art. 6 & 9 apply only per approved privacy matrix.

**AC-04 — Rights Request Routing & Analytics Minimization (`TA-US-034-AC10`, `AC14`)**
- Given a submitted rights request or global search/analytics query
- When routed or queried
- Then rights requests track identity verification, statutory deadlines, and audited outcomes, and medical/personal documents are excluded from global search and minimized in analytics.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core privacy/compliance feature (`TA-US-034`, `NFR-029`, `Section 11.1`). Retention schedule, legal-hold timetable, and jurisdiction compliance matrix are `Pending Clarification` (`OD-14`).  
**Expected Verification:** Fail-closed retention test and consent withdrawal verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; encrypted consent/rights records; restricted access to held records (`NFR-001`, `NFR-002`, `TA-US-034-AC13`).  
**Expected Verification:** Access-control and encryption checks on rights records.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `granted_at`, withdrawal timestamps, and statutory deadlines tracked in UTC (`TA-US-034-AC02`).  
**Expected Verification:** UTC timestamp verification.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Privacy notices, consent prompts, and rights-request UI localized with English fallback (`NFR-017`).  
**Expected Verification:** Locale rendering check on `S61` and notice-version tracking.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Consent grants/withdrawals, restricted-record views, rights outcomes, and retention dispositions logged immutably (`TA-US-032-AC05`, `AC13`, `TA-US-034-AC13`).  
**Expected Verification:** Audit log verification on withdrawal and erasure disposition.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Fail-closed error when unconfigured retention purge is attempted; clear explanation when legal hold prevents full deletion (`TA-US-034-AC12..AC13`).  
**Expected Verification:** Unconfigured-purge block and legal-hold response tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Only owning patient views/submits own rights requests; only authorized Privacy Officer processes rights/dispositions (`NFR-006`).  
**Expected Verification:** Cross-patient rights access denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `ConsentRecord` entity (`Section 9`) with immutable version history; separate retention metadata per evidence class (`TA-US-034-AC17`).  
**Expected Verification:** Consent immutability and retention-class schema checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Paginated consent/rights history (`NFR-021`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Pagination check on `S61`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Withdraw consent during active booking, rights request after case close, erasure request on open financial/dispute hold, and sensitive data export attempt (`TA-US-034`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-24

1. **`AI-Assisted Implementation — Privacy Notices, Consent Ledger, Retention & Individual Rights`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Privacy Notices, Consent Ledger, Retention & Individual Rights`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Privacy Notices, Consent Ledger, Retention & Individual Rights`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Privacy Notices, Consent Ledger, Retention & Individual Rights`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Privacy Notices, Consent Ledger, Retention & Individual Rights`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-25: Event-Driven Notifications, Localization & Global Time-Zone Handling

**Title / subject:** `Event-Driven Notifications, Localization & Global Time-Zone Handling`  
**Feature ID:** `FT-25`  
**Parent Epic:** `EP-07 — Platform Security, Privacy, Globalization, Reliability & Operations`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-091, FR-097; TA-US-031, TA-US-036; UAC-01..UAC-03, UAC-14; S57, S63; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S57, S63 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Implements the transactional Notification Outbox & Preferences Centre (`S57`) delivering deduplicated, role-scoped in-app and email notifications (with push only where opted in, and SMS disabled unless separately configured), masking sensitive identifiers (passports, visas, clinical data, bank/Razorpay Account IDs, direct file URLs), checking authorization when deep links are opened, and distinguishing `Agent-Reported`, `Evidence Attached`, and `Independently Verified` milestones. Simultaneously enforces platform-wide Globalization & Time-Zone standards (`S63`): UTC ISO-8601/`timestamptz` persistence for events, IANA timezones + local wall time + offset for travel itineraries, date-only preservation for hotel check-in/visa validity, DST gap/overlap validation, versioned locale keys with English fallback, Unicode names, and RTL/long-string responsiveness.

**Expected Business Outcome:** Ensures users worldwide receive timely, accurate, privacy-safe notifications in their preferred language and local timezone without duplicate alerts or timezone-induced booking errors.

#### 2. Functional Scope

**In Scope:**
- Transactional notification outbox (`S57`) for all critical domain events (`TA-US-031-AC02`) with backoff retries, deduplication, and dead-letter redrive.
- Notification state tracking (`queued`, `sent`, `delivered`, `failed`, `read`, `suppressed`), quiet-hour preferences (non-bypassable for security/legal notices), and login/access-checked deep links.
- Global UTC storage + IANA timezone conversion (`S63`), date-only preservation (`NFR-016`), and DST/15-min offset/leap-day/midnight boundary support (`UAC-02`).
- Versioned locale resource catalog with English fallback (`NFR-017`), Unicode personal names/addresses, and RTL/long-string layout support.

**Out of Scope:**
- Auto-translating free-text user chat or official source documents (`TA-US-036-AC09`, `AC17`).
- Final launch language matrix and assistive-technology matrix (`Pending Clarification` per `OD-17`).
- Email sender/template international delivery configuration (`Pending Clarification` per `OD-09`).

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Patient, Travel Agent, Super Admin, Hospital Coordinator (recipients)
- Notification Outbox Worker & Localization/Timezone Services (system)

**Main Workflow:**
1. A domain transaction commits a critical state change and atomically writes an outbox `Notification` record with `event_id`, `template_key`, recipient role, and masked payload.
2. Outbox worker renders the template in recipient's `preferred_locale` (falling back to English), converts UTC instants to recipient local IANA timezone (preserving date-only fields), and dispatches via authorized channels (`in-app`, `email`, optional `push`).
3. Duplicate provider/webhook triggers yield at most one logical notification per recipient/template key; failed sends retry with backoff without rolling back the business transaction.
4. When a user clicks a deep link, the app verifies active login and object authorization, displaying a safe unavailable state if expired/suspended/replaced.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-091`, `BR-023`, `TA-US-031-AC07`, `AC15`) | Authorized, privacy-safe, deduplicated notifications. | Zero passport/visa/clinical/bank/Razorpay IDs or private file URLs in email/push previews; duplicate events yield one logical notice. |
| BR-02 (`TA-US-031-AC08`, `AC17..AC18`) | Deep-link access check and milestone provenance clarity. | Deep links check auth at open time; copy distinguishes `Agent-Reported`, `Evidence Attached`, and `Independently Verified`. |
| BR-03 (`FR-097`, `BR-022`, `NFR-015`–`016`) | UTC persistence, IANA conversion, and date-only preservation. | Events stored in UTC; hotel check-in/visa validity remain date-only without UTC shift; server computes SLAs/expiries in UTC. |
| BR-04 (`NFR-017`, `TA-US-036-AC08..AC12`) | Locale keys with English fallback; no auto-translation of user/source docs. | Stored ISO/enum codes unaffected by locale; Unicode names accepted; missing keys observable in QA. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `event_id` / `template_key` | UUID / String | Yes | Unique logical `(event_id, recipient_id, template_key)` | Deduplicates repeated triggers. |
| `created_at_utc` | UTC ISO-8601 (`timestamptz`) | Yes | Never accept browser-local timestamp without offset | Server-enforced UTC. |
| `iana_timezone` | String (IANA ID) | Yes (for travel/user display) | Valid IANA timezone identifier | Rejects invalid timezone IDs. |
| `preferred_locale` | ISO Locale Code | Yes | Maps to versioned catalog with English fallback | Falls back to English without dropping dynamic values. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Patient / Travel Agent | Yes (own notification centre & prefs) | No | Yes (non-critical preferences/quiet hours) | N/A | No | Cannot disable security-critical or legally mandated notices (`AC13`). |
| Super Admin | Yes (read-only notification audit & redrive) | No | Yes (redrive failed outbox jobs) | No | No | Cannot view unredacted private chat in global queue (`AC16`). |

#### 7. Acceptance Criteria

**AC-01 — Transactional Outbox, Deduplication & Resilience (`TA-US-031-AC01..AC04`, `AC09..AC10`, `AC14..AC15`, `FR-091`)**
- Given any critical domain event (`TA-US-031-AC02`)
- When committed
- Then an outbox record is created transactionally, duplicate events yield one logical notification per recipient/template, delivery tracks `queued`/`sent`/`delivered`/`failed`/`read`/`suppressed`, and delivery failure never rolls back the business transaction.

**AC-02 — Privacy Masking, Deep Links & Provenance Copy (`TA-US-031-AC07..AC08`, `AC13`, `AC16..AC19`)**
- Given a notification with travel/evidence/correction context (`S57`)
- When rendered or opened
- Then previews exclude passport/visa/clinical/bank/Razorpay IDs and raw file URLs, copy distinguishes `Agent-Reported`/`Evidence Attached`/`Independently Verified`, deep links check auth at open time, and security/legal notices cannot be disabled.

**AC-03 — UTC, IANA Timezones, Date-Only & DST Matrix (`TA-US-036-AC01..AC06`, `AC14`, `AC16`, `FR-097`)**
- Given events, itineraries, hotel check-ins, and SLAs across India/Nepal 15-min offsets, Nairobi, Europe DST, leap day, and UTC midnight (`S63`)
- When stored and displayed
- Then timestamps persist as UTC, travel legs store UTC + local time + IANA TZ + offset, date-only fields never shift days, SLAs/expiries calculate server-side in UTC, and DST ambiguities resolve explicitly.

**AC-04 — Localization, Unicode & RTL/Responsive Support (`TA-US-036-AC07..AC13`, `AC15`, `AC17`)**
- Given users with different locales, RTL scripts, or Unicode names
- When rendering UI, validation errors, and notifications
- Then locale keys fall back to English without dropping values, ISO/enum codes remain stable, free-text chat and official docs are not auto-translated, and critical terms are not truncated.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Mask sensitive identifiers in previews (`NFR-009`, `TA-US-031-AC07`); admin audit excludes unredacted private chat (`TA-US-031-AC16`).  
**Expected Verification:** Notification preview redaction and admin-queue privacy tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** TLS 1.2+ in transit; deep links re-verify auth and object scope at open time (`TA-US-031-AC08`, `NFR-001`).  
**Expected Verification:** Cross-tenant deep-link access denial test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core timezone feature (`TA-US-036`, `FR-097`, `NFR-015`, `NFR-016`): UTC persistence, IANA TZ conversion, date-only preservation, and DST/15-min offset matrix.  
**Expected Verification:** Cross-region QA matrix (`TA-US-036-AC14`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core localization feature (`TA-US-036`, `NFR-017`): versioned locale keys, English fallback, Unicode names, RTL support. Launch language matrix `Pending Clarification` (`OD-17`).  
**Expected Verification:** Fallback, Unicode, and RTL layout tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Notification delivery/failure states and redrives audited (`TA-US-031-AC10`, `AC14`).  
**Expected Verification:** Notification audit trail inspection.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Email bounce/provider outage handled via backoff retry and dead-letter queue without reverting committed business actions (`TA-US-031-AC09`, `NFR-014`).  
**Expected Verification:** Provider outage and redrive tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Recipients receive only role/agency-scoped alerts; deep links enforce access on open (`TA-US-031-AC04`, `AC08`).  
**Expected Verification:** Cross-agency notification isolation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** `Notification` outbox entity (`Section 9`); Firebase/push transport config `Pending Clarification` (`Section 10`).  
**Expected Verification:** Outbox atomicity and dedupe constraint checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Asynchronous outbox workers with bounded backoff and observable delivery view (`TA-US-031-AC09`, `AC14`). Numeric SLOs `Pending Clarification` (`OD-13`).  
**Expected Verification:** Spike/queue-lag simulation test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Email bounce, provider outage, duplicate webhook, cross-tenant deep link, DST overlap, midnight crossing, non-Latin names, and quote expiry across timezones (`TA-US-031`, `TA-US-036`).  
**Expected Verification:** Negative test suite covering all listed cases.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-25

1. **`AI-Assisted Implementation — Event-Driven Notifications, Localization & Global Time-Zone Handling`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Event-Driven Notifications, Localization & Global Time-Zone Handling`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Event-Driven Notifications, Localization & Global Time-Zone Handling`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Event-Driven Notifications, Localization & Global Time-Zone Handling`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Event-Driven Notifications, Localization & Global Time-Zone Handling`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

### Feature FT-26: Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability

**Title / subject:** `Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`  
**Feature ID:** `FT-26`  
**Parent Epic:** `EP-07 — Platform Security, Privacy, Globalization, Reliability & Operations`  
**Responsible Team Lead:** `Onkar Veer (principal_id: 66)`  
**Requirement Reference:** `FR-092..FR-093, FR-098..FR-100; TA-US-032, TA-US-037, TA-US-038, TA-US-039; UAC-08..UAC-13, UAC-15; S58–S59, S64–S66; VGCG-TA-BRD-2026-11-19 v1.0`  
**Prototype / Design Reference:** `Pending Clarification — V7 Screen Catalogue S58–S59, S64–S66 referenced in BRD Section 8; wireframe/prototype URL not provided in approved sources`

#### 1. Feature Overview

**Description:** Provides Super Admin and Operations with role-scoped Operational Dashboards (`S58`: onboarding funnel, capability inventory, request funnel, travel-only revenue/refund ledger, evidence quality, privacy/access metrics) and an Immutable Audit Log Viewer (`S59`) recording actor, role, scope, entity, old/new state, UTC time, correlation ID, and evidence provenance without leaking raw secrets/passports. Establishes versioned OpenAPI/DTO contracts, optimistic concurrency (`409 VERSION_CONFLICT`), `Idempotency-Key` enforcement, and backward-compatible migrations (`S64`); durable outbox/worker recovery, observability traces, feature flags, and backup/restore drills (`S65`); and the End-to-End QA Journey Matrix (`S66`) gating production release on complete role, authorization, finance, evidence, localization, timezone, and accessibility (`WCAG 2.2 AA` target) regression.

**Expected Business Outcome:** Ensures the Travel Agent Module is observable, recoverable, backward-compatible with existing hospital/VGPay systems, and release-gated by verifiable end-to-end QA evidence.

#### 2. Functional Scope

**In Scope:**
- Role-scoped Operational Dashboards (`S58`) derived from actual persisted travel records (never mixing hospital and travel settlements; labeling `Agent-Reported` vs. `Source-Verified`).
- Append-only `AuditEvent` viewer (`S59`) with indexed bounded cursor queries, redacted exports, and security-signal logging on invalid manual status edits.
- Versioned API contracts & data model (`S64`) with OpenAPI/DTO schemas, deterministic HTTP codes (`400`/`401`/`403`/`404`/`409`/`422`/`429`), `Idempotency-Key`, optimistic row versions/ETags, and backward-compatible migrations.
- Job Reliability & Recovery Console (`S65`) with bounded exponential backoff, dead-letter review/redrive, structured traces, feature flags, and restore-tested backup procedures.
- End-to-End QA Journey Matrix (`S66`) validating all 67 V7 screens, role journeys, negative/evidence/concurrency cases, and responsive viewports (`360px` / `>=1280px`).

**Out of Scope:**
- Modifying existing hospital, VGPay, patient appointment, billing, or insurer APIs without explicit contract and regression tests (`TA-US-037-AC12`).
- Committing to unapproved numeric SLOs or RPO/RTO values (`Pending Clarification` per `OD-13`).
- Including proposed incident-recovery screens (`INC-01`–`08`) in approved V1.0 sprint scope.

#### 3. User Roles & Functional Workflow

**Actors Involved:**
- Super Admin / Platform Operations Engineer
- API Developer / QA Engineer

**Main Workflow:**
1. Every domain mutation executes inside a DB transaction updating state + `AuditEvent` + outbox (`S64`), enforcing `Idempotency-Key` and optimistic `expected_version`.
2. Asynchronous outbox workers process emails/push/provider checks (`S65`) with exponential backoff, deduplication, and dead-letter redrive controls.
3. Super Admin / Operations monitors role-scoped funnel, finance, evidence, and error metrics (`S58`) and investigates correlated audit trails (`S59`) with redacted exports.
4. QA Engineer executes the full journey matrix (`S66`) across all screens/states, blocking release on any high-severity cross-tenant, funds-verification, or data-disclosure failure.

#### 4. Business Rules

| Rule ID | Business Rule | Expected System Behavior |
|---|---|---|
| BR-01 (`FR-092`, `TA-US-032-AC03`, `AC14`) | Metrics derive from persisted travel records only. | Never combine hospital and travel settlements; avoid double-counting replaced requests; label `Agent-Reported` vs. `Source-Verified`. |
| BR-02 (`FR-093`, `TA-US-032-AC04`, `AC06`, `AC09`) | Append-only redacted audit trail. | Every critical mutation logs actor, role, scope, old/new state, UTC time, correlation, and reason; exports require justification and redact secrets/passports. |
| BR-03 (`FR-098`, `TA-US-037-AC04..05`, `AC12..13`) | Versioned APIs, idempotency, and hospital isolation. | Clients never write protected state directly; same `Idempotency-Key` + different body conflicts; existing hospital/VGPay APIs remain unbroken. |
| BR-04 (`FR-099`, `TA-US-038-AC06..07`, `AC13`) | Durable outbox recovery and release-blocking security gate. | Failed background jobs retry with backoff/DLQ redrive; any high-severity tenant/funds/privacy failure blocks release. |
| BR-05 (`FR-100`, `TA-US-039-AC08`, `AC10`) | Full QA traceability and coordination-only UI disclosure. | Every story has backend contract, UI/state, DB, notification, auth, and QA evidence; UI identifies VG Cares as coordinator/facilitator, not supplier. |

#### 5. Field-Level Requirements & Validations

| Field | Data Type | Mandatory | Validation | Expected Error / Behavior |
|---|---|---|---|---|
| `Idempotency-Key` | String (Header) | Yes (on create/send/accept/map/pay/refund) | Same key + same body -> cached result; same key + different body -> `409` | Prevents duplicate side effects. |
| `expected_version` / `ETag` | Integer / String | Yes (on updates) | Optimistic concurrency check | Returns `409 VERSION_CONFLICT` on stale update. |
| `correlation_id` | UUID | System | Propagated across API, audit, outbox, and error responses | Enables privacy-safe incident tracing. |

#### 6. Role & Permission Matrix

| Role | View | Create | Edit | Approve | Delete | Other Restrictions |
|---|---|---|---|---|---|---|
| Super Admin / Operations | Yes (scoped dashboards, audit, DLQ console) | Yes (justified audit export, job redrive) | No (audit is append-only) | No | No | Exports logged and stripped of raw passports/medical/bank data. |
| Travel Agent / Patient | Yes (own agency/case metrics only `AC07`) | No | No | No | No | Cannot view global operational dashboards or audit consoles (`Section 8.1`). |
| QA Engineer | Yes (`S66` test matrix & evidence) | Yes (test execution records) | No | Yes (QA sign-off evidence) | No | Release blocked on high-severity tenant/funds/privacy defects. |

#### 7. Acceptance Criteria

**AC-01 — Role-Scoped Dashboards & Immutable Audit (`TA-US-032-AC01..AC17`, `FR-092`–`FR-093`)**
- Given persisted travel cases, requests, evidence, and verified financial events (`S58`–`S59`)
- When viewed or exported
- Then dashboards exclude hospital settlements and double-counted replacements, label `Agent-Reported` vs. `Source-Verified`, audit logs capture every critical mutation with UTC time and correlation ID, invalid manual edits are blocked/logged, and exports redact secrets/passports/medical data.

**AC-02 — Versioned APIs, Idempotency & Backward Compatibility (`TA-US-037-AC01..AC18`, `FR-098`)**
- Given versioned API endpoints and DB migrations (`S64`)
- When called with `Idempotency-Key`, optimistic `ETag`/version, or invalid inputs
- Then deterministic codes (`400`/`401`/`403`/`404`/`409`/`422`/`429`) return with `correlation_id`, replayed requests are idempotent, direct client DB state writes are blocked, and existing hospital/VGPay/billing APIs pass contract regression.

**AC-03 — Outbox Reliability, Feature Flags & Observability (`TA-US-038-AC01..AC17`, `FR-099`)**
- Given background job failures, traffic spikes, or unapproved launch gates (`S65`)
- When processed
- Then lists are paginated/indexed, outbox workers retry with backoff and DLQ redrive, feature flags gate discovery/Razorpay until approved, restore drills verify backup recovery, and privacy-safe traces/metrics are recorded.

**AC-04 — End-to-End QA Journey & Release Gate (`TA-US-039-AC01..AC21`, `FR-100`)**
- Given the complete Travel Agent Module (`S66`)
- When QA executes the release matrix
- Then all 67 screens cover loading/empty/error/pending/rejected states, full agent/patient/fulfilment/exception/refund journeys pass, Annex C evidence rules pass, WCAG 2.2 AA & 360px/1280px checks are recorded, and UI identifies VG Cares as coordinator/facilitator rather than supplier.

#### 8. Common Technical Standards & Requirements

##### 8.1 Compliance & Data Privacy
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Exports require justification and exclude raw passport/medical/bank data (`TA-US-032-AC06`); error traces never contain raw sensitive fields (`TA-US-032-AC10`).  
**Expected Verification:** Export redaction and error-trace sanitization tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.2 Encryption & Data Security
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Encrypted backups with tested restore (`NFR-024`, `TA-US-038-AC08`); audit logs tamper-evident and secret-free (`TA-US-032-AC09`).  
**Expected Verification:** Backup restore drill and audit-log secret scan.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.3 Time Zone Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Audit `event_at_utc` and dashboard date-range filters use UTC (`TA-US-032-AC04`, `AC08`).  
**Expected Verification:** UTC audit timestamp and bounded date-range query checks.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.4 Multilanguage Support
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** API error messages and dashboard/audit labels localized with English fallback (`TA-US-037-AC07`, `NFR-017`).  
**Expected Verification:** Localized API error response check.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.5 Audit Logging
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core audit feature (`TA-US-032`, `FR-093`, `NFR-010`): append-only `AuditEvent` for all critical transitions, consents, downloads, reviews, and exports.  
**Expected Verification:** Completeness and immutability audit test.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.6 Global Exception Handling
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core error-handling feature (`TA-US-037-AC07..09`, `UAC-09`): deterministic HTTP codes, safe localized messages, field pointers, and `correlation_id`.  
**Expected Verification:** API error-contract validation suite.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.7 Role-Based Access Control (RBAC)
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Dashboards, audit viewer, and DLQ console restricted to authorized internal roles (`Section 8.1`); agents/patients see only own metrics (`TA-US-032-AC07`).  
**Expected Verification:** Non-admin access denial tests on `S58`–`S59`, `S65`.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.8 API & Database Considerations
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Core API/DB feature (`TA-US-037`, `FR-098`): OpenAPI/DTO schemas, reversible migrations, indexes on `scope`/`status`/`created_at`, and hospital contract tests.  
**Expected Verification:** OpenAPI schema validation, migration rollback, and hospital regression tests.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.9 Performance & Scalability
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Load tests with representative dataset (`TA-US-038-AC04`); cursor pagination and N+1 prevention (`TA-US-038-AC05`). Proposed planning SLOs (`<=2s` read p95, `<=3s` write p95, `99.9%` availability, `WCAG 2.2 AA`, `360px`/`1280px`) are `Pending Clarification` until signed off by CTO/SRE (`OD-13`, `A-08`).  
**Expected Verification:** Load test report documenting p95/p99 and measured RPO/RTO.  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

##### 8.10 Edge Cases & Negative Scenarios
**Applicability:** `Applicable`  
**Requirements / Design Decisions:** Cross-tenant export, schema upgrade with stale mobile client, replay, lost response, traffic spikes, queue outage, rollback, and missing error screens (`TA-US-032`, `TA-US-037`–`TA-US-039`).  
**Expected Verification:** End-to-end negative and resilience test suite (`S66`).  
**If Not Applicable — Reason:** `N/A — check is Applicable as documented above.`

#### 11. Feature Definition of Done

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

**Feature Requirement Baseline:** `VGCG-TA-BRD-2026-11-19 (Version 1.0, 19 November 2026)`

**Note:** All child execution stories refer to this parent Feature for detailed requirements. Changes to approved requirements must follow the relevant change-control process.

##### Child Execution Stories for FT-26

1. **`AI-Assisted Implementation — Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`** (`AI-01`, Team Lead: `Onkar Veer`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Team Lead studies the parent Feature and its approved source documents; prepares an AI implementation plan, has Claude analyze the relevant repository/architecture when authorized, coordinates bounded initial code generation, reviews the generated output and identifies handover work for supporting developers. This story covers Team Lead AI-assisted implementation work, not an unreviewed claim that AI code is correct.
   - **Completion / evidence:** Team Lead-reviewed implementation plan and generated-code references; identified handover/gaps; links to applicable branch/commit/MR or other project evidence. In Stage 4 it remains New; execution occurs in Stage 5.

2. **`AC Verification & Gap Analysis — Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`** (`DEV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer reads the *entire parent Feature*, checks Claude-produced/current implementation against applicable AC, business rules, field validations, permissions, technical checks and expected behavior, and documents gaps with reproducible evidence.
   - **Completion / evidence:** Applicable requirements verified; gap register/results recorded and reviewed by Team Lead. This story may close when gaps are fully documented even if DEV-02 fixes remain pending.

3. **`Gap Fixes & Unit Testing — Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`** (`DEV-02`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** Assigned supporting developer resolves Team Lead-approved gaps and implementation defects related to the parent Feature; adds/updates unit tests and runs applicable retesting.
   - **Completion / evidence:** Assigned fixes completed; unit-test results and applicable commits/MRs linked; Team Lead confirms assigned work. Effort estimates and specific work items are refined after code review.

4. **`Code Review & Quality Checks — Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`** (`REV-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** An independent eligible reviewer examines proposed code changes for correctness, standards, security and maintainability, and checks applicable automated quality/security gates (e.g. configured SonarQube).
   - **Completion / evidence:** Review decisions, findings/resolution, configured quality-gate results and MR/merge references recorded. The author must not be the sole approver of their own code; if Team Lead authored changes, assign another independent reviewer.

5. **`QA Verification — Operational Dashboards, Immutable Audit Trail, Versioned APIs & Reliability`** (`QA-01`)
   > Refer to the parent Feature for complete functional requirements, acceptance criteria, business rules, field validations, role permissions, non-functional requirements and approved design/QMS references. All assigned work must comply with the approved parent Feature. Record completion evidence on this execution story.
   - **Description:** QA Engineer reads the parent Feature and approved test references; verifies its applicable AC, business rules, permission/negative scenarios, regression and automation requirements; records results and defects.
   - **Completion / evidence:** QA execution and evidence recorded; required regression complete; linked defects resolved according to approved closure policy; QA verification confirmed.

---

## Appendix

### A.1 Approved Source Index

| Source Document | Document ID / Version | Date | Status / Role |
|---|---|---|---|
| `scrum-harness/knowledge/sources/VG_Cares_Global_Travel_Agent_Developer_BRD_Email_Link_2026-11-19.md` | `VGCG-TA-BRD-2026-11-19` / `1.0` | `19 November 2026` | Consolidated development baseline (V7 stories `TA-US-003`–`043`, `UAC-01`–`18`, `S01`–`S67` + 19 Nov 2026 Email-Link Amendment replacing `TA-US-001`–`002`). |

### A.2 Pending Clarifications (Open Decisions & Configuration Gates)

Per Stage 4 Rule A.1 (Zero Invention), no missing decisions, numeric SLOs, retention durations, or architectural choices were fabricated. All open items from BRD Section 14.3 (`OD-01`–`OD-18`), Section 10, and missing design references are tracked below:

| Clarification ID | Affected Epics / Features | Description | Owner | Severity |
|---|---|---|---|---|
| `PC-01` (`OD-01`) | `EP-01` / `FT-01` | Clarify whether the email-login link applies only to first onboarding or also every subsequent sign-in. | Product / Security | `critical` |
| `PC-02` (`OD-02`) | `EP-01` / `FT-01` | Define verification-link and login-link validity periods, resend rate limits, and concurrent-device handling. | Security / Product | `critical` |
| `PC-03` (`OD-03`) | `EP-01` / `FT-01` | Confirm approved backend auth provider implementation of verification and separate login link. | Engineering | `critical` |
| `PC-04` (`OD-04`) | `EP-01` / `FT-03`, `EP-02` / `FT-04` | Define mandatory agency/individual verification documents per launch country and service. | Legal / Operations | `critical` |
| `PC-05` (`OD-05`) | `EP-02` / `FT-06`, `EP-04` / `FT-13` | Confirm eligible launch countries/agent entity types for linked-account Razorpay Route settlement. | Razorpay / Finance | `critical` |
| `PC-06` (`OD-06`) | `EP-06` / `FT-21` | Define how a settled agent funds a refund and authorizes transfer reversal/replenishment. | Razorpay / Finance | `critical` |
| `PC-07` (`OD-07`) | `EP-04` / `FT-13`, `EP-06` / `FT-21`–`FT-22` | Define chargeback/provider liability vs. internal agent reimbursement contract. | Legal / Finance | `critical` |
| `PC-08` (`OD-08`) | `EP-04` / `FT-12` | Define tax invoice/credit-note schema and recipient-of-record rules for travel services. | Finance / Tax | `critical` |
| `PC-09` (`OD-09`) | `EP-01` / `FT-01`, `EP-07` / `FT-25` | Confirm verified email sender and approved templates for international email-link delivery. | Engineering / Ops | `critical` |
| `PC-10` (`OD-13`) | `EP-07` / `FT-26` (all Features `8.9`) | Sign off final numeric performance/availability/RPO/RTO targets (`NFR-019`–`022`, `024` are planning targets only). | CTO / SRE | `non_critical` |
| `PC-11` (`OD-14`) | `EP-07` / `FT-24` (all Features `8.1`) | Define consent retention, file deletion, and legal-hold timetable per jurisdiction. | Legal / Security | `critical` |
| `PC-12` (`OD-16`) | `EP-03` / `FT-10`, `EP-05` / `FT-14`–`FT-17` | Confirm exact evidence sufficiency rules (Annex C) where supplier API is absent. | Product / QA | `critical` |
| `PC-13` (`OD-17`) | `EP-07` / `FT-25`–`FT-26` (all Features `8.4`) | Confirm launch languages and accessibility assistive-technology test matrix. | Product / UX | `non_critical` |
| `PC-14` (`OD-18`) | `EP-07` / `FT-23` | Define business relationship and RBAC permissions for `Agency Operator` staff sub-accounts. | Product / Ops | `non_critical` |
| `PC-15` (Design Ref) | All Features (`FT-01`–`FT-26`) | Provide approved wireframe/prototype links for V7 Screen Catalogue `S01`–`S67` (with amended `S02`–`S03`). | UI/UX / Product | `non_critical` |
| `PC-16` (Section 10) | `EP-01` / `FT-02`–`FT-03`, `EP-07` / `FT-23`, `FT-25` | Confirm geo/country catalogue provider, malware-scan security stack, and Firebase push transport config. | Engineering / Security | `non_critical` |

### A.3 Change Control — Proposed Scope Excluded from V1.0 Baseline

Per Stage 4 Section B (Source Precedence), the following items in the BRD are explicitly marked **PROPOSED (NOT approved V7)** and are **excluded** from this V1.0 sprint backlog pending formal product/operations approval:
- **Proposed Requirements:** `FR-P-001` through `FR-P-008` (Section 5.I)
- **Proposed Stories:** `TA-US-044` through `TA-US-055` (Emergency Incident & Recovery Module)
- **Proposed Workflow & Screens:** `WF-P-12` and `INC-01` through `INC-08` (Section 8.2)
- **Related Open Decisions:** `OD-10` (24/7 staffing), `OD-11` (stranded-patient replacement funding), `OD-12` (incident escalation SLAs).

### A.4 Verification & Sync Status

- **Document Status:** `Draft` (`V1.0`)
- **Internal Audit (`backlog-reviewer`):** Pending
- **Human Verification (BA / Scrum Master):** Pending
- **OpenProject Sync Status:** Not Synced (blocked until `Verified Latest Version` + `preflight.passed == true`)

### A.5 Mapping Ledger Reference

- **Ledger Path:** `scrum-harness/memory/ledger.json` (currently empty/unmapped for `agent-demo` run `2026-12-03-vg-cares-agent-demo-01`).
- **Backlog Totals:** `7` Epics (`EP-01`–`EP-07`), `26` Features (`FT-01`–`FT-26`), `130` Child Execution Stories (`5` per Feature: `AI-01`, `DEV-01`, `DEV-02`, `REV-01`, `QA-01`).
