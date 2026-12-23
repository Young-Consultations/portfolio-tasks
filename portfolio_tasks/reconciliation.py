"""Source-owned reconciliation for admitted deliveries missing a terminal result."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from typing import Any

_ISSUE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}#[1-9][0-9]*$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}$")
_IDENTITY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_ADAPTER_REF = re.compile(
    r"codex-adapter-v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
    r"(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?"
)
_ADMISSION = re.compile(
    r"^[ \t]*<!-- ai-sdlc-admission:v2 (?P<payload>\{[^\r\n]*\}) -->[ \t]*\r?$",
    re.MULTILINE,
)
_SOURCE_RESULT = re.compile(
    r"^[ \t]*<!-- ai-sdlc-source-result:v2 (?P<payload>\{[^\r\n]*\}) -->[ \t]*\r?$",
    re.MULTILINE,
)
_RECONCILIATION = re.compile(
    r"^[ \t]*<!-- ai-sdlc-reconciliation:v1 (?P<payload>\{[^\r\n]*\}) -->[ \t]*\r?$",
    re.MULTILINE,
)
_ADMISSION_FIELDS = {
    "contract_version",
    "control_plane_release",
    "delivery_id",
    "correlation_id",
    "source_issue",
    "target_repository",
}
_ALLOWED_CONCLUSIONS = {"failure", "cancelled", "timed_out"}
_EXPECTED_TARGET_WORKFLOW = ".github/workflows/codex-execute.yml"
_SOURCE_WORKFLOW_AUTHOR = "github-actions[bot]"
_EXECUTION_INPUT_LOG_KEY = "EXECUTION_INPUT_JSON:"
_V5_RELEASE = "ai-sdlc-v5.0.0"
_V5_TARGET = "Young-Consultations/consulting-playbook"
_V5_ADAPTER_REF = "codex-adapter-v5.0.0"
_V5_ADAPTER_SHA = "e4328a6ddde2da6e691b8127b01863b659a5537b"
_V51_RELEASE = "ai-sdlc-v5.1.0"
_V51_ADAPTERS = {
    "Young-Consultations/consulting-playbook": (
        "codex-adapter-v5.1.0",
        "aa31cbc346dd473b32f8fce6d7a92162ad7ae616",
    ),
    "Young-Consultations/slugger": (
        "codex-adapter-v5.1.0",
        "24ddbbded873b23b32fdd3066b888f54f0eff1e0",
    ),
}
_V511_RELEASE = "ai-sdlc-v5.1.1"
_V511_ADAPTERS = {
    "Young-Consultations/consulting-playbook": (
        "codex-adapter-v5.1.1",
        "dca87987644d0128518a6e6a25e3ec384135e34a",
    ),
    "Young-Consultations/slugger": (
        "codex-adapter-v5.1.1",
        "133a06106acfce58c889f664a9223513e07ad0ab",
    ),
}
_V512_RELEASE = "ai-sdlc-v5.1.2"
_V512_ADAPTERS = {
    "Young-Consultations/consulting-playbook": (
        "codex-adapter-v5.1.2",
        "2c3ba084056ae100aaa4bacda9bdf33139b41973",
    ),
    "Young-Consultations/slugger": (
        "codex-adapter-v5.1.2",
        "ede0e79bcb137c4e5d5c319a046317a1d212a73a",
    ),
}
_V51_RELEASE_ADAPTERS = {
    _V51_RELEASE: _V51_ADAPTERS,
    _V511_RELEASE: _V511_ADAPTERS,
    _V512_RELEASE: _V512_ADAPTERS,
}
_RETIRED_SMOKE_SOURCE = "Young-Consultations/portfolio-tasks#176"
_RETIRED_SMOKE_MARKER = "ai-sdlc-v5-smoke-reservation:v2"


class ReconciliationError(ValueError):
    """The supplied recovery evidence is absent, ambiguous, or contradictory."""


@dataclass(frozen=True)
class Marker:
    author: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class ReconciliationDecision:
    action: str
    marker: str
    comment: str
    target_repository: str


def _markers(pattern: re.Pattern[str], comments: object) -> list[Marker]:
    if not isinstance(comments, list):
        raise ReconciliationError("issue comments are not a list")
    values: list[Marker] = []
    for comment in comments:
        if not isinstance(comment, Mapping) or not isinstance(comment.get("body"), str):
            continue
        user = comment.get("user")
        author = user.get("login") if isinstance(user, Mapping) else None
        if not isinstance(author, str) or not author:
            continue
        for match in pattern.finditer(comment["body"]):
            try:
                payload = json.loads(match.group("payload"))
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict):
                values.append(Marker(author, payload))
    return values


def admission_binding(
    comments: object,
    *,
    source_issue: str,
    delivery_id: str,
    trusted_admission_authors: AbstractSet[str],
    accepted_control_plane_releases: AbstractSet[str],
) -> dict[str, str]:
    """Return the unique trusted durable admission binding for one logical delivery."""
    if source_issue == _RETIRED_SMOKE_SOURCE:
        raise ReconciliationError("retired maintenance issue")
    if isinstance(comments, list) and any(
        isinstance(comment, Mapping)
        and isinstance(comment.get("body"), str)
        and _RETIRED_SMOKE_MARKER in comment["body"]
        for comment in comments
    ):
        raise ReconciliationError("retired maintenance reservation")
    if _ISSUE.fullmatch(source_issue) is None or _IDENTITY.fullmatch(delivery_id) is None:
        raise ReconciliationError("source or delivery identity is invalid")
    if not trusted_admission_authors or not accepted_control_plane_releases:
        raise ReconciliationError("trusted admission policy is unavailable")

    matches: list[dict[str, str]] = []
    for marker in _markers(_ADMISSION, comments):
        payload = marker.payload
        if marker.author not in trusted_admission_authors:
            continue
        if payload.get("delivery_id") != delivery_id or payload.get("source_issue") != source_issue:
            continue
        if payload.get("control_plane_release") not in accepted_control_plane_releases:
            continue
        if not _ADMISSION_FIELDS <= set(payload):
            continue
        binding = {field: payload[field] for field in _ADMISSION_FIELDS}
        if not all(isinstance(value, str) and value for value in binding.values()):
            continue
        if _REPOSITORY.fullmatch(binding["target_repository"]) is None:
            continue
        matches.append(binding)
    if len(matches) != 1:
        raise ReconciliationError("delivery does not have exactly one trusted admission binding")
    binding = matches[0]
    if (
        binding["control_plane_release"] == _V5_RELEASE
        and binding["target_repository"] != _V5_TARGET
    ):
        raise ReconciliationError("v5 admission does not bind the registered consulting target")
    if (
        binding["control_plane_release"] in _V51_RELEASE_ADAPTERS
        and binding["target_repository"]
        not in _V51_RELEASE_ADAPTERS[binding["control_plane_release"]]
    ):
        raise ReconciliationError("v5.1 admission does not bind a reviewed target")
    return binding


def _has_terminal_result(comments: object, delivery_id: str) -> bool:
    return any(
        marker.author == _SOURCE_WORKFLOW_AUTHOR
        and marker.payload.get("delivery_id") == delivery_id
        for marker in _markers(_SOURCE_RESULT, comments)
    )


def _labels(issue: Mapping[str, Any]) -> set[str]:
    labels = issue.get("labels")
    if not isinstance(labels, list):
        return set()
    return {
        str(item["name"])
        for item in labels
        if isinstance(item, Mapping) and isinstance(item.get("name"), str)
    }


def _logged_execution_inputs(target_run_log: str) -> list[dict[str, Any]]:
    if not isinstance(target_run_log, str) or not target_run_log:
        raise ReconciliationError("target workflow logs are unavailable")
    decoder = json.JSONDecoder()
    values: list[dict[str, Any]] = []
    for line in target_run_log.splitlines():
        position = line.find(_EXECUTION_INPUT_LOG_KEY)
        if position < 0:
            continue
        tail = line[position + len(_EXECUTION_INPUT_LOG_KEY) :].lstrip()
        object_start = tail.find("{")
        if object_start < 0:
            continue
        try:
            payload, _ = decoder.raw_decode(tail[object_start:])
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            values.append(payload)
    return values


def _run_is_bound_to_delivery(
    target_run_log: str, *, binding: Mapping[str, str], delivery_id: str
) -> bool:
    return any(
        payload.get("contract_version") == binding["contract_version"]
        and payload.get("delivery_id") == delivery_id
        and payload.get("correlation_id") == binding["correlation_id"]
        and payload.get("source_issue") == binding["source_issue"]
        and payload.get("target_repository") == binding["target_repository"]
        for payload in _logged_execution_inputs(target_run_log)
    )


def decide_missing_result_reconciliation(
    *,
    issue: Mapping[str, Any],
    comments: object,
    source_issue: str,
    delivery_id: str,
    target_run: Mapping[str, Any],
    target_run_log: str,
    trusted_result_authors: AbstractSet[str],
    trusted_admission_authors: AbstractSet[str],
    accepted_control_plane_releases: AbstractSet[str],
) -> ReconciliationDecision:
    """Validate failed workflow evidence without inventing a target execution result."""
    binding = admission_binding(
        comments,
        source_issue=source_issue,
        delivery_id=delivery_id,
        trusted_admission_authors=trusted_admission_authors,
        accepted_control_plane_releases=accepted_control_plane_releases,
    )
    if binding["contract_version"] != "ai-sdlc-contract/v2":
        raise ReconciliationError("admission uses an unsupported contract")
    if _has_terminal_result(comments, delivery_id):
        raise ReconciliationError("delivery already has a receiver-validated terminal result")

    release = binding["control_plane_release"]
    v5 = release in {_V5_RELEASE, _V51_RELEASE, _V511_RELEASE, _V512_RELEASE}
    if v5:
        if not trusted_result_authors or not isinstance(comments, list):
            raise ReconciliationError("v5 result trust or comments unavailable")
        terminal_markers = ("ai-sdlc-result-receipt:v2", "ai-sdlc-result-forwarded:v2")
        for comment in comments:
            if not isinstance(comment, Mapping):
                raise ReconciliationError("invalid v5 comment evidence")
            user = comment.get("user")
            body = comment.get("body")
            if not isinstance(user, Mapping) or not isinstance(body, str):
                raise ReconciliationError("invalid v5 comment evidence")
            if user.get("login") in trusted_result_authors and any(
                kind in body for kind in terminal_markers
            ):
                raise ReconciliationError("trusted terminal evidence awaits projection")

    run_id = target_run.get("id")
    target = binding["target_repository"]
    repository = target_run.get("repository")
    run_repo = repository.get("full_name") if isinstance(repository, Mapping) else None
    if not isinstance(run_id, int) or run_id < 1 or run_repo != target:
        raise ReconciliationError("target workflow run is not bound to the admitted target")
    if target_run.get("path") != _EXPECTED_TARGET_WORKFLOW:
        raise ReconciliationError("target workflow run does not use the registered execution path")
    adapter_ref = target_run.get("head_branch")
    if not isinstance(adapter_ref, str) or _ADAPTER_REF.fullmatch(adapter_ref) is None:
        raise ReconciliationError("target workflow run does not use an immutable adapter release")
    if release == _V5_RELEASE and (
        adapter_ref != _V5_ADAPTER_REF or target_run.get("head_sha") != _V5_ADAPTER_SHA
    ):
        raise ReconciliationError("v5 target run is not the exact immutable consulting adapter")
    if (
        release in _V51_RELEASE_ADAPTERS
        and (adapter_ref, target_run.get("head_sha")) != _V51_RELEASE_ADAPTERS[release][target]
    ):
        raise ReconciliationError("v5.1 target run is not the exact immutable reviewed adapter")
    if target_run.get("event") != "workflow_dispatch" or target_run.get("status") != "completed":
        raise ReconciliationError("target workflow run is not a completed admitted dispatch")
    conclusion = target_run.get("conclusion")
    if conclusion not in _ALLOWED_CONCLUSIONS:
        raise ReconciliationError("target workflow run does not prove a failed transport attempt")
    run_url = target_run.get("html_url")
    expected_url = f"https://github.com/{target}/actions/runs/{run_id}"
    if run_url != expected_url:
        raise ReconciliationError("target workflow run URL does not match its repository and id")
    if not _run_is_bound_to_delivery(target_run_log, binding=binding, delivery_id=delivery_id):
        raise ReconciliationError("target workflow logs do not bind the run to this delivery")

    evidence = {
        "contract_version": binding["contract_version"],
        "correlation_id": binding["correlation_id"],
        "delivery_id": delivery_id,
        "recovery_status": "reconciliation-required",
        "source_issue": source_issue,
        "target_adapter_ref": adapter_ref,
        "target_repository": target,
        "target_run_conclusion": conclusion,
        "target_run_id": run_id,
        "target_run_url": run_url,
        "target_workflow_path": _EXPECTED_TARGET_WORKFLOW,
    }
    marker = (
        "<!-- ai-sdlc-reconciliation:v1 "
        + json.dumps(evidence, sort_keys=True, separators=(",", ":"))
        + " -->"
    )

    prior = [
        marker.payload
        for marker in _markers(_RECONCILIATION, comments)
        if marker.author == _SOURCE_WORKFLOW_AUTHOR
    ]
    if any(item == evidence for item in prior):
        return ReconciliationDecision("no-op", marker, "", target)
    if any(
        item.get("delivery_id") == delivery_id and item.get("target_run_id") == run_id
        for item in prior
    ):
        raise ReconciliationError("conflicting reconciliation evidence exists for this target run")

    if issue.get("state") != "open" or "status:queued" not in _labels(issue):
        raise ReconciliationError("source is not an open queued delivery")

    comment = (
        marker
        + "\n"
        + """### Execution reconciliation required

The admitted delivery has no receiver-validated terminal result. The cited target workflow completed unsuccessfully and its logs bind that run to this exact delivery, so the queued projection is being cleared for human reconciliation. This record does **not** infer a target execution result.

Repair the failed prerequisite, review the evidence, and explicitly authorize any unchanged retry. Preserve the existing delivery and correlation identity; do not create a replacement delivery merely to escape the failed attempt.
"""
    )
    return ReconciliationDecision("apply", marker, comment, target)
