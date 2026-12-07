VG CARES GLOBAL

TRAVEL AGENT MANAGEMENT MODULE

BUSINESS REQUIREMENTS DOCUMENT — DEVELOPMENT KNOWLEDGE BASE

Document ID: VGCG-TA-BRD-2026-11-19 | Version: 1.0 | Prepared: 19 November 2026

Status: Consolidated development baseline; production-release gates remain open

Source precedence: latest confirmed email-link decision > V7 user stories > V7 screen catalogue > V7.1 knowledge base > proposed incident gap register

Baseline: 43 stories and 753 original story-specific criteria (TA-US-001/002 authentication criteria replaced in this BRD), 18 shared controls, 67 V7 screens. Incident-recovery extensions are PROPOSED.

## Executive implementation notice

This BRD does NOT introduce airline inventory or direct ticket issuance. Patients pay travel invoices exclusively within VG Cares via Razorpay. Travel Agents own supplier cancellations, refund eligibility, funding and agent-authorized initiation of refunds inside VG Cares. The Travel Agent login is EMAIL-LINK based: email verification first, followed by a separate secure login link; NO email or mobile OTP. Full or instalment payments are not both supported: MVP uses full payment only.

## Contents

1 Purpose and background

2 Scope and boundaries

3 Stakeholders, personas and permissions

4 Objectives and acceptance measures

5 Functional requirements (FR)

6 Business rules and validation (BR)

7 End-to-end workflows

8 Screen catalogue (SC)

9 Key data entities and integrity

10 Integrations and external dependencies

11 Non-functional requirements (NFR)

12 Reporting and operational metrics

13 Exceptions and negative scenarios

14 Assumptions, constraints and open decisions

15 Risks and mitigations

16 Glossary

Appendix A: story-level source acceptance criteria

Appendix B: email-link authentication amendment

# 1. Purpose and background

VG Cares Global connects patients with verified hospitals and external travel-service partners supporting medical journeys. The Travel Agent Module enables patient-selected, service-specific coordination for flights, visa assistance, accommodation, ground transportation and non-clinical medical travel support. The platform coordinates requests, consent, quotations, invoices, Razorpay payment, evidence, external fulfilment, service changes, travel incidents and Travel Agent-owned refunds. Actual flight ticketing, hotel reservations, transport dispatch, visa decisions and clinical services remain external.

This BRD is intended as the central functional and operational reference for Product Owner, Engineering, QA, UI/UX, Information Security, Finance and Operations. Requirement IDs are stable references for implementation tickets and test cases. The original V7 story IDs remain traceability anchors.

# 2. Project scope and boundaries

## 2.1 In scope

Email verification, subsequent emailed login-link access and recoverable three-step agent onboarding (no OTP).

Agency registration, dynamic service/country eligibility, required legal documents, admin approval of agency and individual services, amendments and suspension.

Patient-created travel cases, eligibility-filtered discovery, manual one-agent-per-service selection, permissions and consent.

Agent request inbox, patient–agent secure chat, attachments, dependency tracking, quotations and revisions.

Accepted-quotation-linked travel invoices, Razorpay checkout, receipt, payment verification, linked-account transfers and settlement statuses.

External flight, visa, accommodation, transport and non-clinical support coordination with evidentiary booking statuses.

Hospital event propagation, rescheduling, cancellation, Travel Agent-initiated in-platform full/partial Razorpay refunds, complaints, disputes and reconciliation.

Security, privacy, audit, localization, time-zone handling, access checks, error recovery, and operating metrics.

## 2.2 Out of scope for MVP

Built-in flight search inventory, Global Distribution System purchase, in-app airline ticket issuance or supplier dispatch execution.

Visa issuance, government decision automation and claims of clinical assistance by ordinary Travel Agents.

Travel Agent autopairing without patient selection; general cross-agent sharing of patient records.

Patient-to-agent cash, bank transfer, personal UPI or external payment/refund links.

Combined multi-agent checkout and patient instalment/advance-balance payments.

VG Cares underwriting or automatically funding routine Travel Agent refund obligations; routine Super Admin approval of all refunds.

A guaranteed 24/7 physical incident-response team or auto-dispatch of replacement drivers until staffing/integrations are approved.

## 2.3 Scope status distinctions

CONFIRMED: V7 functional baseline and subsequent email-link/no-OTP change. PROPOSED: generalized emergency incident/recovery module, 12 supplemental stories TA-US-044..055 and 8 associated screens. CONFIGURATION PENDING: link validity, time-based targets, jurisdiction documentation, international agent settlement and operational emergency coverage. No unspecified targets or legal compliance certifications are approved by this BRD.

# 3. Stakeholders, personas and permissions

| Role / stakeholder | Primary responsibilities | Explicit boundaries |
| --- | --- | --- |
| Patient | Creates case, chooses agents, consents, approves quotes, pays, reviews evidence, raises change/cancel/refund concerns | Cannot approve providers, access other cases or choose refund amount unilaterally |
| Travel Agent Applicant | Verifies email via link, accesses emailed login link, completes drafts/docs and tracks review | Cannot receive patient cases or process payments before approvals |
| Approved Travel Agent | Handles assigned service requests; quotes/invoices; external bookings; cancellations; initiates refunds | Can act only for assigned agency/service; cannot directly forge Razorpay outcomes |
| Agency Operator (assumed) | Authorized staff working under approved agent agency | Permission set must be configured; no default access to all agency cases |
| Super Admin | Reviews agency/service approval, KYC readiness, suspension, disputes and exception oversight | Does not approve every normal refund or allocate patient travel agents silently |
| Hospital Coordinator | Updates authorized admission/treatment changes and invitation-letter context | No default access to Travel Agent finances or unrestricted patient records |
| Platform/Finance Operations | Monitors payment provider reconciliations and unresolved financial events | Must not alter provider-confirmed transaction statuses manually |
| External supplier/authorities | Airline/hotel/visa/transport actual service delivery and official decisions | No direct VG Cares role or data access absent separate approved integration |

# 4. Business objectives and success measures

The following quantitative thresholds are PRODUCT TARGET ASSUMPTIONS for engineering design and UAT planning, not signed-off commercial SLAs. They must be validated at release planning.

| Objective ID | Business outcome | Proposed measurement / target |
| --- | --- | --- |
| OBJ-01 | Reduce applicant effort | At least 80% of applicants with prepared required documents complete active onboarding data entry in <= 7 minutes (pilot measured). |
| OBJ-02 | Correct service matching | 0 unapproved service/route combinations returned in eligibility API tests. |
| OBJ-03 | Financial integrity | 0 duplicate verified captures/refunds for the same idempotent transaction across QA retry/concurrency tests. |
| OBJ-04 | Evidence integrity | 100% of confirmed ticket, visa-outcome, stay and pickup terminal statuses supported by accepted evidence or explicitly labeled agent-reported source. |
| OBJ-05 | Traceability | 100% of critical mutations produce actor, UTC event, state transition and correlation reference. |
| OBJ-06 | Operational recoverability | 100% of urgent incident reports receive durable record and accountable routing; resolution SLA depends on staffed operations approval. |
| OBJ-07 | Accessible workflow | Critical flows meet WCAG 2.2 AA in acceptance audit (target; final policy approval required). |

# 5. Functional requirements (FR)

All FR-001..FR-102 are mandatory (“must”) requirements of the consolidated product baseline or explicit authentication amendment; FR-P-001..FR-P-008 are proposed (“should”) and must not be treated as approved sprint scope. Each statement intentionally contains a single externally observable obligation.

## A. Email verification, authentication and progressive onboarding

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-001 | The public Travel Agent entry page must accept a syntactically valid email address and a registration acknowledgement. | TA-US-001; S01–S02 |
| FR-002 | The server must deliver a single-use, expiry-controlled verification URL to the submitted email address. | TA-US-001/002; S03 |
| FR-003 | The server must mark an email verified only after a valid verification URL is redeemed. | TA-US-002; S03 |
| FR-004 | After email verification succeeds, the system must send a separate secure login URL to that verified address. | Confirmed 19 Nov amendment; S03 |
| FR-005 | The login URL must create an authenticated applicant session only when its token is valid, unexpired, unused and bound to that applicant. | TA-US-002 amended; S03 |
| FR-006 | The module must not show or require email OTP, mobile OTP or OTP resend controls in the onboarding flow. | Confirmed 19 Nov amendment |
| FR-007 | A mobile number must be collected as a contact field without representing it as verified by an absent mobile verification method. | TA-US-001 amended |
| FR-008 | The system must prevent unverified email addresses from accessing protected onboarding data. | TA-US-002 amended |
| FR-009 | The system must offer rate-limited reissue of verification and login URLs without exposing whether an unrelated account exists. | TA-US-002 amended |
| FR-010 | The system must reject expired, superseded or previously redeemed login and verification tokens. | TA-US-002 amended |
| FR-011 | A valid applicant session must reopen the last authorized onboarding draft step. | TA-US-001/002; S02–S07 |
| FR-012 | The account flow must distinguish Individual Agent from Agency and show agency-name fields only for Agency. | TA-US-001; S02 |
| FR-013 | The applicant must be able to save onboarding drafts and resume on another device after secure login. | TA-US-001/004 |
| FR-014 | The onboarding UI must present three primary stages: Account/Business Details, Services, Evidence & Submit. | TA-US-001/003/004 |
| FR-015 | The service selector must require at least one selected approved-catalogue service before submission. | TA-US-003; S04 |
| FR-016 | The onboarding form must display only selected service-specific core fields and jurisdiction-triggered evidence. | TA-US-003; S05 |
| FR-017 | The system must store directional flight and visa country pairs independently and reject duplicate or invalid pairs. | TA-US-003; S05 |
| FR-018 | An applicant must be able to upload only configured valid business/identity/permit documents, subject to scan and access checks. | TA-US-004; S06 |
| FR-019 | Submitting an application must produce an immutable submission version and a Pending Review state. | TA-US-004; S06–S07 |
| FR-020 | The applicant must be able to respond to Super Admin correction requests without losing previous evidence history. | TA-US-004/005; S07/S10 |

## B. Agency verification, approval and activation

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-021 | Super Admin must view a searchable application queue with status and submitted version. | TA-US-005; S08 |
| FR-022 | Super Admin must record review decisions separately for agency identity and each requested service. | TA-US-005; S09 |
| FR-023 | Super Admin must attach a reason and reviewer identity to approval, rejection and clarification decisions. | TA-US-005; S09–S10 |
| FR-024 | A rejected or unapproved service must not be publicly discoverable. | TA-US-003/005; S17 |
| FR-025 | The module must preserve the prior approved service-coverage version during review of new coverage. | TA-US-006; S12 |
| FR-026 | The system must block new operations for suspended agents while preserving authorized outstanding refund remediation. | TA-US-006/028; S11 |
| FR-027 | Super Admin must associate each eligible agency with one verified Razorpay linked account mapping and maintain its history. | TA-US-007; S13 |
| FR-028 | The platform must separately track agency approval, service approval, payment/KYC readiness and operational activation. | TA-US-007/008; S14 |
| FR-029 | The platform must prevent activation of a paid service until required business, service, linked-account and policy readiness checks pass. | TA-US-008; S14 |

## C. Patient selection and case management

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-030 | A Patient must be able to create a Travel Assistance Case with one or more independently tracked service requests. | TA-US-009; S15–S16 |
| FR-031 | The travel request must capture only service-relevant itinerary, traveller, attendant and accessibility data. | TA-US-009; S16 |
| FR-032 | The matching API must filter agents by approved service, exact supported geography, current operational eligibility and required capability. | TA-US-010; S17 |
| FR-033 | The patient must select one active agent per requested service before sending that service request. | TA-US-011; S19 |
| FR-034 | The patient must explicitly authorize scoped information disclosure to each selected Travel Agent before request submission. | TA-US-011/034; S19 |
| FR-035 | The system must support an empty-agent result with safe next actions without fabricating available agencies. | TA-US-010; S17 |
| FR-036 | The patient must be able to withdraw or replace a selected Travel Agent under service-specific state restrictions. | TA-US-012; S20 |
| FR-037 | Replacement must revoke the previous agent’s new access while preserving lawful history and unresolved obligations. | TA-US-012/033; S20 |

## D. Travel Agent requests, communication and evidence

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-038 | The Travel Agent must receive only requests assigned to their approved agency/service. | TA-US-013; S21 |
| FR-039 | The Travel Agent must be able to accept, decline or request information against an assigned request. | TA-US-013/014; S22–S23 |
| FR-040 | Each request must track dependency milestones without automatically changing unrelated service status. | TA-US-014; S24 |
| FR-041 | Patient and assigned Travel Agent must be able to exchange case/service-scoped messages with UTC timestamps. | TA-US-015; S25 |
| FR-042 | Files shared in chat/document center must undergo allowed-type, size, security-scan and authorization checks. | TA-US-016/035; S26 |
| FR-043 | A removed or replaced agent must lose access to new documents and private messages not independently authorized. | TA-US-012/033; S25–S26 |
| FR-044 | Every externally confirmed status must preserve evidence source, captured UTC time and booking/service version. | TA-US-040; S67 |

## E. Quotations, invoices and Razorpay payments

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-045 | The Travel Agent must be able to create an itemized quotation for an accepted assigned service request. | TA-US-017; S27 |
| FR-046 | Quotation line items must distinguish supplier charges, agency charges, taxes, currency, validity and conditions. | TA-US-017; S27 |
| FR-047 | The system must preserve each quotation revision and prevent a superseded version from being paid. | TA-US-017/018; S29 |
| FR-048 | The Patient must be able to accept, reject or request a revision to the current valid quotation. | TA-US-018; S28–S29 |
| FR-049 | Only an accepted quotation must permit issuance of a corresponding travel-service invoice. | TA-US-041; S30 |
| FR-050 | An issued invoice must link to exactly one accepted service/agent obligation and retain a read-only amount snapshot. | TA-US-041; S30–S31 |
| FR-051 | The Patient must pay an eligible travel invoice through the VG Cares Razorpay checkout only. | TA-US-019; S32 |
| FR-052 | A Patient must not be offered personal UPI, cash, off-platform bank transfer or external payment links for travel invoices. | TA-US-019 |
| FR-053 | The platform must mark an invoice Paid only upon verified provider capture tied to that invoice. | TA-US-019; S33 |
| FR-054 | Payment initiation and capture handling must be idempotent under concurrent clicks, retries and webhook replay. | TA-US-019/037; S32–S34 |
| FR-055 | The system must offer safe retry/reconciliation when payment outcome is failed, abandoned or unknown. | TA-US-019; S34 |
| FR-056 | The system must maintain independent payment, Route transfer, settlement, invoice and booking states. | TA-US-042; S35 |
| FR-057 | A failed transfer or delayed settlement must create an actionable financial exception without reversing a successful capture automatically. | TA-US-042/043; S35/S55 |
| FR-058 | An accepted additional price difference must use a separate linked incremental invoice rather than editing a paid invoice. | TA-US-026/041; S30 |
| FR-059 | The MVP must not provide instalment payment schedules or combined payment to multiple agencies. | TA-US-041; release scope |

## F. Externally executed travel fulfilment

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-060 | Flight booking must remain Pending until the agent records the external supplier reference and required issued-ticket evidence. | TA-US-020; S36–S37 |
| FR-061 | Flight booking records must capture confirmed itinerary, passenger identity correspondence, PNR and current ticket version. | TA-US-020; S37 |
| FR-062 | Visa submission must require the corresponding official application reference/receipt before being marked Submitted. | TA-US-021; S38–S39 |
| FR-063 | Visa Approved or Denied must require official authority proof/reference for the specific traveller and attempt. | TA-US-021; S39 |
| FR-064 | Patient and attendant visa-readiness must be evaluated independently. | TA-US-021; S39 |
| FR-065 | Accommodation Confirmed must require matching property, guest, dates and external booking confirmation evidence. | TA-US-022; S40 |
| FR-066 | Accommodation extension or price change must retain prior evidence and seek patient approval of additional charges. | TA-US-022/026; S40/S45 |
| FR-067 | Transport Confirmed must require provider, route, local pickup time and accepted confirmation reference. | TA-US-023; S41 |
| FR-068 | Driver Assigned must require current structured driver and vehicle details from the authorized provider. | TA-US-023; S41 |
| FR-069 | Ground transfer must support independent legs, delayed arrival handling and a structured incident/change record for no-shows. | TA-US-023; S41 |
| FR-070 | Transport Completed must require patient acknowledgement or independently verifiable completion evidence; otherwise it must remain Agent Reported. | TA-US-023/040 |
| FR-071 | Non-clinical medical travel coordination must not enable unapproved clinical claims or unrestricted medical data sharing. | TA-US-024; S42 |
| FR-072 | A material Hospital Coordinator schedule change must create a review task for affected travel services without automatic cancellation. | TA-US-025; S43 |

## G. Changes, cancellations and agent-owned refunds

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-073 | Patients must be able to request change of dates against a specific current service booking version. | TA-US-026; S44 |
| FR-074 | Additional reschedule charges must be itemized and explicitly approved before the agent changes a supplier booking. | TA-US-026; S45 |
| FR-075 | An external reschedule must remain Pending until supplier reissue evidence is attached to the accepted revision. | TA-US-026; S45 |
| FR-076 | Patients must be able to initiate cancellation independently for one service within a parent case. | TA-US-027; S46 |
| FR-077 | A cancellation preview must display applicable supplier charges, agent charges, estimated refundable amount and dependencies before patient confirmation. | TA-US-027; S47 |
| FR-078 | The Travel Agent must attach supplier cancellation acknowledgment/evidence before the service is marked externally Cancelled. | TA-US-027; S48 |
| FR-079 | Only an authorized assigned Travel Agent must be allowed to initiate a routine eligible refund through VG Cares. | TA-US-028; S49–S50 |
| FR-080 | The refund form must display captured amount, previous refunds, reserved refunds, permitted deductions and proposed amount. | TA-US-028; S49 |
| FR-081 | The backend must reject a refund amount outside the remaining verified refundable balance. | TA-US-028; S49 |
| FR-082 | The Travel Agent must acknowledge its funding responsibility and authorize a refund before provider submission. | TA-US-028; S50 |
| FR-083 | Refund processing must occur through authorized VG Cares backend operations against the original Razorpay capture. | TA-US-028; S50 |
| FR-084 | The system must separate linked-account transfer reversal from the patient-facing Razorpay refund. | TA-US-028/042; S51 |
| FR-085 | Insufficient agent funding must create an Awaiting Agent Funding exception without automatically charging VG Cares. | TA-US-028; S51 |
| FR-086 | The refund must become Completed only after verified and reconciled Razorpay outcome. | TA-US-028; S52 |
| FR-087 | Duplicate or out-of-order refund callbacks must not duplicate ledger events, notifications or customer payouts. | TA-US-028/037 |
| FR-088 | Super Admin must monitor disputed or blocked refunds without routine commercial approval authority. | TA-US-028/029; S54 |
| FR-089 | A Patient must be able to raise a documented service, cancellation or refund complaint. | TA-US-029; S53 |
| FR-090 | A case must not be marked closed while a blocking refund, finance exception or dispute remains unresolved. | TA-US-030/043; S56 |

## H. Privacy, quality, operations and reporting

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-091 | The system must produce event-driven notifications only for authorized recipients and avoid duplicate delivery. | TA-US-031; S57 |
| FR-092 | Super Admin and authorized Operations must view role-scoped metrics from actual persisted cases and financial events. | TA-US-032; S58 |
| FR-093 | All critical updates must produce an append-only audit record identifying actor, state, time and correlation. | TA-US-032; S59 |
| FR-094 | Backend endpoints, database queries, realtime channels and file access must enforce tenant and service-scoped permissions. | TA-US-033; S60 |
| FR-095 | The Patient must be able to view consent records and request supported privacy-rights actions. | TA-US-034; S61 |
| FR-096 | Sensitive documents must be stored privately and accessed through short-lived authorization-checked retrieval. | TA-US-035; S62 |
| FR-097 | The application must preserve UTC timestamps and appropriate IANA time zones in all travel records and user presentation. | TA-US-036; S63 |
| FR-098 | The backend must expose versioned request/response contracts and documented state-machine validation. | TA-US-037; S64 |
| FR-099 | Failed background jobs must support visibility, safe retries and deduplicated event processing. | TA-US-038; S65 |
| FR-100 | The release test suite must cover complete role journeys and required negative/evidence scenarios. | TA-US-039; S66 |
| FR-101 | Critical supplier/authority milestones must show whether evidence is agent-reported, attached, reviewed or source-verified. | TA-US-040; S67 |
| FR-102 | The system must preserve previous substantiated statuses when verification evidence is invalid, expired or rejected. | TA-US-040; S67 |

## I. Proposed extension: incident recovery (NOT approved V7)

| Requirement ID | Requirement (one testable obligation) | Trace / dependency |
| --- | --- | --- |
| FR-P-001 | The Patient should be able to report an urgent no-show or unsafe service incident against an exact booking leg. | Proposed TA-US-044; INC-01 |
| FR-P-002 | The platform should create a single accountable incident with severity, owner, timestamps and notification history. | Proposed TA-US-045; INC-02/03 |
| FR-P-003 | The assigned Travel Agent should record supplier contact attempts and a recovery plan for an urgent incident. | Proposed TA-US-045/046; INC-04 |
| FR-P-004 | A replacement service with increased cost should require explicit Patient approval and in-platform invoice where applicable. | Proposed TA-US-046/049; INC-05 |
| FR-P-005 | Overdue and unacknowledged urgent incidents should escalate to a verified staffed backup contact. | Proposed TA-US-047; INC-07 |
| FR-P-006 | An incident should require independent patient or supplier verification before a final resolved status. | Proposed TA-US-052; INC-06 |
| FR-P-007 | Blocking unresolved incidents should prevent premature parent case closure. | Proposed TA-US-054; INC-08 |
| FR-P-008 | The system should provide verified location-appropriate emergency-service contact guidance when safety is at risk. | Proposed TA-US-048; INC-01 |

# 6. Business rules and validation logic

| Business rule ID | Normative rule |
| --- | --- |
| BR-001 | Email-link verification precedes secure login-link access; no OTP is displayed or required. |
| BR-002 | An applicant may save a draft before submission but cannot access patients until agency and service activation. |
| BR-003 | Exactly one selected agent per active service request; multiple services may use different agents. |
| BR-004 | Selected agent sees minimum service-scoped consented information; no general clinical record access. |
| BR-005 | Service eligibility is approval- and geography-specific, not inferred from agency headquarters. |
| BR-006 | A quotation acceptance is not an external supplier booking confirmation. |
| BR-007 | An issued invoice is immutable; changes are versioned, voided/replaced or separately adjusted. |
| BR-008 | Travel-service invoices are payable only within VG Cares using Razorpay. |
| BR-009 | MVP uses full payment per service obligation, not partial/instalment collection or multi-agent consolidated checkout. |
| BR-010 | Captured payment, transfer, settlement and booking completion are independent milestones. |
| BR-011 | Travel Agent owns actual bookings, supplier cancellations and refund eligibility/funding. |
| BR-012 | Only assigned and authorized Travel Agent can initiate routine refunds within VG Cares. |
| BR-013 | Razorpay authenticated response is the authoritative source for completed payment/refund status. |
| BR-014 | Supplier transfer reversal is distinct from customer refund; one does not prove the other. |
| BR-015 | No refund may exceed captured amount minus prior completed and reserved refunds. |
| BR-016 | No unrelated service is automatically cancelled or rescheduled because one dependent service changes. |
| BR-017 | Hotel/flight/transport/visa terminal statuses require current accepted evidence appropriate to the event. |
| BR-018 | Agents cannot claim clinical entitlement without separately approved provider authorization. |
| BR-019 | An outstanding refund or blocking complaint prevents final case closure. |
| BR-020 | Staff access is checked at request, service, agency and object level; private documents are never exposed by guessed IDs. |
| BR-021 | All monetary calculations use integer minor units, currency-coded; display values are locale-formatted. |
| BR-022 | Booking time fields retain local wall time, IANA time zone and UTC instant; hotel check-in/out are local calendar dates. |
| BR-023 | User-visible notifications must not include identity document details, secret tokens or unrestricted medical data. |
| BR-024 | Critical retries must preserve idempotency and immutable audit history. |
| BR-025 | Agent may not independently mark a provider payment/refund Completed from an uploaded screenshot. |
| BR-026 | Suspension blocks new operational work but does not erase documented refund obligations or past records. |
| BR-027 | Newly approved incident requirements must specify realistic staffed response capacity before an SLA is displayed. |

