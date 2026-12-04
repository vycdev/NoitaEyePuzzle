"""Re-derive affine conflicts after closing the observed three-map composition."""

import hashlib
import json
from collections import Counter
import math
from time import monotonic

from certificates import mask_for, replay_core, tiny_oracle, validate_chart
from cores import actions_for, word_inventory
from inputs import GENERATED, RESULTS, IDS, Packet, f83_packets, input_csv, tiny_packets
from repair import Budget, Native, cpu_seconds
from transport import LAYERS, components, endpoints
from w220 import save


def agreement_triangles(packet, kept):
    by_map = {i: {} for i in LAYERS}
    for j in sorted(kept):
        i, x, y = packet.types[j]
        if i in by_map:
            by_map[i][x] = (y, j)
    f, h, g = (by_map[i] for i in (8, 10, 14))
    triangles = []
    for x, (y, first) in f.items():
        if y in g and x in h and g[y][0] == h[x][0]:
            triangles.append((first, g[y][1], h[x][1]))
    return triangles


def find_augmented(packet, omitted, budget, word_limit=4):
    word_stop = cpu_seconds() + word_limit

    def checkpoint():
        budget.check()
        if cpu_seconds() >= word_stop:
            raise TimeoutError("local word-search cap")

    kept = set(range(len(packet.types))) - set(omitted)
    _, clash = actions_for(packet.types, sorted(kept))
    if clash:
        return clash
    triangles = agreement_triangles(packet, kept)
    if len(triangles) < 2:
        direct = next(word_inventory(packet.types, sorted(kept), packet.p, 7, checkpoint), None)
        if direct:
            direct["core"] = list(direct["core"])
        return direct
    anchors = triangles[:2]
    base = {j for tri in anchors for j in tri}
    augmented = {packet.types[j]: (j,) for j in kept}
    for nodes, edges, cyclic in components(packet, omitted):
        if len(nodes) > 3:
            return {"kind": "layer", "core": sorted(base | set(edges[:3])),
                    "anchors": anchors, "trail": edges[:3]}
        if cyclic or len(nodes) != 3:
            continue
        layers = dict(nodes)
        for i, (start, end) in LAYERS.items():
            implied = (i, layers[start], layers[end])
            if implied not in augmented:
                augmented[implied] = tuple(edges)
    types = tuple(sorted(augmented))
    proof = next(word_inventory(types, range(len(types)), packet.p, 7,
                                checkpoint, composition=True), None)
    if proof is None:
        return None
    implied = [(types[j], augmented[types[j]]) for j in proof["core"]]
    footprint = {j for _, trail in implied for j in trail}
    proof["core"] = list(range(len(implied)))
    return {"kind": "augmented", "core": sorted(footprint | base),
            "anchors": anchors, "arrow_dependencies": implied, "proof": proof}


def audit_path(packet, trail):
    segments = [endpoints(packet.types[j]) for j in trail]
    assert len({j for j in trail}) == len(trail) and len(segments) > 0
    for start in segments[0]:
        x = start
        for a, b in segments:
            if x == a:
                x = b
            elif x == b:
                x = a
            else:
                break
        else:
            return start, x
    raise AssertionError(("broken layer path", segments))


def audit_augmented(packet, proof, native):
    if proof["kind"] not in ("layer", "augmented"):
        replay_core(packet, proof, native)
        return
    anchors = proof["anchors"]
    assert len(anchors) == 2
    inputs = []
    for first, second, third in anchors:
        (i, x, y), (j, z, t), (k, u, v) = (packet.types[m] for m in (first, second, third))
        assert (i, j, k) == (8, 14, 10) and (y, x, t) == (z, u, v)
        inputs.append(x)
    assert inputs[0] != inputs[1]
    core = {j for tri in anchors for j in tri}
    if proof["kind"] == "layer":
        a, b = audit_path(packet, proof["trail"])
        assert a[0] == b[0] and a[1] != b[1]
        core.update(proof["trail"])
    else:
        observed = {i: [] for i in IDS}
        for (i, x, y), trail in proof["arrow_dependencies"]:
            if len(trail) == 1:
                assert packet.types[trail[0]] == (i, x, y)
            else:
                a, b = audit_path(packet, trail)
                assert {a, b} == set(endpoints((i, x, y)))
            core.update(trail)
            observed[i].append((x, y))
        temp = Packet(packet.p, observed)
        assert temp.types == tuple(tuple(arrow) for arrow, _ in proof["arrow_dependencies"])
        replay_core(temp, proof["proof"], native, composition=True)
    assert core == set(proof["core"])


