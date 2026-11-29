# Security Architecture

## Security objectives and trust boundaries

Protect human authority, task/result integrity, confidential context, credentials and audit
evidence while treating issue content, external events and AI output as untrusted.

```mermaid
flowchart LR
  U[Human/user environment] -->|TB1| G[Portfolio interfaces]
  G -->|TB2| GH[GitHub records/Projects]
  G -->|TB3| C[Organization control plane]
  C -->|TB4| T[Target execution boundary]
  T -->|TB5| AI[Bounded AI/tool runtime]
  T -->|TB6| PR[Draft PR/artifacts]
```

At each boundary authenticate the producer, authorize the operation, validate version/schema and
semantic authority, constrain data/effects, correlate identity and write redacted evidence.

## Authentication and authorization concepts

Human identity must be attributable through a validated organization identity source; service
identity must be workload-specific and non-human. Authorization is deny-by-default, operation and
repository scoped, and evaluated at use time. Roles for author, prioritizer, approver, revoker,
reconciler, target owner, reviewer and administrator remain distinct even when one person holds
several. Bot activity cannot satisfy human approval. Separation of duties is policy-configurable
and unresolved risk classes fail closed.

Rich approval audit evidence may contain actor, authority basis, time, revision information, decision, and reason internally; those values are not added as undeclared fields to the closed v2 inter-repository payload.
Targets repeat shared and local authorization checks. Revocation/material edits prevent new
initiation; cancellation of an already accepted attempt depends on a validated external contract.

## Confidentiality, integrity and secrets

Classify data before persistence or handoff; send only necessary permitted content. Prohibited,
secret-bearing or uncertain content is quarantined/redacted and never copied to Projects, logs,
prompts or artifacts. Encryption in transit and at rest is required at every supported boundary,
subject to platform validation. Integrity requires authenticated envelopes, semantic digests,
revision checks and tamper-evident evidence where supported.

Credentials live in an approved secret manager/platform secret facility, never issues,
configuration, payloads, logs or generated patches. Use short-lived credentials where possible,
scope by repository/operation/environment, rotate and revoke, prevent fork/untrusted-context
exposure, and audit use. Portfolio, projection, router consumer and local target identities should
be distinct.

The V5 enabled consulting path separates credentials by effect. The disabled portfolio target retains its immutable historical 2.3.2 credential interface; this table does not authorize migration or activation.

| Boundary | Credential/policy | Prohibited authority |
| --- | --- | --- |
| source → router | `CODEX_ROUTER_TOKEN` plus caller `actions: read` | no target publication or result projection |
| target AI runtime | `OPENAI_API_KEY` | no push, PR, receiver, source, merge, release, or deploy |
| target publication adapter | `TARGET_PUBLICATION_TOKEN` | no AI or result/source authority; draft only |
| trusted target credential preflight (V5 consulting) | `AI_SDLC_RESULT_WRITER_PRIVATE_KEY` mints a short-lived portfolio-tasks App installation token scoped to `issues: write` and `contents: write` | bounded identity, source-access, prior-result and forwarding probes only; no model access, terminal-result forwarding, approval, or target publication |
| target report → receiver (V5 consulting) | repository secret `AI_SDLC_RESULT_WRITER_PRIVATE_KEY` passed as receiver input `RESULT_WRITER_PRIVATE_KEY`; receiver mints its own fresh scoped token | no model access, target publication, merge, release, or deploy |
| disabled portfolio target (historical 2.3.2) | `CODEX_RESULT_TOKEN` | historical result-only boundary; not the V5 credential |
| receiver journal trust | immutable organization policy | target cannot define or supply authors |
| receiver → source | receiver-minted scoped installation token and authenticated `repository_dispatch` identity | no target-supplied forwarding token or direct target source projection |

The source accepts only the exact two-field receiver dispatch shape, validates the canonical result
again, requires the trusted router admission and exact receiver receipt/effect on the issue, and fails closed on divergent replay without untrusted-label mutation. See the [organization V5.0.0 acceptance record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md).

## Threat considerations

| Threat | Controls |
| --- | --- |
| Forged/stale approval or confused deputy | human attribution, role checks, digest/revision binding, target revalidation |
| Prompt/instruction injection in issue or result | data/instruction separation, allowlisted tools/effects, sandbox, output validation |
| Replay/duplicate PR | delivery/event IDs, payload digest, durable idempotency and publish-once guard |
| Tampered/out-of-order result | producer authentication, integrity, correlation and state ordering |
| Target controls receiver/source trust | immutable receiver policy, bounded result token, authenticated receiver dispatch, source revalidation |
| Secret/data exfiltration | classification, minimization, egress/tool controls, redaction and artifact scanning |
| Dependency/supply-chain compromise | pinned/verified automation, least privilege, target validation and provenance |
| Project/mirror used as authority | one-way authority mapping and independent routing gates |
| Denial of service/quota exhaustion | size/rate limits, backpressure, circuit breakers, bounded queues |
| Audit deletion/repudiation | append-only semantics, restricted access, retention/legal-hold validation |

## Audit and assurance

Audit intake provenance, revision/materiality, readiness, authorization, configuration, routing,
replay/conflict, external event, reconciliation, projection drift, target evidence and human
disposition. Security logs exclude raw sensitive bodies and secrets. Access to audit/export is
authorized and itself audited. Threat modeling, credential rotation tests, adversarial prompt tests,
contract fuzzing and incident exercises are release evidence.

## Unresolved policy

Data classes, privacy/client/regulatory obligations, approver registry, separation of duties,
retention/deletion/legal hold, incident response, authentication protocol and platform audit
capability require owner approval. Affected automation remains disabled rather than assuming them.
