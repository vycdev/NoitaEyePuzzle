"""Compare a common donor with a closed ring of same-lag copy receivers."""

import time
from collections import Counter

from comb import cross_counts, decide, infer_all, transplant
from histogram import erase_clock
from panel import COPY_LAG, GENERATED, LENGTHS, RESULTS, WIDTH, draw_pair
from panel import seeded, sha256, source_runes
from robust import METHOD, SUBSETS, seven_body_scores
from run import HELD_OUT, dump_row, write_json
from audit import read_json

NAMESPACE = "W223|network|hold"
RECEIVERS = (3, 5, 7, 8)


class CopyLayoutCap(RuntimeError):
    pass


def graph_layouts(ordered, start):
    hub, *receivers = ordered
    layouts = {}
    for count in RECEIVERS:
        group = receivers[:count]
        layouts[f"hub_{count}"] = [(hub, receiver, start) for receiver in group]
        layouts[f"cycle_{count}"] = [
            (donor, receiver, start) for donor, receiver in zip(group, group[1:] + group[:1])
        ]
    return layouts


def graph_copies(index, variants, charts, namespace=NAMESPACE):
    rng = seeded(namespace, index, "layout")
    for attempt in range(1, 4097):
        order = rng.sample(range(9), 9)
        start = rng.randrange(min(LENGTHS) - COPY_LAG - WIDTH + 1)
        layouts = graph_layouts(order, start)
        copies = {}
        for name, edges in layouts.items():
            copied = {kind: transplant(packet, charts.get(kind), edges) for kind, packet in variants.items()}
            if any(value is None for value in copied.values()):
                break
            copies[name] = copied
        if len(copies) == len(layouts):
            minimum = {
                name: min(
                    sum(donor in subset and receiver in subset for donor, receiver, _ in edges)
                    for subset in SUBSETS
                )
                for name, edges in layouts.items()
            }
            return order, start, attempt, copies, minimum
    raise CopyLayoutCap(f"UNKNOWN distributed-copy layout cap: {index=}")


def main():
    start = time.perf_counter()
    runes = source_runes()
    cross_reference = read_json(RESULTS / "comb_calibration.json")["references"]
    robust_reference = read_json(RESULTS / "robust_calibration.json")["references"]
    summary = {}
    path = GENERATED / "network_held_out.jsonl"
    records = RESULTS / "network_cases.jsonl"
    with path.open("x", encoding="utf-8") as handle, records.open("x", encoding="utf-8") as cases:
        for period in (17, 34):
            for index in range(HELD_OUT):
                clock = draw_pair(runes, index, period, NAMESPACE)
                stationary = draw_pair(runes, index, 0, NAMESPACE)
                hist = erase_clock(clock, NAMESPACE)
                clean = {"clock": clock["clean"], "stationary": stationary["clean"], "hist": hist["clean"]}
                order, donor_start, attempts, decks, minimum = graph_copies(index, clean, {"clock": clock["charts"]})
                dump_row(handle, {
                    "index": index, "period": period, "clock": clock, "stationary": stationary, "hist": hist,
                    "order": order, "start": donor_start, "attempts": attempts, "minimum_edges": minimum,
                    "copies": decks,
                })
                for name, variant in {"clean": clean, **decks}.items():
                    for kind, packet in variant.items():
                        cross = infer_all(*cross_counts(packet))
                        robust = list(map(min, zip(*seven_body_scores(packet))))
                        results = {
                            "cross": decide({"cross": cross}, cross_reference)["cross"],
                            METHOD: decide({METHOD: robust}, robust_reference)[METHOD],
                        }
                        row = {
                            "index": index, "period": period, "kind": kind, "layout": name,
                            "minimum_direct_edges": minimum.get(name, 0), "outputs": results,
                        }
                        dump_row(cases, row)
                        group = summary.setdefault(f"{period}/{kind}/{name}", {"cross": Counter(), METHOD: Counter()})
                        for method, result in results.items():
                            call = result["call"]
                            group[method][str(call) if call is not None else result["decision"]] += 1
    write_json(RESULTS / "network.json", {
        "seconds": time.perf_counter() - start, "summary": summary,
        "held_out_bulk_sha256": sha256(path), "cases_sha256": sha256(records),
        "reference_sha256": {
            name: sha256(RESULTS / f"{name}_calibration.json") for name in ("comb", "robust")
        },
    })


if __name__ == "__main__":
    main()
