# VGCares Global – Complete TPA & Insurance Coordination Workflow

Revised Business Workflow | Version 1.2 | 1 December 2026 | For Product Owner Review and Approval

# 1. Business objective

VGCares Global will facilitate insurance coordination between Patients, Hospitals, Third-Party Administrators (TPAs) and Insurance Companies.

The platform will provide TPA Self-Registration and Login, while insurance companies will remain in the system directory without requiring a separate portal.

**Overall business model**

| **Party** | **Role** |
| --- | --- |
| Patient | Selects hospital, gives payment preference and insurer/policy information |
| Hospital | Creates quotation, submits pre-authorization and manages billing |
| TPA | Self-registers, establishes affiliations and handles authorized cases |
| Super Admin | Verifies TPAs, connections and system access |

The platform will support two insurance processing models:

| **Processing model** | **Description** |
| --- | --- |
| TPA-managed | The authorized TPA handles the case through the VGCares TPA workspace and coordinates insurer decisions as permitted. |
| Direct Insurer | The Hospital Insurance Desk coordinates with the insurance company externally and records verified updates in VGCares. |

The important revised rule is:

**Consultation → Patient Payment Preference → Insurance Information (if Cashless) → Hospital Treatment Quotation → Patient Review → Applicable Insurance/Payment Processing.**

# 2. Workflow A – TPA Self-Registration and Super Admin Approval

**Actors:** TPA Representative, Super Admin

![Flowchart of Workflow A](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-01.png)

**Description:** An existing TPA independently registers through VGCares. It provides its legal name, registration details, country, authorized representative's name, designation, official email and phone number. Following email verification, the application goes to Super Admin for regulatory, identity and representative-authority checks.

On approval, the TPA can log in to a restricted workspace. It does not yet receive patient cases.

**Business reasoning:** Self-registration simplifies participation while keeping access controlled. A TPA's regulatory registration and insurer authorization already exist outside VGCares; registration on the platform does not create either.

**Outcome:** Approved TPA organization with restricted portal access.

# 3. Workflow B – Hospital–TPA–Insurer Affiliation

**Actors:** Hospital Admin, TPA Admin, Super Admin

![Flowchart of Workflow B](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-02.png)

**Description:** Either Hospital Admin or an approved TPA can request a connection. The request identifies the hospital, insurer, TPA, permitted services and supporting network/authorization evidence.

The hospital confirms the arrangement; the TPA acknowledges participation. Super Admin performs the final verification and activates the relevant processing route.

**Business reasoning:** A hospital–TPA relationship must not automatically authorize every insurance company's cases. The connection must correspond to the insurer's actual TPA appointment and the hospital's applicable network arrangement.

**Outcome:** Active Hospital–Insurer–TPA route for eligible policies and services.

# 4. Workflow C – Direct Insurer Connection (No TPA)

**Actors:** Hospital Admin, Super Admin, Hospital Insurance Desk

![Flowchart of Workflow C](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-03.png)

**Description:** Where an insurer manages the applicable policy directly, the hospital requests a Direct Insurer connection. Super Admin verifies the relationship and activates it. No insurer login or TPA login is necessary for this route.

**Business reasoning:** Not every insurance policy is administered by a TPA. The Hospital Insurance Desk must be able to coordinate through an authorized external channel without assigning the case to an unrelated TPA.

**Outcome:** Verified Hospital–Insurer direct-processing route.

# 5. Workflow D – Patient Login, Insurance Preference and Consultation

**Actors:** Patient, Hospital

This workflow incorporates the latest change: payment preference and insurance information must be collected before the hospital sends the quotation.

![Flowchart of Workflow D](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-04.png)

**Description:** The patient searches for hospitals and can view their listed insurance-network partners.

After consultation, the patient must select one of the following payment preferences:

| **Preference** | **Patient action before quotation** |
| --- | --- |
| Pay Myself | Confirms treatment will follow the self-payment route |
| Cashless Insurance | Identifies the insurer and policy; supplies required documents and applicable consent |
| Reimbursement | Indicates an intention to pay and pursue a reimbursement claim externally |

The hospital can review submitted insurance information before preparing the quotation.

**Business reasoning:** Collecting payment preference at this stage ensures the hospital knows the patient's intended payment method before issuing the treatment estimate.

The patient must not select a TPA. Identification of the authorized TPA will be handled through the Hospital Insurance Desk and verified connection information.

**Outcome:** Consultation completed, payment preference recorded, required cashless insurance information collected, and case ready for quotation.

# 6. Workflow E – Hospital Treatment Quotation and Patient Acceptance

**Actors:** Hospital Admin / Coordinator, Patient

![Flowchart of Workflow E](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-05.png)

**Description:** The hospital prepares a treatment quotation after receiving the patient's payment preference and, for cashless cases, reviewing the submitted insurer/policy information.

The quotation includes treatment details, estimated charges, currency, validity and applicable terms. It is sent to the patient for review.

The patient may accept, decline or request a revision. After acceptance, the applicable payment or insurance process proceeds.

**Business reasoning:** Quotation creation belongs to the hospital, irrespective of whether the patient has insurance.

The quotation should show the estimated treatment cost, not assume that the insurer will cover it.

