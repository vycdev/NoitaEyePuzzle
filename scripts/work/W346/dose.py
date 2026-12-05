"""Fixed-margin short-window power by copy geometry, without an Eye lookup."""

from collections import Counter, defaultdict
from random import Random
from statistics import median
from time import monotonic

from controls import CUT, equality_kernel, load_corpus, no_doubles
from plants import ATTEMPTS, fill, paired_packet, pattern, placement
from run import OUT, PLANT_SEED, POWER_CASES, hash_packet, power_reference, rank, store

WIDTH = 17
SEED = 3462026120600
DOSES = (3, 6, 9)
CLASSES = ("no_copy", "within", "cross")


def distinct_patterns(size, rng):
    layouts = []
    kernels = set()
    for _ in range(ATTEMPTS):
        candidate = pattern(WIDTH, rng)
        kernel = equality_kernel(candidate)
        if kernel not in kernels:
            layouts.append(candidate)
            kernels.add(kernel)
            if len(layouts) == size:
                return layouts
    raise RuntimeError("could not generate distinct window patterns")


def expected_pairs(kind, n):
    if kind == "within":
        return {frozenset(((i, 0), (i, 1))) for i in range(n)}
    if kind == "cross":
        return {frozenset(((i, 0), ((i + 1) % n, 1))) for i in range(n)}
    return set()


def audit_packet(bodies, packet, starts, kind):
    groups = defaultdict(list)
    for panel, (old, new, locations) in enumerate(zip(bodies, packet, starts)):
        assert old[:CUT + 1] == new[:CUT + 1] and old[-1] == new[-1]
        assert len(old) == len(new) and Counter(old) == Counter(new) and no_doubles(new)
        a, b = locations
        assert a > 0 and a + WIDTH < b and b + WIDTH < len(new) - CUT
        for site, start in enumerate(locations):
            literal = new[CUT + start:CUT + start + WIDTH]
            kernel = equality_kernel(literal)
            assert sum(kernel) == 3
            groups[kernel].append((panel, site, literal))
    certified = set()
    for group in groups.values():
        assert len(group) <= 2
        if len(group) == 2:
            a, b = group
            assert a[2] != b[2]
            certified.add(frozenset((a[:2], b[:2])))
    assert certified == expected_pairs(kind, len(bodies))


def build_packet(bodies, layouts, starts, kind, rng):
    packet = []
    proposals = []
    for old, pair, locations in zip(bodies, layouts, starts):
        for number in range(1, ATTEMPTS + 1):
            candidate = fill(old[CUT:], pair, locations, rng, ((0, 1),))
            if candidate is not None:
                packet.append(old[:CUT] + candidate)
                proposals.append(number)
                break
        else:
            raise RuntimeError(f"{kind} geometry packing cap")
    audit_packet(bodies, packet, starts, kind)
    return tuple(packet), proposals


def build_case(bodies, rng):
    n = len(bodies)
    copied = distinct_patterns(n, rng)
    unique = iter(distinct_patterns(2 * n, rng))
    starts = [placement(len(body) - CUT, rng, (WIDTH, WIDTH)) for body in bodies]
    layouts = {"no_copy": [(next(unique), next(unique)) for _ in bodies],
               "within": [(motif, motif) for motif in copied],
               "cross": [(motif, copied[i - 1]) for i, motif in enumerate(copied)]}
    packets = {kind: build_packet(bodies, layouts[kind], starts, kind, rng) for kind in CLASSES}
    return packets, starts, rng.sample(range(n), n)


def combine(left, right, chosen):
    return sum(a if i in chosen else b for i, (a, b) in enumerate(zip(left, right)))


def verify_primary_regeneration(bodies):
    import json

    saved = json.loads((OUT / "power.json").read_text())
    rng = Random(PLANT_SEED)
    for row in saved["rows"]:
        copy, no_copy, geometry = paired_packet(bodies, rng)
        assert [hash_packet(p) for p in (copy, no_copy)] == [row[k]["sha256"] for k in ("copy", "no_copy")]
        assert [list(g["scored_starts"]) for g in geometry] == [g["scored_starts"] for g in row["geometry"]]
    return len(saved["rows"]) * 2


def main():
    then = monotonic()
    bodies = load_corpus()
    regenerated = verify_primary_regeneration(bodies)
    rng = Random(SEED)
    records = []
    for case in range(POWER_CASES):
        packets, starts, panel_order = build_case(bodies, rng)
        refs = {kind: power_reference(packets[kind][0], Random(SEED + 1 + 3 * case + i))
                for i, kind in enumerate(CLASSES)}
        result = {kind: {"rank": ref["rank"], "observed": sum(ref["observed"]),
                         "scores": list(map(sum, ref["scores"])), "identity_draws": ref["identity_draws"],
                         "sha256": ref["sha256"]}
                  for kind, ref in refs.items()}
        for dose in DOSES:
            chosen = set(panel_order[:dose])
            within, no_copy = refs["within"], refs["no_copy"]
            observed = combine(within["observed"], no_copy["observed"], chosen)
            scores = [combine(a, b, chosen) for a, b in zip(within["scores"], no_copy["scores"])]
            if dose == len(bodies):
                assert result["within"]["rank"] == rank(observed, scores)
            else:
                result[f"within_{dose}"] = {"rank": rank(observed, scores), "observed": observed, "scores": scores}
        result["starts"] = starts
        result["panel_order"] = panel_order
        result["proposals"] = {kind: specs[1] for kind, specs in packets.items()}
        records.append(result)
        if (case + 1) % 6 == 0:
            print(f"Follow-up A cases {case + 1}/{POWER_CASES}", flush=True)
    outcomes = {}
    for kind in (*CLASSES, "within_3", "within_6"):
        outcomes[kind] = {"calls": sum(r[kind]["rank"]["lower_tail"] <= .05 for r in records),
                          "median_observed_minus_reference": median(r[kind]["observed"] - r[kind]["rank"]["median"]
                                                                     for r in records)}
    store(OUT / "dose.json", {"seed": SEED, "regenerated_primary_packets": regenerated,
                             "seconds": monotonic() - then, "outcomes": outcomes, "cases": records}, compact=True)
    print(outcomes)


if __name__ == "__main__":
    main()
