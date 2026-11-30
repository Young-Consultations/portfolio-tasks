# Sequence Diagrams

## Intake, remediation and approval

```mermaid
sequenceDiagram
  actor A as Task author
  participant P as Portfolio application
  participant I as Authoritative issue
  participant G as Governance policies
  actor H as Human approver
  A->>P: Submit structured intent + provenance
  P->>G: Validate classification/sensitivity/completeness
  alt invalid or uncertain
    G-->>P: Violations / quarantine reason
    P-->>A: Actionable remediation (not approved)
  else valid candidate
    P->>I: Create initial revision (not approved)
    I-->>P: Work ID + revision
    H->>P: Approve work ID + observed revision + reason
    P->>G: Verify authority/readiness and compute digest
    G-->>P: Eligible
    P->>I: Record internal human approval truth
    I-->>H: Approved revision or revision conflict
  end
```

## Material edit after approval (alternate flow)

```mermaid
sequenceDiagram
  actor E as Editor
  participant P as Portfolio application
  participant I as Issue
  participant M as Material-change policy
  E->>P: Patch with expected revision
  P->>M: Classify delta
  M-->>P: Material
  P->>I: Atomically apply revision + invalidate approval
  I-->>P: New revision, approval stale
  P-->>E: Revalidation and fresh human approval required
```

## Successful routing and outcome

```mermaid
sequenceDiagram
  actor H as Authorized human
  participant P as Portfolio
  participant D as Idempotency/evidence
  participant C as Router / control plane
  participant T as Target
  participant V as Organization result receiver
  actor R as Target reviewer
  H->>P: Initiate approved task
  P->>P: Recheck revision, approval, dependency, sensitivity, compatibility
  P->>C: Canonical task bound to human label event
  C->>D: Write trusted admission on source issue
  C->>T: Routed target task
  C-->>P: Routing acknowledgement
  P->>D: Queue only if terminal evidence absent
  T->>T: Validate canonical v2 input + target-local policy
  T->>T: Create or reuse one owned draft PR
  T->>V: Canonical execution-result/v2 + source_issue
  V->>V: Authenticate; validate schema, source, and identity
  V->>D: Record trusted receipt and effect digest
  V->>P: Authenticated repository_dispatch with canonical result
  V->>D: Record forward evidence
  V-->>T: Transport accepted or fail closed
  P->>D: Validate exact admission, receipt and effect; deduplicate
  P->>P: Project terminal outcome; clear obsolete approval/queue labels
  Note over C,V: The router does not receive or project the canonical result.
  Note over P,T: Labels are projections, never cross-boundary authority.
  R->>T: Review / merge or reject decision
  Note over R,P: Post-MVP disposition transport is not implied by this sequence.
```

The V5 receiver, not the target, owns authenticated forwarding to portfolio. The receipt precedes dispatch; forwarding evidence can arrive after source projection begins. Source projection validates exact trusted evidence and fails closed on conflicts. Terminal execution evidence is distinct from human acceptance and closure. The diagram describes the accepted V5 #178 path; merge/disposition remains separate and the accepted draft is unmerged. Portfolio PR #177 adopted the immutable V5 source router; V5.12b accepted the specific controlled REAL delivery #178 and its terminal projection. V5.13 final owner acceptance remains pending. See the [organization V5.0.0 acceptance record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md). No additional REAL execution is authorized.

## Target publication create race

```mermaid
sequenceDiagram
  participant T as Target adapter
  participant G as GitHub
  participant Q as Ownership query
  T->>Q: Query branch and PRs in all states by delivery_id + ai-sdlc-delivery-id
  Q-->>T: No owned publication
  T->>G: Create deterministic branch / draft PR
  G--xT: Already exists, conflict, or ambiguous response
  T->>Q: Requery branch and PRs in all states by ownership identity
  alt exactly one owned open draft PR
    Q-->>T: Unique managed publication
    T->>T: Reuse; do not create a second PR
  else any owned closed or merged PR
    Q-->>T: Historical managed publication
    T->>T: Fail closed for manual intervention; do not recreate
  else no conclusive owned publication
    Q-->>T: Not found / uncertain
    T->>T: Stop and reconcile; do not blindly retry creation
  else multiple or conflicting owners
    Q-->>T: Ambiguous ownership
    T->>T: Quarantine; no overwrite, close, or publication
  end
```

A create conflict or ambiguous create response is not terminal evidence by itself. The adapter
MUST requery using the deterministic `delivery_id` branch identity and `ai-sdlc-delivery-id`
ownership marker across all pull-request states. Only one uniquely owned open draft PR may be
reused. Any matching closed or merged PR fails closed even if its branch was deleted; absence or
ambiguity also fails closed without another visible effect.

## Timeout, replay and reconciliation failure flow

```mermaid
sequenceDiagram
  participant P as Portfolio
  participant D as Idempotency record
  participant C as Control plane
  P->>D: Reserve delivery-7 + digest-A
  P->>C: Submit delivery-7
  C--xP: Timeout after possible acceptance
  P->>D: Mark handoff-uncertain
  P->>C: Query delivery-7
  alt found
    C-->>P: Authenticated accepted/status
    P->>D: Finalize without resubmission
  else contract proves never accepted and retry safe
    C-->>P: Not found + retry-safe
    P->>C: Retry same delivery-7 + digest-A
  else no conclusive evidence
    C-->>P: Unknown/Unavailable
    P->>D: Keep blocked; alert human reconciliation owner
  end
  Note over P,C: A replay with digest-B is a conflict, never an update.
```

## Invalid or out-of-order result

```mermaid
sequenceDiagram
  participant C as External producer
  participant P as Result ingestor
  participant Q as Quarantine
  participant I as Issue
  C->>P: Result event
  P->>P: Authenticate, validate schema/version/correlation/order
  alt exact duplicate
    P-->>C: Acknowledge duplicate/no-op
  else stale but valid
    P->>Q: Retain audit; no state regression
  else forged, divergent, unknown or impossible
    P->>Q: Quarantine + alert
    P-->>C: Rejected/conflict
  else valid
    P->>I: Apply compared transition/result link
  end
```

## Project drift

```mermaid
sequenceDiagram
  participant I as Issue
  participant P as Projector
  participant G as GitHub Project
  I-->>P: Authoritative revision
  P->>G: Read projected item
  alt no drift
    P-->>I: Record freshness only
  else issue-owned field drift
    P->>G: Correct using revision/mapping identity
    G-->>P: Updated or quota/permission error
  else human-owned field conflict
    P-->>P: Preserve value and create reconciliation item
  end
  Note over G,I: Project state never grants approval.
```



## Revocation around dispatch

```mermaid
sequenceDiagram
  actor H as Authorized human
  participant P as Portfolio
  participant C as Control plane
  participant T as Target
  alt before acceptance
    H->>P: Revoke bound approval
    P->>P: Withdraw dispatch eligibility
  else after acceptance
    H->>P: Revoke / request cancellation
    P->>C: Cancellation request, same correlation
    C->>T: Contracted cancellation request
    T-->>C: stopped / completed / unable to cancel
    C-->>P: Authenticated terminal fact
    P->>P: Preserve approval history and project confirmed fact
  end
```
