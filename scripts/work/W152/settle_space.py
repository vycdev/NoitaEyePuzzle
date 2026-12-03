"""Finish common two-anchor cases with short proofs and exact collision filters."""

import argparse
import itertools
from collections import Counter

from collision import all_pair_planes, remaining
from congruence import replay_proof
from join import ProjectionCache, candidate_slopes, pack_candidates, store_space
from study import CPU_CAP, GENERATED, IDS, Native, P, RESULTS, fields, read_eye, read_json, save


def settlement(native, cached, alphabet, rows, physical, anchors, slopes_list, proof):
    counts, hull, retained_witness = Counter(), [], None
    if proof:
        replay = {**proof, "transcript": [(kind, tuple(a), tuple(b)) if kind == "anchor"
                                          else (kind, a, b) for kind, a, b in proof["transcript"]],
                  "conflict": tuple(tuple(node) for node in proof["conflict"])}
        replay_proof(physical, anchors, replay)
    for index, slopes in enumerate(slopes_list):
        if native.cpu > CPU_CAP - 50:
            counts["unrun"] = len(slopes_list) - index
            break
        principal, independent = cached.project(slopes, anchors)
        assert principal == independent, (anchors, slopes, principal, independent)
        if principal is None:
            counts["linear_rejected"] += 1
            continue
        total = P**(3 - len(principal))
        counts["linear_feasible"] += 1
        counts["linear_intercepts"] += total
        if proof:
            counts["proof_rejected"] += 1
            outcomes = {"proof_rejected": total}
        else:
            planes, proof_pair = all_pair_planes(cached, anchors, slopes, principal)
            collisions, points = remaining(principal, planes, P)
            assert collisions + len(points) == total
            if proof_pair:
                counts["uniform_collision_profiles"] += 1
            outcomes, witness = pack_candidates(native, alphabet, rows, physical, anchors, slopes,
                                                 points) if points else ({}, None)
            if collisions:
                outcomes["forced_collisions"] = collisions
            if outcomes.get("witnessed"):
                counts["witnessed"] += 1
                if retained_witness is None:
                    retained_witness = {"slopes": slopes, **witness}
            elif outcomes.get("unknown"):
                counts["unknown"] += 1
            else:
                counts["packing_rejected"] += 1
        counts.update({"shifts_" + key: value for key, value in outcomes.items()})
        hull.append({"slope_index": index, "space": principal, "count": total, "packing": outcomes})
        if not proof and (index + 1) % 512 == 0:
            print(f"Common anchors {anchors}, {index + 1} profiles: {dict(counts)} "
                  f"at {native.cpu:.2f} CPU s", flush=True)
    return {"summary": counts, "linear_survivors": hull, "first_witness": retained_witness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", type=float, required=True)
    parser.add_argument("--agl", action="store_true")
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    alphabet, rows, physical, _ = read_eye()
    common = sorted(set.intersection(*(set(itertools.chain.from_iterable(rows[i])) for i in IDS)))
    proofs = {tuple(entry["anchors"]): entry["proof"] for entry in read_json(RESULTS / "congruence.json")["eye"]}
    prior = read_json(RESULTS / "anchor_space.json")
    assert prior["common_labels"] == common
    cached = ProjectionCache(P, alphabet, rows)
    if args.agl:
        square = set(fields(P, "QR"))
        choices = [slopes for slopes in candidate_slopes("AGL") if not set(slopes.values()) <= square]
        assert len(choices) == 4208
        selected = ((54, 62),)
        details = {}
        output = "two_anchor_agl"
    else:
        choices = candidate_slopes()
        selected = itertools.combinations(common, 2)
        details = prior["anchors"]
        output = "anchor_space"
    for anchors in selected:
        label = f"{anchors[0]}.{anchors[1]}"
        if label in details and not any(details[label]["summary"].get(k) for k in ("unrun", "unknown")):
            continue
        record = settlement(native, cached, alphabet, rows, physical, anchors, choices, proofs[anchors])
        record = store_space(label + (".AGL" if args.agl else ""), record)
        details[label] = record
        save(output, {"common_labels": common, "slope_profiles": len(choices),
                      "anchors": details, **native.checkpoint()})
        print(f"Common anchor {anchors}: {dict(record['summary'])} at {native.cpu:.2f} CPU s", flush=True)
    if not args.agl:
        tested = details["22.23"]
        oldest = read_json(RESULTS / "anchors.json")["tuples"]
        trace = read_json(GENERATED / tested["bulk"]["file"])
        assert len(oldest) == 8
        for index, row in enumerate(oldest):
            assert not row["possible"]
            assert not any(trace[index]["packing"].get(k) for k in ("witnessed", "unknown"))


if __name__ == "__main__":
    main()