For cashless cases, the hospital uses the accepted quotation as the basis for preparing the insurance request. Selecting Cashless Insurance does not itself guarantee coverage or create an insurer authorization.

**Outcome:** A valid quotation is sent and the patient's decision is recorded.

# 7. Workflow F – Hospital Insurance Desk and Pre-Authorization

**Actors:** Hospital Insurance Desk, TPA / Direct Insurer

![Flowchart of Workflow F](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-06.png)

**Description:** For a cashless case, the Hospital Insurance Desk verifies the quotation, policy details, patient authorization and applicable insurer relationship.

The system identifies the processing route:

- **TPA-managed**  Hospital submits the pre-authorization package to the authorized TPA workspace.
- **Direct Insurer**  Hospital submits through the insurer's existing external process and records the response in VGCares.

The request should contain the treatment estimate, appropriate medical summary, relevant insurance information and supporting documentation.

**Business reasoning:** The Hospital Insurance Desk owns the submission because the hospital holds the treatment and billing information.

VGCares must not route cases based only on a TPA's affiliation with the hospital. The correct insurer and policy arrangement must also be confirmed.

**Outcome:** Request submitted through the correct route, receipt confirmed, and insurance review tracked.

# 8. Workflow G – TPA Login and Insurance Case Processing

**Actors:** Authorized TPA User, Hospital, Insurer

![Flowchart of Workflow G](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-07.png)

**Description:** The TPA receives only cases assigned through valid insurer, hospital and TPA relationships.

The authorized user reviews the request, asks for missing information if necessary, and processes it under the insurer's delegated arrangements.

Where the TPA can issue a cashless authorization, it records the authorized response. Where the insurer must decide, the TPA obtains that decision through the authorized channel and records the verified result.

**Business reasoning:** TPAs operate on behalf of insurers and do not have unlimited claim-decision authority. VGCares must distinguish a delegated cashless authorization from an insurer-issued rejection or repudiation.

**Outcome:** Verified insurance outcome, with supporting reference and status visible to authorized Hospital and Patient users.

# 9. Workflow H – Treatment, Enhancement, Discharge and Settlement

**Actors:** Hospital, TPA / Direct Insurer, Patient

![Flowchart of Workflow H](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-08.png)

**Description:** After the relevant insurance response, the hospital confirms the treatment and payment arrangements.

If treatment costs increase, the hospital submits an enhancement request to the authorized TPA or directly to the insurer.

At discharge, the hospital prepares the final bill and required supporting documents. Once the final insurance response is received, the hospital calculates the patient's valid payable balance and completes the billing formalities.

**Business reasoning:** Initial authorization, enhanced authorization, final authorization, patient payment and actual insurer settlement are different events.

The hospital must not treat a preliminary authorization as final payment or charge the patient an amount that remains unresolved.

Clinical decisions about treatment and readiness for discharge remain with the treating hospital.

**Outcome:** Treatment and billing completed, discharge recorded, and insurer settlement tracked separately.

# 10. Consolidated End-to-End Workflow

![Flowchart of Workflow X](VGCares_TPA_Insurance_Workflow_v1.2_media/diagram-09.png)

# 11. Core business rules

| **ID** | **Requirement** |
| --- | --- |
| BR-01 | TPA can self-register using a minimal registration process. |
| BR-02 | Super Admin must verify and approve TPA onboarding. |
| BR-03 | Approved TPA receives restricted workspace access. |
| BR-04 | Hospital Admin or TPA may initiate affiliation requests. |
| BR-05 | Hospital confirmation and Super Admin verification are required for affiliation activation. |
| BR-06 | Insurance companies remain directory records; insurer login is not required. |
| BR-07 | The patient views hospital insurer networks but never selects a TPA. |
| BR-08 | Patient selects payment preference after consultation and before quotation. |
| BR-09 | Cashless patients provide insurer/policy details, supporting documents and applicable consent before quotation issuance. |
| BR-10 | Hospital creates and sends the treatment quotation after the payment preference is recorded. |
| BR-11 | The patient reviews the quotation before proceeding with the applicable payment or pre-authorization workflow. |
| BR-12 | Hospital Insurance Desk identifies the applicable authorized TPA or Direct Insurer route. |
| BR-13 | Direct Insurer cases are managed externally by the Hospital Insurance Desk. |
| BR-14 | TPA users may access only their authorized assigned cases. |
| BR-15 | Quotation, insurance authorization, patient payment and insurer settlement remain separate records. |
| BR-16 | All approval decisions, changes, case updates and supporting evidence must be auditable. |

# 12. Role-wise portal responsibilities

| **Portal** | **Main capabilities** |
| --- | --- |
| TPA Public Registration | Register as TPA, verify email, submit application, view status |
| Super Admin | Approve TPA, verify insurer authorization, review connections, activate routes |
| TPA Workspace | Manage profile, initiate affiliations, acknowledge hospital requests, process authorized cases |
| Hospital Admin | Manage insurer network, initiate/confirm affiliations, oversee quotations and insurance coordination |
| Hospital Insurance Desk | Review policies, determine routes, submit pre-authorizations, follow up and record outcomes |
| Patient | View network insurers, request consultation, select payment preference, submit policy information, review quotation and track permitted updates |
