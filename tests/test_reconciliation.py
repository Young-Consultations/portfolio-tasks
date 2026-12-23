import json

import pytest

from portfolio_tasks.reconciliation import (
    ReconciliationError,
    admission_binding,
    decide_missing_result_reconciliation,
)

SOURCE = "Young-Consultations/portfolio-tasks#159"
DELIVERY = "task-b72eaf2503fc3d27c82f8921e8cfbfff"
TARGET = "Young-Consultations/consulting-playbook"
LEGACY_CONTROL_PLANE_RELEASE = "ai-sdlc-v3.0.1"
PREVIOUS_CONTROL_PLANE_RELEASE = "ai-sdlc-v3.0.2"
CURRENT_CONTROL_PLANE_RELEASE = "ai-sdlc-v3.0.3"
ACCEPTED_CONTROL_PLANE_RELEASES = frozenset(
    {
        LEGACY_CONTROL_PLANE_RELEASE,
        PREVIOUS_CONTROL_PLANE_RELEASE,
        CURRENT_CONTROL_PLANE_RELEASE,
        "ai-sdlc-v3.1.0",
        "ai-sdlc-v4.0.0",
        "ai-sdlc-v5.0.0",
        "ai-sdlc-v5.1.0",
        "ai-sdlc-v5.1.1",
        "ai-sdlc-v5.1.2",
    }
)
TRUSTED_ADMISSION_AUTHORS = frozenset({"mightyjoe909"})
SOURCE_WORKFLOW_AUTHOR = "github-actions[bot]"


def marker_comment(body: str, author: str) -> dict[str, object]:
    return {"body": body, "user": {"login": author}}


def comments(
    *extra: str,
    admission_author: str = "mightyjoe909",
    target_repository: str = TARGET,
    control_plane_release: str = LEGACY_CONTROL_PLANE_RELEASE,
) -> list[dict[str, object]]:
    admission = {
        "activation_revision": "3efbe6227a93fa23020ca807387e310f026a1528",
        "activation_sha256": "d1ade8bf193022e72a35738f5baf61528d98441bee28285c5e65a4c7e1dbd9aa",
        "contract_version": "ai-sdlc-contract/v2",
        "control_plane_release": control_plane_release,
        "correlation_id": DELIVERY,
        "delivery_id": DELIVERY,
        "source_issue": SOURCE,
        "target_repository": target_repository,
    }
    marker = (
        "<!-- ai-sdlc-admission:v2 "
        + json.dumps(admission, sort_keys=True, separators=(",", ":"))
        + " -->"
    )
    return [
        marker_comment(marker, admission_author),
        *(marker_comment(body, SOURCE_WORKFLOW_AUTHOR) for body in extra),
    ]


def issue(*labels: str) -> dict[str, object]:
    return {"state": "open", "labels": [{"name": label} for label in labels]}


def target_run(**changes: object) -> dict[str, object]:
    value: dict[str, object] = {
        "id": 36441714913,
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "failure",
        "html_url": f"https://github.com/{TARGET}/actions/runs/36441714913",
        "path": ".github/workflows/codex-execute.yml",
        "head_branch": "codex-adapter-v3.0.0",
        "repository": {"full_name": TARGET},
    }
    value.update(changes)
    return value


def target_log(**changes: object) -> str:
    payload: dict[str, object] = {
        "concurrency_group": "codex-young-consultations-consulting-playbook-real",
        "contract_version": "ai-sdlc-contract/v2",
        "correlation_id": DELIVERY,
        "delivery_id": DELIVERY,
        "source_issue": SOURCE,
        "target_repository": TARGET,
    }
    payload.update(changes)
    return (
        "2026-09-28T15:11:55Z   EXECUTION_INPUT_JSON: "
        + json.dumps(payload, separators=(",", ":"), sort_keys=True)
        + "\n"
    )


def decide(
    *,
    issue_value: dict[str, object] | None = None,
    comment_values: list[dict[str, object]] | None = None,
    run: dict[str, object] | None = None,
    run_log: str | None = None,
):
    return decide_missing_result_reconciliation(
        issue=issue_value or issue("status:queued"),
        comments=comment_values or comments(),
        source_issue=SOURCE,
        delivery_id=DELIVERY,
        target_run=run or target_run(),
        target_run_log=run_log or target_log(),
        trusted_result_authors=frozenset({"synthetic-result-writer"}),
        trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
        accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
    )


