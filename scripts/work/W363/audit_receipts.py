"""Recompute the acceptance rules from sealed synthetic score receipts."""

from collections import Counter
from fractions import Fraction
import math
from pathlib import Path
import sys
import time

from corpus import MODES, SECTIONS, read_json, rng
from run import BULK, RESULTS, pin, save, unpack, utc


BOUNDARY = Fraction(85, 100)
ADVANTAGE = Fraction(5, 100)
BLOCK_CUT = Fraction(3, 4)


def results_by_source(base):
    truth = unpack(base / "evaluator.json.gz")
    predictions = unpack(base / "predictions.json.gz")
    out = {}
    for ticket, answer in truth.items():
        out.setdefault(answer["source"], {})[answer["index"]] = (answer, predictions[ticket])
    return out


def measure(calls, positive):
    counts = Counter(calls)
    good = counts[1 if positive else -1]
    total = sum(counts.values())
    return Fraction(good * 2 + counts[0], total * 2), good, counts[0], total


def exact_frequency(summary, expected):
    value, hits, ties, n = summary
    assert (hits, ties, n) == tuple(expected[k] for k in ("hits", "ties", "n"))
    assert float(value) == expected["accuracy"]
    return value


def percentile(values, numerator, denominator):
    ar = sorted(values)
    index, rest = divmod(numerator * (len(ar)-1), denominator)
    if not rest:
        return float(ar[index])
    return float((ar[index]*(denominator-rest) + ar[index+1]*rest) / denominator)


def check_lower(actual, expected):
    assert math.isclose(actual, expected, abs_tol=1e-14, rel_tol=0.0)


def audit_primary():
    receipt = read_json(RESULTS / "primary.json")
    data = results_by_source(BULK)
    cells = tuple(receipt["menu"])
    methods = ("repeat", "distinct", "known")
    rows = {name: {n: [] for n in SECTIONS} for name in ("EN", "FI")}
    for source in rows:
        for answer, calls in data[source].values():
            rows[source][answer["position"][0]].append(calls)
    draw = rng("bootstrap")
    picks = [[26+draw.randrange(25) for _ in SECTIONS] for _ in range(receipt["replicates"]["bootstrap"])]
    passes = []
    compared = 0
    for cell in cells:
        for arm, source in (("epic", "FI"), ("kivi", "KIVI")):
            r = receipt["results"][arm][cell]
            point = {}
            for method in methods:
                en = exact_frequency(measure([v[cell]["call"][method] for _, v in data["EN"].values()], False),
                                     r["natural"][method]["EN"])
                fi = exact_frequency(measure([v[cell]["call"][method] for _, v in data[source].values()], True),
                                     r["natural"][method]["FI"])
                check_lower(float((en+fi)/2), r["natural"][method]["balanced"])
                point[method] = (en+fi)/2
                compared += 1
            if arm == "epic":
                for method in methods:
                    denominators, numerators = {}, {}
                    for number in SECTIONS:
                        en, fi = rows["EN"][number], rows["FI"][number]
                        assert len(en) == len(fi)
                        denominators[number] = 4*len(en)
                        calls = [(-1, v[cell]["call"][method]) for v in en]
                        calls.extend((1, v[cell]["call"][method]) for v in fi)
                        numerators[number] = sum(2 if a == b else 1 if not b else 0 for a,b in calls)
                    values = [Fraction(sum(numerators[i] for i in sample), sum(denominators[i] for i in sample))
                              for sample in picks]
                    for i, quantile in enumerate((1, 20, 39)):
                        check_lower(percentile(values, quantile, 40), r["bootstrap"][method][i])
                if point["repeat"] >= BOUNDARY and point["repeat"]-point["distinct"] >= ADVANTAGE and r["bootstrap"]["repeat"][0] > BLOCK_CUT:
                    passes.append(cell)
    assert passes == receipt["qualification"]
    return dict(cells_recounted=compared, qualifying=passes)


def audit_decomposition():
    folder = BULK / "decomposition"
    receipt = read_json(RESULTS / "decomposition.json")
    data = results_by_source(folder)
    checked = 0
    qualified = []
    for arm, intervals in receipt["arms"].items():
        for cell, methods in intervals["natural"].items():
            points = {}
            for method, metrics in methods.items():
                points[method] = sum(
                    exact_frequency(measure([v[cell]["calls"][method] for _,v in data[s].values()], s != "EN"),
                                    metrics["EN" if s == "EN" else "FI"])
                    for s in ("EN", arm)
                ) / 2
                check_lower(float(points[method]), metrics["balanced"])
                checked += 1
            if arm == "FI":
                q = receipt["qualification"][cell]
                gain = points["combined"]-points["distinct"]
                check_lower(float(gain), q["gain_over_distinct"])
                improvement = points["combined"]-points["repeat"]
                check_lower(float(improvement), q["gain_over_repeat"])
                qualifies = points["combined"] >= BOUNDARY and gain >= ADVANTAGE and receipt["epic_bootstrap"][cell]["combined"][0] > BLOCK_CUT
                assert qualifies == q["qualifies"]
                assert q["meaningful_gain_over_repeat"] == (
                    improvement >= ADVANTAGE and receipt["paired_gain"][cell]["adjusted_lower"] > 0)
                if qualifies:
                    qualified.append(cell)
    return dict(cells_recounted=checked, qualifying=qualified)