## 6.1 Validation examples

Email normalized for uniqueness; malformed or disposable-domain policy follows approved auth service configuration, not arbitrary UI validation.

URL token checks must be server-side and bound to verified email, purpose, expiry, nonce and single-use state.

Dates must be valid for service, not earlier than allowed horizon, and display local timezone.

Route pairs must use ISO country codes, directed origin/destination and deduplication.

Documents must satisfy allowed MIME/content sniffing, configured file size, malware-scan clearance, identity, country and expiry rules.

Quote line amounts must total correctly and cannot be changed by patient directly.

Patient payment UI must reject stale/superseded/voided/paid invoices.

Refund amount must be >0 and <= remaining verified captured amount; rejected duplicate concurrency.

Agent cannot change another agency’s service by changing API identifiers.

# 7. End-to-end workflows

## WF-01 • Email verification and onboarding

Public Join → enter email → receive email verification URL → redeem URL → separate login URL sent to verified email → redeem login URL → register individual/agency details → choose service cards → upload conditional evidence → accept agreement → submit → status and correction handling. No OTP.

## WF-02 • Admin approval and activation

Admin opens queue → verifies legal identity/docs → approves/rejects requested services independently → links verified Razorpay account → checks operational readiness → activates eligible services → agent appears only for approved geography.

## WF-03 • Patient request and agent selection

Patient starts Travel Assistance Case → selects flight/visa/stay/transport/support → enters minimal trip information → eligible agents shown → chooses agent per service → reviews consent → sends requests → agent accepts, declines or requests clarification.

## WF-04 • Quote, invoice and pay

Agent receives accepted request → prepares itemized quotation → patient accepts or requests revision → agent issues invoice → patient pays using VG Cares Razorpay → verified payment capture updates Paid → transfer/settlement tracked separately.

## WF-05 • Flight confirmation

Agent checks visa/admission dependencies and fare/terms → books externally after permitted paid/approved milestone → enters supplier reference and passenger details → uploads issued ticket → patient sees confirmed itinerary or pending reason.

## WF-06 • Visa and accommodation

Agent manages visa checklist/application reference/official decision evidence; separately coordinates hotel availability, accepted costs, supplier voucher and stay dates; patient views differentiated pending/confirmed milestones.

## WF-07 • Pickup and non-clinical support

Agent coordinates confirmed airport terminal/arrival, provider and assigned driver; patient receives meeting point/contact; agent records changes and completion evidence; no-show creates incident/change path, not false completion.

## WF-08 • Hospital schedule disruption

Hospital Coordinator updates linked treatment/admission date → relevant travel service dependency tasks raised → agents investigate rebook/cancel choices → patient approves any changed amount → external changes recorded only after evidence.

## WF-09 • Cancellation and agent-owned refund

Patient selects affected service → reviews accepted policy and charges → agent contacts supplier and uploads cancellation evidence → agent calculates remaining eligible refund → confirms authorisation → backend validates linked capture, funds and Route reversal rules → Razorpay provider refund → verified outcome shown to patient.

## WF-10 • Payment/refund recovery

Payment or refund provider timeout → record Processing/Unknown → reconcile provider before retry → prevent duplicate submission → if agent funding insufficient show Awaiting Agent Funding and monitored obligation → patient sees accurate pending status.

## WF-11 • Privacy and closure

Patient views scope and files → accesses consent controls/requests rights → assigned agents receive only authorized minimum → when all service records and blocking refunds/disputes resolved, patient closes case and may rate agent.

## WF-P-12 • Proposed urgent airport no-show

Patient flags Driver Not Arrived → urgent incident record → notify agent and staffed backup subject to SLA → agent coordinates supplier or replacement → patient accepts any cost variation → verified pickup resolution or dispute → eligible agent-initiated refund if needed.

# 8. Screen catalogue and key behavior

The V7 atlas contains 67 screen IDs. S03 is renamed and behaviorally redesigned for email verification and separate emailed login links; S02 must defer detailed applicant fields until authenticated; OTP screens must not exist. Proposed incident recovery screens are separate candidates, not approved baseline.

| Screen | Screen purpose / primary UI | Persona(s) | Mapped stories |
| --- | --- | --- | --- |
| S01 | Join as Travel Partner | Agent / Applicant | TA-US-001 |
| S02 | Account details (after login-link authentication) | Agent / Applicant | TA-US-001 |
| S03 | Verify email → emailed login link → secure access | Agent / Applicant | TA-US-002 |
| S04 | Select travel services | Agent / Applicant | TA-US-003 |
| S05 | Dynamic service eligibility cards | Agent / Applicant | TA-US-003 |
| S06 | Business evidence and submit | Agent / Applicant | TA-US-004 |
| S07 | Application progress and correction request | Agent / Applicant | TA-US-004, TA-US-005 |
| S08 | Super Admin application queue | Admin | TA-US-005 |
| S09 | Agency and service review detail | Admin | TA-US-005 |
| S10 | Request corrections / resubmission | Admin | TA-US-005 |
| S11 | Suspension and reactivation | Admin | TA-US-006 |
| S12 | Approved coverage change | Admin | TA-US-003, TA-US-006 |
| S13 | Razorpay linked-account onboarding | Admin | TA-US-007 |
| S14 | Activation and operating readiness checklist | Admin | TA-US-004, TA-US-008 |
| S15 | Patient travel assistance home | Patient | TA-US-009 |
| S16 | Travel request wizard | Patient | TA-US-009 |
| S17 | Eligible agent search and filtering | Patient | TA-US-010 |

| Screen | Screen purpose / primary UI | Persona(s) | Mapped stories |
| --- | --- | --- | --- |
| S18 | Travel agent profile / eligibility | Patient | TA-US-010, TA-US-011 |
| S19 | Assign agent per requested service | Patient | TA-US-011 |
| S20 | Withdraw / replace assigned agent | Patient | TA-US-012 |
| S21 | Travel Agent request inbox | Agent | TA-US-013 |
| S22 | Travel service request detail | Agent | TA-US-013 |
| S23 | Missing information request | Agent | TA-US-014 |
| S24 | Dependencies and case milestones | Agent | TA-US-014, TA-US-025 |
| S25 | Secure patient–agent chat | Agent | TA-US-015 |
| S26 | Service document center | Agent | TA-US-016 |
| S27 | Create itemized travel quotation | Agent | TA-US-017 |
| S28 | Patient quotation review | Patient | TA-US-018 |
| S29 | Quote revision negotiation | Patient | TA-US-017, TA-US-018 |
| S30 | Issue travel invoice | Agent / Patient | TA-US-041 |
| S31 | Patient travel invoice | Agent / Patient | TA-US-019, TA-US-041 |
| S32 | Razorpay checkout handoff | Agent / Patient | TA-US-019 |
| S33 | Payment receipt and verification | Agent / Patient | TA-US-019 |
| S34 | Payment failure and retry | Agent / Patient | TA-US-019 |

| Screen | Screen purpose / primary UI | Persona(s) | Mapped stories |
| --- | --- | --- | --- |
| S35 | Transfer and settlement console | Agent / Patient | TA-US-007, TA-US-042 |
| S36 | Flight pre-booking safety checklist | Agent | TA-US-020, TA-US-025 |
| S37 | Flight issued ticket and evidence | Agent | TA-US-020 |
| S38 | Visa assistance document checklist | Agent | TA-US-021 |
| S39 | Visa application status and official outcome | Agent | TA-US-021 |
| S40 | Accommodation booking and voucher | Agent | TA-US-022 |
| S41 | Ground transport assignment | Agent | TA-US-023 |
| S42 | Medical travel assistance coordination | Agent | TA-US-024 |
| S43 | Hospital treatment schedule change alert | Hospital / Agent / Patient | TA-US-025 |
| S44 | Patient reschedule request | Hospital / Agent / Patient | TA-US-026 |
| S45 | Reschedule quote and consent | Hospital / Agent / Patient | TA-US-026 |
| S46 | Cancellation request | Patient / Agent | TA-US-027 |
| S47 | Cancellation impact and patient acknowledgment | Patient / Agent | TA-US-027, TA-US-028 |
| S48 | External cancellation proof | Patient / Agent | TA-US-027, TA-US-028 |
| S49 | Agent-owned refund calculation | Patient / Agent | TA-US-028 |
| S50 | Refund authorization confirmation | Patient / Agent | TA-US-028 |
| S51 | Refund funding and transfer reversal exception | Patient / Agent | TA-US-028, TA-US-043 |

| Screen | Screen purpose / primary UI | Persona(s) | Mapped stories |
| --- | --- | --- | --- |
| S52 | Patient refund tracking | Patient / Agent | TA-US-028 |
| S53 | Patient complaints and evidence sharing | Patient / Agent | TA-US-029 |
| S54 | Dispute and escalation workbench | Admin | TA-US-029, TA-US-043 |
| S55 | Financial reconciliation and exceptions | Admin | TA-US-042, TA-US-043 |
| S56 | Travel case completion and feedback | Shared / Operations | TA-US-030 |
| S57 | Notification centre and preferences | Shared / Operations | TA-US-031 |
| S58 | Operations dashboard and reporting | Shared / Operations | TA-US-032 |
| S59 | Immutable audit log viewer | Shared / Operations | TA-US-032, TA-US-040 |
| S60 | Role and service access control / denial | Shared / Operations | TA-US-033 |
| S61 | Privacy, consent and rights centre | Shared / Operations | TA-US-034 |
| S62 | Secure document access and blocked state | Shared / Operations | TA-US-016, TA-US-035 |
| S63 | Localization and global time review | Shared / Operations | TA-US-036 |
| S64 | API contracts and data model reference | Shared / Operations | TA-US-037 |
| S65 | Job reliability and recovery console | Shared / Operations | TA-US-038 |
| S66 | End-to-end QA journey matrix | Shared / Operations | TA-US-028, TA-US-039 |
| S67 | Evidence verification and status transition | Shared / Operations | TA-US-040 |

## 8.1 Common screen states and navigation

Every form must expose Ready, In Progress, Field Error, Server Error, Saving, Saved, and Unauthorized states where applicable.

Every list must expose Empty, Loading, Filtered Zero Results and Provider-Unavailable states where applicable.

Critical supplier bookings must show Pending/Agent Reported/Source Verified rather than prematurely Confirmed.

Payment and refund actions must show explicit pending reconciliation on unknown provider responses.

Every major action must offer a return destination and preserve valid draft state across refresh.

Audit and developer/QA consoles remain restricted to authorized internal roles.

## 8.2 Proposed incident screens (not approved)

| Screen | Purpose |
| --- | --- |
| INC-01 | Report urgent issue |
| INC-02 | Patient incident timeline |
| INC-03 | Agent urgent incident inbox |
| INC-04 | Agent investigation and recovery |
| INC-05 | Replacement service and patient approval |
| INC-06 | Patient resolution verification or dispute |
| INC-07 | Operations escalation and safety contacts |
| INC-08 | Incident monitoring and supplier-quality reporting |

# 9. Data requirements and key entities

| Entity | Illustrative key attributes | Data obligation / relationship |
| --- | --- | --- |
| User | user_id, role, email_normalized, locale, status | Global identity; verified email separate |
| EmailToken | token_hash, purpose, user_id, expires_at, consumed_at, revoked_at | Single-use verification/login purpose |
| Session | session_id, user_id, issued_at, expires_at, revoked_at | Authorized login-link redemption |
| Agency | agency_id, entity_type, legal_name, country, verification_state | Applicant owner and account identity |
| AgencyApplication | application_id, agency_id, version, submitted_at, status | Immutable submitted snapshots |
| ServiceCapability | agency_id, service_type, version, approval_status | Individual approvals |
| ServiceCoverage | service_type, direction_pairs, cities, status | Service-specific geography |
| AgencyEvidence | file_id, document_type, country, expiry, scan_status | Encrypted and scoped private documents |
| AgentMembership | user_id, agency_id, role, active | No cross-agency access |
| RazorpayLinkedAccount | agency_id, provider_account_id, provider_status, last_checked_at | Provider account mapping |
| TravelCase | case_id, patient_id, hospital_link, summary_status | Parent trip case |
| ServiceRequest | request_id, case_id, service_type, assigned_agency_id, status | One current agency per service |
| ConsentRecord | consent_id, patient_id, request_id, purpose, version | Auditable disclosure grants |
| ChatMessage | message_id, request_id, sender_id, content, timestamps | Scoped communication |
| EvidenceFile | file_id, owner_scope, upload_status, object_ref | Signed private document access |
| Quotation | quote_id, request_id, version, total_minor, currency, status | Versioned accepted commercial terms |
| QuotationLine | quote_id, description, type, amount_minor, tax_minor | Itemized supplier/agent charges |
| TravelInvoice | invoice_id, accepted_quote_id, issued_at, total_minor, state | One invoice per service obligation |
| Payment | provider_payment_id, invoice_id, capture_status, amount_minor | Verified capture reference |
| ProviderTransfer | transfer_id, payment_id, linked_account_id, state | Distinct transfer lifecycle |
| Settlement | settlement_id, transfer_id, state, timestamps | Distinct bank settlement lifecycle |
| BookingRecord | booking_id, request_id, service_type, provider_ref, version, state | External supplier booking |
| VisaAttempt | attempt_id, traveller_id, destination, authority_ref, evidence | Traveller-level official outcome |
| GroundTransportLeg | leg_id, airport, terminal, pickup_utc, iana_tz, driver_id, state | One leg per transfer |
| ChangeRequest | change_id, booking_version, new_date, patient_decision, state | Reschedule approvals |
| Cancellation | cancellation_id, booking_id, accepted_terms, supplier_proof, state | External cancellation evidence |
| Refund | refund_id, original_payment_id, agent_id, amount_minor, status | Agent-authorized provider refund |
| TransferReversal | reversal_id, transfer_id, provider_status | Separate from patient refund |
| FinanceException | exception_id, type, accountable_owner, state, next_action | Reconciliation and funding failures |
| Complaint | complaint_id, case_id, category, owner, resolution | Authorized dispute support |
| HospitalEvent | event_id, hospital_case_id, old_date, new_date, scope | Travel-dependency notice |
| Notification | event_id, receiver, channel, queued_at, delivered_at | De-duplicated event messages |
| AuditEvent | event_id, actor, object, old_state, new_state, UTC, correlation | Append-only event record |
| Incident [PROPOSED] | incident_id, booking_leg, severity, owner, status, recovery, deadline | Extension; approval pending |

## 9.1 Data lifecycle and consistency

Every critical domain entity must have immutable identifiers, UTC create/update event tracking, tenancy scope and auditable status changes.

Store money as integer minor currency units; retain ISO currency and original effective tax/quote snapshot.

Store exact provider identifiers and correlation IDs securely; do not use raw third-party URLs as proof of trusted outcomes.

Preserve every quote, payment, booking, cancellation and refund attempt; do not overwrite old accepted evidence on revision.

Apply data retention and erasure policy according to applicable country, contract and pending dispute/financial retention requirements.

# 10. Integrations and external dependencies

| System / owner | Input / output | Required control | Readiness |
| --- | --- | --- | --- |
| Identity/email sender | Verification and login-link emails; token redemption | Secure purpose-scoped expiry, rate limit, audit; no OTP | Link lifetime and subsequent-login policy pending |
| Razorpay Checkout | Invoice order, capture/webhook, receipt | Backend signature verification, correlation and idempotency | Existing hospital payment component reused after validation |
| Razorpay Route | Agent linked account, transfer, settlement/reversal | Provider-supported account mappings, funding rules and status | International eligibility and funding arrangements pending |
| VG Cares Hospital | Hospital schedule changes / invitation context | Service-limited permissions and authorized case linkage | Existing integration contract verification |
| Supabase (existing backend) | Auth/data/storage/realtime as applicable | Apply tenant/service RLS, encryption, versioned migrations | Align actual existing architecture before build |
| Firebase notifications (if used) | Push delivery/outbox | Masked content, delivery vs acknowledgement separation | Transport and retry configuration pending |
| Airlines / hotel / visa / drivers | Manual external booking/evidence | No fake automated supplier confirmation | Supplier API integration out of MVP |
| Geo/country catalogue | ISO countries, cities, airports, timezone | Normalized identifiers and versioned mappings | Provider and licensing selection pending |
| Security file scan and storage | Uploads, download, document expiry | MIME sniff, malware scan, short-lived signed access | Security stack to be confirmed |

## 10.1 Production dependency controls

The platform must verify whether the existing hospital Razorpay arrangement legally and technically supports travel service providers as linked accounts. Any cross-border recipient, INR-only Route limitation, permitted refund funding route, chargeback liability, tax invoicing and recipient of record must be signed off by Finance/Legal and Razorpay before production payment activation. This BRD does not deem those items already approved.

# 11. Non-functional requirements (NFR)

| NFR ID | Measurable requirement | Domain |
| --- | --- | --- |
| NFR-001 | Production transport must use TLS 1.2+ (TLS 1.3 preferred); plaintext HTTP must redirect or be rejected. | Security |
| NFR-002 | Sensitive storage, backups and uploaded documents must be encrypted at rest using platform-approved managed keys. | Security |
| NFR-003 | All authentication tokens must be random, purpose-scoped, stored as one-way hashes and single-use. | Authentication |
| NFR-004 | Verification and login URL issuance must be rate-limited per email and originating risk signal. | Authentication |
| NFR-005 | Auth links and financial secrets must not be written into application logs, analytics URLs or browser history beyond what can be avoided with secure redirect design. | Security |
| NFR-006 | Every API mutation must validate actor role, agency, service, request scope and resource ownership on the server. | RBAC |
| NFR-007 | Every document download must evaluate authorization at request time and issue a short-lived URL if allowed. | Document security |
| NFR-008 | Malware-scanned uploads must be quarantined until a passing security result. | Security |
| NFR-009 | Sensitive notifications must mask identity numbers, card/bank data and clinical details. | Privacy |
| NFR-010 | 100% of critical state transitions must create append-only audit events with UTC time and correlation ID. | Audit |
| NFR-011 | Critical billing/refund mutations must guarantee at-most-one provider command per idempotency key. | Reliability |
| NFR-012 | Duplicated/out-of-order provider events must not create duplicate financial ledger records. | Reliability |
| NFR-013 | The system must preserve the last verified state when a supplier evidence check or provider call fails. | Reliability |
| NFR-014 | Provider message handlers must retry safely with a configured backoff and dead-letter investigation process. | Reliability |
| NFR-015 | All patient-visible global timestamps must convert UTC instants using the relevant IANA time zone. | Globalization |
| NFR-016 | All local date-only accommodation fields must retain original local dates without UTC drift. | Globalization |
| NFR-017 | All UI strings, validation messages and notifications must use locale resources with English fallback. | Localization |
| NFR-018 | All core workflows must meet WCAG 2.2 AA keyboard, contrast, focus and form-label requirements in release audit (proposed target). | Accessibility |
| NFR-019 | At least 95% of read API requests should complete <= 2 seconds under the approved reference workload (proposed SLO). | Performance – proposed |
| NFR-020 | At least 95% of mutation API responses should complete <= 3 seconds excluding external provider processing (proposed SLO). | Performance – proposed |
| NFR-021 | Every list endpoint must paginate and enforce configured maximum page size. | Scalability |
| NFR-022 | The production service should target 99.9% monthly availability excluding approved maintenance (proposed SLA). | Availability – proposed |
| NFR-023 | Incident and payment-status events must survive process restart through durable outbox/event processing. | Availability |
| NFR-024 | The system must provide encrypted restore-tested backup procedures with approved RPO/RTO values. | Disaster recovery – targets open |
| NFR-025 | Web/API must reject SQL injection, XSS, CSRF where applicable, SSRF and path traversal in controlled tests. | Security |
| NFR-026 | The implementation must provide versioned API schemas and backwards-compatible migration tests against current hospital/payment data. | Maintainability |
| NFR-027 | Production releases must record passing functional, authorization, finance, evidence and accessibility regression test results. | Quality |
| NFR-028 | The application must maintain readable usable layouts on 360px mobile and >= 1280px desktop viewport sizes (proposed acceptance target). | Responsive design |
| NFR-029 | Data retention, DSAR/rights handling and breach response must follow a jurisdiction-by-jurisdiction approved compliance schedule; no universal retention duration is assumed. | Compliance |
| NFR-030 | System configuration must permit feature disablement by service, country, provider readiness and payment eligibility. | Operational control |

## 11.1 Regulatory note

Indian DPDP Act and Rules use staged commencement; the production compliance matrix must be versioned for the module’s actual release jurisdiction/date rather than treating every provision as simultaneously effective. GDPR, travel intermediary licenses, consumer rights, immigration authorization and supplier contract obligations are applied only where relevant. Legal review is required before declaring compliance.

# 12. Reporting and analytics

| Report / metric | Definition / data source | Audience |
| --- | --- | --- |
| Agent onboarding funnel | Email submitted → email verified → login link redeemed → draft → submission → approval; rates by country and service | Product / Admin |
| Approved capability inventory | Active service capability counts by country/route and status | Admin |
| Request funnel | Request created → delivered → accepted → quote → paid → externally confirmed | Operations |
| Conversion and revenue ledger | Accepted invoices, captured payments, transfers, settlement status, refunds by period and agency | Finance |
| Refund obligations | Refund requests awaiting agent action/funding, failed provider attempts and aged cases | Finance / Admin |
| Evidence quality | Milestones source-verified vs agent-reported or rejected | QA / Operations |
| Travel disruption and no-shows [proposed] | Incidents by category, severity, response age, provider and verified outcome | Operations |
| Privacy and access | Access denials, consent history, rights requests, suspicious document events | Security / Compliance |

Dashboard figures must derive from service-scoped persisted records and must not combine hospital settlement amounts with travel settlement amounts. Aggregates must use transaction-effective currency or documented FX conversion and distinguish settled/collected/refunded amounts.

# 13. Exceptions and negative scenarios

| Scenario | System behavior | Owner / reference |
| --- | --- | --- |
| Verification link expired or reused | Reject; preserve email and offer rate-limited resend without revealing secrets | Identity; FR-002/010 |
| Verified email but login email not delivered | Keep verified state and allow secure link reissue | Identity; FR-004/009 |
| Onboarding changes from Agency to Individual | Recompute conditional fields; preserve versioned prior submission | Agent; FR-012/020 |
| No matching agent | Show zero-results next actions without fake matches | Patient; FR-035 |
| Agent declines while patient selected | Notify patient; allow new explicit selection | Patient; FR-036 |
| Quote expired during checkout | Block stale pay action; require current quote/invoice | Finance; FR-047/055 |
| Razorpay times out after capture | Reconcile signed provider status before second attempt | Finance; FR-054/055 |
| Visa decision without official evidence | Keep pending/agent-reported; do not claim approved | Visa; FR-063 |
| Hotel no room after quote accepted | Request alternative and revised approval; do not say booked | Accommodation; FR-065/066 |
| Driver no-show / wrong terminal | Create structured transport incident/change; do not mark completed | Transport; FR-069/070 |
| Agent unreachable in airport emergency [proposed] | Escalate to verified staffed backup; show official safety guidance | Incident; FR-P-002/005/008 |
| Hospital postpones treatment | Create targeted dependent service reviews; no automatic cancellation | Hospital; FR-072 |
| Patient declines increased reschedule cost | Preserve current supplier state and route to accepted policy | Changes; FR-074/075 |
| Supplier unresponsive after cancellation request | Keep cancellation pending and track contact attempts | Agent; FR-078 |
| Agent tries to refund other agency payment | Deny and audit; no sensitive data returned | Finance; FR-079/094 |
| Agent funding unavailable for refund | Awaiting Agent Funding, escalation and patient notice; no false completion | Finance; FR-085 |
| Duplicate refund click / delayed webhook | Single reserved refund; reconcile before retry | Finance; FR-081/087 |
| Suspended agent with open refund | Block new work but maintain authorized refund remediation | Admin; FR-026 |
| Case has unresolved refund/dispute | Deny closing case; show blocking obligation | Patient; FR-090 |