def controls(budget):
    metrics = Counter()
    for packet in tiny_packets():
        oracle = tiny_oracle(packet, 3)
        proof = find_augmented(packet, (), budget)
        if proof:
            audit_augmented(packet, proof, None)
            assert 0 not in oracle
            metrics["F5_exclusions_replayed"] += 1
        metrics["F5_unomitted_packets"] += 1
        if oracle:
            mask, witness = min(oracle.items(), key=lambda item: bin(item[0]).count("1"))
            omitted = tuple(j for j in range(len(packet.types)) if mask & (1 << j))
            validate_chart(packet, omitted, witness)
            assert find_augmented(packet, omitted, budget) is None
            metrics["F5_repaired_witnesses_survived"] += 1
    for clean, corrupt, supplied, injected, record in f83_packets():
        omitted = tuple(sorted(corrupt.by_arrow[arrow] for arrow in injected))
        for packet, deletions in ((clean, ()), (corrupt, omitted)):
            validate_chart(packet, deletions, supplied)
            try:
                assert find_augmented(packet, deletions, budget) is None
            except TimeoutError:
                metrics["F83_word_checks_capped"] += 1
            else:
                metrics["F83_word_checks_exhausted_without_proof"] += 1
            metrics["F83_witnesses_replayed"] += 1
        proof = find_augmented(corrupt, (), budget)
        assert proof is not None
        audit_augmented(corrupt, proof, None)
        metrics["F83_exclusions_replayed"] += 1
    return metrics


def solve_targets(packet, choices, cache, budget, native, max_calls):
    decisions = {}
    wishes = []
    full = set(range(len(packet.types)))

    def cached_for(omitted):
        mask = mask_for(omitted)
        return next((k for k, item in enumerate(cache) if not item[0] & mask), None)

    def store(proof, omitted):
        assert set(proof["core"]).isdisjoint(omitted)
        audit_augmented(packet, proof, native)
        decisions[omitted] = {"proof": len(cache)}
        cache.append((mask_for(proof["core"]), proof))

    for omitted in choices:
        previous = cached_for(omitted)
        if previous is not None:
            decisions[omitted] = {"proof": previous}
            continue
        if budget.remaining < 115:
            wishes.append(omitted)
            continue
        try:
            certificate = find_augmented(packet, omitted, budget)
        except TimeoutError:
            wishes.append(omitted)
            continue
        if certificate:
            store(certificate, omitted)
        else:
            wishes.append(omitted)

    calls = 0
    witnesses = []
    for omitted in wishes:
        previous = cached_for(omitted)
        if previous is not None:
            decisions[omitted] = {"proof": previous}
            continue
        previous = next((w for prior, w in witnesses if set(prior) <= set(omitted)), None)
        if previous is not None:
            decisions[omitted] = {"witness": previous,
                                  "replay": validate_chart(packet, set(omitted), previous)}
            continue
        if calls >= max_calls or budget.remaining < 4:
            decisions[omitted] = {"status": "unrun"}
            continue
        retained = full - set(omitted)
        result, witness = native.solve(packet, retained, limit=90)
        calls += 1
        assert result["status"] in ("S", "X", "U")
        if witness:
            witnesses.append((omitted, witness))
            decisions[omitted] = {"witness": witness, "native": result,
                                  "replay": validate_chart(packet, set(omitted), witness)}
        elif result["status"] == "X":
            store({"kind": "joint", "core": sorted(retained), "native": result}, omitted)
        else:
            decisions[omitted] = {"status": "unknown", "native": result}
        print("Augmented native", omitted, result, flush=True)

    for omitted, decision in decisions.items():
        if "proof" not in decision and "witness" not in decision:
            previous = cached_for(omitted)
            if previous is not None:
                decision["proof"] = previous
            else:
                fit = next((w for prior, w in witnesses if set(prior) <= set(omitted)), None)
                if fit is not None:
                    decision["witness"] = fit
                    decision["replay"] = validate_chart(packet, set(omitted), fit)
    return decisions, calls