def test_live_pre_adapter_failure_enters_reconciliation_without_terminal_result() -> None:
    decision = decide(issue_value=issue("chatgpt-task", "status:queued"))
    assert decision.action == "apply"
    assert decision.target_repository == TARGET
    assert "reconciliation-required" in decision.marker
    assert "codex-adapter-v3.0.0" in decision.marker
    assert ".github/workflows/codex-execute.yml" in decision.marker
    assert "does **not** infer a target execution result" in decision.comment
    assert "ai-sdlc-source-result" not in decision.comment


def test_previous_3_0_2_admission_enters_reconciliation() -> None:
    decision = decide(
        comment_values=comments(control_plane_release=PREVIOUS_CONTROL_PLANE_RELEASE),
        run=target_run(head_branch="codex-adapter-v3.0.2"),
    )
    assert decision.action == "apply"
    assert "codex-adapter-v3.0.2" in decision.marker


def test_current_3_0_3_admission_enters_reconciliation() -> None:
    decision = decide(
        comment_values=comments(control_plane_release=CURRENT_CONTROL_PLANE_RELEASE),
        run=target_run(head_branch="codex-adapter-v3.0.3"),
    )
    assert decision.action == "apply"
    assert "codex-adapter-v3.0.3" in decision.marker


def test_reconciliation_is_idempotent_for_same_delivery_and_target_run() -> None:
    first = decide()
    repeated = decide(
        issue_value=issue(),
        comment_values=comments(first.comment),
    )
    assert repeated.action == "no-op"
    assert repeated.marker == first.marker


@pytest.mark.parametrize(
    "run_change",
    [
        {"repository": {"full_name": "Young-Consultations/slugger"}},
        {"path": ".github/workflows/other.yml"},
        {"head_branch": "main"},
        {"event": "push"},
        {"status": "in_progress", "conclusion": None},
        {"conclusion": "success"},
        {"html_url": "https://github.com/Young-Consultations/slugger/actions/runs/1"},
    ],
)
def test_target_run_must_be_exact_completed_failed_evidence(run_change: dict[str, object]) -> None:
    with pytest.raises(ReconciliationError):
        decide(run=target_run(**run_change))


@pytest.mark.parametrize(
    "log_change",
    [
        {"delivery_id": "task-other"},
        {"correlation_id": "task-other"},
        {"source_issue": "Young-Consultations/portfolio-tasks#158"},
        {"target_repository": "Young-Consultations/slugger"},
    ],
)
def test_target_run_log_must_bind_exact_delivery(log_change: dict[str, object]) -> None:
    with pytest.raises(ReconciliationError, match="logs do not bind"):
        decide(run_log=target_log(**log_change))


def test_untrusted_admission_author_cannot_authorize_reconciliation() -> None:
    with pytest.raises(ReconciliationError, match="trusted admission"):
        decide(comment_values=comments(admission_author="attacker"))


def test_stale_control_plane_release_cannot_authorize_reconciliation() -> None:
    with pytest.raises(ReconciliationError, match="trusted admission"):
        decide(comment_values=comments(control_plane_release="ai-sdlc-v2.4.5"))


def test_malformed_target_repository_is_rejected_before_api_use() -> None:
    with pytest.raises(ReconciliationError, match="trusted admission"):
        decide(comment_values=comments(target_repository="Young-Consultations/../slugger"))


def test_existing_trusted_terminal_result_blocks_reconciliation() -> None:
    result = (
        "<!-- ai-sdlc-source-result:v2 "
        + json.dumps(
            {"delivery_id": DELIVERY, "result_sha256": "a" * 64},
            sort_keys=True,
            separators=(",", ":"),
        )
        + " -->"
    )
    with pytest.raises(ReconciliationError, match="terminal result"):
        decide(comment_values=comments(result))


