"""Recompute the reported classifications and verify all W062 receipt pins."""

from bisect import bisect_left
from fractions import Fraction
import json
from pathlib import Path
import re
import time

from phase_lag import LAGS, LENGTHS, NOTE, RESULTS, SOURCE, literal_counts, sha, utc
from finnish_transfer import FINNISH
from source_memory import make_pair

SCRIPTS = Path(__file__).parent
OUTPUT = RESULTS / "RECEIPT_AUDIT.json"
LIMIT = Fraction(1, 20)


def load(name, script, section=None):
    raw = (RESULTS / (name + ".json")).read_bytes()
    receipt = json.loads(raw)
    assert receipt["script_sha256"] == sha((SCRIPTS / script).read_bytes())
    if section:
        note = NOTE.read_text().split(f"### Follow-up {section}\n", 1)[1]
        protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
        assert receipt["protocol_sha256"] == sha(protocol.encode())
        date = re.search(r"Protocol recorded at (\S+Z)", protocol)[1]
        assert date <= receipt["start_utc"] <= receipt["end_utc"]
    if "source_sha256" in receipt:
        assert receipt["source_sha256"] == sha(SOURCE.read_bytes())
    return receipt, sha(raw)


def ranks(counts):
    return {int(lag): Fraction(j * n - a * b, a * n)
            for lag, (j, a, b, n) in counts.items()}


def maxima(ref, variant=None):
    return {
        name: sorted(map(Fraction, group["maxima"] if variant is None else group["maxima"][variant]))
        for name, group in ref["cells"].items()
    }


def tail(threshold, pools, size=199):
    endpoints = [
        (len(rows) - bisect_left(rows, threshold), size - bisect_left(rows, threshold))
        for rows in pools
    ]
    return list(map(max, zip(*endpoints)))


def phase_capacity(row):
    sizes = row["minimum_source_inventory_by_period"]
    assert sorted(map(int, sizes)) == list(range(2, 17))
    assert {q for q, size in sizes.items() if size <= 26} == set(row["witness_chart_sha256"])


def audit_verse(reference, evaluation, bounded):
    pools = maxima(reference)
    passes = flags = 0
    for name, cell in evaluation["cells"].items():
        period = int(name.split("/")[0])
        bounds = bounded["cells"][name]["packets"]
        for row, bound in zip(cell["rows"], bounds):
            assert row["number"] == bound["number"]
            for arm in ("feedback", "phase"):
                rec = row[arm]
                menu = ranks(rec["counts"])
                top = [lag for lag, value in menu.items() if value == max(menu.values())]
                assert top == rec["top_lags"]
                threshold = menu[period] if arm == "feedback" else max(menu.values())
                assert threshold == Fraction(rec["threshold"])
                correct = arm == "phase" or top == [period]
                for pool, values in pools.items():
                    assert list(bound[arm]["tail_exceedances_by_cell"][pool]) == tail(threshold, [values])
                lower, upper = tail(threshold, pools.values())
                assert bound[arm]["definite"] == (correct and upper <= 9)
                assert bound[arm]["possible"] == (correct and lower <= 9)
                assert bound[arm]["composite_p_interval"] == [(1 + x) / 200 for x in (lower, upper)]
                if arm == "feedback":
                    passes += bound[arm]["definite"]
                else:
                    flags += bound[arm]["definite"]
    assert passes == bounded["totals"]["feedback"]["definite"]
    assert flags == bounded["totals"]["phase"]["definite"]
    return passes, flags


