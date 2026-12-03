"""Run the frozen W181 protocol with the standard library and W074's null law."""

import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from audit import (certify_mobility, check_null, independent_score,
                   independently_protected, legal_weights, physical_certificate, read_physical,
                   tiny_patterns)
from controls import controls, normalized_runes
from scan import CUT, HOLD, NAMES, TRAIN, WIDTH, score, summarize

ROOT = Path(__file__).resolve().parents[3]
W074 = ROOT / "scripts/work/W074"
sys.path.append(str(W074))
from flanks import draw, free_runs, geometry
from replay import read_atlas_columns
from screen import read_atlas, read_ciphertext

SCRIPT_DIR = Path(__file__).resolve().parent
ATLAS_PATH = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
KALEVALA = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
NOTE = ROOT / "notes/work/WORK_W181.md"
OUTPUT = ROOT / "results/work/W181/main.json"
NULL_SEED = 181074
CONTROL_SEED = 1812137
NULLS = 399
CONTROLS = 24


def menu_size(bodies, atlas):
    return {
        "one_pattern_one_split": 1,
        "training_windows": sum(len(bodies[name]) - CUT - WIDTH + 1 for name in TRAIN),
        "heldout_literal_windows": sum(len(bodies[name]) - CUT - WIDTH + 1 for name in HOLD),
        "cross_cut_rows": sum(a in TRAIN and b in HOLD for _, a, _, b, _, _ in atlas),
        "cross_cut_alignments": sum(size - WIDTH + 1 for _, a, _, b, _, size in atlas
                                    if a in TRAIN and b in HOLD),
        "heldout_atlas_rows": sum(a in HOLD and b in HOLD for _, a, _, b, _, _ in atlas),
        "heldout_directed_alignments": 2 * sum(size - WIDTH + 1 for _, a, _, b, _, size in atlas
                                               if a in HOLD and b in HOLD),
    }


def digest(paths):
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def main():
    start = time.perf_counter()
    atlas = read_atlas()
    entries = read_atlas_columns()
    assert atlas == [(pid, a, lo, b, start, hi - lo)
                     for pid, (a, lo, hi), (b, start, end) in entries]
    tiny = tiny_patterns()
    weights = legal_weights()
    rng = random.Random(CONTROL_SEED)
    decoy_rng = random.Random(rng.getrandbits(64))
    control_packets = controls(normalized_runes(KALEVALA), atlas, rng, decoy_rng, CONTROLS)
    plants = sum(packet["plant"]["statistic"] >= 2 for packet in control_packets)
    decoys = sum(packet["decoy"]["statistic"] >= 2 for packet in control_packets)
    control_end = time.perf_counter()

    full, immutable = read_ciphertext()
    triples, coords = read_physical(JSON_PATH, CSV_PATH, full)
    bodies = {name: list(immutable[name]) for name in NAMES}
    protected, _ = geometry(bodies, entries)
    runs, rotations_mobility = free_runs(bodies, protected)
    expected, free, guards, boundaries = independently_protected(bodies, atlas)
    assert protected == expected
    assert free == [(run["name"], run["lo"], run["hi"]) for run in runs]

    observed = score(bodies, atlas)
    assert observed == independent_score(bodies, atlas)
    evidence = physical_certificate(bodies, atlas, observed, triples, coords)
    setup_end = time.perf_counter()

    packets = []
    seen = defaultdict(set)
    counts, decisions, pass_sets = Counter(), Counter(), Counter()
    attempts_max = attempts_total = 0
    null_rng = random.Random(NULL_SEED)
    for number in range(1, NULLS + 1):
        try:
            packet, attempts = draw(bodies, protected, runs, "permutation", null_rng)
        except RuntimeError as error:
            report = {"verdict": "UNCLEAR", "null_status": "UNKNOWN", "completed": number - 1,
                      "error": str(error), "eye": summarize(observed, details=True),
                      "plants_pass": plants, "decoys_pass": decoys}
            OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
            raise
        check_null(bodies, packet, protected, free)
        for name, lo, hi in free:
            seen[name, lo, hi].add(tuple(packet[name][lo:hi]))
        current = score(packet, atlas)
        assert current == independent_score(packet, atlas)
        summary = summarize(current)
        packets.append(summary)
        counts[current.statistic] += 1
        decisions[bool(current.passing)] += 1
        pass_sets[current.passing] += 1
        attempts_max = max(attempts_max, max(attempts))
        attempts_total += sum(attempts)

    exceed = sum(count for value, count in counts.items() if value >= observed.statistic)
    tail = (exceed + 1) / (NULLS + 1)
    if plants < 18 or decoys > 2:
        verdict = "UNCLEAR"
    elif not observed.passing:
        verdict = "NOTHING"
    elif tail <= 0.05:
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"
    mobility = certify_mobility(bodies, free, seen)
    for item in mobility:
        name, (lo, hi) = item["body"], item["span"]
        assert rotations_mobility[name].intersection(range(lo, hi)) <= set(item["certified_movable"])
    end = time.perf_counter()
    report = {
        "menu": menu_size(bodies, atlas),
        "checks": {"tiny": tiny, "permutation_weights": weights, "physical_cells_including_frames": sum(map(len, full.values()))},
        "controls": {
            "seed": CONTROL_SEED, "plants_pass": plants, "decoys_pass": decoys, "packets": control_packets,
        },
        "eye": summarize(observed, details=True),
        "physical_evidence": evidence,
        "conditional_null": {
            "seed": NULL_SEED, "draws": NULLS, "accepted_run_draws": len(runs) * NULLS,
            "run_draw_attempts": attempts_total, "max_run_attempts": attempts_max,
            "protected": {name: sorted(protected[name]) for name in NAMES},
            "guards_with_core_conflict_offset": guards, "physical_boundaries": boundaries,
            "mobility": mobility, "statistic_histogram": dict(counts),
            "passing_sets": [{"middles": key, "count": freq} for key, freq in sorted(pass_sets.items())],
            "decision_histogram": decisions, "exceedances_inclusive": exceed, "add_one_tail": tail,
            "transfer_unpowered": len(pass_sets) == 1 and len(decisions) == 1,
            "packets": packets,
        },
        "verdict": verdict,
        "wall_seconds": {"controls": control_end - start, "eye_setup": setup_end - control_end,
                         "nulls_and_mobility": end - setup_end, "total": end - start},
        "sha256": digest((ATLAS_PATH, CSV_PATH, JSON_PATH, KALEVALA, NOTE,
                          *sorted(SCRIPT_DIR.glob("*.py")), W074 / "screen.py",
                          W074 / "flanks.py", W074 / "replay.py")),
    }
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verdict": verdict, "plants": plants, "decoys": decoys,
                      "eye": report["eye"]["hits"], "eye_max_flanks": report["eye"]["max_flanks"],
                      "eyes_statistic": observed.statistic, "conditional_tail": tail,
                      "transfer_unpowered": report["conditional_null"]["transfer_unpowered"],
                      "seconds": report["wall_seconds"]}))


if __name__ == "__main__":
    main()
