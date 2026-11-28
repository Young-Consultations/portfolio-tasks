# portfolio-tasks requirements baseline

This directory is the authoritative product requirements baseline for `portfolio-tasks`. The
documents define required outcomes and externally observable behavior, not an implementation.
Where these requirements conflict with current code or operational documentation, the vision and
this approved baseline govern future design; current behavior remains relevant only for migration.

## Document set and precedence

1. [`ProjectRequirements.md`](ProjectRequirements.md) establishes product intent and scope.
2. [`SoftwareRequirementsSpecification.md`](SoftwareRequirementsSpecification.md) is the system
   specification and requirement index.
3. [`FunctionalRequirements.md`](FunctionalRequirements.md) and
   [`NonFunctionalRequirements.md`](NonFunctionalRequirements.md) contain the normative, testable
   requirements.
4. `Interface-*.md` files define boundary contracts that require external-owner validation.
5. The remaining documents provide context, scenarios, rules, terminology, assumptions, and
   traceability.

Normative terms **MUST**, **MUST NOT**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, and
**MAY** are interpreted as described by RFC 2119. Requirement IDs are durable: changed meaning
requires a new ID, while editorial clarification may retain the ID. Open questions are not
requirements until resolved through governed change control.

## Baseline governance

Changes to product authority, approval semantics, repository boundaries, or external contracts
require review by the organization owner, portfolio owner, and affected repository owner. Every
approved change shall update impacted requirements, acceptance criteria, interfaces, glossary,
and traceability in the same change set.

## Next-MVP selection

[`../releases/next-mvp.md`](../releases/next-mvp.md) is the repository-level release selection. It
lists the exact included and deferred requirement IDs, lifecycle/authorization decisions,
continuous interface-validation requirement `FR-CIV-01`, acceptance scenario, external blockers,
and exit criteria. The selected payload remains `ai-sdlc-contract/v2`; the
accepted V5.10 source/control-plane release is published
`ai-sdlc-v5.0.0` at `3cce887fc393fa80ed8f79308ca9b9c7241ce622`. Portfolio PR #177 adopted the immutable V5 source router; V5.12b accepted the specific controlled REAL delivery #178 and its terminal projection. V5.13 final owner acceptance remains pending. See the [organization V5.0.0 acceptance record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md). No additional REAL execution is authorized. The pin alone does not establish deployed preflight or REAL acceptance; those gates passed separately. The historical 3.0.3/2.4.5 releases remain immutable
initial-live-path evidence. This repository's disabled target still retains
immutable 2.3.2 compatibility evidence derived from
`e27b8a541afbd27b4be5606a19ffa43637ad312a`; that evidence does not define the current source
router release. Historical 2.3.0 commit
`c6090e5bbadcc2102a1cb91875466e9decdada1e` and the 2.3.1 recovery remain immutable history.
The release baseline records exact interfaces, schema/fixture blob identities, immutable target
capabilities, complete shared-oracle evidence, and the organization-owned receiver trust boundary.
Mutable target activation remains separately owned and enforced by the organization router; the
current reviewed state enables only `Young-Consultations/consulting-playbook`. A `Must` priority
outside the selected list is not automatically MVP scope.