# 14. Assumptions, constraints and open decisions

## 14.1 Explicit assumptions (not confirmed requirements)

| Assumption | Explicit interpretation / proposed default | Status |
| --- | --- | --- |
| A-01 | This product is the VG Cares Global Travel Agent Module, not the separate After-Care Agent or Subscription product; inferred from full conversation. | High confidence |
| A-02 | “Email verification first” is an email-link verification step, followed by a DIFFERENT email-login link. No OTP. | Interpretation of latest decision; confirm token mechanics |
| A-03 | The verified email becomes the applicant account primary identifier; normalized account duplication policy follows identity service. | Design default |
| A-04 | The phone number remains a contact field and is not independently verified without another approved factor. | Direct consequence of no OTP |
| A-05 | Each emailed login link is purpose-bound, single-use and time-limited; exact expiry/reissue rules configurable, not fixed here. | Security default |
| A-06 | Existing secure login-link mechanism is feasible within current identity provider; if not, auth implementation must be adapted. | Architecture feasibility |
| A-07 | Agency operator/staff capabilities exist only as RBAC-controlled extensions; MVP may use one agency primary account. | Optional actor model |
| A-08 | Operational SLOs, funnel metrics and responsive targets listed here are planning targets, not committed contractual SLAs. | Metrics assumption |
| A-09 | Financial invoices and provider transfers remain INR-ledger-first where supported; international settlement routes are not assumed available. | Provider constraint |
| A-10 | An agent without approved service/financial readiness cannot accept new paid requests. | Safety gating implementation |
| A-11 | The 67-screen reference remains the V7 catalogue; its OTP-centric S03 and registration sequence must be amended before design sign-off. | Latest decision |
| A-12 | Incident recovery additions are separate proposals and do not automatically increase approved stories from 43. | Scope control |
| A-13 | All external airlines/hotels/transport/visa outcomes use manual evidence-first workflows in MVP. | Existing V7 scope |
| A-14 | Electronic evidence/attachments are legal and sufficient only as approved by destination rules and supplier agreement. | Legal dependency |
| A-15 | Initial hospital-date integration and sharing operate only on consented/authorized linked travel cases. | Privacy default |

## 14.2 Constraints

Existing VG Cares uses React for web and Supabase backend; integration contracts and policies must be verified before new schema changes.

Patient payments/refunds must reuse approved Razorpay flow; no direct agent cash/UPI collection.

Supplier inventory and service delivery remain external, so provider confirmation is not automatically knowable.

Cross-border service and currency support require separate Razorpay/legal approval.

Super Admin is exception oversight, not automatic holder of Travel Agent refund liability.

Medical clinical data must not be shared with Travel Agent by default.

## 14.3 Open decisions and implementation gates

| Decision ID | Open decision | Owner | Impact |
| --- | --- | --- | --- |
| OD-01 | Does the email-login link apply only to first onboarding or also every subsequent sign-in? | Product / Security | Block release auth contract |
| OD-02 | What are verification-link and login-link validity periods, resend rate limits and concurrent-device handling? | Security / Product | Config required before QA sign-off |
| OD-03 | What is the approved backend auth provider implementation of verification and separate login link? | Engineering | Confirm feasibility |
| OD-04 | What agency/individual verification documents are required per launch country and service? | Legal / Operations | Compliance config gate |
| OD-05 | Which launch countries/agent entity types are eligible for linked-account Razorpay settlement? | Razorpay / Finance | Financial launch gate |
| OD-06 | How will a settled agent fund a refund and authorize transfer reversal/replenishment? | Razorpay / Finance | Refund launch gate |
| OD-07 | Who bears chargeback/provider liability vs internal agent reimbursement contract? | Legal / Finance | Commercial gate |
| OD-08 | What tax invoice/credit-note schema and recipient-of-record rules apply to travel services? | Finance / Tax | Invoice gate |
| OD-09 | Which verified sender and approved templates deliver email-link messages internationally? | Engineering / Ops | Email delivery gate |
| OD-10 | What daily and urgent support staffing is actually available by time zone and country? | Operations | Emergency product scope |
| OD-11 | Who arranges and funds replacement transport or hotel if a patient is stranded? | Product / Agent Ops | Incident enhancement gate |
| OD-12 | What incident severity and escalation acknowledgement targets are contractually supportable? | Operations | Incident enhancement gate |
| OD-13 | What are final numeric performance/availability/RPO/RTO targets? | CTO / SRE | NFR release gate |
| OD-14 | What consent retention, file deletion and legal-hold timetable applies to each jurisdiction? | Legal / Security | Privacy release gate |
| OD-15 | Should controlled advance/balance payments be in a later release, and for which services? | Product / Finance | Explicitly out of MVP |
| OD-16 | What evidence suffices for travel itinerary status where provider API is absent? | Product / QA | Evidentiary approval |
| OD-17 | Which languages and accessibility assistive technologies are in launch test matrix? | Product / UX | Localization gate |
| OD-18 | What business relationship governs agent staff/team roles and sub-accounts? | Product / Ops | Role-model gate |

# 15. Risks and mitigations

| Risk ID | Risk | Mitigation / gate |
| --- | --- | --- |
| R-01 | False impression that paid invoice means booked travel | Separate financial/supplier states, evidence review, clear text |
| R-02 | Email links intercepted, leaked or replayed | Short-lived purpose-scoped single-use tokens, secure redirection, throttling and audit |
| R-03 | Razorpay unsupported agent country or insufficient refund funding | Feature gate by jurisdiction; confirm provider contract; exception owner |
| R-04 | Stranded patient with no real after-hours support | Do not promise 24/7; designate emergency contacts and accountable staffed escalation before launch |
| R-05 | Refund disputed by patient after agent deduction | Accepted quote/policy snapshot, itemization, supplier proof, complaint path |
| R-06 | Sensitive patient information leaked to replaced/unassigned agent | Tenant/service-scoped checks at API, DB and storage plus access revocation |
| R-07 | Cross-time-zone errors break airport pickups | Store UTC instant, IANA timezone and local wall time; DST/non-hour test matrix |
| R-08 | Supplier claims travel confirmation without valid evidence | Evidence classification, rejection and verification workflow |
| R-09 | Payment callback replay causes double financial event | Idempotent transactions, signed webhooks and durable reconciliation |
| R-10 | Scope creep from V7 to proposed emergency incident system | Separate backlog and formal product approval before baseline promotion |

# 16. Glossary

| Term | Meaning |
| --- | --- |
| Travel Assistance Case | Patient trip container containing independently managed service requests. |
| Service Request | Request for one category (flight, visa, stay, transport, non-clinical support) with one selected agent. |
| Service Capability | Approved type of assistance an agency is authorized to offer. |
| Directional route pair | Explicit origin to destination country combination; reverse direction is separate. |
| Razorpay Route | Payment-transfer arrangement using linked recipient accounts, subject to provider approval. |
| Captured payment | Razorpay-verified customer funds capture; not the same as linked-account settlement. |
| Transfer reversal | Provider-supported reversal of a linked-account transfer; distinct from customer refund. |
| Agent-owned refund | Refund commercially assessed, funded and initiated by assigned Travel Agent through VG Cares. |
| Email verification URL | Single-use link proving the applicant controls the submitted email. |
| Email login URL | Separate single-use link allowing authenticated access after email verification. |
| OTP | One-time passcode. Not used in this Travel Agent onboarding. |
| Agent reported | Agent asserted the event but independent supplier/authority evidence has not verified it. |
| Source verified | Evidence satisfies allowed provider/authority/source verification criteria. |
| IANA time zone | Global timezone identifier (e.g., Asia/Kolkata) for correct local travel scheduling. |
| Idempotency | Retrying the same command does not duplicate the financial or domain outcome. |
| RBAC | Role-based access control; combined with request, agency and service scope. |
| RLS | Row-level security controls in the data layer. |
| DPDP | India Digital Personal Data Protection statutory framework; phased application per effective laws. |
| SLO | Service level objective, measurable operating performance target. |
| UAC | Universal Acceptance Criterion from the V7 source specification. |
| MVP | Minimum viable product; scope approved for initial release. |

# Appendix A. Source V7 story acceptance criteria

The appendix preserves the original V7 user story text and acceptance criteria for TA-US-003 through TA-US-043 as written. TA-US-001/002 are replaced with Appendix B to prevent authentication contradictions. V7 source still serves as the baseline for financial and service responsibilities. Universal shared controls follow the story records.

## TA-US-003 — Select services and complete dynamic eligibility forms

Priority: Must | Actor: Travel Agent Applicant

User story As a Travel Agent Applicant, I want to select services and complete dynamic eligibility forms, so that I can apply for only the services and locations I actually support.

Required data / forms: selected_service_types, core_service_fields, exact coverage pairs/cities, languages, schema_version; conditional evidence and deferred readiness/profile fields (Annex A).

Dependencies: Service catalog, configuration engine, admin capability approval, matching.

Important negative paths: Unsupported route, expired evidence, partial service changes, locale switch.

Acceptance criteria

TA-US-003-AC01 Display selectable FLIGHT, VISA, ACCOMMODATION, GROUND_TRANSPORT and MEDICAL_TRAVEL_SUPPORT capabilities with plain-language descriptions.

TA-US-003-AC02 At least one service must be selected before application submission; drafts may temporarily have zero selected services.

TA-US-003-AC03 Step 2 renders only a short card per selected service; staged Annex A governs submission versus readiness. Unrelated fields are hidden and never mandatory; unanswered optional fields are unknown.

TA-US-003-AC04 Flight core: directional country pairs, booking channel, change/cancellation/refund support in one multi-select, conditional partner name. Derive origin/destination lists and international flag; verify claimed ticketing authority in Step 3.

TA-US-003-AC05 Visa core: exact passport-country/destination pairs, visa categories and assistance activities in one multi-select. Submission/representation triggers applicable authorization proof. Never infer cross-product routes.

TA-US-003-AC06 Accommodation core: cities/countries, accommodation types, own/direct/partner/third-party arrangement. Long stay and accessibility details may be completed later; do not assume them.

TA-US-003-AC07 Ground transport core: cities (airport codes only for airport pickup/drop), service types, fleet arrangement. Driver verification/safety and permits remain readiness/verification gates; individual driver/vehicle details belong to booking.

TA-US-003-AC08 Medical travel core: locations, non-clinical activities and own team/partner arrangement. Clinical activity excluded; applicable partner proof and emergency escalation required before affected service activates.

TA-US-003-AC09 Supported geography is per service, not inferred from agency headquarters country; region/city matching uses normalized ISO/code identifiers.

TA-US-003-AC10 Show core fields and conditional verification evidence by country/entity/activity; optional or patient-specific booking fields never block initial submission.

TA-US-003-AC11 Removing a capability warns about its saved draft; do not delete submitted/approved historical evidence.

TA-US-003-AC12 Subsequent changes to approved capability/coverage create CHANGE_PENDING version; previous approved coverage remains published until decision unless unsafe/expired.

TA-US-003-AC13 Search must never surface an unapproved service even if the agency profile advertises it in free text.

TA-US-003-AC14 Input length, list limits, duplicate route pairs, empty country selections, invalid geo codes and excessive payload are rejected server-side.

TA-US-003-AC15 Save responses as typed schema-versioned data; future form changes require backward-compatible migrations or explicit upgrade paths.

TA-US-003-AC16 Changing language does not reset saved form responses; translatable enum labels are not used as stored enum values.

TA-US-003-AC17 Searchable picklists support exact directional pairs; reverse route separately selected, domestic same-country route permitted where relevant. Suggestions from another service require confirmation. Store exact approved pairs only.

TA-US-003-AC18 Capture at least one supported language once; interface locale separate. Autosave each card; retry failed card without resetting others. Removing draft service clears unrelated validation, not approved history.

TA-US-003-AC19 Schema updates preserve prior answers and approval snapshots. Migrate compatible values; ask only new required fields; re-review material scope expansion. Unknown optional capability must never be assumed supported.

## TA-US-004 — Complete business profile, documents and submission

Priority: Must | Actor: Travel Agent Applicant

User story As a Travel Agent Applicant, I want to complete business profile, documents and submission, so that I can supply verifiable agency details and track approval without losing history.

Required data / forms: confirmed legal name/address, conditional legal identifiers and representative authorization, document checklist/file metadata, partner agreement version, snapshot, readiness checklist, verified contacts.

Dependencies: Private file store, malware scanner, admin approval queue.

Important negative paths: Corrupt file, missing consent, two simultaneous submissions, reviewer requests changes.

Acceptance criteria

TA-US-004-AC01 Step 3 prefills name/location/contact; confirm legal name/address. Collect entity subtype and identifiers only if applicable. Reuse Step 2 languages; hours, capacity and optional profile deferred.

TA-US-004-AC02 Disclose in-platform Razorpay payment responsibility. Baseline cancellation/refund/service policies are required before activation; complete approved linked-account KYC and mapping in readiness, not initial signup. No separate collection of bank details unless approved.

TA-US-004-AC03 Generate checklist by country/entity/service/activity/authority claim; show acceptable alternatives, reason, upload/scan/expiry/review state. Store evidence once and link to services. No universal IATA, GST or tourism recognition certificate requirement.

TA-US-004-AC04 Uploads allow PDF/JPG/PNG within configured size, MIME/content sniffing, malware scan, checksum, private object storage and file metadata.

TA-US-004-AC05 Failed scan stays quarantined and inaccessible; no user receives a download URL before scan passes.

TA-US-004-AC06 Submit checks verified contacts, legal name/address, core cards, required clean valid evidence and current partner agreement. Readiness and optional profile do not block submission. Missing mandatory evidence blocks submit; save/resume remains available.

TA-US-004-AC07 On success, preserve immutable submission snapshot, submitted_at UTC, application version and status SUBMITTED then UNDER_REVIEW.

TA-US-004-AC08 Agent may view status timeline and reviewer comments; cannot silently overwrite material submitted fields during review.

TA-US-004-AC09 When INFO_REQUESTED, only requested corrections or allowed safe fields can be changed; resubmit creates RESUBMITTED and new version with history.

TA-US-004-AC10 Identify exact failing document/field. Required evidence blocks initial submission if missing/invalid; reviewer rejection blocks only affected service unless shared agency evidence fails. Other approvals remain subject to eligibility.

TA-US-004-AC11 Document replacement retains prior version and who changed it; old secure files remain under retention policy rather than public access.

TA-US-004-AC12 Application cannot be approved by applicant APIs or by altering frontend state; enforce authorizations in database and backend.

TA-US-004-AC13 Notify Super Admin on first submit and resubmit once per version; keep application valid if notification queue is unavailable.

TA-US-004-AC14 When draft age exceeds configured archive policy, send advance notice before archival and provide recoverable path per retention policy.

TA-US-004-AC15 Submitted agent identity/business evidence is scoped to its source application and verification purpose; required documents cannot be replaced by unsupported text assertions.

TA-US-004-AC16 If a required agency document is expired, unreadable, rejected by malware scanning, or not linked to the submitted application version, submission remains blocked with a field-specific correction message.

TA-US-004-AC17 Corrected documents create a new immutable version; the submission/review trail retains previous document identifiers without allowing public download.

TA-US-004-AC18 Review summary groups account/services/documents with edit links. Support refresh, mobile camera/file picker, progress, cancellation and retry without re-uploading clean files; avoid duplicate metadata entry.

TA-US-004-AC19 After submit show per-service checklist: contacts, submission, review, readiness, Razorpay and activation. Applicant can see status, correct requested fields and configure readiness, not view patient data or create quotes before eligibility.

TA-US-004-AC20 Readiness requires confirmed IANA timezone/hours (or 24/7), positive capacity, validated support contact, current service/cancellation/refund terms and applicable safety/driver/partner arrangements. Reuse shared policy/contact with explicit service overrides. Optional profile never gates listing.

TA-US-004-AC21 Unknown optional capabilities are Not provided and never advertised. Quote-specific flight class, room availability, actual driver/vehicle and passenger needs only in relevant request/quote/booking.

## TA-US-005 — Review agency applications and request corrections

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to review agency applications and request corrections, so that I can verify legitimacy and provide auditable decisions.

Required data / forms: reviewer_id, decision, reason_code, public_note, evidence_references, application_version, reviewed_at.

Dependencies: Agency application, service review, notifications, audit.

Important negative paths: Stale approval, duplicate reviewer, wrong service evidence, invalid document.

Acceptance criteria

TA-US-005-AC01 Applications queue supports status, service, submission date, country, search and stable cursor pagination without leaking applicant data to other roles.

TA-US-005-AC02 Reviewer sees submitted snapshot, documents, contact verification, legal identity, service-specific submissions and prior reviews.

TA-US-005-AC03 Agency-level APPROVED/REJECTED decision is separate from each capability APPROVED/REJECTED/PENDING_REVIEW.

TA-US-005-AC04 Every rejection/info request requires a structured reason and reviewer note; clear agent-facing reason excludes private investigation data.

TA-US-005-AC05 INFO_REQUESTED -> RESUBMITTED -> UNDER_REVIEW path preserves previous application and documents for audit.

TA-US-005-AC06 Approve is blocked for incomplete required evidence or another reviewer modifying the case; respond 409 VERSION_CONFLICT.

TA-US-005-AC07 An agency with approved identity but no approved service is not eligible for patient results.

TA-US-005-AC08 If configured country documents are missing/expired, review cannot be finalized and validation explains missing criteria.

TA-US-005-AC09 Authorization checks admin privilege on both API and database; a travel agent cannot call review endpoints.

TA-US-005-AC10 Review decisions append event, actor, UTC timestamp, old/new status, reason and snapshot version transactionally.

TA-US-005-AC11 Agent receives localized outcome notification with action link; notification failure is retried independently.

TA-US-005-AC12 Concurrent approve/reject actions cannot both succeed; replay returns consistent final decision.

TA-US-005-AC13 Admin can preview exactly which service/location combinations will become eligible after remaining Razorpay gates.

TA-US-005-AC14 Application search and attachments remain private and are excluded from normal analytics exports.

TA-US-005-AC15 An agency or regulated service is marked verified/approved only when its configured mandatory review evidence is present and the reviewer records the verification method, outcome, reason, and timestamp.

TA-US-005-AC16 Admin rejection of an applicant document returns only that item for correction; the system does not silently clear unrelated service approvals.

TA-US-005-AC17 Evidence reviewed by Super Admin remains confidential and review approval must not imply independent validation beyond the checks actually performed.

TA-US-005-AC18 Review queue distinguishes core/evidence from pending readiness. Admin may approve identity and service scope before readiness; approval alone does not enable listing. Show specific pending gates.

## TA-US-006 — Manage agent suspension, reactivation and service changes

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to review and control agency/service suspension, reactivation and change approvals, so that new patients are protected while existing patient obligations remain supported.

Required data / forms: agency_status, capability_status, suspension_reason, effective_at, pending_change_snapshot, contingency_record.

Dependencies: Agent search, chat, active cases, audit, Razorpay mapping.

Important negative paths: Provider suspension, document expiry, active booking under agency suspension.

Acceptance criteria

TA-US-006-AC01 Only Super Admin may SUSPEND/DEACTIVATE/REACTIVATE an agency; action requires reason, actor identity and UTC effective date.

TA-US-006-AC02 Suspension removes agency and its services from patient discovery immediately and prevents new requests/quotes where policy requires.

TA-US-006-AC03 Existing service requests, external booking records, funds/refund obligations and audit history are not deleted on suspension.

TA-US-006-AC04 Open cases are flagged for operations review; patient receives a neutral notification and can choose replacement rather than silent reassignment.

TA-US-006-AC05 Existing chat becomes CHAT_RESTRICTED where appropriate, with controlled support path; prevent suspended agent sending messages.

TA-US-006-AC06 Reactivation requires reevaluation of agency document expiry, capability approval and Razorpay mapping state, not merely toggling a UI switch.

TA-US-006-AC07 Agency changes to sensitive legal profile or geographic/service capability create versioned review request; old approved data remains active only while safe.

TA-US-006-AC08 Service-level suspension affects only that service; unrelated approved service may remain eligible if other agency gates hold.

TA-US-006-AC09 Admin can record contingency owner for unresolved patient work, but cannot assign a new travel agent to a patient.

TA-US-006-AC10 Provider/verification evidence expiry triggers fail-closed eligibility for affected service and notification to operations and agent.

TA-US-006-AC11 API invalid transitions return 409 with documented code; duplicate suspension requests are idempotent.

TA-US-006-AC12 All changes are audited, visible in agency lifecycle timeline and reflected across cached search results after invalidation.

TA-US-006-AC13 Deactivation is blocked while unresolved obligations remain unless reviewed contingency plan is attached.

TA-US-006-AC14 Existing patients retain documents and service history according to permissions and legal retention rules.

TA-US-006-AC15 Adding service reuses approved common details and valid evidence; ask only new core card, conditional proof and readiness. Material scope changes require review; optional edits do not reset unrelated approvals.

TA-US-006-AC16 Suspension blocks new invoices/checkout and listing. Existing obligations, refunds and disputes remain visible and actionable by authorized operations; restrict agent access only as required for safety and legal obligations. Preserve historical mappings.

## TA-US-007 — Register and verify Razorpay linked account

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to verify and map each Travel Agent’s Razorpay linked account, so that approved travel invoices and agent-authorized refunds use the correct verified recipient and payment configuration.

Required data / forms: razorpay_account_id, environment, rz_status, legal_entity_match, verification_source, verified_at, activation_evidence_id.

Dependencies: Existing hospital linked-account pattern, Razorpay Route provider, admin access.

Important negative paths: Duplicate account ID, test/live confusion, provider outage, wrong legal entity, unsupported country.

Acceptance criteria

TA-US-007-AC01 Razorpay-linked-account workflow starts as RZP_NOT_STARTED and is managed by Super Admin through the provider-approved external onboarding path.

TA-US-007-AC02 Super Admin records only required account mapping values: agency_id, account_id, mode LIVE/TEST, verification source, evidence reference and administrator note.

TA-US-007-AC03 Accept only a plausible provider Account ID format using configurable validation; never rely on regex alone as proof of authenticity.

TA-US-007-AC04 Account ID must be unique per environment and active agency mapping; concurrent mapping attempts are protected by database unique constraints.

TA-US-007-AC05 On RZP_MAPPED, require independent provider verification when supported; otherwise documented controlled evidence/manual verification workflow.

TA-US-007-AC06 Verification checks legal entity/beneficiary consistency and LIVE vs TEST account environment; mismatches set RZP_ACTION_REQUIRED.

TA-US-007-AC07 Admin confirmation of actual provider activation plus evidence transitions RZP_VERIFIED -> RZP_ACTIVE.

TA-US-007-AC08 One agency must not replace another agency’s ID; reassignment requires a reviewed support process preserving previous links and history.

TA-US-007-AC09 All mapping changes require step-up administrative authorization or four-eye review if supported by current admin controls.

TA-US-007-AC10 Do not expose account ID to patient, agent public profile, chat, analytics exports or client log; display masked account ID to permitted admin only.

TA-US-007-AC11 Razorpay API keys remain in server-side secrets store; raw KYC payloads and bank details must not be copied into VG Cares logs.

TA-US-007-AC12 Provider outage leaves mapping pending without falsely marking verified; retries avoid duplicate provider account creation.

TA-US-007-AC13 Provider states are distinct from agency approval and service approval; changing one does not automatically override the others.

TA-US-007-AC14 Mapping an account is not proof of permission to collect, transfer or refund. Enable each capability only after Razorpay’s applicable travel-category, live-account, Route and agent-initiated-refund mechanism are verified. See TA-US-019, 028, 041 and 042.

TA-US-007-AC15 Patient listing requires approved agency/service/geography, service readiness, request acceptance and verified payment readiness. Super Admin facilitates provider mapping after registration; agent enters neither Razorpay API keys nor platform credentials. Refund authority is not assigned to Super Admin by mapping the account.