def test_untrusted_terminal_marker_does_not_block_reconciliation() -> None:
    result = (
        "<!-- ai-sdlc-source-result:v2 "
        + json.dumps(
            {"delivery_id": DELIVERY, "result_sha256": "a" * 64},
            sort_keys=True,
            separators=(",", ":"),
        )
        + " -->"
    )
    values = comments()
    values.append(marker_comment(result, "attacker"))
    assert decide(comment_values=values).action == "apply"


def test_missing_or_duplicate_admission_fails_closed() -> None:
    with pytest.raises(ReconciliationError, match="exactly one"):
        admission_binding(
            [],
            source_issue=SOURCE,
            delivery_id=DELIVERY,
            trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
            accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
        )
    duplicated = comments()
    duplicated.append(duplicated[0].copy())
    with pytest.raises(ReconciliationError, match="exactly one"):
        admission_binding(
            duplicated,
            source_issue=SOURCE,
            delivery_id=DELIVERY,
            trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
            accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
        )


def test_first_reconciliation_requires_open_queued_source() -> None:
    with pytest.raises(ReconciliationError, match="open queued"):
        decide(issue_value=issue("chatgpt-task"))


@pytest.mark.parametrize("release", ["ai-sdlc-v3.1.0", "ai-sdlc-v4.0.0"])
def test_historical_recovery_releases_remain_accepted(release):
    assert decide(comment_values=comments(control_plane_release=release)).action == "apply"


def v5_run(**changes):
    value = target_run(
        head_branch="codex-adapter-v5.0.0",
        head_sha="e4328a6ddde2da6e691b8127b01863b659a5537b",
    )
    value.update(changes)
    return value


def test_v5_missing_result_recovery_is_nonexecuting_and_requires_exact_adapter():
    values = comments(control_plane_release="ai-sdlc-v5.0.0")
    decision = decide(comment_values=values, run=v5_run())
    assert decision.action == "apply"
    assert "reconciliation-required" in decision.marker
    assert "ai-sdlc-source-result" not in decision.comment
    repeated = decide(
        comment_values=comments(decision.comment, control_plane_release="ai-sdlc-v5.0.0"),
        run=v5_run(),
    )
    assert repeated.action == "no-op"


@pytest.mark.parametrize(
    "change",
    [{"head_branch": "codex-adapter-v4.0.0"}, {"head_sha": "a" * 40}, {"head_sha": None}],
)
def test_v5_recovery_rejects_wrong_immutable_adapter(change):
    with pytest.raises(ReconciliationError, match="exact immutable consulting adapter"):
        decide(
            comment_values=comments(control_plane_release="ai-sdlc-v5.0.0"), run=v5_run(**change)
        )


@pytest.mark.parametrize("kind", ["result-receipt", "result-forwarded"])
def test_v5_trusted_terminal_evidence_waits_for_projection_not_missing_result(kind):
    values = comments(control_plane_release="ai-sdlc-v5.0.0")
    values.append(marker_comment(f"<!-- ai-sdlc-{kind}:v2 {{}} -->", "synthetic-result-writer"))
    with pytest.raises(ReconciliationError, match="terminal evidence awaits projection"):
        decide(comment_values=values, run=v5_run())


def test_retired_smoke_is_denied_before_target_evidence_lookup():
    with pytest.raises(ReconciliationError, match="retired maintenance issue"):
        admission_binding(
            [],
            source_issue="Young-Consultations/portfolio-tasks#176",
            delivery_id=DELIVERY,
            trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
            accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
        )
    values = comments(
        "<!-- ai-sdlc-v5-smoke-reservation:v2 {} -->", control_plane_release="ai-sdlc-v5.0.0"
    )
    with pytest.raises(ReconciliationError, match="retired maintenance reservation"):
        decide(comment_values=values, run=v5_run())


def test_v5_recovery_denies_other_target_before_target_lookup():
    values = comments(
        control_plane_release="ai-sdlc-v5.0.0", target_repository="Young-Consultations/slugger"
    )
    with pytest.raises(ReconciliationError, match="registered consulting target"):
        admission_binding(
            values,
            source_issue=SOURCE,
            delivery_id=DELIVERY,
            trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
            accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
        )