def main():
    start = monotonic()
    budget = Budget(560)
    native = Native(budget, name="full_augmented")
    calibrated = controls(budget)
    print("Augmented controls", calibrated, budget.used, flush=True)
    raw, input_hash = input_csv()
    packet = Packet(83, raw)
    structural = json.loads((RESULTS / "composition.json").read_text())
    manifest = structural["candidate_manifest"]
    manifest_bytes = (GENERATED / "composition_candidates.json").read_bytes()
    assert hashlib.sha256(manifest_bytes).hexdigest() == manifest["sha256"]
    assert structural["guaranteed_identity_through"] >= 4
    expected = structural["compatible_counts_by_size_through_four"]
    choices = tuple(sorted((tuple(c) for c in json.loads(manifest_bytes)), key=lambda a: (len(a), a)))
    assert [sum(len(c) == n for c in choices) for n in range(5)] == expected
    cache = []
    boundary_records = []
    for width in (2, 3):
        omitted = tuple(j for j, (i, _, _) in enumerate(packet.types)
                        if all(k < width or k >= len(packet.physical[i]) - width
                               for k in packet.offsets[j]))
        if width == 2:
            assert set(omitted) == packet.boundary
        try:
            proof = find_augmented(packet, omitted, budget)
        except TimeoutError:
            proof = None
        if proof is not None:
            assert set(proof["core"]).isdisjoint(omitted)
            audit_augmented(packet, proof, native)
            cache.append((mask_for(proof["core"]), proof))
        boundary_records.append({"width": width, "omitted": omitted, "obstruction": proof})
    selected = tuple(choice for choice in choices if len(choice) <= 3)
    decisions, calls = solve_targets(packet, selected, cache, budget, native, max_calls=5)
    proved = all("proof" in d or "witness" in d for d in decisions.values())
    if proved and not any("witness" in d for d in decisions.values()) and budget.remaining >= 115:
        fourth, extra = solve_targets(packet, (c for c in choices if len(c) == 4),
                                      cache, budget, native, max_calls=max(0, 5 - calls))
        decisions.update(fourth)
        calls += extra
    summary = {}
    for k in range(5):
        eligible = {c: d for c, d in decisions.items() if len(c) == k}
        if k == 4 and not eligible:
            continue
        count = Counter("excluded" if "proof" in d else "witness" if "witness" in d else "unknown"
                        for d in eligible.values())
        count["structural_excluded"] = math.comb(len(packet.types), k) - expected[k]
        summary[k] = count
        for c, d in eligible.items():
            if "proof" in d:
                assert not cache[d["proof"]][0] & mask_for(c)
            if "witness" in d:
                assert validate_chart(packet, set(c), d["witness"]) == d["replay"]
        print("Augmented", k, dict(count), flush=True)
    receipt = {"calibration": calibrated, "csv_hash": input_hash, "counts": summary,
               "boundary": boundary_records, "native_calls": calls,
               "proofs": [proof for _, proof in cache]}
    decisions_data = [{"omitted": omitted, **d} for omitted, d in sorted(decisions.items())]
    data = (json.dumps(decisions_data, separators=(",", ":"), sort_keys=True) + "\n").encode()
    file = GENERATED / "augmented_decisions.json"
    file.write_bytes(data)
    receipt["decision_manifest"] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                                    "file": str(file.relative_to(GENERATED.parents[1])),
                                    "regenerate": "python3 -B scripts/work/W220/augmented.py"}
    receipt["time_cpu_seconds"] = budget.used
    receipt["time_wall_seconds"] = monotonic() - start
    if len(data) < 600_000:
        receipt["decisions"] = decisions_data
    save("augmented", receipt)


if __name__ == "__main__":
    main()