def audit_local():
    source_pos = {"EN": False, "FI": True, "KIVI": True, "TALES_EN": False, "TALES_FI": True}
    receipt = read_json(RESULTS / "local.json")
    data = results_by_source(BULK / "local")
    computed, abstention = {}, {}
    decisions = {}
    for cell in receipt["menu"]:
        computed[cell], abstention[cell] = {}, {}
        for source, positive in source_pos.items():
            group = [v[cell] for _,v in data[source].values()]
            methods = receipt["methods"]
            computed[cell][source] = {
                method: exact_frequency(measure([r["calls"][i] for r in group], positive),
                                        receipt["sources"][source][cell]["natural"][method])
                for i, method in enumerate(methods)
            }
            outcome = measure([r["prune"] for r in group], positive)
            _, good, no_call, count = outcome
            false = count - no_call - good
            observed = receipt["sources"][source][cell]["prune"]
            assert (good, false, count) == (observed["correct_n"], observed["false_n"], observed["n"])
            abstention[cell][source] = (Fraction(good,count), Fraction(false,count))
        means = {}
        for label, (a,b) in receipt["arms"].items():
            means[label] = {m: (computed[cell][a][m]+computed[cell][b][m])/2 for m in receipt["methods"]}
            for method, proportion in means[label].items():
                check_lower(float(proportion), receipt["pairs"][label]["accuracy"][cell][method])
        epi = means["epics"]
        qualifies = epi["combined"] >= BOUNDARY and epi["combined"]-epi["distinct"] >= ADVANTAGE
        qualifies = qualifies and receipt["pairs"]["epics"]["interval"][cell]["combined"][0] > BLOCK_CUT
        transfer = all(means[p]["combined"] >= BOUNDARY and means[p]["combined"]-means[p]["distinct"] >= ADVANTAGE
                       and min(computed[cell][s]["combined"] for s in receipt["arms"][p]) >= BLOCK_CUT
                       for p in ("tales", "tales_kivi"))
        pairs = (("EN", "FI"), ("TALES_EN", "TALES_FI"))
        en = all(abstention[cell][a][0] >= Fraction(3,10) and abstention[cell][b][1] <= ADVANTAGE for a,b in pairs)
        fi = all(abstention[cell][b][0] >= Fraction(3,10) and abstention[cell][a][1] <= ADVANTAGE for a,b in pairs)
        decisions[cell] = dict(epic=qualifies, transfers=qualifies and transfer, prose_thresholds_pass=transfer,
                               prune_EN=en, prune_FI=fi)
    assert decisions == receipt["qualification"]
    return dict(cells_recounted=len(receipt["menu"])*len(source_pos)*len(receipt["methods"]),
                qualification=decisions)


def audit_packets():
    receipt = read_json(RESULTS / "packets.json")
    data = results_by_source(BULK / "packets")
    qualifying = []
    checks = 0
    for source, results in receipt["metrics"].items():
        for mode, conditions in results.items():
            for regime, widths in conditions.items():
                for i, size in enumerate(receipt["sizes"]):
                    for j, method in enumerate(("repeat", "distinct")):
                        exact_frequency(measure([row[mode][regime][i][j] for _,row in data[source].values()],
                                                source != "EN"), widths[str(size)][method])
                        checks += 1
    for mode, regimes in receipt["contrasts"]["FI"].items():
        for width, thresholds in receipt["qualification"][mode].items():
            repeat = regimes["independent"][width]["repeat"]
            distinct = regimes["independent"][width]["distinct"]
            assert thresholds["qualifies"] == (
                repeat >= .85 and repeat-distinct >= .05 and thresholds["lower_bound"] > .75
            )
            if thresholds["qualifies"]:
                qualifying.append((mode,width))
    return dict(cells_recounted=checks, qualifying=qualifying)


