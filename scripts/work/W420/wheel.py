"""W420 fixed cribs on consecutive F83 ciphertext differences, then exact replay."""

import argparse
import csv
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W420"
REGISTRY = ROOT / "results/plaintext_alphabets_20261011/ALPHABETS.json"
SOURCES = ROOT / "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
STARTS = (1, 2, 5, 9)
PANELS = ("east1", "east4", "west4", "east5")
LENGTHS = dict(zip(("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"),
                   (98, 102, 117, 101, 136, 123, 118, 119, 113)))
MODULUS = 83
ANCHOR = 66
NULL_DRAWS = 399
SEAL = OUT / "sealed_coefficients.json"
SOURCE_PINS = {REGISTRY: "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0",
               SOURCES: "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298"}


@dataclass(frozen=True)
class Trial:
    crib: str
    alphabet: str
    ranks: tuple
    pair: tuple
    normalized: tuple


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_menu():
    for path, digest in SOURCE_PINS.items():
        assert sha256(path) == digest, path
    registry = load_json(REGISTRY)["alphabets"]
    ranks = {a["id"]: {ch: i for i, ch in enumerate(a["characters"])} for a in registry}
    assert len(ranks) == 29 and all(len(r) == MODULUS for r in ranks.values())
    sources = load_json(SOURCES)["cribs"]
    assert len(sources) == 38
    groups = defaultdict(list)
    by_source = defaultdict(list)
    for crib in sources:
        literal = crib["text"]
        assert len(literal) == crib["length_codepoints"]
        assert hashlib.sha256(literal.encode()).hexdigest() == crib["UTF8_sha256"]
        eligible = crib["eligible_alphabet_ids"]
        assert eligible == [aid for aid, rank in ranks.items() if all(ch in rank for ch in literal)]
        for alphabet in eligible:
            p = tuple(ranks[alphabet][ch] for ch in literal)
            pair = next(((i, j) for i, j in itertools.combinations(range(5), 2) if p[i] != p[j]), ())
            if pair:
                i, j = pair
                inverse = pow((p[j] - p[i]) % MODULUS, -1, MODULUS)
                normalized = tuple((v - p[i]) * inverse % MODULUS for v in p)
            else:
                normalized = p
            trial = Trial(crib["id"], alphabet, p, pair, normalized)
            groups[pair, normalized].append(trial)
            by_source[crib["id"]].append(trial)
    return sources, by_source, list(groups.values())


def deltas(sequence):
    return tuple((v - u) % MODULUS for u, v in zip(sequence, sequence[1:]))


def training_values():
    last = max(STARTS) + 4
    values = []
    with TRIGRAMS.open(encoding="utf-8-sig", newline="") as handle:
        body_rows = itertools.islice(csv.DictReader(handle), 1, last + 2)
        for index, row in enumerate(body_rows, start=1):
            assert row["message"] == "east1" and int(row["index"]) == index
            values.append(int(row["value"]))
    assert len(values) == last + 1 and values[0] == ANCHOR
    return values


def seal_coefficients(groups):
    observed = training_values()
    e1_gap = deltas(observed)
    sealed = {}
    for group in groups:
        for trial in group:
            for start in STARTS:
                row = [trial.crib, trial.alphabet, start]
                if trial.pair:
                    i, j = trial.pair
                    di, dj = e1_gap[start + i - 1], e1_gap[start + j - 1]
                    a = (dj - di) * pow((trial.ranks[j] - trial.ranks[i]) % MODULUS, -1, MODULUS) % MODULUS
                    b = (di - a * trial.ranks[i]) % MODULUS
                    sealed[tuple(row)] = [i, j, di, dj, a, b]
                else:
                    sealed[tuple(row)] = []
    return observed, sealed


def write_seal(groups):
    observed, sealed = seal_coefficients(groups)
    with SEAL.open("x", encoding="utf-8") as handle:
        json.dump({"source_sha256": sha256(Path(__file__)),
                   "input_sha256": {str(path.relative_to(ROOT)): digest for path, digest in SOURCE_PINS.items()},
                   "E1_training_body_indices_0_to_13": observed,
                   "columns": ["crib", "alphabet", "start", "fit_i", "fit_j", "gap_i", "gap_j", "a", "b"],
                   "rows": [list(key) + values for key, values in sorted(sealed.items())]},
                  handle, separators=(",", ":"))
        handle.write("\n")
    print(f"Sealed {len(sealed)} literal/alphabet/start rows. SHA-256 {sha256(SEAL)}")


def eye_values():
    from_json = load_json(MESSAGES)["messages"]
    from_csv = {panel: [] for panel in LENGTHS}
    with TRIGRAMS.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            seq = from_csv[row["message"]]
            assert int(row["index"]) == len(seq)
            seq.append(int(row["value"]))
    assert tuple(from_json) == tuple(LENGTHS)
    for panel, size in LENGTHS.items():
        assert len(from_csv[panel]) == size + 1
        assert from_json[panel]["values"] == from_csv[panel]
        from_csv[panel] = from_csv[panel][1:]  # Canonical row zero is the frame glyph.
        assert from_csv[panel][0] == ANCHOR and all(deltas(from_csv[panel]))
    assert {v for seq in from_csv.values() for v in seq} == set(range(MODULUS))
    return from_csv


