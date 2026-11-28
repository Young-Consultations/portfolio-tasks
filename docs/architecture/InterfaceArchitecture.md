# Interface Architecture

## Universal contract rules

Every machine interface shall declare owner, semantic/schema version, identity and correlation,
authentication context, timestamps, size limits, validation rules and outcome categories. Inputs
are untrusted. Validation covers syntax, semantics, authority, revision, compatibility, sensitivity
and target policy. Additive compatible changes use a minor version; breaking semantic/schema
changes use a major version with an owner-published overlap and deprecation plan. Unknown major
versions fail closed.

Retries are bounded with backoff/jitter and only for explicitly transient outcomes. The same retry
uses the same idempotency identity and semantic digest. `accepted`, `rejected`, `conflict`,
`duplicate`, `transient-failure`, `permanent-failure`, and `ambiguous` are distinguishable; no raw
exception is a contract.

## Interface catalogue

| Interface / owner | Responsibilities and contract | Inputs → outputs | Failure, retry, idempotency |
| --- | --- | --- | --- |
| Structured Intake / portfolio | Capture intent, provenance and initial non-approved state | actor, source, rationale, scope, target, criteria, metadata → work ID/revision/violations | invalid/unsafe quarantined; client request ID deduplicates; no automatic retry of user corrections |
| Work Amendment / portfolio | Apply patch against expected issue revision and invalidate stale approval | work ID, revision, actor, patch → revision/materiality/violations | revision conflict requires reread; identical request replay is no-op |
| Governance Command / portfolio | Priority, approve, revoke, close/reopen/supersede by authorized human | actor authority, work/revision, decision, reason → evidence/state | deny unknown actor/stale revision; never retry with changed content; decision ID idempotent |
| Readiness Query / portfolio | Explain every current gate | work/revision, viewer → violations, next actions, policy version | pure/repeatable for snapshot; staleness explicit |
| Project Projection / portfolio↔GitHub | Write declared issue-owned fields; read drift/freshness | issue snapshot + mapping version → no-op/updated/drift/error | bounded quota-aware retry; identity is issue+project+mapping+revision; Project input cannot approve |
| Canonical Routing Submission / **control-plane owner** | Accept versioned self-sufficient task for registered route | envelope described below → authenticated receipt/rejection/ambiguity | stable delivery ID+digest; query before retry after uncertainty; divergent replay conflicts |
| Routing Status Query / **control-plane owner** | Resolve known delivery/correlation without starting work | delivery/correlation ID → authoritative known/unknown/status/retry-safety | read retry allowed; `unknown` is not proof no effect occurred unless contract guarantees it |
| Execution Event Ingress / **control-plane owner produces; portfolio consumes** | Deliver acceptance, ordered status, terminal result and optional disposition | authenticated event envelope → portfolio acknowledgement | event ID+digest dedup; invalid/unknown quarantined; out-of-order policy explicit |
| Target Execution / **target owner** | Independently validate and execute a routed task | routed canonical task → accept/reject, status, evidence/result, max one draft reference | target policy controls safe retry/concurrency; same delivery cannot cause duplicate publication |
| Optional Slugger Mirror / jointly validated, Slugger owns target | Non-authoritative managed copy with provenance | source/revision, managed fields, lifecycle intent → mirror ref/sync result | at most one active mirror; conflicts fail closed; failure never changes approval/execution |
| Optional Consulting Reference / playbook owner | Resolve approved non-sensitive method content if integration is enabled | stable versioned reference → authorized excerpt/metadata | unavailable/withdrawn reference blocks dependent readiness; no content invented |
| Reporting Query/Export / portfolio | Authorized accessible portfolio insight and audit drill-down | filters, period, viewer, page → measures + definitions + freshness | throttled/paginated; unknown differs from zero; request identity for long exports |
| Operations/Admin / portfolio | Reconcile, activate config, inspect quarantine without bypassing policy | authorized command + reason → auditable outcome | privileged, separation-of-duty configurable; repeat operation idempotent |
| Local Target Workflow / portfolio-tasks target owner | Apply shared plus local policy for this repository | control-plane task → status/result/draft reference | logically separate credentials; never implies portfolio approval |

## Recovered next-MVP interface profile

V5.10 adopted published `ai-sdlc-v5.0.0` with unchanged payload `ai-sdlc-contract/v2` through reviewed PR #177. Portfolio PR #177 adopted the immutable V5 source router; V5.12b accepted the specific controlled REAL delivery #178 and its terminal projection. V5.13 final owner acceptance remains pending. See the [organization V5.0.0 acceptance record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md). No additional REAL execution is authorized. This repository's disabled target retains immutable 2.3.2 target
compatibility evidence whose schema/fixture baseline derives from
`Young-Consultations/.github@e27b8a541afbd27b4be5606a19ffa43637ad312a`, as detailed in
[`../requirements/Interface-OrganizationControlPlane.md`](../requirements/Interface-OrganizationControlPlane.md).
That target evidence is not the current source-routing release. Historical
`c6090e5bbadcc2102a1cb91875466e9decdada1e` remains immutable 2.3.0 evidence.

The router accepts required `task_payload`, explicitly supplied `execution_mode`, and
`CODEX_ROUTER_TOKEN`. The target entry point is `workflow_dispatch` with exactly
`execution_input_json` and `concurrency_group`. The separate receiver accepts
`execution_result`, `source_issue`, and only `RESULT_WRITER_PRIVATE_KEY` on the V5 enabled path; the disabled portfolio target retains the historical `CODEX_RESULT_TOKEN` receiver interface. Journal-author trust is organization-owned immutable policy.

Canonical field completeness is defined only by the three pinned closed schemas. Exact local
copies support offline validation but do not transfer ownership. Only `status: approved` can cross
router admission; `queued` is a post-admission projection. The organization router writes the canonical V5 admission binding on the source issue before dispatch. The receiver records the trusted receipt and forwards through `repository_dispatch`; the source independently validates trusted admission, exact receipt and V5 effect before projecting a terminal result. Queue and terminal projection reconcile obsolete labels without automatic closure; #176 is retired. Targets never call source
projection directly.

## Event/result minimum contract

Events contain event identity/type/version, delivery/task/attempt correlation, producer identity,
target, monotonic ordering information, producer time and authenticated integrity evidence. A
terminal result includes outcome, target revision/branch when applicable, checks actually run and
their outcomes, safe diagnostics, evidence references, retry-safety, timestamps and zero or one
draft publication reference. Missing evidence is `not supplied`, never success.

## Ownership and validation register

Payload `ai-sdlc-contract/v2`, the portfolio target's immutable 2.3.2 compatibility evidence,
target workflow signature, exact schema/fixture blob identities, receiver boundary, and executable
adapter files are bound by the non-recursive conformance pin. Source routing selects
published `ai-sdlc-v5.0.0` after accepted PR #177. The
operator-owned missing-result reconciliation policy remains immutable-source
bounded: legacy #159 admission 3.0.1 and reviewed 3.0.2/3.0.3/3.1.0/4.0.0
predecessor admissions remain accepted, with 5.0.0 added to the explicit source
recovery allowlist. The V5 receiver accepts V5 admissions only. No missing-result reconciliation grants authority to replay an
already terminally failed delivery. Target
activation is separate mutable control-plane state that the
router enforces before dispatch; only `consulting-playbook` is enabled and the portfolio target
remains disabled. Normal CI executes all 29 shared scenarios through the real portfolio adapter
seam and requires every prohibited-effect counter to remain zero.