def audit_decoys():
    receipt = read_json(RESULTS / "decoy.json")
    data = results_by_source(BULK / "decoys")
    count = 0
    for cell, condition in receipt["metrics"].items():
        for source, rows in data.items():
            records = [values[cell] for _, values in rows.values()]
            truth = 1 if source in ("FI", "TALES_FI") else -1
            r = condition["fixed"][source]
            assert r["natural"] == {
                "n": len(records),
                "correct": sum(record["natural"][1] == truth for record in records),
                "wrong": sum(record["natural"][1] == -truth for record in records),
            }
            for kind, counts in r["decoy"].items():
                banks = [row["decoys"][kind] for row in records]
                validated = {
                    "n": sum(map(len, banks)),
                    "banks": len(banks),
                    "banks_called": sum(bool({value[1] for value in bank} - {0}) for bank in banks),
                    "single_called": sum(sum(value[1] != 0 for value in bank) for bank in banks),
                    "changed": sum(sum(value[2] for value in bank) for bank in banks),
                    "changed_called": sum(sum(value[2] and value[1] != 0 for value in bank) for bank in banks),
                    "banks_with_changed": sum(any(value[2] for value in bank) for bank in banks),
                    "banks_changed_called": sum(any(value[2] and value[1] != 0 for value in bank) for bank in banks),
                }
                assert counts == validated
                count += 1
        check_setting = condition["oracle"]["common"]
        if check_setting["feasible_retention"]:
            assert all(v["natural"]["correct"] >= 58 for v in check_setting["by_source"].values())
    return dict(control_cells_recounted=count)


def audit_ladder():
    from ladder import DATA as LADDER, stream
    receipt = read_json(RESULTS / "ladder.json")
    truth = unpack(BULK / "decoys" / "evaluator.json.gz")
    predictions = unpack(LADDER / "predictions.json.gz")
    sources = {}
    for ticket, answer in truth.items():
        sources.setdefault(answer["source"], []).append((answer["position"][0], predictions[ticket]))
    thresholds = {}
    for mode_name, arm in (("epics", ("EN", "FI")), ("tales", ("TALES_EN", "TALES_FI"))):
        for cell, row in receipt[mode_name].items():
            for i, method in enumerate(("local", "distinct")):
                point = sum(exact_frequency(
                    measure([score[cell]["calls"][i] for _, score in sources[s]], j==1),
                    row["per_source"][s][method]
                ) for j,s in enumerate(arm))/2
                check_lower(float(point), row["accuracy"][method])
                if mode_name=="epics":
                    thresholds[cell,method] = point

    changed = {}
    randomizer = stream("bootstrap")
    picks = [[26+randomizer.randrange(25) for _ in SECTIONS] for _ in range(10_000)]
    for cell in receipt["menu"]:
        units_by_rune, size_by_rune = Counter(), Counter()
        for source in ("EN", "FI"):
            for rune, row in sources[source]:
                intended = -1 if source=="EN" else 1
                call = row[cell]["calls"][0]
                units_by_rune[rune] += 2 if call==intended else 1 if call==0 else 0
                size_by_rune[rune] += 2
        readings = [Fraction(sum(units_by_rune[r] for r in sample), sum(size_by_rune[r] for r in sample))
                    for sample in picks]
        audited = percentile(readings, 1, 20*len(receipt["menu"]))
        current = receipt["epics"][cell]["bootstrap"]["local"]["adjusted_lower"]
        check_lower(audited,current)
        measured = thresholds[cell,"local"]
        compare = thresholds[cell,"distinct"]
        passed = measured>=BOUNDARY and measured-compare>=ADVANTAGE and audited>BLOCK_CUT
        assert passed==receipt["epics"][cell]["passes"]
        if passed:
            mode_name,length=cell.rsplit("-",1)
            changed.setdefault(mode_name,set()).add(int(length))
    for mode_name in MODES:
        readings = changed.get(mode_name,set())
        first = min(readings) if readings else None
        sustained = min((n for n in readings if {n+1,n+2}<=readings), default=None)
        assert [first,sustained] == [receipt["first"][mode_name], receipt["sustained"][mode_name]]
    return dict(cells_recounted=len(receipt["menu"])*8, adjusted_bands=len(receipt["menu"]),
                first=receipt["first"], sustained=receipt["sustained"])


def inspect(checkpoint=False):
    began = time.monotonic()
    itinerary = {"primary": audit_primary, "decomposition": audit_decomposition,
                 "local": audit_local, "packets": audit_packets, "decoy": audit_decoys, "ladder": audit_ladder}
    staged = BULK / "closing_checkpoint.json"
    previous = read_json(staged) if staged.is_file() else {}
    if previous:
        assert previous["auditor"] == pin(Path(__file__))
    stats = previous.get("independent_summary_recounts", {})
    consumed = previous.get("checked_receipts", {})
    for name, checker in itinerary.items():
        path = RESULTS / f"{name}.json"
        if name in stats:
            assert consumed[name] == pin(path)
        elif path.is_file():
            stats[name] = checker()
            consumed[name] = pin(path)
        elif not checkpoint:
            raise FileNotFoundError(path)
    scripts = {path.name: pin(path) for path in sorted(Path(__file__).parent.glob("*.py"))}
    save(staged if checkpoint else RESULTS / "closing_audit.json", dict(
        utc=utc(), seconds=time.monotonic()-began+previous.get("seconds", 0), independent_summary_recounts=stats,
        scripts=scripts, checked_receipts=consumed, auditor=pin(Path(__file__)),
    ))


if __name__ == "__main__":
    inspect(checkpoint=sys.argv[1:]==["--checkpoint"])
