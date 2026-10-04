"""Independent bounded audit of the new period-83 necessary-condition result."""
import hashlib
import json
from pathlib import Path
import random
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PRODUCER = ROOT / "scripts" / "period83_difference_verify.py"
STARTED_RESULT = ROOT / "results" / "period83_difference_v1" / "STARTED.json"
SAVED_RESULT = ROOT / "results" / "period83_difference_v1" / "result.json"
INPUT = ROOT / "results" / "breadth_first_eight_v1.json"
OWN_MARKER = OUT / "STARTED.json"
OWN_RESULT = OUT / "audit_result.json"
P, T, K = 83, 83, 30
SCALES = tuple(range(1, 42))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def source_input_hash():
    text = PRODUCER.read_text(encoding="utf-8")
    match = re.search(r"(?m)^INPUT_SHA\s*=\s*'([0-9a-f]{64})'\s*$", text)
    if not match:
        raise RuntimeError("pinned input digest literal missing from authorized source")
    return match.group(1)


def scaled_delta(delta, a):
    x = (delta * a) % P
    return min(x, P - x)


def translated_interval_accepts(x, y):
    return any((x - start) % P < K and (y - start) % P < K for start in range(P))


def worst_for_scale(seq, a):
    distances = [scaled_delta(seq[i + T] - seq[i], a) for i in range(len(seq) - T)]
    return max(distances, default=0), distances


def direct_fits(seq, a):
    return all(translated_interval_accepts((a * seq[i]) % P, (a * seq[i + T]) % P)
               for i in range(len(seq) - T))


def synthetic_controls():
    pair_checks = 0
    for x in range(P):
        for y in range(P):
            expected = scaled_delta(y - x, 1) < K
            if translated_interval_accepts(x, y) != expected:
                raise RuntimeError(f"translated interval control failed at {(x, y)}")
            pair_checks += 1
    boundaries = {}
    for delta in (0, 29, 30, 41, 42, 53, 54, 82):
        accepted = scaled_delta(delta, 1) < K
        wanted = delta in (0, 29, 54, 82)
        if accepted != wanted:
            raise RuntimeError("cyclic interval boundary control failed")
        boundaries[str(delta)] = accepted
    rng = random.Random(860583)
    key = [rng.randrange(P) for _ in range(T)]
    inv7 = pow(7, -1, P)
    plants = [[(inv7 * rng.randrange(K) + key[i % T]) % P for i in range(n)] for n in LENGTHS]
    if not all(all(worst_for_scale(body, a)[0] < K for a in (7, P - 7)) for body in plants):
        raise RuntimeError("fixed-seed planted model control failed")
    return {"all_residue_pair_interval_checks": pair_checks,
            "boundary_acceptance": boundaries, "fixed_seed_plant_body_count": len(plants),
            "fixed_seed_plant_scales": [7, P - 7], "seed": 860583}