TA-US-007-AC16 Admin receives exception notification when verification expires, provider status suspends, mapping duplicates or mismatches occur.

TA-US-007-AC17 Super Admin cannot mark RZP_VERIFIED or RZP_ACTIVE merely from a manually entered Account ID; provider identity/environment match and activation evidence are required for the relevant state.

TA-US-007-AC18 A failed, stale, or mismatched Razorpay verification reference leaves the linked account in its existing non-active/action-required state; provider tokens, secrets and full KYC documents are never put in audit/notification payloads.

TA-US-007-AC19 Provider evidence is bound to the mapping version; recheck changes. Historical invoices/payments preserve their original recipient allocation and audit history.

## TA-US-008 — Control provider eligibility and safe activation

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to control provider eligibility and safe activation, so that I can prevent ineligible agents from being shown while preserving existing obligations.

Required data / forms: listing_eligible, listing_reason_codes, provider_state, provider_last_checked_at, published_scope_version.

Dependencies: Razorpay, service catalog, search index, existing cases.

Important negative paths: Stale cached list, provider revocation, unsupported linked account entity.

Acceptance criteria

TA-US-008-AC01 Listing eligibility = approved agency + unsuspended approved service + exact geography + operational readiness + accepting-requests flag + verified and eligible LIVE Razorpay account mapping. Missing required legal, safety, payment or refund-readiness prerequisites fail closed.

TA-US-008-AC02 For multi-service requests apply the eligibility test independently to each service; do not infer a broad right from approval of another service.

TA-US-008-AC03 If any eligibility input is missing/stale, fail closed for new listing; return a user-friendly no-match or ineligible reason without sensitive details.

TA-US-008-AC04 Provider linked-account eligibility for travel agents must be verified commercially and geographically before production enablement.

TA-US-008-AC05 Super Admin sees eligibility, service approval, linked-account activation, payment enablement and refund capability separately, with evidence/last-check UTC. These states must never be collapsed into a misleading single Active flag.

TA-US-008-AC06 When provider state becomes RZP_SUSPENDED, remove from listings, prevent new requests and alert operations and affected active cases.

TA-US-008-AC07 Existing patient documents and verified payment, transfer and refund records remain accessible to authorized parties for continuity; new checkout is blocked when eligibility is lost.

TA-US-008-AC08 No automated patient reassignment occurs after loss of eligibility; patient chooses replacement after required notice.

TA-US-008-AC09 Provider-side changes are received only through approved secure integration or authorized admin evidence, never as untrusted client input.

TA-US-008-AC10 Test accounts never appear in live patient search; environment partition enforced in database.

TA-US-008-AC11 Admin override for listing must not bypass provider/legal eligibility; extraordinary exceptions require documented business and compliance approval.

TA-US-008-AC12 Operational retries and system cache invalidation propagate eligibility changes before the next new request is accepted.

TA-US-008-AC13 Agent discoverability is recalculated from approved agency/service and verified linked-account state; supporting evidence that is revoked, expired, or formally rejected invalidates the relevant gate without deleting prior bookings.

TA-US-008-AC14 A cached patient listing must be revalidated server-side before request submission; if required evidence has become invalid, return a safe eligibility error.

TA-US-008-AC15 Readiness is computed per service from validated fields/current policy, never client writable. Accepting defaults false; agent enables only after other gates pass. Admin sees reasons without overriding legal/provider checks.

## TA-US-009 — Start a Travel Assistance Case and choose services

Priority: Must | Actor: Patient

User story As a Patient, I want to start a travel assistance case and choose services, so that I can request only services relevant to my hospital journey.

Required data / forms: case_id, patient_id, hospital_id, origin_country, destination_country, travel_window, passenger_count, selected_services, journey_reference.

Dependencies: Patient profile, hospital journey, dynamic forms, consent, service request.

Important negative paths: No hospital date, same-day travel, invalid passenger counts, interrupted draft.

Acceptance criteria

TA-US-009-AC01 Travel Assistance entry is visible for an authenticated eligible patient linked to an appropriate medical journey.

TA-US-009-AC02 Patient may create a new CASE_DRAFT without confirmed admission if allowed by clinical workflow; show tentative date labels clearly.

TA-US-009-AC03 Patient can select any nonempty subset of the five approved travel-service types; no bundled-services requirement.

TA-US-009-AC04 Common case form captures origin/destination, hospital linkage where known, intended journey window, travellers, attendants, preferred language and special assistance.

TA-US-009-AC05 For every chosen service, render exact dynamic patient fields from Annex A and validate required and conditional inputs on both client/server.

TA-US-009-AC06 Patient may request multiple service types but exactly one active selected agency per service at submission.

TA-US-009-AC07 Country and city fields use normalized geography; dates display in relevant locale and timezone, while UTC instants are used for timestamps.

TA-US-009-AC08 Patient is clearly told VG Cares coordinates agents only and does not guarantee flights, visas, rooms, or approvals.

TA-US-009-AC09 Draft autosave is versioned; refresh/network loss must not duplicate cases or erase previously saved service forms.

TA-US-009-AC10 Service-specific medical accommodation requirements are collected minimally and never reveal diagnosis to an agent by default.

TA-US-009-AC11 Passenger count and attendant count enforce limits and cannot conflict (e.g. attendants greater than travellers).

TA-US-009-AC12 If hospital date changes before submission, show stale-data indicator, allow refresh and reconfirm selected dates.

TA-US-009-AC13 Deleting a service from draft removes only its unsent data; audit/residual data retention follows policy.

TA-US-009-AC14 Consent is requested before sharing requested details with each selected agency, not just at generic case creation.

TA-US-009-AC15 Submit creates CASE_ACTIVE and child PENDING_AGENT requests atomically; any invalid agency/service aborts full submission with safe retry.

## TA-US-010 — Discover matching approved agents

Priority: Must | Actor: Patient

User story As a Patient, I want to discover matching approved agents, so that I can compare agents who can actually fulfill each selected service.

Required data / forms: service_type, origin/destination filters, agent_public_profile, country/city scope, accepted_languages, result_cursor.

Dependencies: Eligibility gate, search, ratings, consent.

Important negative paths: Zero results, old cached eligibility, unsupported route, forged rating.

Acceptance criteria

TA-US-010-AC01 Search shows only agency-service-location combinations eligible under current admin/Razorpay rules.

TA-US-010-AC02 Public profile shows approved name, exact coverage, confirmed languages/availability/current policies and authentic feedback when available. Optional capabilities appear only if confirmed.

TA-US-010-AC03 Do not show live ticket/hotel prices, guaranteed visa approvals or invented patient ratings.

TA-US-010-AC04 Filter exact directional flight pairs, passport/destination visa pairs, local destination city, service, language, availability and verified accessibility. Unknown optional fields never satisfy positive filters.

TA-US-010-AC05 Results are server filtered with stable cursor pagination, default 20 and max 50; sorting is deterministic.

TA-US-010-AC06 A single agency may appear in multiple service searches only for independently approved capabilities.

TA-US-010-AC07 Search does not leak an unapproved agent through direct URL, cached page, image or API.

TA-US-010-AC08 If no match, show revise filters and support guidance; never auto-assign an agent behind the scenes.

TA-US-010-AC09 If agent becomes unavailable after profile view, submission revalidates and returns AGENT_NO_LONGER_ELIGIBLE.

TA-US-010-AC10 Only minimal public business information is indexed; personal bank, verification/KYC and medical data excluded.

TA-US-010-AC11 Localized labels/search text support non-Latin scripts without corrupting stored identifiers.

TA-US-010-AC12 Patient can view clear booking responsibility and agent terms before selecting.

TA-US-010-AC13 Agent search logs are aggregated/minimized for analytics; do not store sensitive passport/medical details as search keywords.

## TA-US-011 — Manually select one agent for each service and send requests

Priority: Must | Actor: Patient

User story As a Patient, I want to manually select one agent for each service and send requests, so that I can remain in control of exactly who gets my travel information.

Required data / forms: selected_agency_id_by_service, consent_snapshot, travel_case_id, service_request_id, request_status, request_payload_version.

Dependencies: Eligibility service, consent, chat, notifications.

Important negative paths: Agent changes status during send, one service fails, wrong-account access.

Acceptance criteria

TA-US-011-AC01 Agent selection requires explicit action by the patient per requested service; there is no default preselected agent.

TA-US-011-AC02 The system may suggest/filter verified options but may not automatically assign, silently replace or broadcast full patient details.

TA-US-011-AC03 Patient may choose one agent for flights and another for visa/accommodation, or the same agent across different services.

TA-US-011-AC04 On review, display each service, chosen agency, data to be shared, agency terms and consent checkbox separately.

TA-US-011-AC05 Consent record includes purpose, selected agency, selected service, data categories, notice version, locale, action timestamp UTC and withdrawal status.

TA-US-011-AC06 No agent receives patient identity/attachments until the patient confirms sharing and sends the corresponding request.

TA-US-011-AC07 On send, backend revalidates all agent-service-country-Razorpay gates, consent version and patient ownership in one transaction.

TA-US-011-AC08 Each request gets immutable agent_id, service_type, snapshot of needs and unique request_id; status PENDING_AGENT.

TA-US-011-AC09 Create one separate service-bound chat thread per submitted request; only chosen agent is invited to the thread.

TA-US-011-AC10 Emit exactly one request notification per successful send and application event ID, retry delivery asynchronously.

TA-US-011-AC11 If one chosen agency is no longer eligible, do not partially send an inconsistent multi-service case without explicit patient confirmation.

TA-US-011-AC12 If consent is withdrawn after send, stop new disclosure and follow legal/contractual handling of necessary existing records.

TA-US-011-AC13 Show one case timeline with separate statuses; agent-specific information is partitioned by service.

TA-US-011-AC14 Idempotent retry with same key returns identical case/request set and does not duplicate messages.

## TA-US-012 — Withdraw or replace a selected agent myself

Priority: Must | Actor: Patient

User story As a Patient, I want to withdraw or replace a selected agent myself, so that I can recover from declined or unanswered requests without unauthorized reassignment.

Required data / forms: replacement_of_id, declined_reason, agent_response_deadline, withdrawn_at, consent_version.

Dependencies: Requests, eligibility, chat, quotes, case roll-up.

Important negative paths: Concurrent accept vs timeout, already booked ticket, no replacement available.

Acceptance criteria

TA-US-012-AC01 Patient may withdraw PENDING_AGENT request before acceptance; withdrawal marks WITHDRAWN and prevents later accept.

TA-US-012-AC02 Agent may DECLINE with reason; system sends localized patient notification and shows Choose Another Agent.

TA-US-012-AC03 System sends agent reminder at 12 hours and times out unanswered PENDING_AGENT requests at 24 hours by default.

TA-US-012-AC04 Timeout job checks current state/version so a near-simultaneous legitimate acceptance is not overwritten.

TA-US-012-AC05 Neither decline nor timeout automatically selects a replacement; patient opens eligible agent list and chooses again.

TA-US-012-AC06 Replacement creates a new service_request linked by replacement_of_id; old request stays in immutable history.

TA-US-012-AC07 At replacement, renewed sharing consent is captured for the new agency, and only approved minimal data is copied.

TA-US-012-AC08 Old agent chat becomes read-only/restricted; no new agent can view it automatically.

TA-US-012-AC09 Already issued supplier bookings and unsettled refunds must be surfaced before replacement; do not pretend ownership automatically transfers.

TA-US-012-AC10 If no alternative agent exists, patient can retain case and contact support without silent reassignment.

TA-US-012-AC11 Case roll-up ignores historical superseded assignments only once their obligations are resolved/handled.

TA-US-012-AC12 Any old quote acceptance attempted after replacement fails with invalid state/forbidden scope.

TA-US-012-AC13 Event trail records old/new agent IDs without exposing one agent’s private account details to the other.

TA-US-012-AC14 Before replacement, resolve or explicitly transfer only permitted service obligations with patient agreement. Existing invoices and captured funds stay with original issuer; refund or adjust under the approved policy. Never silently redirect payment to a replacement agent.

## TA-US-013 — Manage incoming service requests

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to manage incoming service requests, so that I can accept only requests I am authorized and able to fulfill.

Required data / forms: request_id, agent_id, accepted_at, declined_reason, expected_version, response_deadline_utc.

Dependencies: Patient selected requests, RBAC, notification queue.

Important negative paths: Unauthorized agency, late acceptance, duplicate response, suspended agent.

Acceptance criteria

TA-US-013-AC01 Agent dashboard lists only requests sent by patients to that agent for an approved service, with status, priority, created_at and response deadline.

TA-US-013-AC02 Agent inbox supports cursor pagination, status/service/date filters and no data leakage across agencies.

TA-US-013-AC03 Each request shows minimum itinerary needs and explicitly shared attachments, not unrestricted medical record.

TA-US-013-AC04 Agent accepts while PENDING_AGENT and before deadline; creates ACCEPTED state and notification.

TA-US-013-AC05 Agent declines while PENDING_AGENT with required reason; creates DECLINED and invites patient to choose another agent.

TA-US-013-AC06 Expired, withdrawn, already accepted or ineligible/suspended requests cannot be accepted; backend returns 409.

TA-US-013-AC07 One agent cannot accept on behalf of another agency, including by changing URL or request body.

TA-US-013-AC08 Agent may mark ACCEPTED -> IN_PROGRESS once actual coordination begins; this is independent of supplier booking.

TA-US-013-AC09 Every transition is transactional with audit and notification outbox; email failure does not revert accepted request.

TA-US-013-AC10 Concurrent acceptance/decline is resolved with expected_version and one winner.

TA-US-013-AC11 Upcoming response deadlines display in agent timezone with UTC backend source.

TA-US-013-AC12 Agent rejection reasons avoid sensitive third-party information, and messages are localized for the patient.

TA-US-013-AC13 Agent can report that selected service cannot be supported; app never auto assigns an alternate agent.

## TA-US-014 — Request missing information and coordinate service dependencies

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to request missing information and coordinate service dependencies with my assigned patient, so that I can prepare the correct quote and booking without unnecessary data collection.

Required data / forms: requested_fields, document_category, due_at, task_status, document_id, consent_scope.

Dependencies: Case services, chat, file store, hospital schedule.

Important negative paths: Sensitive overcollection, agent replaced mid-upload, missed due date.

Acceptance criteria

TA-US-014-AC01 Agent can send structured information request with required fields and optional document categories specific to selected service.

TA-US-014-AC02 Patient receives clear task with required-by date, permissible formats and reason; the service remains in allowed active state.

TA-US-014-AC03 Information request cannot demand full medical records or unrelated passport/bank data by default.

TA-US-014-AC04 Patient submits through private service request document center; agent sees only authorized service attachments.

TA-US-014-AC05 If patient uploads invalid file, retain current request and show malware/size/format correction action.

TA-US-014-AC06 Agent may mark information provided/needs clarification; all changes and due dates are auditable.

TA-US-014-AC07 Case displays dependencies (e.g., visa authorization vs ticket issuance, hospital date change vs accommodation) without forcing premature reservation.

TA-US-014-AC08 Agents responsible for separate services cannot read each other’s chat or attachments; share only minimal coordination facts with patient consent.

TA-US-014-AC09 All information requests use timestamp timezone and locale-aware display; missing fields remain typed/configurable.

TA-US-014-AC10 Closing a task cannot falsely transition external booking to CONFIRMED.

TA-US-014-AC11 Automatic reminders may be sent before due date through outbox without duplicate repeated reminders.

TA-US-014-AC12 Declined/replaced request revokes further information submission to prior agent except an approved dispute channel.

TA-US-014-AC13 The agent may create a structured document/evidence request identifying required proof type, service milestone and permitted recipients; a simple chat message cannot satisfy a mandatory status-transition evidence rule.

TA-US-014-AC14 Visa and flight milestones dependent on hospital documents must reference the authorized hospital-issued record rather than allowing the Travel Agent to author or falsify that hospital record.

TA-US-014-AC15 Before a paid service commitment, confirm relevant invoice capture (unless a documented zero-cost service), approved funding model, current quotation and service-specific gates. Visa application fees and provisional holds may precede visa approval; final non-refundable flight/stay arrangements require applicable travel permission and hospital date confirmation.

## TA-US-015 — Use private service-linked in-app chat

Priority: Must | Actor: Patient

User story As a Patient, I want to communicate privately with my selected Travel Agent about a specific service, so that I can resolve questions without exposing unrelated case information.

Required data / forms: thread_id, request_id, message_id, client_message_id, body, sender_id, sent_at_utc, delivery_state, read_at_utc.

Dependencies: Realtime backend, auth/RLS, notification outbox.

Important negative paths: Cross-agency spoofing, offline/reconnect duplicates, stale thread, injection.

Acceptance criteria

TA-US-015-AC01 A one-to-one chat thread is created for each submitted service request, even when the same agency handles multiple services.

TA-US-015-AC02 Only patient and the assigned eligible agency principal can read/send, with Super Admin support access separately authorized and audited.

TA-US-015-AC03 Agent cannot initiate an unsolicited patient conversation without submitted request; no directory-wide unsolicited messaging.

TA-US-015-AC04 Text message is 1–4000 characters after trimming; reject blank payload, HTML/script injection and oversized body.

TA-US-015-AC05 Each message has server-generated id, request_id, sender role/id, created_at UTC, sequence, delivery/read state and optional attachment IDs.

TA-US-015-AC06 Real-time delivery when connected and eventual history fetch on reconnect; no dropped message solely because recipient was offline.

TA-US-015-AC07 Client sends idempotency key/client_message_id; retries are de-duplicated server-side, including on poor mobile networks.

TA-US-015-AC08 History is cursor-paginated (50 default/100 max) with deterministic ordering and no duplicate gaps.

TA-US-015-AC09 Delivery/read receipt refers to recipient account action; do not claim read merely because push was delivered.

TA-US-015-AC10 Chat uses clear system markers for quotation sent, accepted, booking confirmed and cancellation events, linked to authoritative structured records.

TA-US-015-AC11 An agent cannot turn a chat message into a quotation acceptance, cancellation approval or refund completion.

TA-US-015-AC12 After decline/withdrawal/replacement, prior thread becomes read-only; after suspension use CHAT_RESTRICTED support workflow.

TA-US-015-AC13 Messages are escaped/sanitized in rendering; links and notifications must not expose credentials or private document URLs.

TA-US-015-AC14 User notifications use safe previews with no passport numbers/medical content; preferences and quiet hours respected for noncritical events.

TA-US-015-AC15 All access rules checked at websocket subscription AND message send AND history/API read, not merely in visible UI.

TA-US-015-AC16 If real-time infrastructure fails, user sees reconnect state and messages are safely retried using sequence and dedupe semantics.

TA-US-015-AC17 Uploading a file or typing a confirmation in chat does not automatically change a regulated service, booking, visa, payment, cancellation or refund status; only the authorized structured workflow can perform those transitions.

TA-US-015-AC18 A chat attachment reused as evidence must be explicitly linked to a permitted status event and pass the evidence eligibility, malware, scope and validation checks before the transition is accepted.

## TA-US-016 — Share files securely in chat and service document center

Priority: Must | Actor: Patient

User story As a Patient, I want to exchange necessary documents securely with my selected Travel Agent, so that the agent can fulfil my authorized service without unnecessary information disclosure.

Required data / forms: file_id, service_request_id, type, status, checksum, size_bytes, storage_key, access_scope, uploaded_by.

Dependencies: Storage, malware scanning, consent, hospital document service.

Important negative paths: Malware, MIME spoofing, expired link, unauthorized document, offline upload.

Acceptance criteria

TA-US-016-AC01 Attachment actions check current request membership, active sharing scope and document category access on every upload/download.

TA-US-016-AC02 Chat attachment allowed PDF/JPG/JPEG/PNG to 10 MB; official document center to 20 MB under Phase 1 configuration.

TA-US-016-AC03 Server validates real content type, magic bytes, size, checksum, malware scan and filename normalization.

TA-US-016-AC04 Files remain quarantined until scan passes; infected or executable files return a safe error without propagating to recipient.

TA-US-016-AC05 Uploaded files are private encrypted objects, accessible only by short-lived authorization-bound URLs; public buckets forbidden.

TA-US-016-AC06 Patient may explicitly choose a relevant hospital invitation letter where approved consent and hospital API permit it; avoid automatic sharing of all records.

TA-US-016-AC07 Agent sees only documents belonging to their own selected service request; no access to other agent’s passport files or hospital clinical documents.

TA-US-016-AC08 Private identifiers and passport data are redacted from thumbnail, notification and logs where not needed.

TA-US-016-AC09 Upload process supports retries with chunk/atomic finalization where configured, without duplicate file records.

TA-US-016-AC10 File version replacement preserves secure history and who uploaded/replaced it; old documents obey retention/withdrawal constraints.

TA-US-016-AC11 Expiry of attachment links, agent suspension, or consent withdrawal revokes unauthorized future access.

TA-US-016-AC12 Agent and patient can see upload/pending-scan/rejected/available status and safe errors.

TA-US-016-AC13 Document views/downloads, failed access and consent decisions enter access audit with no raw file contents.

TA-US-016-AC14 Privacy and security tests confirm forged object IDs, path traversal, SVG/polyglot files and cross-tenant URLs fail closed.

TA-US-016-AC15 A user can choose an existing permitted service document or upload a new file as evidence; both paths enforce the same security checks, ownership rules, source metadata and per-service consent.

TA-US-016-AC16 Evidence documents have protected versions and retention metadata; replacing a file does not erase prior status evidence or make a previously restricted item public.

TA-US-016-AC17 If antivirus or content verification is pending, the uploaded file remains quarantined and must not enable a status transition or generate an accessible download URL.

TA-US-016-AC18 A failed upload, expired upload session or wrong file type keeps the requested status unchanged; retries must not leave orphaned private files visible to unauthorized users.

## TA-US-017 — Create a structured travel service quotation

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to create a structured travel service quotation, so that I can offer a clear price and conditions before arranging supplier services.

Required data / forms: quote_id, request_id, version, currency, line_items_minor, taxes_minor, total_minor, conditions, expires_at_utc.

Dependencies: Service request, documents, localized pricing, notifications.

Important negative paths: Invalid FX/currency, expired quote, negative amount, concurrent revision.

Acceptance criteria

TA-US-017-AC01 Create quotation only for ACCEPTED/IN_PROGRESS service request owned by the agent.

TA-US-017-AC02 Quote includes service_type, external service description/itinerary, travel dates, line items, fees, applicable taxes, one ISO currency, total, terms and valid-until.

TA-US-017-AC03 Max 30 quote line items; every monetary value stored in integer minor units and validated as nonnegative per allowed discount rules.

TA-US-017-AC04 Server computes total from line items, taxes and discounts; client-supplied total is not trusted.

TA-US-017-AC05 Quote draft may be edited without patient notification; sent quote is immutable versioned snapshot.

TA-US-017-AC06 Sent quote has explicit expiry; default 24 h, bounded from 1 hour to 30 days per implementation settings.

TA-US-017-AC07 Upload quote attachments only in allowed file types with secure access and tenant authorization.

TA-US-017-AC08 Show itemized supplier charges, agent charges, applicable taxes, quote expiry, accepted policy version, refund/cancellation terms, supplier-specific penalties and VG Cares-only Razorpay payment/refund rules. Never advertise direct patient-to-agent payment or off-agent-initiated in-platform refund.

TA-US-017-AC09 Agent cannot claim fare or hotel inventory is guaranteed simply because a quote is sent.

TA-US-017-AC10 Sending quote moves QUOTE_DRAFT -> QUOTE_SENT and creates in-app/email notice once per revision.

TA-US-017-AC11 Old version is superseded when a newer version is sent and cannot be accepted.

TA-US-017-AC12 Incorrect currency, expiration in past, unsupported category, oversized amount or invalid tax line returns field-specific error.

TA-US-017-AC13 Concurrent create/send requests use expected_version/idempotency and preserve a single canonical quote per revision.

TA-US-017-AC14 Quote labels and PDF summary can be localized without altering stored code/amount values.

TA-US-017-AC15 Quote creation never issues an external supplier booking or Razorpay payment order.

