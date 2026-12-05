"""Run the frozen W408 controls, exposure grid and atlas provenance audit."""

import argparse
from collections import Counter
from itertools import combinations, permutations
import hashlib
import json
from random import Random
import sys
import time

from core import (ROOT, RESULTS, chart, complete, interpolation, interpolation_prefixes,
                  native, permutation_ceiling_witness, replay_rank, test_score_witnesses,
                  validated_pairs)
from plants import Q, SEED, controls


def write(name, value):
    path = RESULTS / name
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def normalize(values, q):
    scale = pow((values[1] - values[0]) % q, -1, q)
    return tuple((y - values[0]) * scale % q for y in values)


def inversion_bfs(q):
    """Independent shortest inversion counts modulo an outer affine change."""
    identity = tuple(range(q))
    frontier = {identity}
    depth = 0
    rank = {identity: depth}
    while frontier:
        depth += 1
        after = set()
        for perm in frontier:
            for b in range(q):
                stepped = tuple(pow((y + b) % q, q - 2, q) for y in perm)
                rep = normalize(stepped, q)
                if rep not in rank:
                    rank[rep] = depth
                    after.add(rep)
        frontier = after
    return rank


def restrictions(perm):
    q = len(perm)
    for d in range(q + 1):
        for domain in combinations(range(q), d):
            yield tuple((x, perm[x]) for x in domain)


def small_audit(q):
    started = time.monotonic()
    all_perms = list(permutations(range(q)))
    bfs = inversion_bfs(q)
    ranks = [bfs[normalize(perm, q)] for perm in all_perms]
    is_complete = [complete(q, perm) for perm in all_perms]
    full = [tuple(enumerate(p)) for p in all_perms]
    full_scores = native(q, full)
    kinds = ("affine", "projective")
    finite_maps = [[chart(q, i)[:q] for i in range(size)]
                   for size in (q * (q - 1), q * (q * q - 1))]
    for perm, pairs, rank, scored in zip(all_perms, full, ranks, full_scores):
        assert scored["projective"]["rank"]["value"] == rank
        top = interpolation(q, pairs)
        for i, kind in enumerate(kinds):
            assert (scored[kind]["observed"]["value"], scored[kind]["observed"]["ties"]) == top[i]
        replay_rank(q, pairs, scored["projective"]["rank"])
        if complete(q, perm) and rank < q // 2:
            assert scored["affine"]["rank"]["value"] == rank
            assert top[0][0] >= q - max(0, rank - 1)

    if q == 5:
        requested = None
    else:
        first = {}
        for p, r, c in zip(all_perms, ranks, is_complete):
            first.setdefault((r, c), p)
        requested = {pairs for p in first.values() for pairs in restrictions(p)}
        rng = Random(SEED)
        for d in range(q + 1):
            for _ in range(16):
                perm = rng.choice(all_perms)
                requested.add(tuple((x, perm[x]) for x in sorted(rng.sample(range(q), d))))

    expected = {}
    for pairs, rank, c, scored in zip(full, ranks, is_complete, full_scores):
        scores = [scored[kind]["observed"]["value"] for kind in kinds]
        perm = tuple(y for _, y in pairs)
        for part in restrictions(perm):
            if requested is not None and part not in requested:
                continue
            entry = expected.setdefault(part, [q * 3, 0, 0, -1, -1])
            entry[0] = min(entry[0], rank)
            for i, score in enumerate(scores, 1):
                entry[i] = max(entry[i], score)
                if c:
                    entry[i + 2] = max(entry[i + 2], score)

    near_dual_bound_slack = Counter()
    partials = sorted(expected)
    sized = Counter(map(len, partials))
    for pairs, score in zip(partials, native(q, partials)):
        rank, raw_a, raw_p, complete_a, complete_p = expected[pairs]
        assert score["projective"]["rank"]["value"] == rank
        for i, (kind, raw, comp) in enumerate(zip(kinds, (raw_a, raw_p), (complete_a, complete_p))):
            observed = max(sum(m[x] == y for x, y in pairs) for m in finite_maps[i])
            assert score[kind]["observed"]["value"] == observed
            assert score[kind]["permutation_ceiling"]["value"] == raw
            ceiling = score[kind]["complete_ceiling"]["value"]
            assert ceiling >= comp
            if comp >= 0:
                near_dual_bound_slack[ceiling - comp] += 1
        test_score_witnesses(q, pairs, score)
        for kind in kinds:
            replay_rank(q, pairs, score[kind]["rank"])

    counts = Counter(ranks)
    complete_counts = Counter(r for r, c in zip(ranks, is_complete) if c)
    return {"q": q, "full_permutations": len(full), "rank_histogram": counts,
            "complete_rank_histogram": complete_counts, "left_affine_classes": len(bfs),
            "checked_partial_injections": len(partials), "partials_by_exposure": sized,
            "complete_optimistic_slack": near_dual_bound_slack, "seconds": time.monotonic() - started}