def main():
    # Verify exclusive marker and source/result bindings before opening the input.
    if not OWN_MARKER.exists():
        raise RuntimeError("own STARTED marker is missing")
    marker = json.loads(OWN_MARKER.read_text(encoding="utf-8-sig"))
    if marker.get("audit_source_sha256") != sha(Path(__file__)):
        raise RuntimeError("audit source hash differs from STARTED marker")
    expected = source_input_hash()
    if marker.get("expected_input_sha256") != expected:
        raise RuntimeError("expected input hash differs from literal in authorized source")
    if marker.get("producer_source_sha256") != sha(PRODUCER):
        raise RuntimeError("authorized producer source changed since marker")
    if marker.get("saved_result_sha256") != sha(SAVED_RESULT):
        raise RuntimeError("authorized saved result changed since marker")
    if marker.get("saved_started_sha256") != sha(STARTED_RESULT):
        raise RuntimeError("authorized saved STARTED record changed since marker")

    observed = sha(INPUT)
    if observed != expected:
        raise RuntimeError("pinned first-eight input hash mismatch")
    blob = INPUT.read_bytes()
    data = json.loads(blob)
    rows = data.get("body_rows")
    if not isinstance(rows, list) or len(rows) != 8 or tuple(len(v) for _, v in rows) != LENGTHS:
        raise RuntimeError("first-eight body shape mismatch")
    if sum(map(len, (v for _, v in rows))) != 914:
        raise RuntimeError("first-eight pooled label count mismatch")
    for name, seq in rows:
        if any(type(x) is not int or not 0 <= x < P for x in seq):
            raise RuntimeError(f"invalid residue in {name}")

    saved = json.loads(SAVED_RESULT.read_text(encoding="utf-8"))
    expected_spec = json.loads(STARTED_RESULT.read_text(encoding="utf-8"))
    if saved.get("spec") != expected_spec:
        raise RuntimeError("saved result does not carry its STARTED specification")
    if (expected_spec.get("period"), expected_spec.get("modulus"), expected_spec.get("plaintext_rank_count"), expected_spec.get("scales")) != (T, P, K, list(SCALES)):
        raise RuntimeError("frozen period/modulus/rank/scale menu mismatch")
    controls = synthetic_controls()
    if saved.get("controls", {}).get("all_residue_pair_interval_comparisons") != controls["all_residue_pair_interval_checks"]:
        raise RuntimeError("saved synthetic interval comparison count mismatch")
    saved_controls = saved.get("controls", {})
    if saved_controls.get("fixed_seed_planted_bodies") != controls["fixed_seed_plant_body_count"] or saved_controls.get("plant_scale") != 7 or saved_controls.get("plant_seed") != 860583:
        raise RuntimeError("saved fixed-seed plant control metadata mismatch")
    if saved_controls.get("boundary_controls") != [{"difference": int(d), "accepted": accepted} for d, accepted in controls["boundary_acceptance"].items()]:
        raise RuntimeError("saved interval boundary control mismatch")

    if len(saved.get("bodies", [])) != 8:
        raise RuntimeError("saved result must contain 8 body records")
    common_survivors = set(SCALES)
    audited_bodies = []
    cases_checked = witness_checks = reversal_checks = direct_checks = direct_case_checks = 0
    for (name, seq), record in zip(rows, saved["bodies"]):
        if record.get("body") != name or record.get("length") != len(seq) or record.get("lag_pairs") != len(seq) - T:
            raise RuntimeError("saved body identity/lag count mismatch")
        scale_results, witness_results = [], []
        survivors = []
        for a in SCALES:
            worst, deltas = worst_for_scale(seq, a)
            scale_results.append(worst)
            direct = direct_fits(seq, a)
            if direct != (worst < K):
                raise RuntimeError("direct translated intervals disagree with difference bound")
            direct_checks += len(deltas)
            direct_case_checks += 1
            reversed_seq = seq[::-1]
            _, rev_deltas = worst_for_scale(reversed_seq, a)
            if rev_deltas != list(reversed(deltas)):
                raise RuntimeError("whole-token-order reversal changed lag-distance sequence")
            neg_worst, _ = worst_for_scale(seq, P-a)
            if neg_worst != worst:
                raise RuntimeError("negative scale reflection changed cyclic distances")
            reversal_checks += 2
            cases_checked += 1
            if worst < K:
                survivors.append(a)
                witness_results.append(None)
            else:
                first = next(i for i, d in enumerate(deltas) if d >= K)
                witness_results.append({"scale": a, "positions_zero_based": [first, first + T],
                                        "scaled_cyclic_distance": deltas[first]})
                witness_checks += 1
        if scale_results != record.get("worst_distance_by_scale"):
            raise RuntimeError(f"worst-distance vector mismatch for {name}")
        if survivors != record.get("surviving_scale_representatives"):
            raise RuntimeError(f"survivor list mismatch for {name}")
        if min(scale_results) + 1 != record.get("minimum_required_rank_count_over_scales"):
            raise RuntimeError(f"minimum rank-count mismatch for {name}")
        saved_witnesses = record.get("failure_witnesses", [])
        actual_witnesses = [x for x in witness_results if x is not None]
        if saved_witnesses != actual_witnesses:
            raise RuntimeError(f"failure witness mismatch for {name}")
        common_survivors.intersection_update(survivors)
        audited_bodies.append({"body": name, "length": len(seq), "lag_pairs": len(seq)-T,
                               "surviving_scales": survivors, "minimum_required_ranks": min(scale_results)+1,
                               "failure_witnesses_checked": len(actual_witnesses),
                               "all_41_worst_distances_match": True,
                               "direct_intervals_match": True, "scale_sign_and_reversal_match": True})

    all_pass = all(x["surviving_scales"] for x in audited_bodies)
    if saved.get("actual_direct_interval_comparisons") != direct_case_checks:
        raise RuntimeError("saved aggregate direct interval case count mismatch")
    if saved.get("actual_sign_and_reversal_comparisons") != reversal_checks:
        raise RuntimeError("saved sign/reversal check count mismatch")
    if saved.get("all_bodies_independently_compatible") != all_pass:
        raise RuntimeError("saved compatibility summary mismatch")
    if saved.get("shared_scale_necessary_survivors") != sorted(common_survivors):
        raise RuntimeError("saved shared-scale survivor intersection mismatch")
    expected_status = "NECESSARY_CONDITION_PASSED" if all_pass else "SCOPED_MODEL_EXCLUDED"
    if saved.get("status") != expected_status or saved.get("eye_solution_status") != "UNSOLVED":
        raise RuntimeError("saved scoped conclusion mismatch")

    audit = {"status": "INDEPENDENT_AUDIT_PASS", "scope": "period83 consecutive-rank necessary condition only; exact first-eight snapshot; no ninth/private input",
             "audit_source_sha256": sha(Path(__file__)), "producer_source_sha256": sha(PRODUCER),
             "own_started_sha256": sha(OWN_MARKER), "input_sha256": observed,
             "saved_started_sha256": sha(STARTED_RESULT), "saved_result_sha256": sha(SAVED_RESULT),
             "expected_input_sha256_from_producer_literal": expected,
             "synthetic_controls": controls, "body_scale_cases_recomputed": cases_checked,
             "body_scale_cases_expected": 8*41, "actual_lag_pair_interval_checks": direct_checks,
             "body_scale_direct_interval_calls": direct_case_checks,
             "sign_and_reversal_checks": reversal_checks, "failure_witnesses_checked": witness_checks,
             "shared_scale_necessary_survivors": sorted(common_survivors),
             "independent_body_results": audited_bodies,
             "interpretation": "Failure for each body under independent scale/key/phase is a necessary-condition exclusion for this fixed period-83 consecutive 30-rank model. It says nothing about other periods, nonconsecutive rank sets, nonlinear encoders, or other tokenizations."}
    with OWN_RESULT.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(audit, f, indent=2)
        f.write("\n")
    print(json.dumps({"status": audit["status"], "body_scale_cases": cases_checked,
                      "lag_pair_checks": direct_checks, "witnesses": witness_checks,
                      "minimum_required_ranks": [x["minimum_required_ranks"] for x in audited_bodies],
                      "audit_result_sha256": sha(OWN_RESULT)}))


if __name__ == "__main__":
    main()