TA-US-017-AC16 The agent may attach supporting supplier fare rules, accommodation conditions or reference material, but a draft or proposed quotation must never be represented as supplier-confirmed solely because an attachment exists.

TA-US-017-AC17 Any evidence cited in quotation terms is snapshot-linked to that quote version; superseding a quote does not retroactively alter evidence supplied for an earlier accepted version.

## TA-US-018 — Accept, reject or ask for quotation revision

Priority: Must | Actor: Patient

User story As a Patient, I want to accept, reject or ask for quotation revision, so that I can approve the precise current offer rather than an outdated price.

Required data / forms: quote_version, quoted_total_minor, accepted_at_utc, terms_version, decision, revision_reason.

Dependencies: Quote state machine, agent inbox, notifications.

Important negative paths: Two devices, stale currency, accepted after expiry, wrong agent.

Acceptance criteria

TA-US-018-AC01 Patient views quote version, itinerary, supplier terms, cancellation policy, price breakdown, currency, expiry and in-platform payment method.

TA-US-018-AC02 Patient may ACCEPT, REJECT or REQUEST_REVISION only a QUOTE_SENT current non-superseded unexpired version.

TA-US-018-AC03 Accept requires exact quote ID, revision, amount, terms-version acknowledgement and patient ownership; backend checks atomically.

TA-US-018-AC04 Quote accepted at server UTC time even if client timezone clock differs; accept exactly at expiry boundary follows server rule.

TA-US-018-AC05 Expired quote becomes QUOTE_EXPIRED; patient requests a new version, never accepts stale price.

TA-US-018-AC06 When agent sends next version, prior quote becomes QUOTE_SUPERSEDED and links to new revision.

TA-US-018-AC07 Revision request records reason/message and keeps immutable prior offer for evidence.

TA-US-018-AC08 Accepting a quote does NOT mark flight TICKET_ISSUED, visa approved, hotel booked or funds collected.

TA-US-018-AC09 After acceptance show Awaiting Invoice or Payment Pending; after verified capture and other booking gates show Booking Pending until supplier confirmation. Acceptance never implies payment or booking.

TA-US-018-AC10 Two simultaneous acceptance calls result in one canonical decision; duplicate command returns same accepted outcome.

TA-US-018-AC11 Wrong patient, other agent or unauthorized account receives 403/404 without exposing quote amounts.

TA-US-018-AC12 Out-of-date UI reloads latest quote with clear differences and requires renewed acceptance.

TA-US-018-AC13 Patient receives localized decision confirmation and agent receives actionable notification.

TA-US-018-AC14 Quote rejection or revision does not automatically cancel unrelated services in same travel case.

TA-US-018-AC15 Accepted quote enables invoice issuance (041); no payment is initiated on acceptance. Where a revision supersedes an accepted quote with payment history, preserve original acceptance and handle additional charges/refunds separately.

## TA-US-019 — Pay travel invoice securely through Razorpay

Priority: Must | Actor: Patient

User story As a Patient, I want to pay my accepted travel invoice inside VG Cares, so that I can complete payment securely without paying the agent outside the platform.

Required data / forms: Invoice ID, internal payment attempt ID, Razorpay order/payment IDs, mapping version, amount and currency, capture status, provider event ID, timestamps, receipt.

Dependencies: TA-US-007, 008, 018, 041; existing hospital checkout and server-side Razorpay integration; TA-US-042, 043

Acceptance criteria

TA-US-019-AC01 Given an issued, unpaid invoice and a currently eligible agent, when I select Pay Now, then the server creates or retrieves the correct Razorpay order for the outstanding amount and displays the existing approved checkout experience.

TA-US-019-AC02 The payment is initiated only in VG Cares. External UPI IDs, agent bank instructions, separately issued payment links and cash collection are not supported as travel invoice payment channels.

TA-US-019-AC03 Before creating an order, the server checks patient ownership, current accepted quote, invoice version and payment deadline, permitted currency, live account mapping and payment eligibility. It calculates amount in minor units from the invoice, not client input.

TA-US-019-AC04 Reuse an unresolved order/attempt where permitted. Lock invoice payment initiation across devices; a second click cannot create a second payable obligation. Do not allow retry while a previous attempt is unresolved without checking its provider state.

TA-US-019-AC05 Display only payment methods enabled by Razorpay for the patient and transaction; do not promise support for any card, UPI method, international card or currency not approved.

TA-US-019-AC06 When checkout is closed or abandoned, show unpaid or processing based on verified provider state; allow safe retry only for a definitively failed/expired attempt.

TA-US-019-AC07 An authorization, client success callback, screenshot or agent message alone does not mark the invoice paid. Validate the checkout signature, verify provider order/payment identity, captured amount and currency using trusted server-side records.

TA-US-019-AC08 After authoritative capture is verified, atomically record the payment and mark the invoice Paid once; issue a payment receipt and notify the patient and selected agent. No ticket or hotel confirmation is inferred.

TA-US-019-AC09 Provider webhooks use raw-body signature verification, durable event storage and unique event identifiers. Deduplicate event and business operation separately; tolerate delays and out-of-order events without regressing a verified captured state.

TA-US-019-AC10 If callback or webhook is lost, reconcile with the provider API and display Payment Processing until resolved. Do not ask the patient to pay again merely because the network failed.

TA-US-019-AC11 If the amount, currency, invoice, environment or recipient mapping does not match, quarantine the transaction, prevent fulfilment and route it to financial exception handling (043).

TA-US-019-AC12 If Razorpay confirms capture after quote/invoice expiry, cancellation or eligibility loss, record the actual capture, hold unsafe booking/transfer and create a linked exception. Notify the responsible agent to resolve the commercial obligation through the in-platform refund path; provider/legal exceptions remain controlled under TA-US-043. Never hide or discard a capture.

TA-US-019-AC13 A confirmed duplicate capture must be recorded separately, without duplicated booking or invoice credit. The excess is reserved as a refund obligation and routed for agent-authorized Razorpay refund; if the agent is unavailable or mandated provider rules require an intervention, create TA-US-043 exception without inventing a successful refund.

TA-US-019-AC14 A declined, failed or cancelled checkout leaves invoice unpaid unless a later verified capture proves otherwise; display safe retry/help options without sensitive provider messages.

TA-US-019-AC15 The patient can view invoice, payment reference, status, paid amount, receipt, refunds and remaining net amount. Agent sees only assigned transaction details; financial admin sees permitted reconciliation details.

TA-US-019-AC16 No raw card details, CVV, credentials or full bank information are collected or stored by VG Cares; use the approved Razorpay checkout and secrets management.

TA-US-019-AC17 Payment events are isolated from hospital treatment receipts, insurance payments, VGPay and subscriptions; existing hospital payments continue unchanged.

TA-US-019-AC18 An increased price after capture requires fresh patient acceptance and a separate incremental invoice. A reduced price creates an agent-authorized partial refund request through TA-US-028, not mutation of the original captured payment.

TA-US-019-AC19 Test success, pending, authorization without capture, failed payment, timeout, lost callback, duplicate click, wrong amount, invalid signature, late capture, repeated webhook, out-of-order event and simultaneous payment/cancellation.

## TA-US-020 — Coordinate flight booking externally and record issued ticket

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to coordinate flight booking externally and record issued ticket, so that I can help the patient travel without VG Cares becoming a booking engine.

Required data / forms: airline, issuer, pnr, eticket_number, passenger_manifest, flight_segments, timezone, ticket_document_id, booking_source.

Dependencies: Hospital scheduling, visa status, quote approval, secure documents, change management.

Important negative paths: Ticket not issued, PNR held only, airline cancel, wrong passenger name, timezone shift.

Acceptance criteria

TA-US-020-AC01 Agent receives flight request details including origins, destinations, tentative hospital dates, passengers, accessibility and baggage requirements.

TA-US-020-AC02 Agent searches flights and books only on their own external systems; VG Cares does not display live inventory or call ticket issuance APIs.

TA-US-020-AC03 Agent can submit proposed itinerary as part of quotation but proposed flight is not an issued ticket.

TA-US-020-AC04 Before final paid booking, verify captured payment, approved funding readiness, valid accepted price, confirmed hospital dates and suitable visa/travel authorization for all required travellers. Provisional holds for visa purposes are labeled and do not imply issuance.

TA-US-020-AC05 If proof of itinerary is needed for visa application, allow PROVISIONAL/RESERVATION_HELD with provider hold expiry; do not mark TICKET_ISSUED.

TA-US-020-AC06 Booking record moves BOOKING_NOT_STARTED -> BOOKING_PENDING -> RESERVATION_HELD/TICKET_ISSUED only through allowed transitions.

TA-US-020-AC07 TICKET_ISSUED requires airline/issuer, passenger names, route, UTC+local departure/arrival, PNR, e-ticket number and issuer evidence document.

TA-US-020-AC08 Do not accept booking reference alone as confirmation of ticket issuance; evidence requirement validated by backend.

TA-US-020-AC09 Departure and arrival store local wall time, IANA timezone, offset and corresponding UTC instant where time is unambiguous.

TA-US-020-AC10 Agent-reported modification/cancellation captures supplier reference, reason, fees and revised evidence.

TA-US-020-AC11 If airline changes/cancels flight, record external event manually, notify patient and create structured change flow.

TA-US-020-AC12 Uploaded ticket visible only to patient and selected flight agent; hospital gets minimum arrival facts only with consent.

TA-US-020-AC13 Flight ticket numbers and passport identifiers are masked outside authorized document view.

TA-US-020-AC14 Agent cannot mark request COMPLETED until required issued-ticket/journey evidence is present per completion rule.

TA-US-020-AC15 For payment failure, ticketing failure, PNR expiry or duplicate booking, show pending/failure state, not false success.

TA-US-020-AC16 Changing flight does not automatically alter hotel/visa records; case dependency alerts notify owners for review.

TA-US-020-AC17 Recording RESERVATION_HELD requires a provider reservation identifier and a hold expiry or explicit no-expiry provider designation; mark the reservation as provisional even if a confirmation screenshot is supplied.

TA-US-020-AC18 Changing to TICKET_ISSUED requires attached issued e-ticket/issuer confirmation AND structured airline, passenger, segment, PNR and ticket-number checks; a reference alone or generic itinerary is insufficient.

TA-US-020-AC19 If ticket evidence is missing, malware-pending, belongs to another passenger, has contradictory dates, or is not issued, retain BOOKING_PENDING/RESERVATION_HELD and raise an actionable evidence error.

TA-US-020-AC20 Airline cancellation or reissue claimed as confirmed requires supplier notice or verifiable provider reference plus a new immutable booking version; without proof, show agent-reported pending verification and preserve the last substantiated ticket.

## TA-US-021 — Guide visa assistance and report authority outcome

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to guide visa assistance and report authority outcome, so that I can manage the application journey while recognizing that only the authority grants visas.

Required data / forms: passport_country, visa_destination, application_ref, visa_status, submission_at, decision_date, visa_document_id, source.

Dependencies: Hospital invitation letter, flight dependency, privacy, external authority.

Important negative paths: Denied/delayed visa, invalid passport, authority refusal, reapplication.

Acceptance criteria

TA-US-021-AC01 Agent reviews origin passport country, nationality where required, destination, purpose, expected dates and visa support authorization.

TA-US-021-AC02 Only an approved VISA capability with applicable destination authorization may accept visa service requests.

TA-US-021-AC03 Agent provides country-configured checklist and request for required evidence; does not apply universal immigration rules.

TA-US-021-AC04 Hospital-issued medical invitation letter is offered through authorized document linkage, not blanket hospital access.

TA-US-021-AC05 Visa progresses through DOCUMENTS_PENDING, DOCUMENTS_RECEIVED, APPLICATION_PREPARED, VISA_SUBMITTED, UNDER_REVIEW, VISA_APPROVED/VISA_DENIED/ADDITIONAL_INFO/DELAYED as applicable.

TA-US-021-AC06 Application submission requires lawful agent role, submission date/source and confirmation reference/evidence when available.

TA-US-021-AC07 Visa approval/denial must be recorded as external authority decision with source/evidence; agent cannot claim to grant a visa.

TA-US-021-AC08 Visa status change logs source, UTC recorded time, authority decision date, note and agent identity.

TA-US-021-AC09 APPROVED status alerts linked flight/accommodation tasks to review readiness; it must not automatically buy any ticket.

TA-US-021-AC10 DENIED or DELAYED status highlights hotel/flight non-refundable commitments and triggers change/cancel review, not unconditional automatic cancellation.

TA-US-021-AC11 When patient withdraws document consent, further downloads stop except lawful retention/access pathways.

TA-US-021-AC12 Visa copies and passport scans have stricter scope/retention and are omitted from generic notifications.

TA-US-021-AC13 Incorrect nationality, expired passport, mismatched name, missing invitation letter or unsupported jurisdiction produce actionable task rather than fabricated legal advice.

TA-US-021-AC14 Visa appointment changes and additional-information requests are visible to patient as separate milestones.

TA-US-021-AC15 External delays can leave service open even after quotation accepted; no forced close until an outcome or accepted cancellation.

TA-US-021-AC16 Any reapplication creates a new attempt/version and preserves denial history without overwriting authority decisions.

TA-US-021-AC17 VISA_SUBMITTED requires official application receipt/reference, issuing channel, traveller identity and submitted date; an agent statement without that information remains Preparation / Evidence Pending, not a completed submission.

TA-US-021-AC18 VISA_APPROVED and VISA_DENIED require official decision evidence or verifiable official decision reference for the specific traveller, destination and application; never accept an agent-written PDF alone as an official decision.

TA-US-021-AC19 An agent may report visa delay or Under Review with a dated explanatory note; if claiming an official authority status, record the official source/reference, else display clearly as Agent-Reported and not Authority-Confirmed.

TA-US-021-AC20 Visa readiness is evaluated for each traveller independently; approval evidence for the patient cannot be reused as approval for an attendant.

TA-US-021-AC21 If official evidence contains sensitive passport/visa identifiers, only the authorized patient and selected visa agent may view the original; other affected agents receive minimal travel-readiness flags, not the visa document.

TA-US-021-AC22 Revoked, replaced or disputed visa evidence creates a review/impact event; it does not silently convert the entire travel case to approved or cancel independent bookings.

TA-US-021-AC23 Collect applicable visa service charges through an accepted invoice and verified Razorpay capture before paid work under agreed terms. Visa denial or withdrawal does not guarantee a full refund: distinguish actual permitted non-refundable government fees from unused/undelivered amounts and initiate 028 as eligible.

## TA-US-022 — Coordinate accommodation externally and upload confirmation

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to coordinate accommodation externally and upload confirmation, so that I can help patient and attendants stay near the hospital.

Required data / forms: property_name, property_address, checkin_local_date, checkout_local_date, property_timezone, guest_count, ref, confirmation_document.

Dependencies: Quote, hotel supplier, hospital schedule, refunds.

Important negative paths: No room, shortened/extended treatment, wrong check-in date, accessibility mismatch.

Acceptance criteria

TA-US-022-AC01 Patient stay request captures destination city, hospital reference, expected dates, guests, attendants, budget, accessibility and preferred accommodation type.

TA-US-022-AC02 Agent finds hotels/guesthouses/apartments externally and describes options and cancellation conditions in quote.

TA-US-022-AC03 Quotation approval is not hotel confirmation. Before committing paid/non-refundable stay, verify capture, funding readiness, hospital dates and applicable travel permission; record Pending until supplier confirms.

TA-US-022-AC04 ACCOMMODATION_CONFIRMED requires property legal/display name, address, confirmed check-in/out, guests, supplier booking ref and document evidence.

TA-US-022-AC05 Use property-local IANA timezone and local check-in/check-out calendar dates; do not convert a check-in date into a different day by naïve UTC conversion.

TA-US-022-AC06 An accommodation date extension creates revised quote where extra charges apply and preserves previous confirmation.

TA-US-022-AC07 Agent records room/guest accessibility needs only with consent and avoids disclosing diagnosis.

TA-US-022-AC08 Overlapping duplicate confirmed stay must warn patient; system does not silently cancel either supplier booking.

TA-US-022-AC09 If no room available or price changes after quote approval, agent seeks replacement quote and patient decision.

TA-US-022-AC10 Check-in/checkout completion is reported with source; customer complaints handled through support flow.

TA-US-022-AC11 Hospital treatment date changes trigger affected accommodation review; no automatic reschedule or cancellation.

TA-US-022-AC12 Accommodation cancellation records external supplier policy, penalties and refund link.

TA-US-022-AC13 Agent may manage attendant accommodation independently of patient accommodation within the same approved service request.

TA-US-022-AC14 Patient can view/download hotel confirmation and contact information permitted by privacy policy.

TA-US-022-AC15 ACCOMMODATION_CONFIRMED requires supplier voucher/booking confirmation or a verifiable provider reference with property, guest, check-in/check-out and booked room/service details.

TA-US-022-AC16 A hotel option, enquiry, quotation, reservation request, or agent-only assertion must remain pending and cannot be displayed to the patient as confirmed.

TA-US-022-AC17 Supplier cancellation/extension/modification is shown as completed only after corresponding external confirmation evidence is recorded against the correct booking version.

TA-US-022-AC18 A price/date mismatch between voucher and accepted quote triggers a correction or renewed patient approval before the new terms can be considered accepted.

## TA-US-023 — Arrange airport pickup and local transportation

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to arrange airport pickup and local transportation, so that I can coordinate a reliable transfer based on confirmed travel details.

Required data / forms: pickup_airport, terminal, pickup_at_utc, pickup_tz, dropoff, vehicle, driver_contact, external_ref, leg_status.

Dependencies: Flight confirmation, selected transport agent, notifications.

Important negative paths: Delayed flight, vehicle no-show, terminal mismatch, duplicate leg.

Acceptance criteria

TA-US-023-AC01 Capture origin airport/terminal or pickup location, flight reference, arrival time, drop-off hospital/accommodation and traveller count.

TA-US-023-AC02 Agent records mobility requirements and vehicle class/accessible vehicle needs with minimization.

TA-US-023-AC03 External partner availability and price are handled by agent, not by a VG Cares transport booking API.

TA-US-023-AC04 Accepted quote permits coordination but TRANSPORT_CONFIRMED requires vendor, date/time, pickup/drop-off, vehicle type and confirmation reference.

TA-US-023-AC05 Agent shares driver identity/contact only when operationally confirmed and permitted, with a safe time-limited disclosure period.

TA-US-023-AC06 Pickup local time is tied to airport IANA timezone and UTC instant; flight changes must recalculate local display without altering historical record.

TA-US-023-AC07 If flight delayed/cancelled, agent receives dependency alert and records revised driver/pickup plan.

TA-US-023-AC08 No-show, wrong terminal, driver unavailable, vehicle failure and mobility mismatch have a structured Incident/Change path.

TA-US-023-AC09 Patient can contact assigned agent through service chat; agent can provide revised pickup directions and emergency contact.

TA-US-023-AC10 Pickup status includes REQUESTED, ARRANGING, CONFIRMED, DRIVER_ASSIGNED, EN_ROUTE, COMPLETED, FAILED/CANCELLED (where applicable).

TA-US-023-AC11 Only actual evidence or patient acknowledgement can mark pickup completed, with source identified.

TA-US-023-AC12 Driver/partner should not receive hospital clinical documents or chat history from VG Cares.

TA-US-023-AC13 If patient declines a revised pickup charge, previous booking handling follows supplier terms; no silent charge or reassignment.

TA-US-023-AC14 Agent can record multiple transport legs as separate booking records linked to same service request.

TA-US-023-AC15 TRANSPORT_CONFIRMED requires a provider/vehicle arrangement reference or provider confirmation showing pickup date/time, route, passenger capacity and requested accessibility features.

TA-US-023-AC16 DRIVER_ASSIGNED requires structured driver and vehicle details from the authorized transport provider, but uploading the driver's identity document or live location history is not a default requirement.

TA-US-023-AC17 PICKUP_COMPLETED may use provider trip-completion record or patient acknowledgement; in the absence of either, preserve an Agent-Reported completion indicator and provide a dispute option rather than claiming independent verification.

TA-US-023-AC18 A missed pickup, driver no-show or vendor cancellation must capture agent incident notes and external reference/evidence where available; affected service is not falsely marked completed.

TA-US-023-AC19 Before committing a paid ground transport service, validate applicable captured invoice, funding readiness and confirmed pickup requirements. If flight arrival changes, review cost difference through 026, never collect external payments.

## TA-US-024 — Coordinate non-clinical medical travel support

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to coordinate non-clinical medical travel support, so that I can arrange accessibility and companion services safely.

Required data / forms: support_type, accessibility_needs, supplier_contact, booking_reference, consent_scope, outcome.

Dependencies: Travel service, hospital itinerary, privacy, external supplier.

Important negative paths: Unsafe service claims, unavailable support, unauthorized health disclosure.

Acceptance criteria

TA-US-024-AC01 Medical travel support is explicitly non-clinical and cannot imply medical assessment, treatment or emergency clinical service.

TA-US-024-AC02 Patient may request wheelchair logistics, extra baggage coordination, boarding assistance or non-clinical escort according to agent approved capability.

TA-US-024-AC03 Agent profile shows actual verified services; unsupported requests are declined or routed to new patient-driven selection.

TA-US-024-AC04 Request collects only functional accessibility needs necessary for travel, not broad diagnoses/medical histories.

TA-US-024-AC05 Where a separate clinical escort is legally required, agent must identify an authorized external provider and VG Cares must not claim clinical coverage by default.

TA-US-024-AC06 Quotes show included staff/services, exclusions, safety limitations and applicable booking conditions.

TA-US-024-AC07 Confirmation requires external provider reference, responsible contact, service date/route, evidence and contingency plan.

TA-US-024-AC08 Agent coordinates timing with travel/hospital only using minimum necessary facts and permission.

TA-US-024-AC09 Service failure, inaccessible vehicle, unavailable assistance or medical escalation creates incident and prompt patient notification.

TA-US-024-AC10 Service completion records outcome/source; unprovided support cannot be marked completed.

TA-US-024-AC11 Any required consent for disclosing limited health-related support need is captured distinctly and can be reviewed.

TA-US-024-AC12 All sensitive support fields are excluded from public profile, push preview and general support exports.

TA-US-024-AC13 Alternate agent selection remains patient-controlled; backend does not automatically allocate medical-support vendor.

TA-US-024-AC14 Where a special-assistance service has an independently issued supplier confirmation or credentials requirement, the corresponding proof is required before showing that arrangement as confirmed.

TA-US-024-AC15 Do not require medical diagnosis, photos of the patient or full clinical records as generic evidence; capture only the minimum needed to prove the agreed non-clinical service.

TA-US-024-AC16 Paid non-clinical assistance uses the travel invoice workflow before commitment. Regulated clinical service may not be invoiced under this entitlement.

## TA-US-025 — React safely to hospital treatment and admission date changes

Priority: Must | Actor: Hospital Coordinator

User story As a Hospital Coordinator, I want material treatment or admission-date changes to notify authorized linked travel cases, so that patients and assigned agents can review the travel consequences before making changes.

Required data / forms: hospital_event_id, source_case_id, old/new_date, affected_service_ids, dependency_review_status, delivered_at.

Dependencies: Existing hospital scheduling/medical invitation, notification, change/refund services.

Important negative paths: Repeated event, wrong hospital case, date moved in DST change, late notice.

Acceptance criteria

TA-US-025-AC01 Hospital may publish verified admission/treatment date changes through existing authorized VG Cares event, not free-form agent edits to clinical schedules.

TA-US-025-AC02 Event contains case/hospital reference, old/new date or status, event ID, source and UTC recorded_at without unnecessary clinical detail.

TA-US-025-AC03 System finds only travel services in relevant case dependent on changed dates and creates review tasks rather than booking/cancelling automatically.

TA-US-025-AC04 Patient is notified and can discuss options with relevant selected agents; consent and access scopes remain enforced.

TA-US-025-AC05 Flight, hotel and transport agents receive minimum change context only for their selected services; unrelated agents receive none.

TA-US-025-AC06 Agent assesses supplier reschedule/refund terms, prepares revised quotation where needed, and waits for patient decision.

