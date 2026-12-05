"""Finite synthetic exposure search and a complete agreement-only false pass."""

from collections import Counter
import json
from random import Random
import time

from complete_boundary import solve
from core import RESULTS, complete, native, replay_rank, replay_word
from joint import affine_actions, optimize
from plants import Q, SEED
from run import write
from verify import cycle_count, exhaust_branches

DRAWS = 128
KEEP = 8


def samples(rng, domain, d):
    bank = set()
    while len(bank) < DRAWS:
        bank.add(tuple(sorted(rng.sample(domain, d))))
    return sorted(bank)


def pairs(perm, domain):
    return tuple((x, perm[x]) for x in domain)


def search(perm, reciprocal, affines, known):
    rng = Random(SEED + 7)
    selected = []
    for d in range(16, 22):
        for name, domain in (("all", list(range(Q))), ("reciprocal", reciprocal)):
            ranked = []
            for subset in samples(rng, domain, d):
                rank, _ = optimize(Q, pairs(perm, subset), affines)
                assert rank is not None
                ranked.append((rank, subset))
            ranked.sort(key=lambda t: (-t[0], t[1]))
            selected.append({"size": d, "pool": name,
                             "relaxed_rank_counts": Counter(rank for rank, _ in ranked),
                             "tested": [{"inputs": sub, "relaxed_rank": rank} for rank, sub in ranked[:KEEP]]})
    winners = list(known)
    tried = Counter()
    for row in selected:
        d = row["size"]
        if d > min(map(len, winners)):
            break
        for candidate in row["tested"]:
            observed = pairs(perm, candidate["inputs"])
            result = solve(Q, observed, 40, affines)
            candidate.update(result)
            tried[result["status"]] += 1
            if result["status"] == "UNSAT":
                winners.append(candidate["inputs"])
    return min(winners, key=lambda a: (len(a), a)), selected, tried


def shrink(perm, subset, affines):
    audit = []
    while True:
        attempt = []
        for x in subset:
            reduced = tuple(y for y in subset if y != x)
            result = solve(Q, pairs(perm, reduced), 40, affines)
            attempt.append({"removed": x, **result})
            if result["status"] == "UNSAT":
                audit.append(attempt)
                subset = reduced
                break
        else:
            audit.append(attempt)
            return subset, audit


def agreement_counterexample(sharp):
    seed = next(row for row in sharp["witnesses"] if row["kind"] == "extension")
    arcs = dict(seed["arcs"])
    all_arcs, chosen = {}, []
    for t in range(Q):
        shifted = {(x + t) % Q: (y + t) % Q for x, y in arcs.items()}
        if shifted.keys() & all_arcs.keys():
            continue
        all_arcs.update(shifted)
        chosen.append(t)
        if len(chosen) == 3:
            break
    assert len(chosen) == 3
    assert cycle_count(all_arcs) == 3
    a = seed["slope"]
    perm = tuple(a * all_arcs.get(x, x) % Q for x in range(Q))
    assert complete(Q, perm)
    observed = tuple(enumerate(perm))
    score = native(Q, [observed])[0]
    assert score["projective"]["rank"]["value"] == 24
    assert score["affine"]["observed"]["value"] == 62
    word = replay_rank(Q, observed, score["projective"]["rank"])["finite_word"]
    return {"short_length": 11, "affine_requirement": 62, "exact_rank": 24, "translations": chosen,
            "slope": a, "permutation": perm, "word": word, "scores": score}


def main():
    started = time.monotonic()
    plants = json.loads((RESULTS / "plants.json").read_text())
    sharp = json.loads((RESULTS / "sharpness.json").read_text())
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    perm = next(row["permutation"] for row in plants["packets"] if row["id"] == "rank41_complete")
    reciprocal = plants["construction"]["rank41_complete"]["prescribed_inputs"]
    known = [tuple(x for x, _ in exposure["witnesses"][key]["arrows"][:size])
             for key, size in (("numeric", 21), ("reciprocal_only", 22))]
    affines = tuple(affine_actions(Q))
    chosen, design, trials = search(perm, reciprocal, affines, known)
    subset, deletion = shrink(perm, chosen, affines)
    branches, replay_status = exhaust_branches(pairs(perm, subset), 40, support_cap=10_000)
    for row in deletion[-1]:
        if row["status"] != "SAT":
            continue
        matched = pairs(perm, (x for x in subset if x != row["removed"]))
        witness = row["witness"]
        out = replay_word(Q, witness["word"])
        assert complete(Q, out) and all(out[x] == y for x, y in matched)
    support_controls = []
    for row in sharp["witnesses"]:
        out = replay_word(Q, row["finite_word"])
        assert complete(Q, out)
        rank, _ = optimize(Q, pairs(out, subset), affines)
        assert rank is not None and rank <= row["rank"]
        support_controls.append(rank)
    write("small_falsifier.json", {"design": design, "exact_status_counts": trials, "initial_choice": chosen,
                                    "arrows": pairs(perm, subset), "deletions": deletion,
                                    "inclusion_minimal": all(row["status"] == "SAT" for row in deletion[-1]),
                                    "independent_status": replay_status, "independent_branches": branches,
                                    "matched_short_rank_controls": support_controls,
                                    "sufficiency_control": agreement_counterexample(sharp),
                                    "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