def audit_copy(verse_ref, copy_ref, evaluation):
    verse = list(maxima(verse_ref).values())
    copy_maxima = {mode: maxima(copy_ref, mode) for mode in ("full", "masked")}
    checked = 0
    for name, group in evaluation["cells"].items():
        period, width = map(int, name.split("/"))
        counters = {mode: {arm: {"definite": 0, "possible": 0}
                           for arm in ("feedback", "aligned", "shifted")}
                    for mode in ("verse", "full", "masked")}
        for row in group["rows"]:
            for arm in counters["verse"]:
                if arm not in row:
                    continue
                actual = row[arm]
                for variant in counters:
                    rec = actual[variant]
                    menu = ranks(actual["full"]["counts"] if variant == "verse" else rec["counts"])
                    top = [lag for lag, value in menu.items() if value == max(menu.values())]
                    threshold = menu[period] if arm == "feedback" else max(menu.values())
                    assert rec["top"] == top and Fraction(rec["threshold"]) == threshold
                    if variant == "verse":
                        pool = verse
                    else:
                        pool = [values for label, values in copy_maxima[variant].items()
                                if int(label.split("/")[1]) == width]
                    lower, upper = tail(threshold, pool)
                    assert rec["tail_exceedances"] == [lower, upper]
                    correct = arm != "feedback" or top == [period]
                    relevant = {"definite": correct and upper <= 9, "possible": correct and lower <= 9}
                    for key, value in relevant.items():
                        assert rec[key] == value
                        counters[variant][arm][key] += value
                    checked += 1
                if arm != "feedback":
                    for lag, multiplicity in actual["copy_pairs"].items():
                        d = int(lag)
                        assert multiplicity == (9 * max(width - d, 0) if arm == "aligned" else 0)
                        assert actual["full"]["counts"][lag][0] >= multiplicity
        assert group["outcomes"] == counters
    return checked


def audit_pair_mask(reference, evaluation):
    pools = maxima(reference)
    checked = 0
    for name, cell in evaluation["cells"].items():
        period, width = map(int, name.split("/"))
        selected = [rows for label, rows in pools.items() if int(label.split("/")[1]) == width]
        report = {arm: {"definite": 0, "possible": 0, "missing": 0}
                  for arm in ("feedback", "aligned", "shifted")}
        for row in cell["rows"]:
            for arm, totals in report.items():
                if arm not in row:
                    totals["missing"] += 1
                    totals["possible"] += 1
                    continue
                rec = row[arm]
                menu = ranks(rec["counts"])
                top = [lag for lag, value in menu.items() if value == max(menu.values())]
                threshold = menu[period] if arm == "feedback" else max(menu.values())
                assert top == rec["top"] and threshold == Fraction(rec["threshold"])
                correct = arm != "feedback" or top == [period]
                lower, upper = tail(threshold, selected)
                assert [lower, upper] == rec["tail_exceedances"]
                for key, result in (("definite", correct and upper <= 9),
                                    ("possible", correct and lower <= 9)):
                    assert rec[key] == result
                    totals[key] += result
                for d, (j, a, b, n) in rec["removed"].items():
                    assert n == (0 if arm == "shifted" else 9 * max(width - int(d), 0))
                    assert 0 <= j <= min(a, b) <= n
                    if arm == "aligned":
                        assert j == a == b == n
                checked += 1
        assert report == cell["outcome"]
    return checked


def audit_powered(reference, evaluation):
    selected = [rows for label, rows in maxima(reference).items() if label.endswith("/32")]
    n = evaluation["trials_per_period"]
    tested = 0
    for label, cell in evaluation["cells"].items():
        period = int(label)
        for arm, totals in cell["totals"].items():
            definite = possible = missing = correct = 0
            for row in cell["rows"]:
                scores = row.get(arm, {})
                if "threshold" not in scores:
                    missing += 1
                    possible += 1
                    continue
                threshold = Fraction(scores["threshold"])
                lower, upper = tail(threshold, selected)
                assert [lower, upper] == scores["tail_exceedances"]
                true_rank = scores["top"] == [period]
                correct += true_rank
                qualified = arm != "feedback" or true_rank
                definite += qualified and upper <= 9
                possible += qualified and lower <= 9
                tested += 1
            assert totals == {"definite": definite, "possible": possible, "missing": missing,
                              "unique_at_planted_lag": correct}
            inference = cell["inference"][arm]
            probability = Fraction(3, 4) if arm == "feedback" else Fraction(1, 12)
            q = 1 - probability
            pmf = q ** n
            cumulative = []
            for k in range(n + 1):
                cumulative.append(pmf if k == 0 else cumulative[-1] + pmf)
                pmf *= Fraction(n - k, k + 1) * probability / q
            assert cumulative[-1] == 1
            below = cumulative[possible]
            above = 1 - cumulative[definite - 1] if definite else Fraction(1)
            assert inference["p_above"] == float(above) and inference["p_below"] == float(below)
            threshold = Fraction(evaluation["alpha_per_direction"])
            outcome = "above" if above <= threshold else ("below" if below <= threshold else "unresolved")
            assert inference["classification"] == outcome
    return tested