TA-US-025-AC07 If date is tentative rather than confirmed, the UI must label it as tentative and avoid false booking guarantee.

TA-US-025-AC08 Out-of-order or duplicate hospital events are versioned/deduplicated; older event cannot overwrite a newer confirmed date.

TA-US-025-AC09 Hospital event failure is retryable with outbox; already committed hospital change not lost if agent notification service fails.

TA-US-025-AC10 Patient can view affected services and unresolved financial impacts in one case overview.

TA-US-025-AC11 System does not expose diagnosis, treatment notes or prescription to travel agents through the dependency event.

TA-US-025-AC12 When travel service cannot be modified, patient receives applicable cancellation/alternative paths rather than automatic loss of booking.

TA-US-025-AC13 All changes record source version, affected request IDs, notifications and audit links.

TA-US-025-AC14 Hospital admission/treatment-date changes must use authenticated hospital-system events or an authorized hospital-issued document/reference; Travel Agents may report concerns but cannot create an authoritative hospital date change.

TA-US-025-AC15 Affected agent actions and confirmations retain the original hospital-event ID, effective dates and evidence/review status; no automatic external booking change occurs on notification alone.

## TA-US-026 — Request and approve rescheduling

Priority: Must | Actor: Patient

User story As a Patient, I want to request a travel reschedule and approve its disclosed costs before the agent changes a booking, so that I control the timing and expense.

Required data / forms: change_id, original_booking_version, proposed_datetime, original_datetime, fee_minor, current_quote_id, supplier_ref.

Dependencies: Quotes, bookings, hospital events, dependencies, notifications.

Important negative paths: Rejected revised quote, supplier refuses change, DST ambiguity, two changes at once.

Acceptance criteria

TA-US-026-AC01 Patient initiates structured change request against specific service and current booking/quote, with requested new dates/reason.

TA-US-026-AC02 Agent can also propose change after supplier/hospital event, but patient must explicitly approve new paid terms.

TA-US-026-AC03 Change request stores original booking snapshot, affected service, requested local dates/timezone, reason and timestamp.

TA-US-026-AC04 Agent checks external provider availability, fee/price difference, cancellation conditions and dependent services.

TA-US-026-AC05 A higher reschedule cost requires a revised accepted quote and an incremental VG Cares invoice; any agreed reduction is handled through a Travel Agent-initiated eligible partial Razorpay refund, not an automatic credit or off-platform reimbursement.

TA-US-026-AC06 Patient can accept, reject or request revision of proposed change; timed-out quote must be renewed.

TA-US-026-AC07 Approved change requires external provider action and new evidence before marking supplier booking updated.

TA-US-026-AC08 If external reschedule fails after patient approval, preserve old booking state and show unresolved exception.

TA-US-026-AC09 Unrelated services remain unchanged unless a dependency review explicitly flags them for separate action.

TA-US-026-AC10 Overlapping requests on same booking use optimistic version/state lock; conflict returns 409 rather than double reschedule.

TA-US-026-AC11 Timezones preserve local wall time and true instant through DST; offer ambiguous-time choice if needed.

TA-US-026-AC12 Patient gets localized milestone notifications with original/new dates clearly differentiated.

TA-US-026-AC13 Agent records supplier change reference and breakdown of penalty/fees in original currency.

TA-US-026-AC14 Change request cannot be closed with unresolved refund/charge dispute.

TA-US-026-AC15 A revised flight, stay or transport booking is marked externally confirmed only after current supplier reissue/rebooking evidence is linked to the accepted revision; the original confirmation remains versioned.

TA-US-026-AC16 When the agent cannot obtain rebooking confirmation, preserve the prior external booking state and show Change Pending / Supplier Unconfirmed; do not assert that the requested change took effect.

TA-US-026-AC17 Where a fare difference or cancellation penalty changes, preserve the revised quote terms and patient approval evidence before the agent records final supplier fulfillment.

## TA-US-027 — Cancel an individual travel service with impact disclosure

Priority: Must | Actor: Patient

User story As a Patient, I want to request cancellation of one travel service and see the expected financial impact, so that my selected Travel Agent can perform the external cancellation while I understand any eligible refund.

Required data / forms: cancellation_id, requested_by, reason, policy_snapshot, supplier_confirmed_at, cancellation_evidence, refund_case_id.

Dependencies: Accepted quotation/policy version, external booking evidence, assigned Travel Agent and in-platform agent-owned refund workflow (TA-US-028).

Important negative paths: Nonrefundable fare, double cancel, pending supplier confirmation.

Acceptance criteria

TA-US-027-AC01 Cancellation is structured action against service request; free-text chat does not cancel an external reservation.

TA-US-027-AC02 Before patient confirmation, display affected service, paid amount, booking status, itemized supplier and permitted agent deductions, expected net refund, timing and related-service warnings. Apply accepted policy and law; no arbitrary deduction.

TA-US-027-AC03 Patient may cancel one service without automatically cancelling flight, visa, hotel or transport services belonging to others.

TA-US-027-AC04 Patient confirmation authorizes cancellation; the agent owns actual supplier cancellation and supporting evidence. Request becomes Cancellation Pending until substantiated Cancelled. Supplier-initiated cancellations are recorded without falsely implying patient consent.

TA-US-027-AC05 If no supplier cancellation yet, UI must not claim booking cancelled; display pending and supplier contact timeline.

TA-US-027-AC06 Nonrefundable does not necessarily mean noncancellable. Explain actual supplier options, lawful penalties, available alternatives and dispute entry; do not mark Cancelled until confirmed.

TA-US-027-AC07 Cancellation timestamp UTC, responsible actor, request reason, acknowledgement and supplier reference retained.

TA-US-027-AC08 Evaluate refund eligibility separately from supplier cancellation. The assigned Travel Agent is accountable for refund amount, funding and initiation in VG Cares under TA-US-028. An unpaid invoice is voided only after pending captures are reconciled; no-refund decisions require evidence and permitted policy basis.

TA-US-027-AC09 Previously accepted quote/booking remains preserved as history with cancelled status overlay and evidence.

TA-US-027-AC10 Patient may withdraw a cancellation request only if still pending and agent/supplier permits it.

TA-US-027-AC11 Expired/closed/unauthorized cancellation action returns safe error, preserves existing state and writes attempted access audit.

TA-US-027-AC12 Agent or hospital schedule change can suggest cancellation review, but no silent patient service cancellation occurs.

TA-US-027-AC13 Changes to access/chat follow cancellation state and preservation of refund/dispute channel.

TA-US-027-AC14 Case cannot close while a refund/dispute triggered by cancellation is unresolved.

TA-US-027-AC15 For supplier-booked services, Cancelled requires supplier cancellation acknowledgment, booking reference and applicable penalty evidence. If no supplier commitment exists, record no-booking evidence/attestation and void payment request or initiate eligible refund.

TA-US-027-AC16 If a supplier is unreachable, the patient may submit a cancellation request and agent may mark Supplier Cancellation Pending, but must not assert that the supplier booking is cancelled.

TA-US-027-AC17 Proof and cancellation terms are scoped to the affected service only and must not overwrite unrelated services within the parent Travel Assistance Case.

TA-US-027-AC18 If supplier cancellation evidence is rejected or contradicted by current booking evidence, the cancellation remains under review with safe patient messaging and a complaint escalation path.

TA-US-027-AC19 If payment was captured and no booking or billable work occurred, agent proposes a full refund by default except legally permitted disclosed work charges. Agent-caused non-delivery must not generate an unsupported cancellation penalty. The Travel Agent initiates any due refund in VG Cares; disputes remain available.

TA-US-027-AC20 For time-sensitive supplier deadlines, show deadline in local time and request immediate patient decision; if no response, follow agreed policy and escalation rather than automatically cancelling. Record supplier-initiated cancellation independently.

TA-US-027-AC21 If cancellation and checkout occur together, block further payment initiation, reconcile any capture, and route late capture to 043. Do not cancel unrelated service or duplicate refund.

TA-US-027-AC22 Given the Travel Agent receives a cancellation notice, when they confirm the supplier cancellation, then they must attach the supplier booking reference, cancellation proof, dated terms and itemized deductions before patient-facing Cancelled status.

TA-US-027-AC23 Given the supplier confirms no cancellation charge, when the agent prepares the refund breakdown, then the agent must not enter an unsupported supplier penalty; any disclosed service fee remains separately identified and lawful.

TA-US-027-AC24 Given the hospital changes a medical date, when the Travel Agent sees linked travel bookings, then it presents rebook/cancel options and no cancellation or refund automatically occurs before the applicable authorized decision.

## TA-US-028 — Travel Agent initiates and manages full or partial refunds in VG Cares

Priority: Must | Actor: Travel Agent

User story As an assigned Travel Agent, I want to calculate, fund and initiate a full or partial refund in VG Cares, so that my patient receives the eligible amount through Razorpay and I can manage my contractual refund responsibility end to end.

Required data / forms: refund_case_id, agency/actor identity, original invoice and captured Razorpay payment, service request, reason, accepted policy snapshot, supplier cancellation reference/proof, itemized eligible deductions, current refunded/reserved amounts, proposed amount, funding status, linked transfer/reversal, Razorpay refund reference, outcome and timestamps.

Dependencies: TA-US-019, 027, 041, 042 and 043; authorized Travel Agent membership and approved service agreement; versioned quotation terms, applicable legal rights, Razorpay refund/Route permissions, agent-funded reserve or recovery workflow.

Acceptance criteria

TA-US-028-AC01 Given a captured travel payment, when the assigned Travel Agent opens Refund, create a scoped refund case linked to the original service, accepted quote, invoice, provider payment, booking and cancellation/change event where applicable. Do not create a refund against an unpaid invoice or another agency’s payment.

TA-US-028-AC02 Agent enters a complete breakdown: captured paid amount, supplier deductions, permitted agent charges, tax/fee treatment, previous refunds, outstanding reserved refunds and proposed patient refund. Attach supplier evidence and the accepted terms supporting deductions; platform does not decide the commercial deduction for the agent.

TA-US-028-AC03 For a rate reduction, duplicate charge, undelivered service, supplier cancellation or approved goodwill adjustment, record the correct reason and supporting evidence; a cancellation is not required for every valid refund.

TA-US-028-AC04 Before accepting agent authorization, backend calculates the refundable ceiling in minor currency units from verified capture minus completed and outstanding reserved refunds. Reject zero/negative amount, excess, unauthorized currency and duplicate reservation; disallow cumulative refunds over the captured amount.

TA-US-028-AC05 When the agent changes deductions after the patient saw them, disclose the revised breakdown and obtain patient acknowledgment where contract/law requires it; the agent remains responsible for legally required refunds without arbitrary delay.

TA-US-028-AC06 Only the assigned authorized Travel Agent may initiate the routine refund in its VG Cares dashboard. The platform must not require routine Super Admin approval. Disputed, suspicious, suspended or technically blocked requests enter a controlled exception; Super Admin monitors and escalates but does not silently become commercial refund decision-maker.

TA-US-028-AC07 The Travel Agent may attach supplier cancellation or refund evidence but cannot call Razorpay directly using platform secrets, change provider outcomes or mark Refunded/Completed. External cash, direct transfer, UPI and external refund links are forbidden for patient refunds.

TA-US-028-AC08 At the moment of agent confirmation, validate current agent membership, affected service/tenant, current payment and refund status, policy evidence, available refundable balance, allowed operation, and agent-funded refund/reversal readiness. Reserve the amount transactionally and prevent concurrent double requests.

TA-US-028-AC09 If Razorpay Route requires a linked transfer reversal, the backend submits the provider-approved full/partial reversal tied to the original transfer and records its independent result. A reversal is not itself a successful patient refund or proof of the agent’s bank account being debited.

TA-US-028-AC10 If the linked account lacks available funds, transfer reversal is not allowed, or settlement already occurred, record AWAITING_AGENT_FUNDING with agent as accountable owner. Notify agent of approved replenishment/recovery steps and deadline; do not debit an agent bank account without authorization or fund the routine liability from VG Cares. Escalate overdue obligations to TA-US-043.

TA-US-028-AC11 Given agent authorization, passed validations and provider/funding readiness, VG Cares backend submits the refund securely via the approved Razorpay API on the original captured payment and records the provider refund ID. This technical orchestration does not transfer cancellation decision-making or refund funding ownership to VG Cares.

TA-US-028-AC12 Record immutable agent ID, agency ID, permission context, initiating UI action, amount, reason, timestamp, provider request correlation and idempotency key. If the provider times out or returns unknown, reconcile the original attempt before another submission; repeated button clicks never create duplicate refunds.

TA-US-028-AC13 Refund lifecycle must distinguish REQUESTED, AGENT_AUTHORIZED, AWAITING_AGENT_FUNDING, REVERSAL_PENDING where needed, SUBMITTED, PROCESSING, COMPLETED, FAILED_ACTION_REQUIRED, REJECTED_OR_NO_REFUND_DUE and DISPUTED. Cancellation, supplier refund, reversal and patient refund remain separate records; store every attempt and status event.

TA-US-028-AC14 Only authenticated, reconciled Razorpay status for the linked original payment can mark patient refund COMPLETED. Agent text, uploaded proof, a success toast, a transfer reversal or supplier remittance must not mark a patient refund complete.

TA-US-028-AC15 On refund failure, insufficient funds, provider outage, unsupported method or ambiguous timeout, keep the refund obligation open, show corrective next action to the Travel Agent, notify the patient of an honest pending/failed status, and prevent blind retry. Super Admin receives an exception for oversight, not routine refund approval.

TA-US-028-AC16 Patient may view service, paid amount, allowed deductions, eligible refund, original method, initiation date, Razorpay reference where available, honest provider status and provider-confirmed estimated timing if given. Do not display guaranteed refund date or reveal agent banking credentials.

TA-US-028-AC17 Each partial refund reduces remaining refundable balance; the original invoice and captured payment remain immutable. A full refund results in zero net retained payment, while preserving supplier costs, agent charges and all reversal/settlement histories separately.

TA-US-028-AC18 Travel Agent owns supplier coordination, any supplier recovery, refund funding and patient follow-up. Supplier remittance and patient Razorpay refund are independently tracked; lack of supplier reimbursement does not automatically cancel an otherwise due refund.

TA-US-028-AC19 If supplier reimbursement is pending or an agent cannot fund the refund, preserve supplier-recovery and agent-funding obligation statuses separately, notify the agent, start the configured escalation clock and apply approved restrictions on new work when overdue; protect mandatory consumer rights.

TA-US-028-AC20 Patient can contest deductions, unexplained delay or claimed non-receipt. Super Admin may investigate evidence and involve provider support, but cannot forge provider status or unilaterally change the agent’s policy amount without documented legal/contractual authority.

TA-US-028-AC21 Booking, cancellation, patient capture, transfer, bank settlement, reversal, supplier refund and patient refund are separate states. A parent case cannot close with pending refund, agent funding obligation or blocking dispute.

TA-US-028-AC22 Test full and partial refunds; concurrent/multiple partials; full residual; over-refund; wrong owner; duplicate click and webhook; insufficient funds; settled transfer; blocked reversal; missing supplier evidence; fee dispute; late capture; failed provider refund; delayed callback; agent suspension; chargeback; patient complaint and expired permission.

TA-US-028-AC23 Given a captured payment belonging to Agency A, when an agent from Agency B attempts to open the refund action using a guessed invoice/payment ID, then the API and database deny the action and do not expose financial details.

TA-US-028-AC24 Given a valid refund request, when the agent confirms the amount, then the UI displays the original method, financial deductions, agent funding responsibility and an explicit confirmation action; clicking Cancel creates no provider refund.

TA-US-028-AC25 Given a correctly authorized agent and sufficient funding, when Initiate Refund is confirmed, then one durable refund command is recorded with the agent identity and transmitted to Razorpay via the server, and the UI never displays Completed until provider verification.

TA-US-028-AC26 Given a paid invoice whose agent has been suspended, when the patient has a pending eligible refund, then the system retains a restricted agent-owned refund remediation path or a tracked exceptional case; suspension must not erase the obligation or grant routine refund ownership to Super Admin.

TA-US-028-AC27 Given a failed refund caused by insufficient agent funding, when the agent replenishes funds through a provider-approved method, then an authorized agent may retry after the previous attempt is reconciled; the patient sees the linked attempt history and no duplicate repayment.

TA-US-028-AC28 Given an agency whose commercial refund amount is disputed, when Super Admin reviews the case, then the review may request evidence, enforce permitted protective holds and record an outcome, but does not silently create, change or mark a gateway refund on behalf of the agent.

TA-US-028-AC29 Given a partial refund already completed, when the agent initiates another partial refund, then the system calculates remaining refundable amount from verified financial events and locks it to prevent simultaneous over-refunds.

TA-US-028-AC30 Given a checkout paid inside VG Cares, when an agent tries to record an external cash/UPI refund as completion, then the system rejects the completion claim and requires the supported Razorpay operation and provider confirmation.

TA-US-028-AC31 Given a successful provider refund event, when duplicate/out-of-order webhook events arrive, then the refund is completed only once, the remaining balance is updated once and patient/agent notifications are not duplicated.

TA-US-028-AC32 Given no approved supplier or service cancellation evidence for a claimed non-refundable charge, when an agent submits a deduction, then require an allowed supporting explanation/evidence and block unsupported finalization pending review without erasing the original refund request.

## TA-US-029 — Raise complaints and resolve disputes with controlled access

Priority: Must | Actor: Patient

User story As a Patient, I want to raise and track a complaint about my Travel Agent or service, so that authorized operations staff can investigate unresolved fulfilment, privacy or refund concerns.

Required data / forms: complaint_id, related_object_id, category, severity, evidence, status, owner, resolution.

Dependencies: Audit, chat, agent suspension, refunds, support operations.

Important negative paths: Agent denies issue, repeated complaint, unauthorized staff access.

Acceptance criteria

TA-US-029-AC01 Patient can submit complaint against a specific agent/service/quote/booking/refund with category, description and optional evidence.

TA-US-029-AC02 Complaint creation does not automatically change underlying supplier booking or financial record.

TA-US-029-AC03 Operations ticket has OPEN, IN_REVIEW, WAITING_ON_AGENT, WAITING_ON_PATIENT, RESOLVED, CLOSED statuses and assigned internal handler.

TA-US-029-AC04 Super Admin can access minimum necessary dispute records with documented purpose; support access to sensitive chat is audited and gated.

TA-US-029-AC05 Agent sees only complaint contents relevant to its service, not another agency’s private records.

TA-US-029-AC06 Complaint may place financial/service closure on hold until outcome is recorded.

TA-US-029-AC07 Resolution must capture outcome, reason, evidence, accountable owner and timestamps; communicate to patient and agent as appropriate.

TA-US-029-AC08 Appeal/reopen policies are configurable; resolved case cannot be secretly deleted or changed without history.

TA-US-029-AC09 Abuse reports and threats are routed through safe incident policy; do not expose private patient identity to unrelated staff.

TA-US-029-AC10 Duplicate complaints for same event can be linked without discarding original complaint identity.

TA-US-029-AC11 Patient receives updates and due dates in locale/timezone; notification failure is retried.

TA-US-029-AC12 Operational reports use minimized data and do not export passports or medical documents.

TA-US-029-AC13 Failure to reach agreement produces a recorded unresolved outcome and escalation—not a fabricated refund success.

TA-US-029-AC14 A complaint may contest authenticity, ownership, accuracy or privacy of evidence; the system freezes the disputed evidence version and restricts any unsupported terminal status claims while the review is open.

TA-US-029-AC15 An admin review records what was checked, by whom, and whether the proof was only agent-provided or actually verified with the issuing source; a review cannot retrospectively rewrite the original external event.

## TA-US-030 — Complete travel assistance case and provide feedback

Priority: Must | Actor: Patient

User story As a Patient, I want to close my Travel Assistance Case and provide feedback only after relevant services and financial obligations are resolved, so that my journey history remains accurate.

Required data / forms: case_rollup_status, terminal_children, open_obligations, feedback_rating, review_text, closure_reason.

Dependencies: All child services, refunds, notifications, ratings.

Important negative paths: Pending refund at closure, no completed services, duplicate rating.

Acceptance criteria

TA-US-030-AC01 Case roll-up is server derived from current child requests, not editable by agent or patient client.

TA-US-030-AC02 CASE_ACTIVE remains while any child request, change, cancellation, complaint requiring hold or refund is unresolved.

TA-US-030-AC03 CASE_CLOSED requires every current service request terminal and zero open refund/change/dispute obligations.

TA-US-030-AC04 Historical superseded/replaced requests remain visible but do not independently block closure if obligations are handled.

TA-US-030-AC05 If all services are withdrawn/declined/timed out and no completed services, use unfulfilled/cancelled roll-up instead of falsely completed.

TA-US-030-AC06 Service completion requires type-specific external evidence, not merely agent text update.

TA-US-030-AC07 When eligible, patient receives completed-case summary with each service, documents and financial outcomes.

TA-US-030-AC08 Patient may leave one review per completed eligible service/agency under anti-abuse/moderation rules; cannot review unrelated agency.

TA-US-030-AC09 Ratings are tied to real service history; deletion/moderation rules preserve evidence of decisions.

TA-US-030-AC10 On closure, chat changes to read-only as retention policy specifies; urgent support/disputes follow controlled channel.

TA-US-030-AC11 Authorized admin reopen requires reason, new audit event and owner, not silent status edit.

TA-US-030-AC12 Closed case remains accessible in patient history under retention/consent limits.

TA-US-030-AC13 Closure workers are idempotent and resist a refund being opened concurrently with closure.

TA-US-030-AC14 Notification delivery failure must not falsely roll back case status or produce duplicate feedback requests.

TA-US-030-AC15 Case closure calculates completion only from supported terminal service states and blocking claim states; an evidence-pending critical milestone or unresolved evidence dispute blocks CASE_CLOSED.

TA-US-030-AC16 Closing the case never deletes supporting evidence or prior status versions; records are retained or erased only according to approved retention and legal rights policies.

TA-US-030-AC17 Closure also requires all captured payments allocated or reconciled, no unresolved settlement/reversal exceptions affecting the case, no chargeback requiring hold and no pending refund obligation. A cancelled service can remain financially open.

## TA-US-031 — Receive event-driven notifications and reminders

Priority: Must | Actor: Patient

User story As a Patient, I want to receive notifications when important actions or service/refund statuses change, so that I can respond promptly without opening the app repeatedly.

Required data / forms: event_id, template_key, locale, recipient_id, channel, delivery_status, retry_count, deep_link_ref, read_at.

Dependencies: Email, in-app push service, event outbox, user preferences.

Important negative paths: Email bounce, provider outage, duplicate webhook, cross-tenant deep link.

Acceptance criteria

TA-US-031-AC01 Every critical domain event creates an outbox record transactionally with event_id, actor, recipient role, template key and safe payload.

TA-US-031-AC02 Notify relevant users of onboarding, approval, linked account issues, agent request/decision, chat, quote, invoice issuance, verified capture/failure, booking, visa, stay, transport, cancellation, refund progress/failure, financial exception, complaint, closure and hospital date changes.

TA-US-031-AC03 In-app and email are Phase 1 critical channels; push only where supported/opted in, SMS disabled unless separately configured.

TA-US-031-AC04 Each template identifies intended audience; patient/agent/admin should not receive unrelated other-agency details.

TA-US-031-AC05 Notifications use event-time UTC in storage and recipient-local timezone on presentation; include timezone abbreviation/offset for travel dates.

TA-US-031-AC06 Notifications are localized using versioned templates with safe fallback English; dynamic user content escaped and not automatically machine translated.

TA-US-031-AC07 No passport number, visa identifier, clinical details, bank account, Razorpay Account ID or direct private file URL in email/push preview.

TA-US-031-AC08 Clickable deep link checks login and object access at open time; expired/suspended/replaced recipient sees safe unavailable state.

TA-US-031-AC09 Send worker supports retries, backoff, dedupe and dead-letter escalation; failure never rolls back committed business action.

TA-US-031-AC10 Notification state tracks queued, sent, delivered if provider signal available, failed, read in-app and suppressed by preference.

