# Architecture Traceability Matrix

## Trace model

```mermaid
flowchart LR
  V[Vision goals VG] --> B[Business objectives BO]
  B --> R[Functional/NFR requirements]
  R --> A[Architecture decisions and views]
  A --> C[Components]
  C --> I[Interfaces]
  I --> F[Future implementation and evidence]
```

Vision and requirements identifiers are defined in `docs/requirements/RequirementsTraceability.md`.
`SoftwareArchitecture.md` defines component names; `ADR.md` defines decisions; interface names are
from `InterfaceArchitecture.md`. Future implementation labels are verification obligations, not
claims about current code.

## End-to-end functional traceability

| Vision / business | Requirements | Architectural response | Components / interfaces | Future implementation evidence |
| --- | --- | --- | --- | --- |
| VG-01 / BO-01,03 | FR-INT-01, FR-INT-02 | ADR-001/002; authoritative revision/provenance aggregate | Intake Gateway; Structured Intake, Work Amendment | Intake omissions/no implicit route; revision/audit reconstruction; accessible first-use tests |
| VG-10 / BO-02,04 | FR-INT-03 | ADR-008; classify/minimize/quarantine before effects | Intake, Governance, Audit; intake/task interfaces | prohibited/uncertain fixtures, redaction and incident tests |
| VG-01,02 / BO-01,03,05 | FR-CLS-01..04 | Versioned taxonomy; hierarchy/dependency invariants; read models | Portfolio Aggregate, Config, Reporting | taxonomy round-trip, target decomposition, cycle/blocker and scale/health tests |
| VG-02,03 / BO-01,02 | FR-GOV-01,02 | ADR-003; priority distinct from approval; deterministic readiness | Governance; Readiness and Governance interfaces | priority-not-permission, violation matrix, actor/role and revision tests |
| VG-03 / BO-02 | FR-GOV-03,04 | Revision/digest-bound human approval; material-change invalidation | Governance, Work Record; approve/revoke/amend | bot denial, revoke, stale event and material-field matrix |
| VG-01,04,09 / BO-03,04,06 | FR-RTE-01,02 | ADR-004/005; self-sufficient versioned task through external router | Task Builder, Routing Coordinator; submission/status | isolated-target equivalence, gates, incompatible version and timeout tests |
| VG-05 / BO-04,05 | FR-RTE-03,04 | ADR-006; durable identity/digest saga and reconciliation | Routing, Idempotency, Reconciler | 100 replays, divergent payload, concurrency, timeout-after-accept and recovery exercise |
| VG-07,09 / BO-03,05,06 | FR-OUT-01 | Authenticated/correlated/ordered fact ingestion | Result Ingestor; Execution Event Ingress | forged/unknown/out-of-order/result evidence tests |
| VG-06,07 / BO-02,03,04 | FR-OUT-02,03 | ADR-007; draft is not done; disposition and historical lifecycle | Outcomes, Reporting; Target Execution/Event ingress | disposition matrix, no automated merge, close/reopen/supersession |
| VG-03,08 / BO-02,05 | FR-PRJ-01,02 | ADR-001; issue-to-Project authority and drift states | Projector; Project Projection | mapping, Project-cannot-approve, outage/drift/freshness tests |
| VG-02,07 / BO-03,05 | FR-RPT-01 | Defined accessible measures with drill-down/freshness | Reporting Query/Export | definition, unknown-vs-zero, accessible drill-down tests |
| VG-06,09,10 / BO-02,04,06 | FR-TGT-01,02 | ADR-007/008/009/013/014; independent local gate, isolated executor, exact dispatch, receiver trust boundary and draft-only guard | Local Target Gateway; Target Execution/Local Target Workflow | exact wrapper, branch+PR ownership, create-race, credential separation, canonical result and prohibited-effect evidence |
| VG-03,04,05,06,07,09 / BO-02,03,04,06 | FR-CIV-01 | ADR-012/015; non-recursive exact-file pin and complete shared oracle through the real adapter seam | Conformance harness; target adapter effect port | 29 scenario report, 22 adapter invocations, exact shared/target blobs and ten zero-effect counters |

## Cross-cutting traceability

| NFR families | Architecture documents / mechanisms | Required future evidence |
| --- | --- | --- |
| NFR-PER, NFR-SCL | HLD partitioning; component statelessness; Deployment scaling/backpressure | latency/capacity/quota tests against approved three-year baseline |
| NFR-AVL, NFR-REL, NFR-REC | idempotent saga, State Models, Error Handling, recovery checkpoints | availability SLI, restart/fault injection, state restore and semiannual recovery |
| NFR-SEC, NFR-CMP | Security trust boundaries, fail-closed gates, data minimization/secrets | threat suite, credential rotation, policy/retention approval and audits |
| NFR-AUD, NFR-OBS | evidence port and Observability correlation/signals | event completeness, task reconstruction, trace/alert/redaction tests |
| NFR-MNT, NFR-EXT, NFR-CFG | clean modules, ports, Configuration and Extension architecture | ownership review, invalid config/rollback and target onboarding conformance |
| NFR-DPL, NFR-PRT, NFR-INT | external router boundary, semantic model, version overlap | independent-upgrade/version matrix and implementation-neutral review |
| NFR-USA, NFR-ACC | actionable violations, accessible status/report alternatives | timed comprehension studies and WCAG/assistive-technology audit |
| NFR-DOC, NFR-TST, NFR-AUT, NFR-AI | this baseline, test seams, deterministic schemas/fixtures, model evaluation | documentation audit, trace coverage, deterministic parsing and executor evaluation |