def gap_windows(wires):
    by_panel = [deltas(wires[panel]) for panel in PANELS]
    return {start: [gaps[start - 1:start + 18] for gaps in by_panel] for start in STARTS}


def scan(wires, groups, sealed=None, permutation=None, details=False):
    windows = gap_windows(wires)
    maximum = (0, 0, 0, 0)
    calls = []
    rows = []
    for class_id, group in enumerate(groups):
        trial = group[0]
        p = trial.normalized
        if permutation is not None:
            p = tuple(p[k] for k in permutation[len(p)])
        for start, panels in windows.items():
            if not trial.pair:
                if details:
                    rows.append([class_id, start, "underidentified"])
                continue
            i, j = trial.pair
            e1 = panels[0]
            di, dj = e1[i], e1[j]
            slope = (dj - di) % MODULUS
            if sealed is not None:
                fit = sealed[trial.crib, trial.alphabet, start]
                assert fit[:4] == [i, j, di, dj]
                a, b = fit[4:]
                if a:
                    expected = tuple((a * rank + b) % MODULUS for rank in trial.ranks)
                    assert expected == tuple((slope * q + di) % MODULUS for q in p)
            elif slope:
                expected = tuple((slope * q + di) % MODULUS for q in p)
            if not slope:
                if details:
                    rows.append([class_id, start, "zero_slope"])
                continue
            consecutive = next((k for k, (x, y) in enumerate(zip(expected, e1)) if x != y), len(p))
            full = consecutive == len(p)
            matches = [sum(x == y for x, y in zip(expected, gaps)) for gaps in panels]
            second = sorted(matches[1:])[1]
            call = full and second >= 12
            score = (int(call), int(full), consecutive, second)
            maximum = max(maximum, score)
            if call:
                calls.append([class_id, start])
            if details:
                cumulative = []
                for panel in PANELS:
                    previous = wires[panel][start - 1]
                    hits = 0
                    for k, increment in enumerate(expected):
                        previous = (previous + increment) % MODULUS
                        hits += previous == wires[panel][start + k]
                    cumulative.append(hits)
                rows.append([class_id, start, "call" if call else "tested", list(score), matches, cumulative,
                             [k for k, increment in enumerate(expected) if increment == 0]])
    return {"score": maximum, "calls": calls, "rows": rows}


def case_menu(groups):
    return {(trial.crib, trial.alphabet): i for i, group in enumerate(groups) for trial in group}


def control_packets(sources, by_source):
    rng = random.Random(4201201)
    selected = [s for s in sources if len(s["text"]) < 19]
    selected += rng.sample([s for s in sources if len(s["text"]) == 19], 24 - len(selected))
    rng.shuffle(selected)
    starts = list(STARTS) * 6
    rng.shuffle(starts)
    for case, (source, start) in enumerate(zip(selected, starts)):
        trial = rng.choice(by_source[source["id"]])
        a = rng.randrange(1, MODULUS)
        forbidden = {(-a * p) % MODULUS for p in trial.ranks}
        b = rng.choice([b for b in range(MODULUS) if b not in forbidden])
        increments = [(a * p + b) % MODULUS for p in trial.ranks]
        assert all(increments)
        holdouts = [p for p in PANELS[1:] if p != PANELS[1 + case % 3]]
        positive = {}
        decoy = {}
        for panel, size in LENGTHS.items():
            filler = [rng.randrange(1, MODULUS) for _ in range(size - 1)]
            good = filler.copy()
            bad = filler.copy()
            if panel in PANELS:
                wrong = increments[:5]
                for increment in increments[5:]:
                    value = rng.randrange(1, MODULUS - 1)
                    wrong.append(value + int(value >= increment))
                window = slice(start - 1, start - 1 + len(increments))
                good[window] = increments if panel == "east1" or panel in holdouts else wrong
                bad[window] = increments if panel == "east1" else wrong
            positive[panel] = list(itertools.accumulate([ANCHOR] + good, lambda u, v: (u + v) % MODULUS))
            decoy[panel] = list(itertools.accumulate([ANCHOR] + bad, lambda u, v: (u + v) % MODULUS))
        yield {"case": case, "crib": trial.crib, "alphabet": trial.alphabet, "start": start,
               "key": [a, b], "supporting_panels": holdouts}, trial, positive, decoy