TA-US-031-AC11 Agent request reminder 12h and timeout 24h are based on request created_at UTC and guarded by current version/state.

TA-US-031-AC12 Quote expiry reminder if configured cannot alter acceptance/expiry guard; no misleading promise of live fare availability.

TA-US-031-AC13 Users can set noncritical preferences/quiet hours but cannot disable security-critical or legally required notices where policy mandates them.

TA-US-031-AC14 Critical events have observable delivery SLA and failed-event operations view with safe redrive controls.

TA-US-031-AC15 External provider webhook/event duplicates yield one logical notification event per recipient/template key.

TA-US-031-AC16 Admin has a read-only notification audit, not an ability to view unredacted private chat in the global queue.

TA-US-031-AC17 Notifications for externally confirmed milestones are queued only after required evidence metadata and the status transition commit in the same transaction; an upload alone triggers at most a neutral review/update alert.

TA-US-031-AC18 Patient notification copy distinguishes Agent-Reported, Evidence Attached and Independently Verified, and never exposes raw documents, passport details or sensitive supplier references in push/email previews.

TA-US-031-AC19 If a previously issued milestone is corrected or disputed, deliver a correction notice with a link to the current state; duplicate notification retries do not re-trigger status changes.

## TA-US-032 — View operational dashboards and immutable audit history

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to view operational dashboards and immutable audit history, so that I can monitor service quality and investigate security or business exceptions.

Required data / forms: audit_event_id, actor_id, role, entity_id, old/new_status, correlation_id, event_at_utc, export_filter.

Dependencies: All service events, audit infrastructure, reporting permissions.

Important negative paths: Cross-tenant export, outdated metrics, logging sensitive payload.

Acceptance criteria

TA-US-032-AC01 Admin dashboard reports agent onboarding funnel, submitted/approved/pending, capability coverage, Razorpay mapping exceptions and active case status.

TA-US-032-AC02 Report selected service types, patient-chosen agent utilization, acceptance/decline/timeout, quote outcomes, booking evidence, refund backlog and complaint metrics.

TA-US-032-AC03 Counts/filters derive from authorized canonical states and have definitions in reporting metadata; avoid double-counting replaced service requests.

TA-US-032-AC04 Every critical mutation has append-only audit entry: actor, role, agency/patient scope, entity ID, operation, state before/after, request correlation, UTC timestamp and reason.

TA-US-032-AC05 Consent grants/withdrawals, document views/downloads, admin review, linked-account mapping and chat support access are separately audited.

TA-US-032-AC06 Exports are access controlled with justification and scope, exclude raw passport/medical/bank data by default, and log export event.

TA-US-032-AC07 Agent reports show only their own agency and service data; patients see only own case history.

TA-US-032-AC08 Performance of audit queries uses indexes, bounded date ranges and cursor pagination; raw audit data not available in anonymous APIs.

TA-US-032-AC09 Logs/audit redact secrets and minimize personal content while preserving accountability and tamper-evidence.

TA-US-032-AC10 Errors can be correlated with event IDs but error traces never contain raw sensitive fields.

TA-US-032-AC11 An invalid manual status edit or database write is blocked by authorization/transition rules and recorded as security signal.

TA-US-032-AC12 Admin can filter integration failures without publishing supplier/Razorpay secrets.

TA-US-032-AC13 Long-lived data retention/erasure changes keep legally required evidence and track deletion decisions.

TA-US-032-AC14 Metrics label external booking evidence as agent-reported unless source-verified. Payment/transfer/refund metrics use verified gateway data and show reconciliation exceptions separately.

TA-US-032-AC15 Audit trail includes immutable evidence_id, evidence_version, source_type, validation result, linked status_event_id, reviewer, UTC timestamps and reason, while excluding raw passport/financial document contents.

TA-US-032-AC16 Evidence access, download, rejection, replacement and legal disposition are logged under scoped permission controls.

TA-US-032-AC17 Display verified invoice, captured payment, transfer, settlement, reversal, refund and chargeback metrics in travel-only finance reporting. Reconcile using 043, not agent-reported payment screenshots.

## TA-US-033 — Enforce role and per-service permissions

Priority: Must | Actor: Platform Security Owner

User story As a Platform Security Owner, I want to enforce role and per-service permissions, so that I can ensure only the correct patient, agency and administrator can access travel data.

Required data / forms: actor_role, agency_membership_id, patient_id, authorization_scope, access_reason, revoked_at.

Dependencies: Existing VG Cares auth, Supabase RLS/backend, file storage, realtime.

Important negative paths: IDOR, forged JWT scope, suspended agent, cross-case access.

Acceptance criteria

TA-US-033-AC01 Role scopes are PUBLIC_APPLICANT, AGENT, PATIENT, SUPER_ADMIN and restricted HOSPITAL integration; anonymous read only of public profiles.

TA-US-033-AC02 Agent access to assigned request, quote, invoice, chat, booking and refund initiation is scoped to exact service request and permitted state; provider-controlled financial completion cannot be manually set by agent.

TA-US-033-AC03 Patient read-write requires record patient_id; agent_id must be chosen explicitly by the patient and is immutable for that assignment.

TA-US-033-AC04 Super Admin access is permissioned by task; sensitive chat/documents require justified support access and audit rather than blanket admin browse.

TA-US-033-AC05 Hospital schedule integration exposes only authorized minimal dates and documents under patient consent.

TA-US-033-AC06 RLS/database policies match backend authorization so bypass via alternative API/query/websocket/storage URL fails.

TA-US-033-AC07 No access to another agency’s service thread or quotation even when two agents belong to one travel case.

TA-US-033-AC08 Protected actions re-check role, object relation and status after every suspension/replacement/consent withdrawal.

TA-US-033-AC09 Cross-tenant guessed IDs return 403/404 with no existence leak; filter/sort inputs cannot bypass tenant scope.

TA-US-033-AC10 Administrative elevation, permissions update and linked-account mapping require audit and independent authorization checks.

TA-US-033-AC11 API uses short-lived validated tokens and rejects missing, expired or wrong audience credentials.

TA-US-033-AC12 Frontend hides denied actions but server remains authoritative; dev tests include direct HTTP and realtime privilege escalation.

TA-US-033-AC13 Agents cannot access unrestricted hospital clinical records, insurer data, VGPay data or unrelated HMS records.

TA-US-033-AC14 All privacy/access audit events have consistent correlation and source timezone-independent UTC timestamps.

TA-US-033-AC15 Only the currently selected service agent, owning patient and explicitly authorized reviewer may upload, read or attach evidence to that service; agent selection alone does not grant unrelated medical documents.

TA-US-033-AC16 Any evidence API, storage download URL, review endpoint or status mutation using another patient/agent/service identifier returns a safe authorization denial and creates no domain transition.

## TA-US-034 — Manage privacy notices, consent, retention and individual rights

Priority: Must | Actor: Privacy Officer

User story As a Privacy Officer, I want to manage lawful notices, consents, disclosure, retention and data-rights workflows, so that the module protects sensitive patient and travel information.

Required data / forms: consent_id, purpose, legal_basis_config, notice_version, category, retention_class, jurisdiction, erasure_request.

Dependencies: DPDPA, GDPR where applicable, security team, legal policy, consent service.

Important negative paths: Withdraw consent during active booking, requests after case close, sensitive data export.

Acceptance criteria

TA-US-034-AC01 Each disclosure to selected agent has explicit specified purpose and service-level categories; no blanket sharing of clinical history.

TA-US-034-AC02 Consent record stores notice/policy version, locale, actor, agency, service, data categories, granted_at UTC and withdrawal history.

TA-US-034-AC03 Patient may view where their data has been shared and can request withdrawal/access/correction/deletion under applicable law.

TA-US-034-AC04 On consent withdrawal stop future optional disclosure immediately; existing contractual/legal retention handled through policy, not silent deletion.

TA-US-034-AC05 Identity documents, visa evidence, accessibility/health-adjacent details and chat attachments use sensitivity classes and separate retention schedule.

TA-US-034-AC06 Legal basis, controller/processor duties, transfer obligations, child data and applicable jurisdiction are determined through approved privacy matrix.

TA-US-034-AC07 India DPDP Act/Rules enforcement is phased; compliance is evaluated against legal obligations effective at launch date, not incorrectly assumed all commenced.

TA-US-034-AC08 GDPR health-related processing, where applicable, requires valid Art. 6 lawful basis and Art. 9 condition with protective measures.

TA-US-034-AC09 International transfers or data processing in EU/UK/other regions require approved contractual safeguards when applicable.

TA-US-034-AC10 Privacy rights requests are routed to responsible team with identity verification, statutory deadline tracking and outcome audit.

TA-US-034-AC11 No fixed retention number is fabricated; production config must contain legal-approved retention policy by category/jurisdiction.

TA-US-034-AC12 Before retention is configured, fail-closed rules prevent uncontrolled automatic purge and public document disclosure.

TA-US-034-AC13 Access to restricted records is logged; removal/anonymization preserves lawful immutable finance/complaint evidence where mandated.

TA-US-034-AC14 Notifications and analytics minimize sensitive identifiers; no medical/personal documents included in global search.

TA-US-034-AC15 Breach detection and escalation follow approved incident procedure with region-specific notification deadlines, not universal hardcoded 72h for all laws.

TA-US-034-AC16 Evidence collection specifies purpose and lawful basis/consent where applicable; original passport/visa/financial records are not sent to unrelated agents merely to prove a milestone.

TA-US-034-AC17 Retention and deletion rules cover each evidence class and audit metadata separately, including deletion/withdrawal requests, preservation obligations and secure expiry of public-facing links.

## TA-US-035 — Encrypt and securely process documents, identity and communications

Priority: Must | Actor: Platform Engineer

User story As a Platform Engineer, I want to encrypt and securely process documents, identity and communications, so that I can protect personal records against unauthorized access or leakage.

Required data / forms: sensitivity_class, encrypted_storage_ref, object_key, signed_link_ttl, kms_key_version, secret_name.

Dependencies: Cloud database/storage, auth, API gateway, provider secret management.

Important negative paths: Leaked URL, malicious attachment, secret in logs, compromised admin session.

Acceptance criteria

TA-US-035-AC01 Enforce HTTPS/TLS for web/API/realtime/storage upload and approved encryption at rest for databases/objects/backups.

TA-US-035-AC02 Keep encryption keys and provider credentials in dedicated secret manager/KMS with access restriction, rotation and non-production isolation.

TA-US-035-AC03 Apply field-level encryption/tokenization to high-risk passports, tax/identity references and provider account mappings where threat assessment calls for it.

TA-US-035-AC04 Password and OTP values must never be stored in reversible plaintext; security logs mask secrets.

TA-US-035-AC05 File scans, MIME sniffing, quotas and short-lived signed URL access are enforced server-side.

TA-US-035-AC06 Prevent XSS, SQL injection, path traversal, SSRF via supplied document URLs, CSRF where relevant and unsafe HTML chat rendering.

TA-US-035-AC07 Protect data in transit from patient to correct selected agent only; support access requires explicit authorization.

TA-US-035-AC08 Storage object keys are not public predictable identifiers; authorization checked before link generation and download.

TA-US-035-AC09 Production backups encrypted, access controlled and tested for restore; audit stays consistent after recovery.

TA-US-035-AC10 Sensitive fields in user-visible notifications are redacted; generic error pages never print stack traces.

TA-US-035-AC11 Rate-limit auth, chat send, profile search, quote send, document download and admin mapping attempts based on threat model.

TA-US-035-AC12 When agency suspended or consent withdrawn, revoke future access to newly requested signed links and deny subsequent download requests.

TA-US-035-AC13 Security regression suite must attempt role escalation, wrong tenant files, forged Account ID, replay and log poisoning.

TA-US-035-AC14 Data hosted in external regions must comply with applicable residency/transfer policy once defined.

TA-US-035-AC15 Evidence upload uses private temporary storage, server-side MIME/content checks, antivirus scanning and finalize-to-private-object only after validation; no evidence file is made directly public.

TA-US-035-AC16 Where applicable, mask passport, bank, ticket and national-ID data in previews/logs/notifications; originals are only retrievable by authorized users using short-lived scoped URLs.

TA-US-035-AC17 Evidence hash, immutable version and object metadata are captured; rejected/quarantined objects cannot be served as proof of a confirmed state.

## TA-US-036 — Use localized experiences and accurate global travel times

Priority: Must | Actor: Patient

User story As a Patient, I want times, dates and travel information displayed accurately in my language and location, so that I can understand international itineraries and service deadlines.

Required data / forms: created_at_utc, scheduled_local, iana_timezone, utc_offset, preferred_locale, ISO currency/country.

Dependencies: Timezone library, translation catalog, provider itineraries, notification templates.

Important negative paths: DST overlap, midnight crossing, non-Latin names, quote expires across zones.

Acceptance criteria

TA-US-036-AC01 All persisted event timestamps use UTC ISO-8601/typed timestamptz; never persist a browser-local timestamp without offset.

TA-US-036-AC02 Date-only fields (hotel check-in) remain local calendar dates with property timezone, not UTC-shifted dates.

TA-US-036-AC03 Flight/transport segments store actual instant plus local scheduled time, IANA timezone and applicable offset at departure/arrival.

TA-US-036-AC04 DST gap/overlap dates are validated; ambiguous local time is resolved using explicit offset or the external supplier timestamp.

TA-US-036-AC05 Patient, agent and admin see same event ordered by UTC but localized display with recognizable timezone/offset.

TA-US-036-AC06 Long-running SLA/quote expiry calculated server-side in UTC; browser timezone clock changes cannot extend deadline.

TA-US-036-AC07 Locale keys cover labels, validation errors, notification templates, system chat events, currencies, pluralization and date formats.

TA-US-036-AC08 Dynamic onboarding forms render localized labels but store stable enum/ISO codes.

TA-US-036-AC09 Free-text patient/agent content is displayed verbatim in original language; any machine translation is opt-in and marked as translation if later added.

TA-US-036-AC10 Right-to-left and long translated strings are supported by responsive UI; no truncation of critical consent/cancellation terms.

TA-US-036-AC11 Accept valid Unicode personal names and addresses while enforcing safe length/normalization; avoid English-only name regex.

TA-US-036-AC12 Locale fallback is English without dropping dynamic values; missing translation keys are observable in QA.

TA-US-036-AC13 ISO country/currency codes and IANA timezone IDs drive localization independent of user display language.

TA-US-036-AC14 Cross-region QA tests include India/Nepal 15-minute offsets, Nairobi, Europe summer/winter DST, leap day and UTC midnight boundary.

TA-US-036-AC15 Users can change preferred locale without changing original accepted terms/version and without resetting draft or quote state.

TA-US-036-AC16 Evidence event time is recorded as a UTC instant with optional original provider local time, IANA timezone and stated offset; original date-only check-in/visa-validity values remain date-only.

TA-US-036-AC17 Evidence descriptors, review outcomes, validation messages and notification templates support locale keys and Unicode filenames without translating official source documents.

## TA-US-037 — Expose versioned secure travel API and data model

Priority: Must | Actor: API Developer

User story As a API Developer, I want to expose versioned secure travel api and data model, so that I can support web/mobile clients without duplicate side effects or brittle migrations.

Required data / forms: ids, version, timestamps, idempotency_key, correlation_id, canonical_status, audit/outbox.

Dependencies: Backend framework, Supabase/DB, existing API clients, auth.

Important negative paths: Schema upgrade, stale mobile app, replay, lost response, provider unavailable.

Acceptance criteria

TA-US-037-AC01 Define versioned APIs for agency, approval, mapping, travel cases, service requests, chat, documents, quotes, invoices, checkout, provider webhooks, transfers, settlements, refunds, exceptions, notifications and audit.

TA-US-037-AC02 Model Agency → capabilities/geographies/mapping versions; case → service requests → quotes/invoices/bookings/chat; invoice → payment attempts/captures → allocations/transfers/settlements/refunds/reversals. Preserve append-only audit/outbox and reconciliation records.

TA-US-037-AC03 Foreign key constraints ensure every request belongs to a patient case and one explicitly selected agency; unique active assignment per case+service.

TA-US-037-AC04 Use optimistic row version or ETag for updates and atomic state transitions; stale client receives 409 VERSION_CONFLICT.

TA-US-037-AC05 All create/send/accept/mapping calls support Idempotency-Key; same key+body returns same result, same key+different body conflicts.

TA-US-037-AC06 Use database transactions for state change + domain event + audit + outbox; asynchronous workers handle email/push/provider checks.

TA-US-037-AC07 API errors follow stable code, HTTP status, safe localized message, correlation ID and field pointer where relevant.

TA-US-037-AC08 400 invalid field, 401 auth, 403 scope, 404 not found, 409 status/version/conflict, 422 evidence/consent and 429 rate limit are defined.

TA-US-037-AC09 Provider unavailability returns safe pending/retry status and correlation ID. Reconcile unknown financial outcomes before any retry; never falsely confirm activation, capture, transfer, refund or booking.

TA-US-037-AC10 Cursor pagination is consistent by timestamp+ID for inbox/search/chat; cap page size and enforce scoped filters.

TA-US-037-AC11 Migrations are reversible where feasible, with indexes, constraints, existing VG Cares service namespace and backward-compatible DTOs.

TA-US-037-AC12 Existing hospital, VGPay, patient appointment, billing and insurer APIs are not changed without explicit contract and regression test.

TA-US-037-AC13 Client must never write protected state or verified source directly to database outside authorized server/RLS function.

TA-US-037-AC14 Provider webhook signatures are verified wherever used; travel-money webhooks remain off Phase 1.

TA-US-037-AC15 Full OpenAPI/DTO schema, migration scripts and source-of-truth state transition tests are delivered with story implementation.

TA-US-037-AC16 Introduce evidence metadata and status-event linkage as additive versioned tables/APIs with role-scoped reads, constraints, immutable event versions and no destructive migrations to existing hospital documents.

TA-US-037-AC17 Every critical transition validates required evidence atomically on the backend (file scan complete, scope, status, request, source type, actor and expected version); otherwise return a localized EVIDENCE_REQUIRED/EVIDENCE_INVALID/EVIDENCE_PENDING error.

TA-US-037-AC18 Evidence create/finalize/review APIs are idempotent and preserve the existing booking/status endpoints for backward compatibility; missing legacy evidence is represented honestly rather than backfilled as verified.

## TA-US-038 — Deliver reliable and measurable travel workflows

Priority: Must | Actor: Platform Operations Engineer

User story As a Platform Operations Engineer, I want measurable and recoverable travel-service workflows, so that patient, agent and payment actions remain reliable under load and failure.

Required data / forms: service_slo, error_rate, p95_latency, event_queue_lag, retried_count, trace_id.

Dependencies: CI/CD, monitoring, load-test fixture, database, notification providers.

Important negative paths: Traffic spikes, queue outage, rollback, duplicate webhook.

Acceptance criteria

TA-US-038-AC01 Search/inbox/chat lists are paginated; no unbounded database query or full patient/agent export in ordinary UI.

TA-US-038-AC02 Initial engineering SLO targets are p95 <= 2 s for filtered list, <= 3 s for detail/quote write, subject to performance baselines and load sign-off.

TA-US-038-AC03 Chat message persistence acknowledges only after commit; realtime recipient visibility target <= 5 s under healthy network, with polling/reconnect fallback.

TA-US-038-AC04 Run load tests with representative agents, cases, service requests, quotes, chat traffic, documents and notification spikes; document dataset and p95/p99.

TA-US-038-AC05 Enforce indexes on scope/status/created_at and geographic capability search; inspect slow queries and avoid N+1 patterns.

TA-US-038-AC06 Outbox/worker retries are bounded with exponential backoff, duplicate suppression, dead-letter review and safe operator redrive.

TA-US-038-AC07 Provider/API timeout leaves workflow in known pending state with correlation ID; client sees retry guidance without ambiguous success.

TA-US-038-AC08 Backups and restore drill cover data, attachments, audit and queue recovery; report measured RPO/RTO to operations.

TA-US-038-AC09 Observability includes structured traces, metrics on transitions, provider checks, rejections, queue lag and API errors with privacy-safe logs.

TA-US-038-AC10 Feature flags gate agent discovery and Razorpay production mapping until eligibility/legal review approved.

TA-US-038-AC11 Rollout has migration compatibility tests, monitored canary/rollback strategy and contract tests for existing hospital workflows.

TA-US-038-AC12 QA must execute positive/negative/accessibility/localization/timezone/security cases and link pass evidence to every US/AC ID.

TA-US-038-AC13 High-severity cross-tenant, funds verification or patient data disclosure failure blocks release regardless of functional completion.

TA-US-038-AC14 Accept/reject concurrency, quote expiry boundary, lost notification, document malware and refund dispute are mandatory end-to-end tests.

TA-US-038-AC15 Exact volume/SLO budgets are implementation baselines requiring performance owner acceptance, not claims about current infrastructure.

TA-US-038-AC16 An evidence-upload/storage/virus-scan outage must leave the business status unchanged; bounded retries and a recoverable pending upload record prevent partial confirmation.

TA-US-038-AC17 Performance and scale tests include attachment finalize latency, multiple concurrent uploads, pagination of evidence history, simultaneous reviewer actions and signed-URL expiry.

## TA-US-039 — Validate all screens and full journeys before deployment

Priority: Must | Actor: QA Engineer

User story As a QA Engineer, I want to validate full Travel Agent journeys and exceptions against approved acceptance criteria, so that the release is demonstrably safe for each stakeholder.

Required data / forms: screen_id, story_id, api_route, workflow_state, test_case_id, owner, validation_result.

Dependencies: Wireframes, code repo, design system, QA matrix, release approvals.

Important negative paths: Missing error screen, bypass consent, misleading payment button, broken old hospital module.

Acceptance criteria

TA-US-039-AC01 Maintain a screen-to-story map for all agent, patient, admin and finance workflows, including invoice, checkout, payment status, transfers, refunds and exceptions; replace outdated off-platform wireframes before sign-off.

TA-US-039-AC02 Screens cover loading/empty/success/error/pending/expired/rejected/review states, not only happy-path screenshots.

TA-US-039-AC03 Agent journey: three-step application -> restricted dashboard -> scoped corrections/partial approval -> readiness and Razorpay mapping -> explicit accepting toggle -> eligible listing. Test single and multi-service applications.

TA-US-039-AC04 Patient journey: create case → select service → discover eligible agent → explicit consent and selection → agent accepts → quotation → patient accepts → travel invoice → in-platform Razorpay payment → trusted capture confirmation. No external agent pay instructions.

TA-US-039-AC05 Fulfillment journey includes real-world flight, visa, accommodation, ground transport and accessibility support confirmation evidence.

TA-US-039-AC06 Exception journey includes rejected quote, agent decline/timeout, replacement, hospital date change, revised quotation, patient cancellation, agent external cancellation, agent-funded full/partial refund within VG Cares, funding failure, dispute and case closure.

TA-US-039-AC07 Super Admin screens show independent agency/service/Razorpay statuses, reasons, evidence, suspension and audit.

TA-US-039-AC08 UI must identify VG Cares as medical travel coordination and payment/refund facilitation channel, not airline issuer, hotel supplier, visa authority or commercial owner of agent cancellations/refunds. The agent takes responsibility for travel-service refunds; Razorpay processes permitted payment and refund transactions.

TA-US-039-AC09 Use existing VG Cares design system and authentication patterns; new mobile/web pages follow existing accessibility conventions.

TA-US-039-AC10 Every user story has backend contract, UI/state, database/migration, notification, authorization and QA evidence or explicit Not Applicable rationale.

TA-US-039-AC11 All user-facing actions are accessible via keyboard/screen reader and error messages identify corrective action.

TA-US-039-AC12 Critical flow survives browser refresh, mobile reconnect, repeated submit and expired credentials with consistent result.

TA-US-039-AC13 Compliance and Razorpay commercial release gates are signed off before live onboarding; unresolved gates stay disabled via configuration.

TA-US-039-AC14 Publish test report and remaining approved deviations with owner; no silent changes to confirmed business decisions.