V51_EXPECTED_TARGETS = [
    (
        "Young-Consultations/consulting-playbook",
        "codex-adapter-v5.1.0",
        "aa31cbc346dd473b32f8fce6d7a92162ad7ae616",
    ),
    (
        "Young-Consultations/slugger",
        "codex-adapter-v5.1.0",
        "24ddbbded873b23b32fdd3066b888f54f0eff1e0",
    ),
]

V511_EXPECTED_TARGETS = [
    (
        "Young-Consultations/consulting-playbook",
        "codex-adapter-v5.1.1",
        "dca87987644d0128518a6e6a25e3ec384135e34a",
    ),
    (
        "Young-Consultations/slugger",
        "codex-adapter-v5.1.1",
        "133a06106acfce58c889f664a9223513e07ad0ab",
    ),
]


V512_EXPECTED_TARGETS = [
    (
        "Young-Consultations/consulting-playbook",
        "codex-adapter-v5.1.2",
        "2c3ba084056ae100aaa4bacda9bdf33139b41973",
    ),
    (
        "Young-Consultations/slugger",
        "codex-adapter-v5.1.2",
        "ede0e79bcb137c4e5d5c319a046317a1d212a73a",
    ),
]


@pytest.mark.parametrize(
    "release,targets",
    [
        ("ai-sdlc-v5.1.0", V51_EXPECTED_TARGETS),
        ("ai-sdlc-v5.1.1", V511_EXPECTED_TARGETS),
        ("ai-sdlc-v5.1.2", V512_EXPECTED_TARGETS),
    ],
)
@pytest.mark.parametrize("target_index", [0, 1])
def test_v51_exact_immutable_target_recovery(release, targets, target_index):
    target, ref, sha = targets[target_index]
    values = comments(control_plane_release=release, target_repository=target)
    run = target_run(
        head_branch=ref,
        head_sha=sha,
        repository={"full_name": target},
        html_url=f"https://github.com/{target}/actions/runs/36441714913",
    )
    log = target_log(target_repository=target)
    decision = decide(comment_values=values, run=run, run_log=log)
    assert decision.action == "apply" and decision.target_repository == target
    assert (
        "reconciliation-required" in decision.marker
        and "ai-sdlc-source-result" not in decision.comment
    )
    repeated = decide(
        comment_values=comments(
            decision.comment, control_plane_release=release, target_repository=target
        ),
        run=run,
        run_log=log,
    )
    assert repeated.action == "no-op"
    other = next(item for item in targets if item[0] != target)
    previous = V51_EXPECTED_TARGETS if release == "ai-sdlc-v5.1.1" else V511_EXPECTED_TARGETS
    wrong_release = next(item for item in previous if item[0] == target)
    for bad in (
        {"head_branch": "codex-adapter-v5.0.0"},
        {"head_sha": "a" * 40},
        {"head_sha": None},
        {"head_branch": other[1], "head_sha": other[2]},
        {"head_branch": wrong_release[1], "head_sha": wrong_release[2]},
    ):
        with pytest.raises(ReconciliationError, match="exact immutable reviewed adapter"):
            decide(comment_values=values, run={**run, **bad}, run_log=log)
    for kind in ("result-receipt", "result-forwarded"):
        marked = values + [
            marker_comment(f"<!-- ai-sdlc-{kind}:v2 {{}} -->", "synthetic-result-writer")
        ]
        with pytest.raises(ReconciliationError, match="terminal evidence awaits projection"):
            decide(comment_values=marked, run=run, run_log=log)


@pytest.mark.parametrize("release", ["ai-sdlc-v5.1.0", "ai-sdlc-v5.1.1", "ai-sdlc-v5.1.2"])
def test_v51_unknown_target_denied_before_lookup(release):
    values = comments(
        control_plane_release=release,
        target_repository="Young-Consultations/portfolio-tasks",
    )
    with pytest.raises(ReconciliationError, match="does not bind a reviewed target"):
        admission_binding(
            values,
            source_issue=SOURCE,
            delivery_id=DELIVERY,
            trusted_admission_authors=TRUSTED_ADMISSION_AUTHORS,
            accepted_control_plane_releases=ACCEPTED_CONTROL_PLANE_RELEASES,
        )