def exact_exposure_grid(q):
    rows = []
    for length in range(22):
        cap = 2 * length
        aff_defects = max(0, cap - 1) if cap < q // 2 else None
        aff_required = q - aff_defects if aff_defects is not None else None
        rows.append({"length": length, "rank_cap": cap,
                     "affine_full_required_for_complete": aff_required,
                     "affine_observed_required_by_d":
                         [max(0, d - aff_defects) for d in range(q + 1)] if aff_required is not None else None,
                     "first_raw_affine_exposure_possible": aff_defects + 3 if aff_required is not None else None,
                     "projective_full_required": q - cap,
                     "projective_observed_required_by_d": [max(0, d - cap) for d in range(q + 1)],
                     "first_raw_projective_exposure_possible": cap + 4})
    return rows


def verify_card(q, pairs, record, interpolated):
    test_score_witnesses(q, pairs, record)
    for i, kind in enumerate(("affine", "projective")):
        observed = record[kind]["observed"]
        assert (observed["value"], observed["ties"]) == interpolated[i]
        replay_rank(q, pairs, record[kind]["rank"])


def inspect_83():
    started = time.monotonic()
    packets, construction, rng = controls()
    shuffled = []
    for row in packets:
        outputs = list(row["permutation"])
        rng.shuffle(outputs)
        shuffled.append({"id": row["id"] + "_shuffled", "permutation": outputs})
    all_cases = packets + shuffled
    full_pairs = [tuple(enumerate(row["permutation"])) for row in all_cases]
    for row, pairs, scored in zip(all_cases, full_pairs, native(Q, full_pairs)):
        rank = scored["projective"]["rank"]["value"]
        verify_card(Q, pairs, scored, interpolation(Q, pairs))
        if "word" in row:
            assert rank <= len(row["word"]["outer_inversions"])
        if "terms_in_application_order" in row:
            assert rank <= sum(len(term["outer_inversions"]) for term in row["terms_in_application_order"])
        is_complete = complete(Q, row["permutation"])
        if is_complete and rank < Q // 2:
            assert scored["affine"]["rank"]["value"] == rank
            assert scored["affine"]["observed"]["value"] >= Q - max(0, rank - 1)
        row.update(complete=is_complete, scores=scored)
    ids = {row["id"]: row for row in packets}
    assert ids["identity"]["scores"]["projective"]["rank"]["value"] == 0
    assert ids["translation"]["complete"]
    assert ids["inversion"]["scores"]["projective"]["rank"]["value"] == 1
    assert ids["two_inversions"]["scores"]["projective"]["rank"]["value"] == 2
    assert not ids["long_noncomplete"]["complete"]
    assert ids["long_noncomplete"]["scores"]["projective"]["rank"]["value"] == 40
    high = ids.get("rank41_complete")
    if high:
        assert high["complete"]
        assert high["scores"]["projective"]["rank"]["value"] == 41
        assert high["scores"]["projective"]["observed"]["value"] == 42
        assert high["scores"]["affine"]["observed"]["value"] < 44
    else:
        high = ids["cyclotomic_complete_fallback"]
    write("plants.json", {"construction": construction, "packets": all_cases,
                          "seconds": time.monotonic() - started, "seed": SEED,
                          "projective_menu": Q * (Q * Q - 1), "affine_menu": Q * (Q - 1)})

    exposures = exact_exposure_grid(Q)
    all_order = tuple(range(Q))
    orders = {"numeric": all_order}
    if high["id"] == "rank41_complete":
        orders["reciprocal_only"] = construction["rank41_complete"]["prescribed_inputs"]
    witness_output = {}
    for name, order in orders.items():
        observed = tuple((x, high["permutation"][x]) for x in order)
        prefixes = [observed[:d] for d in range(len(order) + 1)]
        scores = native(Q, prefixes)
        for prefix, score, interp in zip(prefixes, scores, interpolation_prefixes(Q, observed)):
            verify_card(Q, prefix, score, interp)
        first_failures = []
        for row in exposures:
            cap, req = row["rank_cap"], row["affine_full_required_for_complete"]
            predicates = {
                "raw_projective": lambda s, d: d - s["projective"]["observed"]["value"] > cap,
                "projective_completion": lambda s, d: s["projective"]["permutation_ceiling"]["value"] < Q - cap,
                "exact_rank": lambda s, d: s["projective"]["rank"]["value"] > cap,
            }
            if req is not None:
                predicates.update({
                    "raw_affine": lambda s, d: d - s["affine"]["observed"]["value"] > Q - req,
                    "affine_completion": lambda s, d: s["affine"]["permutation_ceiling"]["value"] < req,
                    "affine_sum_ceiling": lambda s, d: s["affine"]["complete_ceiling"]["value"] < req,
                    "affine_rank": lambda s, d: s["affine"]["rank"]["value"] > cap,
                })
            first_failures.append({"length": row["length"], **{
                label: next((d for d, s in enumerate(scores) if excludes(s, d)), None)
                for label, excludes in predicates.items()}})
        witness_output[name] = {"arrows": observed, "by_prefix": scores, "first_failures": first_failures}
    assert witness_output["numeric"]["first_failures"][20]["raw_affine"] is not None
    assert witness_output["numeric"]["first_failures"][20]["exact_rank"] is not None
    if "reciprocal_only" in witness_output:
        assert witness_output["reciprocal_only"]["first_failures"][20]["raw_affine"] == 42
    write("exposure.json", {"grid": exposures, "control_id": high["id"],
                            "witnesses": witness_output, "seconds_total": time.monotonic() - started})


