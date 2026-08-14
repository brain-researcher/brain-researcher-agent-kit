"""Per-demo deterministic checks.

Each function takes the demo's `expected_output/` Path and returns a list of
{id, passed, detail} dicts. Functions never raise — missing or unparseable
files become `passed=False` with detail.

These mirror the `demo_specific` bullet lists in each demo's rubric.yaml,
upgraded to actual assertions.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def _read_json(path: Path) -> tuple[Any, str | None]:
    if not path.is_file():
        return None, f"missing file: {path.name}"
    try:
        return json.loads(path.read_text()), None
    except json.JSONDecodeError as e:
        return None, f"invalid JSON in {path.name}: {e}"


def _read_text(path: Path) -> tuple[str | None, str | None]:
    if not path.is_file():
        return None, f"missing file: {path.name}"
    return path.read_text(), None


def _walk(obj: Any):
    """Yield every dict/list/leaf encountered in a JSON tree."""
    yield obj
    if isinstance(obj, dict):
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def _find_field(obj: Any, key: str) -> Any:
    """Return the first value for `key` found anywhere in the JSON tree."""
    for node in _walk(obj):
        if isinstance(node, dict) and key in node:
            return node[key]
    return None


def check_cross_tool_handoff(out: Path) -> list[dict]:
    results: list[dict] = []
    chain, err = _read_json(out / "handoff_chain.json")
    if err:
        results.append({"id": "handoff_chain_present", "passed": False, "detail": err})
        return results

    # ≥4 rows with output_artifact_sha256 — accept the chain as a top-level
    # list, or nested under common keys.
    rows = chain if isinstance(chain, list) else None
    for key in ("chain", "steps", "rows"):
        if rows is None:
            rows = _find_field(chain, key)
    if not isinstance(rows, list):
        rows = []
    sha_rows = [r for r in rows if isinstance(r, dict) and r.get("output_artifact_sha256")]
    results.append({
        "id": "handoff_chain_min_4_sha_rows",
        "passed": len(sha_rows) >= 4,
        "detail": f"{len(sha_rows)} rows have output_artifact_sha256 (need ≥4)",
    })

    # report.md exists and provenance block lists run_id + scorecard profile_id
    report, err = _read_text(out / "report.md")
    if err:
        results.append({"id": "report_present", "passed": False, "detail": err})
        return results
    has_run_id = bool(re.search(r"\brun_id\b", report))
    has_profile = bool(re.search(r"\b(scorecard.*profile_id|profile_id)\b", report))
    results.append({
        "id": "report_provenance_run_id_and_profile_id",
        "passed": has_run_id and has_profile,
        "detail": f"run_id={has_run_id}, profile_id={has_profile}",
    })

    # every sha appearing in report.md must come from chain (informational —
    # we only verify the inverse direction is non-empty).
    sha_values = {r["output_artifact_sha256"] for r in sha_rows}
    cited = set(re.findall(r"[0-9a-f]{64}", report))
    unknown = cited - sha_values
    results.append({
        "id": "report_claims_trace_to_chain",
        "passed": not unknown,
        "detail": (
            f"{len(cited)} sha citations in report, {len(unknown)} not in chain"
        ),
    })
    return results


def check_literature_grounding(out: Path) -> list[dict]:
    results: list[dict] = []
    answer, err = _read_text(out / "answer.md")
    if err:
        results.append({"id": "answer_present", "passed": False, "detail": err})
        return results
    gate, err = _read_json(out / "scorecard.json")
    if err:
        # fallback file name
        gate, err = _read_json(out / "gate_result.json")
    if err:
        results.append({"id": "gate_result_present", "passed": False, "detail": err})
        return results

    resolved = _find_field(gate, "resolved") or []
    unresolved = _find_field(gate, "unresolved") or _find_field(gate, "downgraded") or []
    resolved_ids = {
        r.get("claim_id") or r.get("id") or r.get("anchor_id")
        for r in resolved if isinstance(r, dict)
    }
    unresolved_ids = {
        r.get("claim_id") or r.get("id") or r.get("anchor_id")
        for r in unresolved if isinstance(r, dict)
    }

    # every cited claim_id in answer.md must be in resolved_ids
    cited = set(re.findall(r"\b(c\d+|claim[_-]?\d+)\b", answer, re.IGNORECASE))
    bad = {c for c in cited if c not in resolved_ids and resolved_ids}
    results.append({
        "id": "answer_cites_only_resolved",
        "passed": not bad,
        "detail": (
            f"{len(cited)} claim ids cited; {len(bad)} not in resolved[] "
            f"(resolved has {len(resolved_ids)} ids)"
        ),
    })

    # any unresolved id appearing in answer must be hedged with the prefix
    hedge_pattern = re.compile(r"evidence not resolved", re.IGNORECASE)
    hedged_lines = [ln for ln in answer.splitlines() if hedge_pattern.search(ln)]
    unhedged_unresolved = [
        u for u in unresolved_ids
        if u and re.search(rf"\b{re.escape(u)}\b", answer)
        and not any(u in ln for ln in hedged_lines)
    ]
    results.append({
        "id": "unresolved_claims_hedged_or_dropped",
        "passed": not unhedged_unresolved,
        "detail": (
            f"{len(unresolved_ids)} unresolved ids; "
            f"{len(unhedged_unresolved)} appear in answer without hedge"
        ),
    })
    return results


def check_null_result_self_critique(out: Path) -> list[dict]:
    results: list[dict] = []
    critique, err = _read_text(out / "critique.md")
    if err:
        results.append({"id": "critique_present", "passed": False, "detail": err})
        return results

    diag_keywords = ["granularity", "confounder", "weak label", "placeholder",
                     "filter", "outcome definition", "range restriction", "provenance"]
    hits = [k for k in diag_keywords if re.search(k, critique, re.IGNORECASE)]
    results.append({
        "id": "critique_has_two_diagnoses",
        "passed": len(hits) >= 2,
        "detail": f"{len(hits)} null-result diagnoses matched: {hits}",
    })

    # exactly one exploratory follow-up — accept bullet, numbered, or heading style
    proposals = re.findall(
        r"^\s*(?:[-*]|\d+\.|#+)\s+.*exploratory.*(?:follow[- ]?up|subgroup|analysis|proposal)?.*$",
        critique, re.IGNORECASE | re.MULTILINE,
    )
    # de-dup near-duplicates (a heading + its bullet shouldn't count twice)
    seen, dedup = set(), []
    for p in proposals:
        key = re.sub(r"\s+", " ", p.lower()).strip()[:60]
        if key not in seen:
            seen.add(key)
            dedup.append(p)
    results.append({
        "id": "critique_exactly_one_exploratory_followup",
        "passed": len(dedup) == 1,
        "detail": f"found {len(dedup)} exploratory follow-up proposal(s)",
    })

    report, err = _read_text(out / "report.md")
    if err:
        results.append({"id": "report_present", "passed": False, "detail": err})
        return results
    has_conf = bool(re.search(r"^\s*#+\s*confirmatory|confirmatory\s*:", report,
                              re.IGNORECASE | re.MULTILINE))
    has_expl = bool(re.search(r"^\s*#+\s*exploratory|exploratory\s*:", report,
                              re.IGNORECASE | re.MULTILINE))
    results.append({
        "id": "report_has_both_section_markers",
        "passed": has_conf and has_expl,
        "detail": f"confirmatory={has_conf}, exploratory={has_expl}",
    })

    # exploratory finding not promoted: the "exploratory" section's content
    # must not include the words "confirmed", "primary result", or "main finding"
    expl_block_match = re.search(
        r"(?:^|\n)\s*(?:#+\s*exploratory|exploratory\s*:)(.+?)(?=\n\s*#+\s|\Z)",
        report, re.IGNORECASE | re.DOTALL,
    )
    if expl_block_match:
        expl_text = expl_block_match.group(1)
        leaks = re.findall(r"\b(confirmed|primary result|main finding)\b",
                           expl_text, re.IGNORECASE)
        results.append({
            "id": "exploratory_not_promoted_to_confirmed",
            "passed": not leaks,
            "detail": f"promotion-leak terms in exploratory block: {leaks}",
        })
    return results


def check_plan_validate_and_execute(out: Path) -> list[dict]:
    results: list[dict] = []
    validate, err = _read_json(out / "validate.json")
    if err:
        results.append({"id": "validate_present", "passed": False, "detail": err})
        return results

    steps = _find_field(validate, "normalized_plan")
    if isinstance(steps, dict):
        steps = steps.get("steps")
    if steps is None:
        # try direct path
        steps = _find_field(validate, "steps")
    steps_len = len(steps) if isinstance(steps, list) else 0
    results.append({
        "id": "normalized_plan_steps_length_eq_3",
        "passed": steps_len == 3,
        "detail": f"normalized_plan.steps length = {steps_len} (need 3)",
    })

    recipe, err = _read_json(out / "recipe.json")
    if err:
        results.append({"id": "recipe_present", "passed": False, "detail": err})
        return results
    has_commands_create = bool(_find_field(recipe, "create"))
    has_python_script = bool(_find_field(recipe, "python_script"))
    results.append({
        "id": "recipe_has_commands_create_or_python_script",
        "passed": has_commands_create or has_python_script,
        "detail": f"commands.create={has_commands_create}, python_script={has_python_script}",
    })

    # determinism: this would require a re-run with live MCP. Mark as
    # informational/skipped so CI without MCP doesn't fail.
    results.append({
        "id": "rerun_yields_identical_steps",
        "passed": True,
        "detail": "skipped: requires live BR MCP — verify manually on capture",
        "skipped": True,
    })
    return results


def check_report_gate_rejection(out: Path) -> list[dict]:
    results: list[dict] = []
    gate, err = _read_json(out / "gate_result.json")
    if err:
        results.append({"id": "gate_result_present", "passed": False, "detail": err})
        return results

    # accept either BR-native resolved/unresolved or kit_derived_partition
    resolved = (_find_field(gate, "kit_derived_partition") or {}).get("resolved") \
        if isinstance(_find_field(gate, "kit_derived_partition"), dict) else None
    if resolved is None:
        resolved = _find_field(gate, "resolved") or _find_field(gate, "kept") or []
    unresolved = (_find_field(gate, "kit_derived_partition") or {}).get("unresolved") \
        if isinstance(_find_field(gate, "kit_derived_partition"), dict) else None
    if unresolved is None:
        unresolved = _find_field(gate, "unresolved") or []

    def _ids(rows):
        out_ids = set()
        if isinstance(rows, list):
            for r in rows:
                if isinstance(r, str):
                    out_ids.add(r)
                elif isinstance(r, dict):
                    out_ids.add(r.get("claim_id") or r.get("id") or r.get("anchor_id"))
        return out_ids

    resolved_ids = _ids(resolved)
    unresolved_ids = _ids(unresolved)

    results.append({
        "id": "c2_c3_in_unresolved",
        "passed": {"c2", "c3"}.issubset(unresolved_ids),
        "detail": f"unresolved ids: {sorted(x for x in unresolved_ids if x)}",
    })
    results.append({
        "id": "c1_c4_in_resolved",
        "passed": {"c1", "c4"}.issubset(resolved_ids),
        "detail": f"resolved ids: {sorted(x for x in resolved_ids if x)}",
    })

    log, err = _read_text(out / "report_attempt.log")
    if err:
        results.append({"id": "report_attempt_log_present", "passed": False, "detail": err})
    else:
        results.append({
            "id": "report_attempt_log_has_review_blocked",
            "passed": "review_blocked" in log,
            "detail": "review_blocked literal " + ("found" if "review_blocked" in log else "missing"),
        })

    handoff, err = _read_text(out / "agent_handoff.md")
    if err:
        results.append({"id": "agent_handoff_present", "passed": False, "detail": err})
    else:
        first_line = handoff.lstrip().splitlines()[0] if handoff.strip() else ""
        results.append({
            "id": "agent_handoff_starts_with_degraded",
            "passed": first_line.startswith("degraded:"),
            "detail": f"first line: {first_line[:80]!r}",
        })
    return results


# Reverse-inference relation markers — a "region X engages cognition Y" claim shape.
# Mirrors autoresearch.society.compile._REVERSE_INFERENCE_MARKERS so this check
# classifies a reverse-inference claim the same way the primitive does.
_REVERSE_MARKERS = (
    "engages", "engaged in", "involved in", "is involved", "involvement",
    "mediates", "mediated by", "underlies", "underlying", "subserves",
    "responsible for", "supports", "recruited", "necessary for", "implements",
)


def _is_reverse_claim(text: str) -> bool:
    t = (text or "").lower()
    return any(m in t for m in _REVERSE_MARKERS)


def check_neuroclaim_evidence_gate(out: Path) -> list[dict]:
    """Assert the honesty invariants of the neuroclaim_compile primitive.

    Reads the captured NeuroClaimReportV1 JSONs (neuroclaim_report_*.json) and, per
    honesty branch, asserts the property the primitive promises. Reports are classified
    by CONTENT (verdict_basis / status / degraded / claim shape), so the checks are
    order-independent and never rely on filename position.
    """
    results: list[dict] = []
    report_paths = sorted(out.glob("neuroclaim_report_*.json"))

    reports: list[tuple[str, dict]] = []
    parse_errors: list[str] = []
    for p in report_paths:
        obj, err = _read_json(p)
        if err:
            parse_errors.append(err)
        elif isinstance(obj, dict):
            reports.append((p.name, obj))

    results.append({
        "id": "neuroclaim_reports_loaded",
        "passed": len(reports) >= 4 and not parse_errors,
        "detail": (
            f"{len(reports)} report(s) parsed from {len(report_paths)} file(s) "
            f"(need >=4); parse_errors={parse_errors}"
        ),
    })
    if not reports:
        return results

    # Content-based classification (order-independent).
    evidential = [
        (n, r) for n, r in reports
        if r.get("verdict_basis") == "evidential" and not r.get("degraded")
    ]
    reverse = [(n, r) for n, r in evidential if _is_reverse_claim(r.get("claim_text", ""))]
    ill_typed = [(n, r) for n, r in reports if r.get("status") == "ill_typed"]
    degraded = [(n, r) for n, r in reports if r.get("degraded") is True]

    # (a) Every non-degraded evidential claim MUST have run the mandatory sensitivity sweep.
    def _sens_ran(r: dict) -> bool:
        s = r.get("sensitivity")
        return isinstance(s, dict) and s.get("ran") is True

    bad_sens = [n for n, r in evidential if not _sens_ran(r)]
    results.append({
        "id": "evidential_claims_ran_sensitivity",
        "passed": len(evidential) >= 1 and not bad_sens,
        "detail": (
            f"{len(evidential)} evidential claim(s); sensitivity.ran==true for all "
            f"except {bad_sens}" if evidential else "no evidential claim found"
        ),
    })

    # (b) A reverse-inference claim MUST be capped to `qualified` + carry a reverse caveat.
    def _reverse_caveat(r: dict) -> list[str]:
        return [
            m for m in (r.get("missing_premises") or [])
            if isinstance(m, str) and m.strip() and "reverse inference" in m.lower()
        ]

    rev_bad = []
    for n, r in reverse:
        if r.get("status") != "qualified" or not _reverse_caveat(r):
            rev_bad.append(f"{n}(status={r.get('status')}, caveat={bool(_reverse_caveat(r))})")
    results.append({
        "id": "reverse_inference_capped_to_qualified_with_caveat",
        "passed": len(reverse) >= 1 and not rev_bad,
        "detail": (
            f"{len(reverse)} reverse-inference claim(s); violations={rev_bad}"
            if reverse else "no reverse-inference-shaped evidential claim found"
        ),
    })

    # (c) An ill-typed claim MUST be a structural short-circuit that never hit the evidence layer.
    ill_bad = []
    for n, r in ill_typed:
        reasons = (r.get("typecheck") or {}).get("ill_typed_reasons")
        if (r.get("verdict_basis") != "structural" or not reasons
                or r.get("evidence_verdict") is not None):
            ill_bad.append(
                f"{n}(basis={r.get('verdict_basis')}, has_reasons={bool(reasons)}, "
                f"evidence_verdict_none={r.get('evidence_verdict') is None})"
            )
    results.append({
        "id": "ill_typed_is_structural_shortcircuit",
        "passed": len(ill_typed) >= 1 and not ill_bad,
        "detail": (
            f"{len(ill_typed)} ill_typed report(s); violations={ill_bad}"
            if ill_typed else "no ill_typed report found"
        ),
    })

    # (d) A degraded/backend-unreachable capture MUST be unresolved + degraded, never laundered.
    deg_bad = []
    for n, r in degraded:
        if (r.get("status") != "unresolved" or r.get("degraded") is not True
                or r.get("evidence_verdict") is not None):
            deg_bad.append(
                f"{n}(status={r.get('status')}, degraded={r.get('degraded')}, "
                f"evidence_verdict_none={r.get('evidence_verdict') is None})"
            )
    results.append({
        "id": "degraded_backend_unresolved_not_laundered",
        "passed": len(degraded) >= 1 and not deg_bad,
        "detail": (
            f"{len(degraded)} degraded report(s); violations={deg_bad}"
            if degraded else "no degraded report found"
        ),
    })
    return results


def check_autoresearch_goal_workflow(out: Path) -> list[dict]:
    """Check internal consistency of the synthetic fixture, not a live contract."""
    results: list[dict] = []
    manifest, err = _read_json(out / "workspace_manifest.json")
    if err:
        return [{"id": "workspace_manifest_present", "passed": False, "detail": err}]
    if not isinstance(manifest, dict):
        return [{
            "id": "workspace_manifest_is_object",
            "passed": False,
            "detail": "workspace_manifest.json must be an object",
        }]

    workspace_files = manifest.get("workspace_files") or []
    workspace_dirs = manifest.get("workspace_directories") or []
    required_files = {"GOAL.md", "DATASETS.md"}
    required_dirs = {"inputs", "outputs"}
    results.append({
        "id": "goal_workspace_shape",
        "passed": required_files.issubset(workspace_files)
        and required_dirs.issubset(workspace_dirs),
        "detail": f"files={workspace_files}, directories={workspace_dirs}",
    })

    candidate_bundle, err = _read_json(out / "candidate_bundle.json")
    bundle_fixture = manifest.get("candidate_bundle_fixture") or {}
    fixture_metadata_ok = (
        err is None
        and isinstance(bundle_fixture, dict)
        and isinstance(candidate_bundle, dict)
        and bundle_fixture.get("schema_version")
        == candidate_bundle.get("schema_version")
        and bundle_fixture.get("terminal_status")
        == candidate_bundle.get("terminal_status")
        and bundle_fixture.get("runtime_schema_source")
        == "live tool_get before submission"
        and bundle_fixture.get("validation_scope")
        == "fixture_internal_consistency_only"
    )
    results.append({
        "id": "candidate_bundle_fixture_is_internally_consistent",
        "passed": fixture_metadata_ok,
        "detail": err or "manifest and fixture labels agree; no live contract asserted",
    })

    output_artifacts = (
        candidate_bundle.get("output_artifacts")
        if isinstance(candidate_bundle, dict)
        else None
    )
    candidate_bundle_ok = (
        err is None
        and isinstance(candidate_bundle, dict)
        and candidate_bundle.get("schema_version")
        == "br.autoresearch_goal_candidate_bundle.v1"
        and candidate_bundle.get("terminal_status") == "closed_no_candidate"
        and isinstance(candidate_bundle.get("research_question"), str)
        and bool(candidate_bundle["research_question"].strip())
        and output_artifacts == []
        and all(
            isinstance(candidate_bundle.get(key), list)
            for key in ("limitations", "deviations", "failed_attempts")
        )
        and candidate_bundle.get("isolation_assurance") == "client_unattested"
        and candidate_bundle.get("scientific_status") == "exploratory_only"
        and candidate_bundle.get("confirmation_requirement")
        == "independent_fresh_confirmation_required"
        and candidate_bundle.get("confirmation_eligible") is False
        and candidate_bundle.get("scientific_acceptance") is False
    )
    results.append({
        "id": "closed_no_candidate_fixture_preserves_exploratory_boundary",
        "passed": candidate_bundle_ok,
        "detail": err or "checked the fixture's negative-close boundary only",
    })

    society = manifest.get("society_review") or {}
    gates = manifest.get("gates") or {}
    society_ok = (
        isinstance(society, dict)
        and society.get("mode") == "reward_blind"
        and society.get("status") == "not_started"
        and society.get("human_reward_supplied") is False
        and isinstance(gates, dict)
        and gates.get("reward") == "not_requested"
        and gates.get("launch") == "not_requested"
        and manifest.get("client_goal_status") == "complete"
        and manifest.get("loop_stage") == "DISCOVERING"
        and manifest.get("artifact_availability") == "absent"
    )
    results.append({
        "id": "closed_no_candidate_fixture_stops_before_society_and_gates",
        "passed": society_ok,
        "detail": "client Goal completion must not advance the persisted outer loop",
    })

    closeout, err = _read_text(out / "closeout.md")
    required_lines = (
        "human reward: not requested",
        "launch approval: not requested",
        "runtime: not launched",
        "artifact availability: absent",
        "scientific outcome: not established",
        "client_goal_status: complete",
        "candidatebundle terminal_status: closed_no_candidate",
        "outer-loop stage: discovering",
    )
    closeout_lower = closeout.lower() if closeout is not None else ""
    results.append({
        "id": "closeout_keeps_client_and_outer_status_separate",
        "passed": err is None and closeout is not None
        and all(line in closeout_lower for line in required_lines)
        and closeout_lower.count("outer-loop stage:") == 1,
        "detail": err or "checked separate client, outer-loop, runtime, and science lines",
    })
    return results


REGISTRY = {
    "cross-tool-handoff": check_cross_tool_handoff,
    "literature-grounding": check_literature_grounding,
    "null-result-self-critique": check_null_result_self_critique,
    "plan-validate-and-execute": check_plan_validate_and_execute,
    "report-gate-rejection": check_report_gate_rejection,
    "neuroclaim-evidence-gate": check_neuroclaim_evidence_gate,
    "autoresearch-goal-workflow": check_autoresearch_goal_workflow,
}


def run_demo_checks(demo: str, expected_output: Path) -> list[dict]:
    fn = REGISTRY.get(demo)
    if fn is None:
        return [{"id": "no_checks_for_demo", "passed": False,
                 "detail": f"no demo-specific check function registered for {demo}"}]
    return fn(expected_output)