## Future implementation gate

Every backlog change shall identify requirement IDs, affected ADR/component/interface, positive and
negative tests, security/observability impact, migration/rollback and external validation. A
requirement is not verified by unit tests alone when provider-owned behavior remains unknown.
Changes to Vision or Requirements update this matrix before architecture or implementation.

## Next-MVP decision status

The v2 source, target, receiver, and conformance decisions are implemented with payload
`ai-sdlc-contract/v2`. After the accepted PR #177 consumer migration,
source routing selects published `ai-sdlc-v5.0.0` at immutable control-plane
commit `3cce887fc393fa80ed8f79308ca9b9c7241ce622`. Its registered consulting target
adapter `codex-adapter-v5.0.0` is immutable at
`e4328a6ddde2da6e691b8127b01863b659a5537b`.
Source-pin selection and SIM alone do not establish live acceptance. Portfolio PR #177 adopted the immutable V5 source router; V5.12b accepted the specific controlled REAL delivery #178 and its terminal projection. V5.13 final owner acceptance remains pending. See the [organization V5.0.0 acceptance record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md). No additional REAL execution is authorized. Deployed preflight and immutable REAL readiness passed separately. The portfolio
target remains disabled and retains immutable 2.3.2 target-compatibility evidence. The portfolio
target report passes all 29 shared scenarios with all effects trapped, and immutable adapter tags
and registry evidence remain published for the core targets.

The reviewed mutable activation state enables only `Young-Consultations/consulting-playbook`.
Fresh issue #154 completed the initial controlled live path through source admission and 2.4.5
routing. Issue #156 then exposed organization control-plane defect #83 during same-delivery
redelivery. Published 3.0.1 repaired the result-writer identity/preflight path. REAL #159
then exposed DEF-0073 at the receiver. Published 3.0.2 repaired that
split-release compatibility boundary, after which the preserved 3.0.1 admission
exposed DEF-0086 on unchanged retry. Historical published 3.0.3 and immutable
`codex-adapter-v3.0.3` repaired that specific cross-release admission-reuse
boundary, **not** the later terminal-failed-delivery replay defect in
[organization #111](https://github.com/Young-Consultations/.github/issues/111);
V5 retains pre-Codex trusted terminal-receipt checking. The following
3.0.3 operational evidence remains historical:
deployed Runtime Preflight run 36867504568 and immutable REAL readiness
preflight run 36867939797 passed before source cutover. Fresh #159 then
completed the external REAL acceptance gate: source route 36911277900 and
target/receiver run 36911342397 produced one managed draft PR #82 and one
source terminal projection in run 36911478182; unchanged reroute 36913373900
and target run 36913463403 returned `duplicate-reused` for the same
delivery/branch/PR before Codex with no second receiver/source visible effect.
Issue #121 was the historical human MVP acceptance boundary. Current V5 final owner acceptance remains under organization #77.

## Next-MVP architecture trace

`FR-CIV-01` traces from VG-03/04/05/06/07/09 and BO-02/03/04/06 through ADR-011/012, the
approval/routing/target/result state and sequence views, and deterministic adapters for every
external port to `PT-MVP-APPROVED`, `PT-MVP-NONAPPROVED`, `PT-MVP-QUEUED`,
`PT-MVP-MATERIAL-EDIT`, `PT-MVP-VERIFY`, `PT-MVP-IMPLEMENT`, `PT-MVP-TARGETS`,
`PT-MVP-DISABLED`, `PT-MVP-UNKNOWN`, `PT-MVP-DUP-DISPATCH`, `PT-MVP-RETRY-ID`,
`PT-MVP-OWNERSHIP`, `PT-MVP-CREATE-RACE`, `PT-MVP-CREATE-RACE-NONE`,
`PT-MVP-CREATE-RACE-AMBIGUOUS`,
`PT-MVP-RESULT`, `PT-MVP-RESULT-DUP`, `PT-MVP-RESULT-CONFLICT`, `PT-MVP-RESULT-DELAY`,
`PT-MVP-ROUTER-REJECT`, `PT-MVP-RECEIVER-CLOSED`, and `PT-MVP-NOEFFECT`. Those tests trace back respectively to lifecycle success, fail-closed human
authority, at-least-once replay/reconciliation, and absence of live Codex/branch/PR effects.