def audit_atlas():
    path = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
    raw = path.read_bytes()
    atlas = json.loads(raw)
    seen = []
    for row in atlas["rows"]:
        pairs = validated_pairs(Q, row["forward_map"])
        assert sorted((y, x) for x, y in pairs) == sorted(map(tuple, row["inverse_map"]))
        assert sorted(x for x, _ in pairs) == sorted(row["support"]["source"])
        assert sorted(y for _, y in pairs) == sorted(row["support"]["target"])
        assert len(pairs) == row["distinct"] == len(set(row["core_signature"]))
        assert all(end - start == row["length"] for start, end in row["coordinates"])
        seen.append({"id": row["id"], "bodies": row["bodies"], "coordinates": row["coordinates"],
                     "window_length": row["length"], "distinct_inputs": len(pairs),
                     "certified_primitive_length": None, "explicit_complete_mapping": False,
                     "eligible": False})
    assert [row["id"] for row in seen] == [f"P{i:02}" for i in range(1, 19)]
    write("atlas_audit.json", {"source": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(raw).hexdigest(),
                              "provenance": "notes/NONABELIAN_20261105.md",
                              "eligible_count": 0, "numeric_eye_screen": False, "rows": seen})


def score_stdin():
    pairs = validated_pairs(Q, json.load(sys.stdin))
    scores = native(Q, [pairs])[0]
    verify_card(Q, pairs, scores, interpolation(Q, pairs))
    witnesses = {}
    for kind, row in scores.items():
        map_ = chart(Q, row["permutation_ceiling"]["chart"])
        witnesses[kind] = {"maximum_agreement_completion": permutation_ceiling_witness(Q, pairs, map_),
                           "minimum_rank_completion": replay_rank(Q, pairs, row["rank"])}
    print(json.dumps({"q": Q, "rules": "numeric prime-field chart, infinity is q",
                      "observed": pairs, "scores": scores, "witnesses": witnesses}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["small", "plants", "atlas", "all", "score"])
    stage = parser.parse_args().stage
    if stage == "score":
        score_stdin()
    if stage in ("small", "all"):
        write("small.json", [small_audit(q) for q in (5, 7)])
    if stage in ("plants", "all"):
        inspect_83()
    if stage in ("atlas", "all"):
        audit_atlas()


if __name__ == "__main__":
    main()
