"""Find exactly which retained observations support the chart-free contradiction."""

from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
from time import perf_counter, process_time

CIRCLE = run_path(str(Path(__file__).with_name("circle.py")))
BULK, NOTE, RESULTS, WIDTHS = (CIRCLE[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (CIRCLE[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
inspect, replay_failure = (CIRCLE[key] for key in ("inspect", "replay_failure"))
ERASURES = run_path(str(Path(__file__).with_name("erasures.py")))
oriented_offsets, has_three = (ERASURES[key] for key in ("oriented_offsets", "has_three"))
from controls import NATIVE
from feasibility import PERIOD, SIZE, starts

CAP = 600


def make_mask(wire, method, value=None):
    observed = []
    for p, row in enumerate(wire):
        size = len(row)
        if method == "full":
            coords = range(1, size)
        elif method == "prefix":
            coords = range(1, min(size, value + 1))
        elif method == "suffix":
            coords = range(max(1, size - value), size)
        elif method == "drop_prefix":
            coords = range(24, size)
        elif method == "drop_tail":
            coords = range(1, size - 23)
        elif method in ("fit", "fit_register", "fit_register_score"):
            if p < 6:
                coords = range(24, size)
            elif method == "fit":
                coords = ()
            elif method == "fit_register":
                coords = range(24, 48)
            else:
                coords = (*range(24, 48), *range(24 + (size - 24) // 2, size))
        else:
            raise ValueError(method)
        observed.append(tuple(coords))
    return observed


def remember(first, second, masks):
    bit_rows, literal_rows = [], []
    for source, replay, coords in zip(first, second, masks):
        bits = [0] * PERIOD
        for index in coords:
            bits[(index - 1) % PERIOD] |= 1 << source[index]
        rows = [set() for _ in range(PERIOD)]
        for phase in range(PERIOD):
            rows[phase].update(replay[index] for index in coords if (index - phase - 1) % PERIOD == 0)
        bit_rows.append(bits)
        literal_rows.append(rows)
    return bit_rows, literal_rows


def observations(fast, exact, origins):
    bits, literal = [0] * PERIOD, [set() for _ in range(PERIOD)]
    for p, start in enumerate(origins):
        for q, allowed in enumerate(fast[p]):
            bits[(q + start) % PERIOD] |= allowed
    for phase in range(PERIOD):
        for pair, start in zip(exact, origins):
            literal[phase].update(pair[(phase - start) % PERIOD])
    assert bits == [sum(1 << x for x in column) for column in literal]
    return bits, literal


def replay_survivor(sets, width):
    assert max(map(len, sets)) <= width
    offset = {}
    for a, b in combinations(range(PERIOD), 2):
        offset[a, b] = oriented_offsets(SIZE, width, len(sets[a] & sets[b]), len(sets[a] | sets[b]))
        assert offset[a, b]
    for a, b, c in combinations(range(PERIOD), 3):
        assert has_three((offset[a, b], offset[a, c], offset[b, c]), SIZE)


def classify(physical, width, end):
    rows, route = physical
    records = []
    menu = 1 << (len(rows) - 1)
    for mask in range(menu):
        if process_time() >= end:
            return {"status": "cap", "checked": len(records), "menu": menu}, records
        a = starts(mask, len(rows), menu_panels=len(rows))
        b = [17 * int(bit) for bit in f"{mask:0{len(rows)}b}"]
        assert a == b
        encoded, sets = observations(rows, route, a)
        status = inspect(encoded, width, 0)
        records.append(status)
        if status["status"] == "survives":
            replay_survivor(sets, width)
            return {"status": "survives", "checked": len(records), "menu": menu, "first_local_survivor": mask}, records
        replay_failure(status, sets, width, 0)
    return {"status": "excluded", "checked": menu, "menu": menu}, records


def scope_summary(subsets):
    return {width: {n: dict(Counter(row["decisions"][width]["status"]
                                    for row in subsets if len(row["panels"]) == n))
                    for n in range(1, 10)} for width in WIDTHS}


def subset_audit(full, end):
    results, proofs = [], []
    for n in range(1, 10):
        for subset in combinations(range(9), n):
            short = [[route[i] for i in subset] for route in full]
            row = {"panels": [i + 1 for i in subset], "decisions": {}}
            proof = {}
            for width in WIDTHS:
                row["decisions"][width], proof[width] = classify(short, width, end)
            results.append(row)
            proofs.append(proof)
    assert sum(row["decisions"][26]["menu"] for row in results) == (3**9 - 1) // 2
    smallest = {}
    for width in WIDTHS:
        accepted = [row["panels"] for row in results if row["decisions"][width]["status"] == "excluded"]
        n = min(map(len, accepted), default=None)
        smallest[width] = [row for row in accepted if len(row) == n]
        assert not any(row["decisions"][width]["status"] == "cap" and (n is None or len(row["panels"]) <= n)
                       for row in results)
    return {"subsets": results, "summary": scope_summary(results), "smallest_closed_subsets": smallest}, proofs


def fixed_views(first, second, end):
    views, proofs = {}, {}
    cell_counts = {"fit": 533, "fit_register": 605, "fit_register_score": 745, "drop_prefix": 811, "drop_tail": 811}
    for method, expected in cell_counts.items():
        masks = make_mask(first, method)
        assert sum(map(len, masks)) == expected
        data = remember(first, second, masks)
        row = {"payload_cells": expected, "decisions": {}}
        proof = {}
        for width in WIDTHS:
            row["decisions"][width], proof[width] = classify(data, width, end)
        views[method], proofs[method] = row, proof
    return views, proofs


def dose_threshold(first, second, method, width, end):
    checks, products = {}, {}

    def test(value):
        if value not in checks:
            masks = make_mask(first, method, value)
            measured, proof = classify(remember(first, second, masks), width, end)
            checks[value] = dict(measured, cells=sum(map(len, masks)))
            products[value] = proof
        return checks[value]["status"]

    low, high = 0, max(map(len, first)) - 1
    assert test(low) == "survives"
    assert test(high) == "excluded"
    while high - low > 1:
        middle = (low + high) // 2
        status = test(middle)
        if status == "cap":
            break
        if status == "excluded":
            high = middle
        else:
            assert status == "survives"
            low = middle
    return {"least_excluding_range": [low + 1, high], "checks": checks}, products


def control_audit(cases, thresholds, end):
    counts, records = {}, []
    views = ("fit", "fit_register", "fit_register_score", "drop_prefix", "drop_tail")
    for case in cases:
        assert case["status"] == "complete"
        width = NATIVE[case["language"]]
        origin = starts(case["true_mask"], 9)
        methods = [(view, None) for view in views]
        methods.extend((method, thresholds[method][width]["least_excluding_range"][1])
                       for method in ("prefix", "suffix"))
        for arm, wire in case["wires"].items():
            for method, depth in methods:
                if process_time() >= end:
                    raise TimeoutError("exposure control CPU cap")
                observed = make_mask(wire, method, depth)
                encoded, sets = observations(*remember(wire, wire, observed), origin)
                output = inspect(encoded, width, 0)
                status = output["status"]
                if status == "survives":
                    replay_survivor(sets, width)
                else:
                    replay_failure(output, sets, width, 0)
                if arm != "euler":
                    assert status == "survives"
                counts.setdefault(method, {}).setdefault(arm, Counter())[status] += 1
                records.append({"language": case["language"], "index": case["index"], "arm": arm, "method": method,
                                "depth": depth, "output": output})
    return {"counts": counts, "records": records}


def main():
    before, cpu = perf_counter(), process_time()
    end = cpu + CAP
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    fixed = NOTE.read_text().split("### Follow-up F", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "exposure_freeze.json", {"utc": now(), "protocol": "### Follow-up F" + fixed,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "cpu_cap": CAP,
         "reuse": {name: digest(Path(__file__).with_name(name)) for name in ("circle.py", "erasures.py")}})
    raw, csv, _ = carriers()
    whole_mask = make_mask(raw, "full")
    subsets, subset_proofs = subset_audit(remember(raw, csv, whole_mask), end)
    views, view_proofs = fixed_views(raw, csv, end)
    thresholds, threshold_proofs = {}, {}
    for method in ("prefix", "suffix"):
        thresholds[method], threshold_proofs[method] = {}, {}
        for width in WIDTHS:
            thresholds[method][width], threshold_proofs[method][width] = dose_threshold(raw, csv, method, width, end)
    control = control_audit(json.loads(path.read_text()), thresholds, end)
    evidence = BULK / "exposure_certificates.json"
    save(evidence, {"subsets": subset_proofs, "views": view_proofs, "thresholds": threshold_proofs})
    report = {"subsets": subsets, "views": views, "uniform_thresholds": thresholds, "controls": control,
              "cpu_seconds": process_time() - cpu, "wall_seconds": perf_counter() - before,
              "bulk_certificates": {"size": evidence.stat().st_size, "sha256": digest(evidence)}}
    save(RESULTS / "exposure.json", report)
    print(subsets["summary"], flush=True)
    print(subsets["smallest_closed_subsets"], flush=True)
    print(views, flush=True)
    print({method: {w: m["least_excluding_range"] for w, m in outcomes.items()}
           for method, outcomes in thresholds.items()}, flush=True)


if __name__ == "__main__":
    main()