def audit_jitter(exact, reference, evaluation):
    pools = {"transfer": [rows for label, rows in maxima(exact).items() if label.endswith("/32")],
             "tolerance": list(maxima(reference).values())}
    recalcs = 0
    for period, group in evaluation["cells"].items():
        totals = {variant: {arm: {"definite": 0, "possible": 0, "missing": 0}
                            for arm in ("feedback", "aligned", "shifted")}
                  for variant in pools}
        for sample in group["rows"]:
            for arm in ("feedback", "aligned", "shifted"):
                for variant, values in pools.items():
                    result = sample[arm].get(variant)
                    outcome = totals[variant][arm]
                    if result is None:
                        outcome["possible"] += 1
                        outcome["missing"] += 1
                        continue
                    lower, upper = tail(Fraction(result["threshold"]), values)
                    assert result["tail_exceedances"] == [lower, upper]
                    correct = arm != "feedback" or result["top"] == [int(period)]
                    for key, active in (("definite", correct and upper <= 9),
                                        ("possible", correct and lower <= 9)):
                        assert result[key] == active
                        outcome[key] += active
                    recalcs += 1
        assert totals == group["totals"]
    return recalcs


def audit_finnish(english, finnish, english_eval, evaluation):
    pools = {"english": maxima(english).values(), "finnish": maxima(finnish).values()}
    audited = 0
    for period_band, cell in evaluation["cells"].items():
        period = int(period_band.split("/")[0])
        tally = {model: {arm: {"definite": 0, "possible": 0, "missing": 0}
                         for arm in ("feedback", "phase")} for model in pools}
        for sample in cell["rows"]:
            for arm in ("feedback", "phase"):
                for model, pool in pools.items():
                    reply = sample[arm]
                    totals = tally[model][arm]
                    if "issue" in reply:
                        totals["missing"] += 1
                        totals["possible"] += 1
                        continue
                    lower, upper = tail(Fraction(reply["threshold"]), pool)
                    result = reply[model]
                    assert [lower, upper] == result["tail_exceedances"]
                    correct = arm == "phase" or reply["top"] == [period]
                    for label, good in (("definite", correct and upper <= 9),
                                        ("possible", correct and lower <= 9)):
                        assert good == result[label]
                        totals[label] += good
                    audited += 1
        assert tally == cell["totals"]
    for period_band, cell in english_eval["cells"].items():
        period = int(period_band.split("/")[0])
        counts = {arm: {"definite": 0, "possible": 0, "missing": 0} for arm in ("feedback", "phase")}
        for sample in cell["rows"]:
            for arm, totals in counts.items():
                values = ranks(sample[arm]["counts"])
                threshold = values[period] if arm == "feedback" else max(values.values())
                largest = [d for d, value in values.items() if value == max(values.values())]
                correct = arm == "phase" or largest == [period]
                lower, upper = tail(threshold, pools["finnish"])
                totals["definite"] += correct and upper <= 9
                totals["possible"] += correct and lower <= 9
        assert {"finnish": counts} == evaluation["finnish_null_english_observations"]["cells"][period_band]
    return audited


