"""Rebuild source, cipher and detector evidence by direct independent routes."""

import cmath
import json
import math
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
RESULTS = ROOT / "results/work/W223"
GENERATED = ROOT / "generated/work_W223"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
METHODS = ("lag", "gaps", "spectrum")


def read_lines(path):
    with path.open(encoding="utf-8") as handle:
        yield from map(json.loads, handle)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reconstruct_runes():
    sections = []
    for line in BOOK.read_text(encoding="utf-8").splitlines():
        if line == "GLOSSARY":
            break
        fields = line.split()
        heading = (len(fields) == 2 and fields[0] == "RUNE" and fields[1].endswith(".")
                   and set(fields[1][:-1]) <= set("IVXL"))
        if heading:
            sections.append([])
        elif sections:
            sections[-1].append(line)
    return [
        [ord(letter) - 97 for letter, _ in groupby(
            character for character in "".join(section[1:]).lower()
            if "a" <= character <= "z"
        )]
        for section in sections
    ]


def check_sample(runes, sample):
    charts = sample["charts"]
    copy_lag = sample["copy_lag"]
    copies = dict(sample["copies"])
    assert len(copies) == 2 and len(set(row[0] for row in sample["windows"])) == 9
    for chart in charts:
        assert sorted(chart) == list(range(83))
    for active_size in (26, 83):
        periods = [
            shift for shift in range(1, len(charts) + 1)
            if all(row[:active_size] == charts[(position + shift) % len(charts)][:active_size]
                   for position, row in enumerate(charts))
        ]
        assert periods == [sample["period"] or 1]

    copy_pairs = 0
    for body, (rune, start, attempts) in enumerate(sample["windows"]):
        length = LENGTHS[body]
        clear, copied = sample["clean"][body], sample["copy"][body]
        assert len(clear) == len(copied) == length and 1 <= attempts <= 4096
        plain = runes[rune][start:start + length]
        assert len(plain) == length
        with_copy = list(plain)
        if body in copies:
            donor = copies[body]
            assert 0 <= donor < donor + 28 <= donor + copy_lag <= length - 28
            for offset in range(28):
                with_copy[donor + copy_lag + offset] = plain[donor + offset]
            agreements = sum(
                copied[donor + offset] == copied[donor + copy_lag + offset]
                for offset in range(28)
            )
            if copy_lag % len(charts) == 0:
                assert agreements == 28
            copy_pairs += agreements
        for cipher, text in ((clear, plain), (copied, with_copy)):
            previous = None
            for position, (label, letter) in enumerate(zip(cipher, text)):
                chart = charts[position % len(charts)]
                assert chart.index(label) == letter and chart[letter] == label
                assert label != previous
                previous = label
    return copy_pairs


def direct_observations(packet):
    equal, exposure, repeats = Counter(), Counter(), Counter()
    for body in packet:
        for lag in range(1, 101):
            for start in range(len(body) - lag):
                exposure[lag] += 1
                if body[start] == body[start + lag]:
                    equal[lag] += 1
        triples = list(zip(body, body[1:], body[2:]))
        for first, second in combinations(range(len(triples)), 2):
            gap = second - first
            if gap <= 100 and triples[first] == triples[second]:
                repeats[gap] += 1
    return equal, exposure, repeats


def direct_scores(equal, exposure, repeats):
    rates = {lag: Fraction(equal[lag], exposure[lag]) for lag in range(1, 101)}
    average = sum(rates.values()) / 100
    scores = {}
    for candidate in range(2, 81):
        trigram_score = sum(count for gap, count in repeats.items() if gap % candidate == 0)
        coefficient = sum(
            float(rate - average) * cmath.exp(-2j * math.pi * lag / candidate)
            for lag, rate in rates.items()
        )
        scores[candidate] = (rates[candidate], trigram_score, abs(coefficient) / 100)
    return scores


def checked_scores(packet):
    from detectors import gap_histogram, lag_counts, recurrence_amplitudes

    equal, exposure, repeats = direct_observations(packet)
    hits, pairs = lag_counts(packet)
    assert hits == [equal[lag] for lag in range(1, 101)]
    assert pairs == [exposure[lag] for lag in range(1, 101)]
    assert gap_histogram(packet) == [repeats[gap] for gap in range(101)]
    independent = direct_scores(equal, exposure, repeats)
    amplitudes = recurrence_amplitudes([hits[lag] / pairs[lag] for lag in range(100)])
    assert all(abs(amplitude - independent[period][2]) <= 1e-14
               for period, amplitude in enumerate(amplitudes, start=2))
    return independent


def max_and_peaks(scores, method_index):
    bank = {candidate: row[method_index] for candidate, row in scores.items()}
    top = max(bank.values())
    if METHODS[method_index] == "spectrum":
        peaks = [period for period, value in bank.items() if math.isclose(value, top, rel_tol=0, abs_tol=1e-12)]
    else:
        peaks = [period for period, value in bank.items() if value == top]
    return top, peaks


def check_numeric(method, stored, recomputed):
    if method == "lag":
        assert Fraction(*stored) == recomputed
    elif method == "gaps":
        assert stored == recomputed
    else:
        assert abs(stored - recomputed) <= 1e-14


