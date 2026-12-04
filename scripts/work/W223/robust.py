"""Withhold any two receivers and certify the surviving seven-body subset."""

import time
from itertools import combinations

from comb import LAWS, PAIRS, cross_pair_counts, decide, infer_all, label_positions
from comb import tally, transplant
from histogram import erase_clock
from panel import CLOCKS, COPY_LAG, GENERATED, LENGTHS, RESULTS, WIDTH, draw_pair
from panel import seeded, sha256, source_runes
from run import CALIBRATION, HELD_OUT, dump_row, write_json

NAMESPACE = "W223|robust|"
METHOD = "robust_cross"
ARMS = ("clean", "within_copy", "cross_copy", "three_copy")
SUBSETS = tuple(combinations(range(len(LENGTHS)), 7))
SUBSET_INDEX = {frozenset(subset): i for i, subset in enumerate(SUBSETS)}
SUBSET_EDGES = tuple(
    tuple(edge for edge, (left, right) in enumerate(PAIRS) if left in subset and right in subset)
    for subset in SUBSETS
)
EDGES_EXPOSURE = [
    [max(0, min(LENGTHS[left], LENGTHS[right] - lag))
     + max(0, min(LENGTHS[right], LENGTHS[left] - lag)) for lag in range(1, 101)]
    for left, right in PAIRS
]
SUBSET_EXPOSURE = [
    list(map(sum, zip(*(EDGES_EXPOSURE[edge] for edge in edges))))
    for edges in SUBSET_EDGES
]


def seven_body_scores(packet):
    positions = label_positions(packet)
    hits = [cross_pair_counts(positions[left], positions[right]) for left, right in PAIRS]
    return [
        infer_all(list(map(sum, zip(*(hits[edge] for edge in edges)))), exposure)
        for edges, exposure in zip(SUBSET_EDGES, SUBSET_EXPOSURE)
    ]


def generate_references(runes):
    references, hashes = {}, {}
    for law in LAWS:
        namespace = f"{NAMESPACE}cal|{law}"
        path = GENERATED / f"robust_cal_{law}.jsonl"
        values = []
        with path.open("x", encoding="utf-8") as handle:
            for index in range(CALIBRATION):
                period = CLOCKS[index % 4] if law == "hist" else 0
                plant = draw_pair(runes, index, period, namespace)
                sample = erase_clock(plant, namespace) if period else plant
                dump_row(handle, {"plant": plant, "null": sample} if period else sample)
                values.append(max(max(scores) for scores in seven_body_scores(sample["clean"])))
        references[law] = {METHOD: values}
        hashes[law] = sha256(path)
    write_json(RESULTS / "robust_calibration.json", {
        "references": references, "bulk_sha256": hashes,
        "upper_cutoffs": {
            law: sorted(bank[METHOD], reverse=True)[19] for law, bank in references.items()
        },
    })
    return references


def draw_joint_layout(index, clock, erased, stationary):
    rng = seeded(NAMESPACE + "hold", index, "cross_layout")
    for attempt in range(1, 4097):
        body_order = rng.sample(range(len(LENGTHS)), 6)
        layout = []
        for donor, receiver in zip(body_order[::2], body_order[1::2]):
            last = min(LENGTHS[donor], LENGTHS[receiver] - COPY_LAG) - WIDTH
            if last >= 0:
                layout.append((donor, receiver, rng.randrange(last + 1)))
        if len(layout) < 3:
            continue
        copied = []
        for count in (2, 3):
            cropped = layout[:count]
            copied.append({
                "clock": transplant(clock["clean"], clock["charts"], cropped),
                "hist": transplant(erased["clean"], None, cropped),
                "stationary": transplant(stationary["clean"], None, cropped),
            })
        if all(all(value is not None for value in group.values()) for group in copied):
            return layout, copied[0], copied[1], attempt
    raise RuntimeError(f"UNKNOWN three-copy layout cap: {index=}")


def prove_matching_subset(clean, edited, receivers):
    untouched = frozenset(range(len(LENGTHS))) - receivers
    assert len(untouched) == 7
    index = SUBSET_INDEX[untouched]
    assert clean[index] == edited[index]
    assert all(min(after) <= max(before) for before, after in zip(zip(*clean), zip(*edited)))
    return tuple(sorted(untouched))


def main():
    start = time.perf_counter()
    runes = source_runes()
    references = generate_references(runes)
    print("Both conservative reference banks frozen", flush=True)
    cases = []
    path = GENERATED / "robust_held_out.jsonl"
    with path.open("x", encoding="utf-8") as handle:
        for period in CLOCKS[:4]:
            for index in range(HELD_OUT):
                clock = draw_pair(runes, index, period, NAMESPACE + "hold")
                stationary = draw_pair(runes, index, 0, NAMESPACE + "hold")
                erased = erase_clock(clock, NAMESPACE + "hold")
                layout, cross, three, attempts = draw_joint_layout(index, clock, erased, stationary)
                dump_row(handle, {
                    "clock": clock, "stationary": stationary, "hist": erased, "cross": cross,
                    "three": three, "layout": layout, "layout_attempts": attempts,
                })
                for kind, variant in (("clock", clock), ("hist", erased), ("stationary", stationary)):
                    packets = (variant["clean"], variant["copy"], cross[kind], three[kind])
                    clean = seven_body_scores(variant["clean"])
                    for arm, packet in zip(ARMS, packets):
                        profile = clean if arm == "clean" else seven_body_scores(packet)
                        subset = None
                        if arm == "within_copy":
                            subset = prove_matching_subset(clean, profile, set(dict(clock["copies"])))
                        if arm == "cross_copy":
                            subset = prove_matching_subset(clean, profile, {receiver for _, receiver, _ in layout[:2]})
                        cases.append({
                            "period": period, "index": index, "kind": kind, "arm": arm, "witness": subset,
                            "outputs": decide({METHOD: list(map(min, zip(*profile)))}, references),
                        })
    summary = tally(cases, (METHOD,))
    write_json(RESULTS / "robust.json", {
        "summary": summary, "rows": cases, "seconds": time.perf_counter() - start,
        "calibration_sha256": sha256(RESULTS / "robust_calibration.json"),
        "bulk_sha256": sha256(path),
    })
    print("Held-out cases", len(cases))


if __name__ == "__main__":
    main()