def controls(sources, by_source, groups):
    id_lookup = case_menu(groups)
    rows = []
    for record, trial, positive, decoy in control_packets(sources, by_source):
        class_id = id_lookup[trial.crib, trial.alphabet]
        start = record["start"]
        a, b = record["key"]
        i, j = trial.pair
        d = deltas(positive["east1"])
        di, dj = d[start + i - 1], d[start + j - 1]
        recovered = (dj - di) * pow((trial.ranks[j] - trial.ranks[i]) % MODULUS, -1, MODULUS) % MODULUS
        assert (recovered, (di - recovered * trial.ranks[i]) % MODULUS) == (a, b)
        for panel in ("east1", *record["supporting_panels"]):
            summed = list(itertools.accumulate([positive[panel][start - 1]] +
                                               [a * p + b for p in trial.ranks]))
            assert [v % MODULUS for v in summed[1:]] == positive[panel][start:start + len(trial.ranks)]
        pos = scan(positive, groups)
        neg = scan(decoy, groups)
        rows.append({**record, "designated": [class_id, start] in pos["calls"],
                     "positive_calls": pos["calls"], "decoy_calls": neg["calls"],
                     "positive_score": pos["score"], "decoy_score": neg["score"]})
    return {"pairs": rows, "positives_called": sum(bool(r["positive_calls"]) for r in rows),
            "designated_calls": sum(r["designated"] for r in rows),
            "decoys_called": sum(bool(r["decoy_calls"]) for r in rows)}


def run_nulls(wires, groups):
    suffix_rng = random.Random(4201202)
    rank_rng = random.Random(4201203)
    rank_domain = [v for v in range(MODULUS) if v != ANCHOR]
    lengths = sorted({len(group[0].ranks) for group in groups})
    source_scores = []
    rank_scores = []
    for _ in range(NULL_DRAWS):
        permutation = {}
        for length in lengths:
            tail = list(range(5, length))
            suffix_rng.shuffle(tail)
            permutation[length] = list(range(5)) + tail
        source_scores.append(scan(wires, groups, permutation=permutation)["score"])

        shuffled_ranks = rank_domain.copy()
        rank_rng.shuffle(shuffled_ranks)
        chart = dict(zip(rank_domain, shuffled_ranks))
        chart[ANCHOR] = ANCHOR
        shuffled = {panel: [chart[v] for v in wires[panel]] for panel in PANELS}
        rank_scores.append(scan(shuffled, groups)["score"])
    return source_scores, rank_scores


def upper_tail(scores, threshold):
    return (1 + sum(score >= threshold for score in scores)) / (len(scores) + 1)


def run_screen(sources, by_source, groups):
    begun = perf_counter()
    saved = load_json(SEAL)
    assert saved["source_sha256"] == sha256(Path(__file__))
    sealed = {tuple(row[:3]): row[3:] for row in saved["rows"]}
    observed, recomputed = seal_coefficients(groups)
    assert observed == saved["E1_training_body_indices_0_to_13"] and recomputed == sealed
    control = controls(sources, by_source, groups)
    control_seconds = perf_counter() - begun
    wires = eye_values()
    result = scan(wires, groups, sealed=sealed, details=True)
    eye_seconds = perf_counter() - begun - control_seconds
    source_scores, rank_scores = run_nulls(wires, groups)
    source_p = upper_tail(source_scores, result["score"])
    rank_p = upper_tail(rank_scores, result["score"])
    calls = result["calls"]
    literals = {s["id"]: s["text"] for s in sources}
    result["call_literals"] = [[idx, start, sorted({literals[t.crib] for t in groups[idx]})]
                               for idx, start in calls]
    result["classes"] = [[[t.crib, t.alphabet] for t in group] for group in groups]
    result["rows_columns"] = ["class_id", "start", "status", "score", "gap_matches_by_panel",
                              "cumulative_matches_by_panel", "zero_step_source_slots"]
    result["row_status_counts"] = Counter((str(start) + ":" + status) for _, start, status, *_ in result["rows"])
    result["lead"] = bool(calls and control["positives_called"] >= 18 and control["decoys_called"] <= 2 and source_p <= .05)
    save_json(OUT / "primary.json", {"sealed_sha256": sha256(SEAL), "raw_menu_rows": len(sealed),
                                     "distinct_menu_rows": len(groups) * len(STARTS), "panel_order": PANELS,
                                     "eye_pins": {p.name: sha256(p) for p in (MESSAGES, TRIGRAMS)},
                                     "eye": result, "controls": control,
                                     "nulls": {"source_scores": source_scores, "rank_scores": rank_scores,
                                               "source_p": source_p, "rank_p": rank_p},
                                     "seconds": {"controls": control_seconds, "eye": eye_seconds,
                                                 "total": perf_counter() - begun}})
    print(json.dumps({"eye_score": result["score"], "eye_calls": len(calls), "classes": len(groups),
                      "positives": control["positives_called"], "decoys": control["decoys_called"],
                      "source_p": source_p, "rank_p": rank_p, "seconds": perf_counter() - begun}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "seal", "screen"))
    args = parser.parse_args()
    sources, by_source, groups = source_menu()
    if args.stage == "check":
        result = controls(sources, by_source, groups)
        print(json.dumps({key: value for key, value in result.items() if key != "pairs"}))
    elif args.stage == "seal":
        write_seal(groups)
    else:
        run_screen(sources, by_source, groups)


if __name__ == "__main__":
    main()