def independent_kind(period, call, copy_lag, result):
    if call is None:
        if result["decision"] == "tie" and result["rank"] <= 20:
            return "significant_tie"
        return result["decision"]
    if period == 0:
        return "false_copy_lag" if call == copy_lag else "false_other"
    if call == copy_lag:
        if call == period:
            return "exact_and_copy_lag"
        if call % period == 0:
            return "multiple_and_copy_lag"
        return "copy_lag"
    if call == period:
        return "exact"
    if call in range(period * 2, 81, period):
        return "multiple"
    return "divisor" if period % call == 0 else "other"


def main():
    start = time.perf_counter()
    actual = read_json(RESULTS / "main.json")
    calibration = read_json(RESULTS / "calibration.json")
    runes = reconstruct_runes()
    assert len(runes) == 50 and list(map(len, runes)) == calibration["normalized_rune_lengths"]
    reference = {method: [] for method in METHODS}
    covered_charts, covered_cells, windows_max = 0, 0, 0
    comparisons = Counter()
    copy_agreements = {}
    for sample in read_lines(GENERATED / "calibration.jsonl"):
        index = sample["index"]
        check_sample(runes, sample)
        covered_charts += len(sample["charts"])
        covered_cells += 2 * sum(LENGTHS)
        windows_max = max(windows_max, max(row[2] for row in sample["windows"]))
        scores = checked_scores(sample["clean"])
        for method_index, method in enumerate(METHODS):
            value, _ = max_and_peaks(scores, method_index)
            check_numeric(method, calibration["reference_maxima"][method][index], value)
            reference[method].append(value)
            comparisons["reference_maxima"] += 1

    observed = {(row["period"], row["index"], row["arm"]): row for row in actual["rows"]}
    classifications = {}
    rescue = {method: Counter(raw_lag_aliases=0, significant_lag_aliases=0,
                              raw_lag_aliases_rescued=0, significant_lag_aliases_rescued=0)
              for method in ("gaps", "spectrum")}
    for sample in read_lines(GENERATED / "held_out.jsonl"):
        period, index = sample["period"], sample["index"]
        copy_agreements.setdefault(period, []).append(check_sample(runes, sample))
        covered_charts += len(sample["charts"])
        covered_cells += 2 * sum(LENGTHS)
        windows_max = max(windows_max, max(row[2] for row in sample["windows"]))
        for arm in ("clean", "copy"):
            copy_lag = sample["copy_lag"] if arm == "copy" else None
            outputs = observed.pop((period, index, arm))["outputs"]
            scores = checked_scores(sample[arm])
            kwargs = {method: Counter() for method in METHODS}
            groups = classifications.setdefault(f"{period}/{arm}", kwargs)
            for method_index, method in enumerate(METHODS):
                best, peaks = max_and_peaks(scores, method_index)
                result = outputs[method]
                check_numeric(method, result["score"], best)
                rank = 400 - sum(
                    value < best and (method != "spectrum" or best - value > 1e-12)
                    for value in reference[method]
                )
                assert rank == result["rank"] and peaks == result["peaks"]
                expected_call = peaks[0] if rank <= 20 and len(peaks) == 1 else None
                expected_decision = ("tie" if len(peaks) != 1
                                     else "call" if expected_call is not None else "weak")
                assert result["call"] == expected_call and result["decision"] == expected_decision
                groups[method][independent_kind(period, expected_call, copy_lag, result)] += 1
                comparisons["held_out_maxima_ranks_and_calls"] += 1

            lag = outputs["lag"]
            if period and len(lag["peaks"]) == 1:
                candidate = lag["peaks"][0]
                proper_multiple = candidate > period and candidate % period == 0
                copy_only = candidate == copy_lag and candidate != period
                if proper_multiple or copy_only:
                    for method in rescue:
                        matched = outputs[method]["call"] == period
                        rescue[method]["raw_lag_aliases"] += 1
                        rescue[method]["raw_lag_aliases_rescued"] += matched
                        rescue[method]["significant_lag_aliases"] += lag["call"] is not None
                        rescue[method]["significant_lag_aliases_rescued"] += lag["call"] is not None and matched

    assert not observed and all(len(bank) == 399 for bank in reference.values())
    assert classifications == actual["summary"]["arms"]
    assert rescue == actual["summary"]["rescue"]
    receipt = {
        "timing_seconds": time.perf_counter() - start,
        "samples": 399 + 120,
        "chart_rows_verified": covered_charts,
        "cipher_cells_reencoded_and_inverted": covered_cells,
        "window_attempt_maximum": windows_max,
        "detector_replays": comparisons,
        "lag_bins_verified": (399 + 240) * 100,
        "gap_bins_verified": (399 + 240) * 100,
        "spectral_amplitudes_verified": (399 + 240) * 79,
        "copy_equalities_per_pair_of_copies_by_period": copy_agreements,
    }
    (RESULTS / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "copy_equalities_per_pair_of_copies_by_period"}))


if __name__ == "__main__":
    main()
