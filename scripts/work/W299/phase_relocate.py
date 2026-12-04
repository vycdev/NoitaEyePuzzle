"""Census the entire nine-body placement space for powered phase charts."""

from collections import Counter, defaultdict
from itertools import product
import json
from time import perf_counter

import phase_charts
import replay
import screen

PERIODS = (2, 4, 5, 10)
MOD = 83
H = 21


def scan_heads(bodies, frames, orientations):
    ready = []
    counts = defaultdict(Counter)
    certificates = 0
    for period, spelling, arm, variant in product(PERIODS, screen.SPELLINGS, (0, 1), "AB"):
        word = screen.HEADS[spelling][variant] + screen.HOLDS[variant]
        key = (period, spelling, arm, variant)
        for panel, body in bodies.items():
            for start in range(len(body) - len(word) + 1):
                counts[key]["starts"] += 1
                probe = phase_charts.build_leg(period, spelling, arm, panel, start, variant, bodies, orientations)
                if variant == "A" and 10 % period == 0:
                    pairs = tuple((start + j, start + j + 10) for j in range(11, 21))
                    obstruction = next((p for p in pairs if (body[p[1]] - body[p[0]]) % MOD != 10 * arm), None)
                    assert obstruction is not None, (period, spelling, arm, start, panel)
                    i, j = obstruction
                    a, b = [replay.read_observed(frames[panel][t + 1]) for t in (i, j)]
                    assert (b - a) % MOD != 10 * arm
                    certificates += 1
                if probe.chart is not None:
                    ready.append((key, panel, start, probe))
                    counts[key]["legal_heads"] += 1
    return ready, counts, certificates


def evaluate(active, holds, frames=None):
    binder = defaultdict(lambda: defaultdict(list))
    exact, qualified = [], []
    for key, panel, start, leg in active:
        period, spelling, arm, variant = key
        fragment = holds[variant]
        chart, enabled, contrast, predictions, _ = phase_charts.complete(leg, fragment, holds[screen.OTHER[variant]])
        if chart is None:
            continue
        word = leg.head + fragment
        exact.append((*key, panel, start, len(predictions), contrast))
        binder[key[:3]][variant].append((panel, enabled, contrast))
        if enabled:
            qualified.append(exact[-1])
        if frames is not None:
            inverse = {(p, g): c for (p, c), g in chart.items()}
            replayed = []
            for i, t in enumerate(range(start, start + len(word))):
                observed = replay.read_observed(frames[panel][t + 1])
                replayed.append(inverse[t % period, (observed - arm * t) % MOD])
            assert "".join(replayed) == word
    mixed_exact = 0
    mixed_qualified = 0
    qualified_edges = set()
    for versions in binder.values():
        for (p1, a_power, a_diff), (p2, b_power, b_diff) in product(versions["A"], versions["B"]):
            if p1 == p2:
                continue
            mixed_exact += 1
            if a_power and b_power and (a_diff or b_diff):
                mixed_qualified += 1
                qualified_edges.add((p1, p2))
    return {"exacts": exact, "forecast_legs": qualified, "mixed_exact": mixed_exact, "mixed_qualified": mixed_qualified,
            "disjoint": replay.matching(qualified_edges)}


def main():
    started = perf_counter()
    atlas, bodies, frames = replay.physical.load_frames()
    orientations = phase_charts.physical_tags(frames)
    active, counts, repeats = scan_heads(bodies, frames, orientations)
    result = evaluate(active, screen.HOLDS, frames)
    controls = []
    for fake in replay.null_words(screen.HOLDS):
        control = evaluate(active, fake)
        controls.append((len(control["exacts"]), len(control["forecast_legs"]), control["mixed_exact"], control["mixed_qualified"]))
    receipt = {"attempts": [[*k, v] for k, v in counts.items()], "target": result,
               "nulls": controls, "repeat_certificates": repeats, "wall_seconds": perf_counter() - started}
    (replay.OUT / "phase_relocate.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"starts": sum(x["starts"] for x in counts.values()), "legal_heads": len(active),
           "repeat_certificates": repeats, "exact_A": sum(x[3] == "A" for x in result["exacts"]),
           "exact_B": sum(x[3] == "B" for x in result["exacts"]), "mixed_exact": result["mixed_exact"],
           "mixed_qualified": result["mixed_qualified"], "null_counts": Counter(controls),
           "seconds": receipt["wall_seconds"]})


if __name__ == "__main__":
    main()