def audit_memory(memory, ref):
    pools = list(maxima(ref).values())
    verified = 0
    for name, cell in memory["cells"].items():
        lag, dose = map(int, name.split("/"))
        for candidate, claimed in cell["expected_parity_scores"].items():
            d = int(candidate)
            expected = (Fraction(dose, 100) ** (2 * (d // lag)) * Fraction(25, 26)
                        if d % lag == 0 else Fraction(0))
            assert Fraction(claimed) == expected
        namespace = f"W062-source-memory-lag-{lag}-dose-{dose}"
        packet, plaintext, _, _, _ = make_pair(lag, dose, 1, namespace)
        counters = {}
        for arm in ("uniform_charts", "parity_separated"):
            counters[arm] = {"complete": 0, "flags": [0, 0], "calls": [0, 0]}
            if "maximum" in cell["rows"][0].get(arm, {}):
                expected = cell["rows"][0][arm]
                counts = {d: literal_counts(packet[arm], d, 8) for d in LAGS}
                assert counts == {d: literal_counts(plaintext[arm], d, 8) for d in LAGS}
                menu = ranks(counts)
                assert max(menu.values()) == Fraction(expected["maximum"])
                assert menu[lag] == Fraction(expected["memory_score"])
                assert [d for d in LAGS if menu[d] == max(menu.values())] == expected["top"]
        for row in cell["rows"]:
            for arm in counters:
                rec = row.get(arm, {})
                if "maximum" not in rec:
                    continue
                lower, upper = tail(Fraction(rec["maximum"]), pools)
                assert [lower, upper] == rec["tail_exceedances"]
                counters[arm]["complete"] += 1
                for index, (tag, count) in enumerate((("definite", upper), ("possible", lower))):
                    flag = count <= 9
                    call = flag and rec["top"] == [lag]
                    assert rec[tag + "_flag"] == flag and rec[tag + "_call"] == call
                    counters[arm]["flags"][index] += flag
                    counters[arm]["calls"][index] += call
                verified += 1
        assert counters == cell["totals"]
    return verified


def main():
    start = utc()
    clock = time.perf_counter()
    a = "A — Intact-verse phase null"
    b = "B — Bounds for a capped reference draw"
    c = "C — Shared-verse stress and known-copy masking"
    d = "D — Clock periods outside the calibration grid"
    e = "E — Source memory without output feedback"
    f = "F — Power with the source-memory countermodel admitted"
    g = "G — Exhaustive cap and capacity checks"
    h = "H — Exclude only the registered pair"
    i = "I — Unknown body clocks and exact alphabet capacity"
    j = "J — Larger holdout at width 32"
    k = "K — One-position registration errors"
    l = "L — Finnish source transfer"
    base, base_sha = load("BASE", "phase_lag.py")
    base_audit, _ = load("BASE_AUDIT", "audit_base.py")
    reference, ref_sha = load("SOURCE_NULL_REFERENCE", "source_null.py", a)
    evaluation, eval_sha = load("SOURCE_NULL_EVALUATION", "source_null.py", a)
    bounded, _ = load("SOURCE_NULL_BOUNDS", "bounded_ref.py", b)
    copy_ref, copy_ref_sha = load("COPY_REFERENCE", "copy_stress.py", c)
    copy_eval, _ = load("COPY_EVALUATION", "copy_stress.py", c)
    clocks, _ = load("OFF_GRID", "off_grid.py", d)
    memory, memory_sha = load("SOURCE_MEMORY", "source_memory.py", e)
    widened, _ = load("WIDENED_NULL", "widen_null.py", f)
    cap, _ = load("CAP_AUDIT", "audit_cap.py", g)
    pair_ref, pair_sha = load("PAIR_MASK_REFERENCE", "pair_mask.py", h)
    pair_eval, _ = load("PAIR_MASK_EVALUATION", "pair_mask.py", h)
    variable, _ = load("VARIABLE_CLOCK", "variable_clock.py", i)
    powered, _ = load("POWERED_COPY", "powered_copy.py", j)
    jitter_ref, jitter_sha = load("JITTER_REFERENCE", "jitter_mask.py", k)
    jitter_eval, _ = load("JITTER_EVALUATION", "jitter_mask.py", k)
    finnish_ref, fin_sha = load("FINNISH_REFERENCE", "finnish_transfer.py", l)
    finnish_eval, _ = load("FINNISH_TRANSFER", "finnish_transfer.py", l)
    assert base_audit["base_sha256"] == base_sha and tuple(base["lengths"]) == LENGTHS
    assert evaluation["reference_sha256"] == bounded["reference_sha256"] == ref_sha
    assert clocks["verse_reference_sha256"] == memory["verse_reference_sha256"] == ref_sha
    assert widened["verse_reference_sha256"] == copy_eval["verse_reference_sha256"] == ref_sha
    assert cap["verse_reference_sha256"] == ref_sha
    assert bounded["evaluation_sha256"] == clocks["verse_evaluation_sha256"] == eval_sha
    assert widened["evaluation_sha256"] == eval_sha and widened["source_memory_sha256"] == memory_sha
    assert copy_eval["reference_sha256"] == copy_ref_sha
    assert pair_eval["reference_sha256"] == powered["reference_sha256"] == pair_sha
    assert jitter_eval["exact_reference_sha256"] == pair_sha
    assert jitter_eval["reference_sha256"] == jitter_sha
    assert jitter_ref["end_utc"] <= jitter_eval["start_utc"]
    assert finnish_ref["finnish_source_sha256"] == finnish_eval["finnish_source_sha256"] == sha(FINNISH.read_bytes())
    assert finnish_eval["finnish_reference_sha256"] == fin_sha
    assert finnish_eval["english_reference_sha256"] == ref_sha and finnish_eval["english_evaluation_sha256"] == eval_sha
    assert finnish_ref["end_utc"] <= finnish_eval["start_utc"]
    assert variable["verse_reference_sha256"] == ref_sha and variable["verse_evaluation_sha256"] == eval_sha
    assert pair_ref["end_utc"] <= pair_eval["start_utc"]
    assert reference["end_utc"] <= evaluation["start_utc"] <= bounded["start_utc"]
    assert copy_ref["end_utc"] <= copy_eval["start_utc"]
    passes, flags = audit_verse(reference, evaluation, bounded)
    n_copy = audit_copy(reference, copy_ref, copy_eval)
    n_pair = audit_pair_mask(pair_ref, pair_eval)
    n_powered = audit_powered(pair_ref, powered)
    n_jitter = audit_jitter(pair_ref, jitter_ref, jitter_eval)
    n_finnish = audit_finnish(reference, finnish_ref, evaluation, finnish_eval)
    variable_pools = maxima(reference).values()
    for data in variable["controls"].values():
        for row in data["rows"]:
            for arm in ("common", "variable"):
                if arm in row:
                    score = row[arm]
                    assert score["tail_exceedances"] == tail(Fraction(score["maximum"]), variable_pools)
    counts = {"absent_replayed": 0, "witnesses": 0, "unknown": 0}
    for row in variable["feedback"]:
        for decision in row["clocks"].values():
            if decision["search"] == "witness":
                counts["witnesses"] += 1
            elif decision["search"] == "absent" and decision["replay"] == "absent":
                counts["absent_replayed"] += 1
            else:
                counts["unknown"] += 1
    assert {key: n for key, n in counts.items() if n} == variable["feedback_model_counts"]
    n_memory = audit_memory(memory, reference)
    for row in clocks["feedback_capacity_cases"]:
        phase_capacity(row)
    for period, group in clocks["off_grid"].items():
        for row in group["rows"]:
            if "incomplete" in row:
                continue
            phase_capacity(row["capacity"])
            assert period in row["capacity"]["witness_chart_sha256"]
            threshold = Fraction(row["wrong_modulus_max"])
            assert row["tail_exceedances"] == tail(threshold, maxima(reference).values())
    pools = [
        sorted(Fraction(row[arm]["maximum"]) for row in cell["rows"]
               if "maximum" in row.get(arm, {}))
        for cell in memory["cells"].values()
        for arm in ("uniform_charts", "parity_separated")
    ]
    n_width = 0
    for data in widened["cells"].values():
        for row in data["rows"]:
            threshold = Fraction(row["true_lag_score"])
            memory_bounds = [Fraction(1 + x, 49) for x in tail(threshold, pools, 48)]
            verse_bounds = [Fraction(1 + x, 200) for x in tail(threshold, maxima(reference).values())]
            lower, upper = map(max, zip(memory_bounds, verse_bounds))
            assert lower == Fraction(row["lower_tail"]) and upper == Fraction(row["upper_tail"])
            assert row["possible"] == (row["correct_unique_rank"] and lower <= LIMIT)
            assert row["definite"] == (row["correct_unique_rank"] and upper <= LIMIT)
            n_width += 1
    inspection = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "script_sha256": sha(Path(__file__).read_bytes()),
        "intact_verse_passes": passes, "intact_verse_flags": flags,
        "copy_tail_recalculations": n_copy, "pair_mask_tail_recalculations": n_pair,
        "clock_capacity_counts": counts, "source_memory_tail_recalculations": n_memory,
        "powered_copy_tail_recalculations": n_powered,
        "jitter_copy_tail_recalculations": n_jitter,
        "Finnish_transfer_tail_recalculations": n_finnish,
        "widened_null_recalculations": n_width,
    }
    OUTPUT.write_text(json.dumps(inspection, indent=2) + "\n")
    print(json.dumps(inspection), flush=True)


if __name__ == "__main__":
    main()
