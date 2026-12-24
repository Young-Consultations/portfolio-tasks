# portfolio-tasks

`portfolio-tasks` is Young Consultations' governed portfolio front door for AI-assisted software
delivery. GitHub Issues are the authoritative executable portfolio records; Projects are
projections only. This repository owns portfolio approval and source projection, not the
organization router or sibling-repository execution.

Read [`AI_CONTEXT.md`](AI_CONTEXT.md) first. The authority order is:

1. [`docs/VISION.md`](docs/VISION.md)
2. [`docs/requirements/README.md`](docs/requirements/README.md)
3. approved architecture and interface documents
4. [`docs/releases/next-mvp.md`](docs/releases/next-mvp.md)

## Current source-routing baseline (2026-12-23)

Portfolio PR #184 migrated source routing to the published immutable
`ai-sdlc-v5.1.2` router at organization commit
`218229b9c330af45d4bfe27764d2fe8d624d8f0b` without changing the closed
`ai-sdlc-contract/v2` payload. The source workflow's actual router pin is
authoritative; the portfolio target itself remains disabled. Only consulting-playbook
and Slugger are enabled under the organization activation record.

The [December 23 owner closeout](https://github.com/Young-Consultations/.github/issues/129#issuecomment-8012446794)
accepts SF-001 Core and Slugger target enablement. Verify-only [#185](https://github.com/Young-Consultations/portfolio-tasks/issues/185)
passed; REAL [#186](https://github.com/Young-Consultations/portfolio-tasks/issues/186)
returned an authenticated managed draft. This demonstrates a governed delivery,
not intent satisfaction or integration acceptance; Slugger #122 and correction
#123 are preserved unmerged. #178 remains the sole trusted implementation capture
within its existing V5 trust domain. No additional REAL execution, replay, merge
or deployment is authorized.

Historical V5.10 source migration PR #177, V5.12b #178 acceptance, and V5.0.0
release evidence remain release-specific. See the [V5.0.0 release record](https://github.com/Young-Consultations/.github/blob/37c84d0dbba03effc67ee5ee1819e77b5bc9e0c5/docs/releases/5.0.0.md).
Historical 3.0.3 and 4.0.0 evidence remains release-specific.

## Historical Issue 135 recovery state

The historical 2.3.2 target-compatibility unit is `ai-sdlc-v2.3.2` in
`Young-Consultations/.github`, pointing to immutable commit
`5738ace3ee90dde11336f8f8099e64e5645f7139`. It remains compatibility evidence
for this repository's disabled target adapter, not the current source-routing release. Its schema
and fixture baseline derives from corrected recovery commit
`e27b8a541afbd27b4be5606a19ffa43637ad312a`. Historical commit
`c6090e5bbadcc2102a1cb91875466e9decdada1e` remains immutable 2.3.0 evidence and is never
amended or retagged.

The exact shared v2 schemas and `TC-MVP-CI-001` fixture files are vendored only for deterministic,
offline compatibility validation. Their approved Git blob identities are bound in
[`config/mvp-conformance-pin.json`](config/mvp-conformance-pin.json); they are not
repository-owned extensions or alternate contracts.

The one target entry point for this disabled historical portfolio adapter is
[`.github/workflows/codex-execute.yml`](.github/workflows/codex-execute.yml). It exposes
`workflow_dispatch` with exactly `execution_input_json` and `concurrency_group`, validates the
closed execution schema and portfolio target policy, reconciles the canonical branch and managed
draft before Codex, and sends a canonical result through the published
`ai-sdlc-v2.3.2` organization receiver. Codex receives neither publication nor result credentials.
Only the workflow may create one delivery-owned branch and draft PR; it cannot merge, release, or
deploy.

The portfolio source path constructs the exact closed task schema, binds the one
human `status:approved` action to every authoritative routing field, and grants
the reusable router its required `actions: read` permission. The organization
router is the sole writer of the receiver-compatible `ai-sdlc-admission:v2`
journal marker before dispatch, binding release and activation evidence; the source projects `queued` only after routing succeeds and terminal evidence is absent.
Receiver-validated results return through authenticated
`repository_dispatch`; the target never directly invokes source projection or supplies a source
write token.

## Evidence and safety state

[`.ai-sdlc/conformance/tc-mvp-ci-001.json`](.ai-sdlc/conformance/tc-mvp-ci-001.json) records all
29 shared scenarios passing through the real portfolio adapter seam, including 22 adapter
invocations, with all prohibited Codex, branch, commit, push, PR, merge, release, deployment,
production, and secret-output counters at zero.

This evidence is target compatibility evidence, not activation or production readiness. The
portfolio target remains disabled. The current source migration selects `ai-sdlc-v5.1.2`; organization activation
enables exactly `consulting-playbook` and `slugger`. Deployed Runtime Preflight and fresh-identity REAL acceptance passed separately for V5 #178. The historical stale-content-baseline defect [consulting-playbook #93](https://github.com/Young-Consultations/consulting-playbook/issues/93) was a predecessor acceptance concern. Rollback is deny-only; DEF-0105 remains accepted-risk. Never replay the finalized
delivery in [.github #111](https://github.com/Young-Consultations/.github/issues/111).
The following 3.0.3 path is historical evidence. Fresh issue #154 verified the initial live route on 2.4.5. Issue #156 exposed the
result-writer identity defect; issue #159 exposed the split-release receiver
compatibility defect repaired by 3.0.2, then exposed DEF-0086 when an unchanged
retry could not reuse its preserved 3.0.1 admission. Published 3.0.3 repairs that
cross-release reuse boundary. Fresh #159 REAL acceptance is complete: first
delivery produced one receiver-validated `draft-pr-created` projection and PR
#82; the unchanged second delivery returned `duplicate-reused` for the same
branch and PR before Codex, with no second receiver forwarding or source
terminal projection. Historical #121 was a separate human MVP disposition; organization #77 is historical V5 evidence.

GitHub Projects synchronization and Slugger issue mirroring remain outside the selected MVP. No
workflow here mutates a Project or a sibling repository.

## Development

Use Python 3.12:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
ruff check .
ruff format --check portfolio_tasks scripts tests
mypy portfolio_tasks
python -m pytest
python scripts/test_codex_execute_contract.py
python scripts/run_tc_mvp_ci_001.py
$(go env GOPATH)/bin/actionlint -shellcheck=
git diff --check
```

Normal CI is deterministic and has no Codex, routing, branch, push, PR, receiver, tag, release,
deployment, or production effect.

## Retired v5 maintenance verification

See [historical one-shot maintenance evidence](docs/releases/v5-maintenance-smoke.md).
V5.10 removes the temporary runtime; issue #176 is evidence only, never a replay input.