TA-US-039-AC15 QA must execute each evidence rule in Annex C for positive, missing, invalid, wrong-owner, expired, duplicate, conflict, provider-disagreement and privacy-withdrawal scenarios.

TA-US-039-AC16 Release evidence includes traceability from every mandatory status transition to evidence validation, notification timing, audit record and restricted document download.

TA-US-039-AC17 Production acceptance must confirm that updated screens and APIs distinguish agent-provided evidence from independent issuer verification.

TA-US-039-AC18 QA tests minimum core submission, no hidden required fields, draft resume, contact reuse, exact coverage, service-specific activation and missing optional capabilities. Measure completion/abandonment with privacy-safe telemetry; 4–7 minutes is a target only.

TA-US-039-AC19 End-to-end QA must cover captured/failed/late patient payment, transfer and settlement failure, Travel Agent-authorized full/partial refund inside VG Cares, agent funding deficiency, refund reversal failure, chargeback and reconciliation with no routine Super Admin approval.

TA-US-039-AC20 Given agent-initiated refund requirements are implemented, when QA tests the refund journey, then it must verify the agent alone owns the refund action, VG Cares backend performs provider calls and Super Admin has no ordinary Refund action.

TA-US-039-AC21 Given a complete cancellation and refund request, when QA tests refusal, missing funds, failed reversal, duplicated refund submission and disputed deduction, then the agent obligation remains visible with accurate patient status, audit events and escalations.

## TA-US-040 — Maintain evidence-backed status transitions and source provenance

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want critical external booking and cancellation milestones to have accepted evidence and clear verification labels, so that my patient sees reliable information and my actions are auditable.

Required data / forms: evidence_id, request_id, subject_type, subject_id, status_event_id, evidence_type, issuer_source, external_reference, issuer_event_time, file_object_id, evidence_validation_status, review_status, review_reason, version, uploader_id, created_at_utc, retention_class.

Dependencies: Agent document upload, chat/file permissions, status machines, hospital invitation dates, notifications, audit, case closure, data privacy, dispute handling.

Important negative paths: Missing proof, forged document, wrong passenger, unsupported reference, malware, scan pending, duplicate transition, wrong tenant, stale state, replacement agent, evidence dispute, data-erasure conflict.

Acceptance criteria

TA-US-040-AC01 Define three evidence levels: E0 Operational Note (not required), E1 Conditional/Structured Evidence and E2 Mandatory Issuer/Transaction Evidence, configured per service transition according to Annex C.

TA-US-040-AC02 Record source, subject/service, uploader, exact related status event, evidence version, UTC event time, original issuer-local time if provided, validation result, optional official reference and linked private file.

TA-US-040-AC03 Accept evidence as an uploaded document or a configured structured official/provider reference; generic free-text remarks alone never satisfy E2, except a documented proof type explicitly approved in Annex C.

TA-US-040-AC04 Keep evidence lifecycle separate from service, booking, visa, payment and refund statuses; attaching proof does not itself advance any business status.

TA-US-040-AC05 Support EVIDENCE_PENDING_UPLOAD, EVIDENCE_SCANNING, EVIDENCE_ACCEPTED, EVIDENCE_REJECTED and EVIDENCE_SUPERSEDED as evidence processing states, not new booking statuses.

TA-US-040-AC06 Default to Agent-Reported / Evidence Attached when no independent provider integration or issuer-side check exists; only show Source-Verified when there is actual verified source proof with recorded verifier and method.

TA-US-040-AC07 Present conditional requirements before agent submits status, showing permitted proof types and the reason supporting evidence is needed.

TA-US-040-AC08 For E2 transitions, backend rejects missing, unscanned, malformed, wrong-subject, unsupported, expired or non-authorized evidence before status and notification are committed.

TA-US-040-AC09 For missing evidence, allow a nonterminal draft/pending action (using existing pending states), preserve current substantiated business state and show a meaningful next step.

TA-US-040-AC10 Each proof is linked to exactly the correct service request and subject; flight ticket evidence for a different traveller or visa decision for an attendant cannot be reused as another traveller's approval.

TA-US-040-AC11 An agent cannot alter a hospital-issued invitation letter or authoritative hospital event; hospital source records are referenced from existing approved hospital workflows.

TA-US-040-AC12 Reviewers can Accept as Record Evidence, Request Clarification, Reject, or mark Source-Verified only with documented independent validation; reviewers do not mutate issuer data.

TA-US-040-AC13 Retain immutable versions and an audit chain for status, evidence, review and correction; correction creates a new version and cannot silently erase the old history.

TA-US-040-AC14 When corrected evidence invalidates a prior milestone, flag affected dependent services for review and notify authorized users without automatically cancelling externally booked arrangements.

TA-US-040-AC15 Authorized patients can open relevant evidence and raise an evidence discrepancy; assigned agents see only proof needed for their own service, with Super Admin access controlled and audited.

TA-US-040-AC16 Evidence download links are private, time-limited and access-checked on issuance; attachment bodies are encrypted and sensitive identifiers masked in previews/logs/notifications.

TA-US-040-AC17 File upload handles MIME/size checks, malware scanning, hash capture, content moderation rules and stable idempotency keys; failed upload keeps the original business state.

TA-US-040-AC18 Reference-based evidence requires configurable issuer name, reference type, source URL where supported, and subject/time matching; no automated network verification is inferred unless integration exists.

TA-US-040-AC19 When evidence is disputed, freeze disputed versions, create a review task, and prevent automatic case closure when the disputed status is blocking.

TA-US-040-AC20 Support in-app/email notifications on substantiated milestone changes and separate neutral alerts for evidence rejections or missing proof; delivery errors do not undo a committed valid status.

TA-US-040-AC21 Maintain UTC storage for evidence, review and official decision timestamps; date-only visa validity or hotel stay fields must not shift across time zones.

TA-US-040-AC22 Localize evidence labels, error messages, and review text with secure fallback while never automatically translating official source documents.

TA-US-040-AC23 Provide pagination, filtering by evidence type/status/service/date, accessible controls, performance instrumentation and safe legacy handling of status records created before this feature.

TA-US-040-AC24 Regression covers onboarding, Razorpay invoice/payment/transfer/refund, medical billing, hospital documents, chat, quotes, booking changes and evidence without adding supplier inventory or automatic agent assignment.

TA-US-040-AC25 For payment captured, transfer, settlement, reversal and refund completion, mandatory evidence is trusted Razorpay provider data linked to the original transaction and environment. Agent uploads or reviewer acceptance cannot satisfy provider-controlled financial completion.

## TA-US-041 — Issue a travel-service invoice against an accepted quotation

Priority: Must | Actor: Travel Agent

User story As a Travel Agent, I want to issue an invoice after the patient accepts my quotation, so that the patient can review and pay the exact agreed amount in VG Cares.

Required data / forms: Invoice number, service request, accepted quote/version, issuer legal name and applicable tax ID, patient billing details as necessary, currency, line items, discounts, taxes, gross total, eligible prior credit, due amount, due date, applicable policy, status.

Dependencies: TA-US-007, 008, 017, 018; invoice numbering and tax policy; TA-US-019

Acceptance criteria

TA-US-041-AC01 Given a current accepted quote, when the assigned payment-ready agent issues an invoice, then create one immutable issued invoice for the approved amount and display it to the correct patient.

TA-US-041-AC02 Only the assigned agent may issue its own invoice. Verify approved service, eligibility, exact accepted version, quote and invoice validity and no unresolved conflicting payment or cancellation.

TA-US-041-AC03 Invoice shows unique number, date, lawful issuer, approved agent, service, line items, taxes, total, currency, due date, accepted cancellation/refund policy and the required VG Cares Razorpay checkout. Tax/credit-note requirements follow approved jurisdiction rules.

TA-US-041-AC04 Amounts are calculated by server in minor units; invoice cannot exceed the accepted amount, change approved fees or include unrelated services. The patient cannot edit amounts.

TA-US-041-AC05 MVP default: one invoice per accepted service/agent obligation; no combined multi-agent checkout or instalments. Additional approved price differences use a distinct linked incremental invoice.

TA-US-041-AC06 Invoice state is Draft, Issued/Unpaid, Processing, Paid, Void or Expired; partial/full refund is a separate financial overlay. An issued invoice is read-only; corrections create a linked replacement or credit record under tax rules.

TA-US-041-AC07 When a quote is revised before payment, void the old unpaid invoice only after confirming there is no unresolved provider attempt; issue new invoice only after renewed acceptance.

TA-US-041-AC08 If a new price is agreed after payment, preserve original captured transaction; invoice only the positive difference or initiate partial refund for a negative difference. Do not collect twice.

TA-US-041-AC09 If the quotation or invoice expires before checkout, disable Pay Now and offer re-quote; if expiry occurs during checkout, handle authoritative late capture under 043.

TA-US-041-AC10 Generate downloadable invoice using the approved numbering and legal/tax format. Receipt is generated only following verified capture; never imply invoice issuance equals payment.

TA-US-041-AC11 The invoice is visible only to the patient, issuing agent and authorized financial operations. Do not embed any personal UPI ID, external payment link, cash request or off-agent-initiated in-platform refund instruction.

TA-US-041-AC12 Notify patient once on issuance, correction or void; agent can see pending/paid invoice status without editing payment state.

TA-US-041-AC13 For duplicate issue requests or concurrent quote revision, enforce one canonical active invoice per obligation and reject stale versions. Preserve history and audit.

TA-US-041-AC14 Test valid, expired, superseded, unauthorized, invalid amount, duplicate invoice, concurrent cancel/pay, price increase/decrease, zero balance and download permissions.

## TA-US-042 — Route captured travel payments and monitor agent settlement

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to view and reconcile Razorpay routing and settlement to each verified Travel Agent, so that transfers, bank settlement and refund-funding liabilities remain traceable without making VG Cares the travel-service merchant of record by assumption.

Required data / forms: Payment ID, invoice ID, linked account mapping version, recipient ID, allocated amount, transfer ID, settlement ID/status, bank-reference fields where permitted, fee/commission breakdown, reversal amount, provider timestamps.

Dependencies: TA-US-007, 008, 019 and 041; permitted Razorpay Route setup; agreed payment collection, linked-account beneficiary, settlement and refund recovery mechanisms. Legal/commercial roles must be explicitly approved; they are not implied by the UI.

Acceptance criteria

TA-US-042-AC01 Given a verified capture and valid live linked-account mapping, when the payment routing operation is eligible, then create or confirm the configured Razorpay Route allocation to the immutable recipient and record the provider result.

TA-US-042-AC02 Reuse the approved hospital-style architecture but validate travel-service underwriting, fees, tax, currency, agent country and account eligibility before production. No unsupported cross-border settlement or off-platform fallback.

TA-US-042-AC03 Capture, routing and settlement are separate; an invoice can be Paid while transfer is Pending or settlement Unsettled. Display these distinctions on agent and admin dashboards.

TA-US-042-AC04 Use server-calculated allocations, permitted fees and any explicitly approved platform commission. No commission deduction by default unless commercial and tax rules are approved; allocations cannot exceed available capture.

TA-US-042-AC05 Protect against multiple transfer attempts through immutable allocation ID, atomic uniqueness, provider idempotency where supported, and reconciliation before retrying uncertain outcomes.

TA-US-042-AC06 Before transfer, check payment authenticity, recipient/environment, permitted holds, and pending refunds. Never silently reassign money to a new agent mapping. Refund funding and transfer reversal remain linked to the original transaction and are driven by the Travel Agent’s refund obligation.

TA-US-042-AC07 When transfer or settlement is confirmed by verified provider response/event, update the matching state and transaction reference. A successful transfer does not prove settlement to bank.

TA-US-042-AC08 Failure, pending, restricted account or insufficient balance creates a financial exception, alerts operations and never changes the patient capture to Failed.

TA-US-042-AC09 Maintain agent working-capital/booking readiness rule: with verified payment and valid travel gates, proceed only under the approved funding model. Do not promise instant bank settlement or guaranteed fares.

TA-US-042-AC10 If an agent is suspended after capture, freeze new checkout and unsafe transfers as allowed; preserve bookings, financial records, support and refund obligations. No silent reassignment of funds.

TA-US-042-AC11 Agent views its own gross payment, applicable fees, transfers, bank settlement, held balances, reversal/refund and its outstanding funding obligations; Super Admin sees reconciled provider status and exceptions without taking ownership of refunds or accessing full bank/card data.

TA-US-042-AC12 Test wrong linked ID, test/live mismatch, duplicate transfer, provider timeout, transfer failure, delayed settlement, account restriction, price change, refund before transfer and refund after settlement.

## TA-US-043 — Reconcile travel transactions and resolve financial exceptions

Priority: Must | Actor: Super Admin

User story As a Super Admin, I want to monitor and investigate travel payment, settlement and refund exceptions, so that transactions remain auditable and accountable to the responsible Travel Agent without shifting routine refund responsibility to VG Cares.

Required data / forms: Exception ID, type, invoice/payment/transfer/refund IDs, expected vs observed amount/currency/status, evidence, owner, due date, resolution, authorization and audit events.

Dependencies: TA-US-019, 028, 041, 042; permitted financial/complaint access; Razorpay reports; approved agent liability, funds recovery, chargeback and exceptional intervention rules.

Acceptance criteria

TA-US-043-AC01 Create a financial exception for unknown/late capture, duplicate charge, amount mismatch, failed or stale transfer, insufficient refund funds, refund failure, settlement mismatch, chargeback or restricted recipient.

TA-US-043-AC02 Exception queue shows case, invoice, agent, patient-safe identifier, provider references, amount, severity, age, assigned owner, next action and due time. No raw card or KYC data.

TA-US-043-AC03 Compare gateway orders, captured payments, transfers, settlements, reversals and refunds with internal records using provider APIs/reports. Reconciliation results are recorded with source, time and differences.

TA-US-043-AC04 A late capture after expiry/cancellation is recorded, unsafe fulfilment blocked and the responsible agent notified for reacceptance or an agent-initiated in-platform refund. If agent unavailable or legal/provider intervention mandated, open an exceptional operations case; never silently move money or claim an automatic refund.

TA-US-043-AC05 Confirmed duplicate captures generate a separate excess-refund obligation for the responsible Travel Agent and must not fund duplicate service delivery. The agent initiates the matching Razorpay refund; any inability or unresponsiveness is escalated without fabricating completion.

TA-US-043-AC06 If the agent lacks refund funds, assign the financial exception to the agent as accountable obligor, record amount, deadline and approved funding/recovery route, and monitor follow-up. Finance/Super Admin may restrict new transactions and escalate; VG Cares does not automatically pay using its own funds. Legal or payment-provider overrides require documented approval.

TA-US-043-AC07 Routine refunds are agent-authorized with no ordinary Super Admin approval. Admin reviews only complaints, suspected fraud, policy disputes, provider holds, obligations overdue or exceptions requiring a documented separate authority; admin must not alter accepted supplier terms or bypass provider/funding rules.

TA-US-043-AC08 For a chargeback/dispute, record provider dispute reference, evidence deadline, disputed amount and holds; respond via authorized provider workflow and prevent double refund while liability is uncertain.

TA-US-043-AC09 Only verified provider status can reconcile financial completion. Manual corrections are append-only adjustment entries with reason, evidence and approval; never overwrite original capture, transfer or refund history.

TA-US-043-AC10 Reconcile unknown provider operations before retry; track the agent-owned outstanding obligation until completed Razorpay refund, valid documented no-refund outcome or legally approved resolution. Close a financial exception only with verified records and outstanding actions assigned or discharged.

TA-US-043-AC11 Keep separate reporting for travel, hospital, insurance, subscriptions and VGPay. Travel report includes captured payments, transfers, settlements, agent balances/funding obligations, supplier reimbursements where recorded, reversal, successful/pending refunds, payment-provider fees, chargebacks and unresolved liability.

TA-US-043-AC12 Scheduled, provider-event and on-demand reconciliation checks must alert Super Admin and accountable Travel Agent for stale refund failures or funding obligations, with restricted masked exports and audited support access.

TA-US-043-AC13 Test out-of-order events, missing webhook, settlement mismatch, reversal failure, duplicate refund, chargeback, unauthorized approval, stale exception and concurrent resolution.

TA-US-043-AC14 Given refund funding is blocked, when financial operations open the exception, then the responsible Travel Agent, remaining amount, approved funding path, contractual deadline and communication history are visible and auditable.

TA-US-043-AC15 Given an agent has an overdue refund obligation, when the SLA passes, then configurable restrictions may prevent new bookings or checkout while preserving existing customer access, cancellation duties and legal redress.

TA-US-043-AC16 Given a complaint about unreasonable agent deductions, when Super Admin investigates, then the findings record accepted quote terms, supplier evidence, agent reply and relevant legal rules; the platform does not invent a supplier refund or override Razorpay status.

TA-US-043-AC17 Given the platform is legally or contractually required to intervene beyond agent authorization, when an exception occurs, then execution is blocked unless an approved exception owner, documented source of authority and funding source exist; this does not convert ordinary refunds into Super Admin-managed activity.

TA-US-043-AC18 Given a provider confirms a customer refund but transfer reversal remains pending, when reconciliation runs, then refund and reversal remain separate with independent completion status and the agent recovery obligation is tracked.

TA-US-043-AC19 Given a permitted agent recovery mechanism has been configured, when finance uses it, then only explicitly authorized balance/hold or reserve operations may execute; no guessed debit from a completed bank settlement or arbitrary withholding.

# Appendix B. Amendment replacing TA-US-001 / TA-US-002 authentication requirements

Status: Latest user-confirmed product decision of 19 November 2026. This section supersedes every older V7 email OTP, mobile OTP, OTP field, OTP retry and password-only onboarding step. The updated original story titles and statements below are authoritative for development.

## TA-US-001 — Begin Travel Agent registration with an email address

As a Travel Agent Applicant, I want to begin registration by submitting my email address, so that VG Cares can verify my email ownership before granting onboarding access.

AC01 Public Join as Travel Agent must be available without a Super Admin invitation.

AC02 Initial unauthenticated collection must include email, applicable policy acknowledgement and anti-abuse protection; full applicant details are collected after email-login access.

AC03 When a valid new email is submitted, the system must create or recover one pending applicant intent and send an email verification link.

AC04 The public confirmation must not reveal unrelated account existence or private profile details.

AC05 Invalid email format must trigger actionable inline validation and no verification link is created.

AC06 Simultaneous or repeated register requests must not create duplicate applicant identities.

AC07 Verification-link delivery failure must permit controlled resend without leaking tokens.

AC08 Verified email remains primary registered login contact; changing it triggers fresh verification.

AC09 Following successful secure login, Step 1 collects Individual/Agency, legal/contact details and country/city, with agency fields conditional.

AC10 Initial data fields do not include OTP, compulsory bank details, logo, biography or irrelevant service forms.

AC11 Invalid international mobile formatting and city/country combinations are rejected; mobile remains an unverified contact.

AC12 The three main onboarding stages must support draft-save, resume, review and required-field correction.

AC13 A draft applicant must not be publicly discoverable or receive patient requests.

AC14 All registration/authentication events must be correlated and auditable without token disclosure.

AC15 Verified email, applicant status, agency approval and operational activation must be independent records.

AC16 For an already-registered applicant, the safe sign-in/recovery path is presented without duplicate registration.

## TA-US-002 — Verify email and access onboarding using a secure emailed login link

As a Travel Agent Applicant, I want to verify my email address and then open a separate secure login link, so that I can complete onboarding without OTP verification.

AC01 Verification email must contain a time-limited single-use purpose-scoped URL sent to the submitted email address.

AC02 The server must reject an invalid, expired, revoked or consumed verification token.

AC03 Successful verification must record verified_at UTC once with method EMAIL_LINK and audit event.

AC04 Immediately after successful verification, the system must issue a separate login link to that verified email.

AC05 A login link must be purpose-scoped, time-limited, single-use and bound to the verified applicant identity.

AC06 Successful login link redemption must create an authenticated applicant session and route to the saved onboarding step.

AC07 Authentication must not equate to agency or service approval and must not unlock patient data.

AC08 Expired/missing/reused login links must not open protected applicant or agency screens.

AC09 The UI must provide controlled resend of verification and login links using safe anti-enumeration messages.

AC10 Concurrent link redemptions must have at most one successful login/verification outcome per token.

AC11 Changing the email must revoke outstanding tokens and require new verification.

AC12 The flow must not display email OTP, mobile OTP, OTP timer or OTP input fields.

AC13 Stored contact number must not be presented as phone-verified without a separate approved method.

AC14 Auth events must not log raw tokens or secret URLs and must be rate limited.

AC15 Suspended/deactivated agency sessions may access only explicitly permitted support/refund remediation paths.

AC16 The system must explain safe link reissue when a link opens on another device or is consumed, without bypassing token rules.

AC17 Previous draft data must remain available to the authenticated applicant after refresh/reconnect.

AC18 Subsequent login policy and exact token expiry are configuration decisions documented in OD-01/OD-02, not fixed in this BRD.

## Universal acceptance controls – V7 source (UAC-01 to UAC-18)

UAC-01 — UTC and timezone: Persist created/updated/decision/expiry timestamps as UTC instants; display in recipient local timezone; schedule dates retain relevant IANA timezone and local wall date; server calculates SLA/expiry.

UAC-02 — DST and regional boundaries: Test UTC midnight, non-hour offsets (Asia/Kathmandu), DST gaps/overlaps (Europe), leap-day, long-haul arrival next day and date-only check-in without unintended day shift.

UAC-03 — Localization: All UI copy/validation/notification event templates use versioned locale keys with English fallback; stable ISO/enums stored; Unicode names and localized formats supported.

UAC-04 — Data privacy: Collect only requested service data; consent and purpose recorded before agent disclosure; no clinical record access by default; privacy rights/retention applied where relevant.

UAC-05 — Regulatory launch control: Apply approved India DPDP phase-effective policy and GDPR rules only where applicable; no unsupported claims of compliance or universal country/legal document lists.

UAC-06 — Transport/storage encryption: TLS in transit; encrypted database/object/backups; server-side key management; restricted signed file access; credentials not logged.

UAC-07 — RBAC / RLS: Enforce actor + tenant + request + service scope in client/API/database/realtime/storage; unauthorized ID guesses and token privilege escalation denied.

UAC-08 — Audit trails: Create immutable domain and access records including actor, role, old/new state, UTC time, reason and correlation, with personal content minimized.

UAC-09 — Errors and retry: Use deterministic HTTP/error codes, safe localized message, field pointer/correlation, optimistic concurrency and idempotent mutation endpoints.

UAC-10 — Schema and APIs: Version DTOs, validate every input server-side, enforce constraints, and test migrations/backward compatibility against existing patients/hospitals.

UAC-11 — Performance: Paginate/filter by server, index role/status/time queries, rate-limit sensitive actions, run load tests and instrument SLO/error metrics.

UAC-12 — Failure and negative cases: Verify missing/duplicate/invalid/expired inputs, network loss, provider outage, concurrent updates, repeated delivery, stale auth and malicious payload.

UAC-13 — Integration and independence: Reuse approved hospital Razorpay components without changing medical payment records. Travel invoices, payments, transfers, refunds and booking records remain separately scoped. No live supplier APIs or automatic agent allocation.

UAC-14 — Notifications: Enqueue authorized, minimized event alerts via outbox; localize dates/text; retry safely; verify correct recipient and no duplicate notice.

UAC-15 — Accessibility and states: Provide loading/empty/invalid/pending/terminal states; screen-reader labels, keyboard access, clear corrective guidance and refresh recovery.

UAC-16 — Evidence-backed status accuracy: For critical externally reported milestones, apply the E0/E1/E2 matrix in Annex C; do not promote a terminal/confirmed business status without allowed proof verified by the backend.

UAC-17 — Evidence provenance and review: Keep agent-reported/attached/reviewed/source-verified distinct; use immutable evidence/status event linkage, encrypted scoped storage, retention rules, safe corrections and auditable reviewer decisions.

UAC-18 — Evidence failure and lifecycle: On upload/scan/reference failure or discrepancy, preserve the last substantiated state; send safe, localized actionable errors and notifications; test replay, concurrency, identity mismatch, revocation and legacy records.
