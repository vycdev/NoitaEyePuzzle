"""Calibrate the pooled suffix trie and replay its opening/atlas references."""

import json
from itertools import combinations
from random import Random
from statistics import median
from time import monotonic

from controls import CUT, PANELS, EulerReference, ProtectionReplay, equality_kernel, load_atlas, load_corpus, protected_positions
from dose import CLASSES, SEED, build_case
from pooled_trie import checked_branches, qualification
from run import EYE_DRAWS, EYE_SEEDS, OUT, POWER_DRAWS, hash_packet, packet_scores, store


def scoring(packet):
    branches = checked_branches(tuple(body[CUT:] for body in packet))
    count = sum(extra for extra, _ in branches.values())
    return count, branches


def upper_rank(observed, references):
    greater = sum(value > observed for value in references)
    ties = references.count(observed)
    return {"observed": observed, "greater": greater, "ties": ties, "n": len(references),
            "median": median(references), "min": min(references), "max": max(references),
            "upper_tail": (1 + greater + ties) / (1 + len(references))}


def supporting_pairs(bodies, branches, masks):
    all_pairs = set()
    new_branch_pairs = set()
    free_witnesses = {}
    for label, (extra, witnesses) in branches.items():
        width = len(label)
        for (a, first, token_a), (b, second, token_b) in combinations(witnesses, 2):
            if a == b or token_a == token_b:
                continue
            lo, hi = first + CUT, second + CUT
            ends = ((a, lo, lo + width), (b, hi, hi + width))
            assert equality_kernel(bodies[a][lo:lo + width]) == equality_kernel(bodies[b][hi:hi + width])
            pair = (a, b)
            all_pairs.add(pair)
            if extra:
                new_branch_pairs.add(pair)
                if all(masks[p].isdisjoint(range(start, stop)) for p, start, stop in ends):
                    free_witnesses.setdefault(pair, []).append(ends)
    disjoint = [(a, b) for a, b in combinations(sorted(free_witnesses), 2) if set(a).isdisjoint(b)]
    return {"all_shared_branch_pairs": [[PANELS[a], PANELS[b]] for a, b in sorted(all_pairs)],
            "new_branch_pairs": [[PANELS[a], PANELS[b]] for a, b in sorted(new_branch_pairs)],
            "fully_free": [{"pair": [PANELS[a], PANELS[b]], "witnesses": free_witnesses[a, b]}
                           for a, b in sorted(free_witnesses)],
            "has_two_disjoint_free_pairs": bool(disjoint)}


def power(bodies):
    then = monotonic()
    rng = Random(SEED)
    reference = json.loads((OUT / "dose.json").read_text())["cases"]
    cases = []
    for i, original in enumerate(reference):
        packets, starts, order = build_case(bodies, rng)
        assert [list(pair) for pair in starts] == original["starts"] and order == original["panel_order"]
        row = {}
        for group, kind in enumerate(CLASSES):
            packet = packets[kind][0]
            assert hash_packet(packet) == original[kind]["sha256"]
            observed, branches = scoring(packet)
            source = EulerReference(packet, protected_positions(packet, {}))
            replay = ProtectionReplay(packet, {})
            stream = Random(SEED + 1 + 3 * i + group)
            scores = []
            for ordinal in range(POWER_DRAWS):
                trial = source.draw(stream)
                replay.verify(trial)
                if ordinal < 2:
                    assert sum(packet_scores(trial)) == original[kind]["scores"][ordinal]
                scores.append(scoring(trial)[0])
            row[kind] = {"rank": upper_rank(observed, scores), "all_shared_branches": len(branches), "draws": scores}
        cases.append(row)
        if (i + 1) % 6 == 0:
            print(f"Follow-up D power {i + 1}/{len(reference)}", flush=True)
    calls = {kind: sum(row[kind]["rank"]["upper_tail"] <= .05 for row in cases) for kind in CLASSES}
    return {"calls": calls, "qualified": calls["cross"] >= 18 and calls["within"] <= 2 and calls["no_copy"] <= 2,
            "rows": cases, "seconds": monotonic() - then}


def eye(bodies):
    then = monotonic()
    legacy = json.loads((OUT / "primary.json").read_text())
    atlas, independently_parsed = load_atlas()
    observed, branches = scoring(bodies)
    pairs = supporting_pairs(bodies, branches, protected_positions(bodies, atlas))
    arms = {}
    for name, seed in EYE_SEEDS.items():
        mask = atlas if name == "atlas" else {}
        reference = EulerReference(bodies, protected_positions(bodies, mask), support=True)
        replay = ProtectionReplay(bodies, independently_parsed if name == "atlas" else {})
        stream = Random(seed)
        scores = []
        for ordinal in range(EYE_DRAWS):
            packet = reference.draw(stream)
            assert hash_packet(packet) == legacy["arms"][name]["hashes"][ordinal]
            replay.verify(packet)
            scores.append(scoring(packet)[0])
        arms[name] = {"rank": upper_rank(observed, scores), "draws": scores}
    passed = all(row["rank"]["upper_tail"] <= .0125 for row in arms.values()) and pairs["has_two_disjoint_free_pairs"]
    return {"seconds": monotonic() - then, "observed": observed, "all_shared_branches": len(branches),
            "witnesses": pairs, "arms": arms, "passes_companion": passed}


def main():
    checked = qualification()
    print("Follow-up D exact qualification", checked, flush=True)
    bodies = load_corpus()
    result = power(bodies)
    store(OUT / "pooled_power.json", {"membership_qualification": checked, "power": result}, compact=True)
    print("Follow-up D calls", result["calls"], "seconds", result["seconds"], flush=True)
    if result["qualified"]:
        result_eye = eye(bodies)
        store(OUT / "pooled_eye.json", result_eye, compact=True)
        print("Follow-up D Eye", result_eye["observed"], {k: a["rank"] for k, a in result_eye["arms"].items()}, flush=True)


if __name__ == "__main__":
    main()
