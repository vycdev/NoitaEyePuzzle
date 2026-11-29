#!/usr/bin/env python3
"""Regrade the historical natural-deck receipt from its saved score histograms."""

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from time import monotonic, process_time


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/natdeck_1802_20261126"
OUT = ROOT / "results/naturaldeck_2085_20261129"
WINDOWS = (8, 16, 32)
GROUPS = tuple(product(("en", "fi"), ("L1249", "W4")))
ALPHA = Fraction(1, 100)


def tail(row, hist, expected_draws):
    assert all(int(score) >= 0 and count > 0 for score, count in hist.items())
    draws = sum(hist.values())
    at_least = sum(count for score, count in hist.items() if int(score) >= row["covered"])
    p = Fraction(1 + at_least, 1 + draws)
    assert draws == row["nulls"] == expected_draws
    assert at_least == row["null_at_least"] and float(p) == row["p"]
    return p


def menu_counts(preflight):
    digits = [(glyph // 25, glyph // 5 % 5, glyph % 5) for glyph in range(83)]
    orders = tuple(permutations(range(3)))
    directions = tuple(permutations(range(5)))
    result = {}
    for family, mappings in (("F", (tuple(range(5)),)), ("F2", directions)):
        decks = {
            tuple(sorted(range(83), key=lambda g: tuple(mapping[digits[g][i]] for i in order)))
            for mapping, order in product(mappings, orders)
        }
        # Reversing the deck and negating the advance reflects all residues.
        effective = len({min(deck, deck[::-1]) for deck in decks})
        nominal = len(mappings) * len(orders) * 82
        assert effective == preflight["evaluated_rank_maps"][family]
        assert nominal == preflight["family_pairs"][family]
        result[family] = dict(nominal_settings=nominal, distinct_decks=len(decks),
                              evaluated_settings=effective * 82)
    return result


def replay():
    archive = {}
    pins = {}
    for name in ("STAGE0", "STAGE1", "PILOT", "STAGE2", "STAGE3", "STAGE4", "CLOSE"):
        path = ARCHIVE / f"{name}.json"
        raw = path.read_bytes()
        archive[name] = json.loads(raw)
        pins[str(path.relative_to(ROOT))] = sha256(raw).hexdigest()

    freeze, pilot, nulls, eyes = (archive[k] for k in ("STAGE1", "PILOT", "STAGE2", "STAGE3"))
    assert freeze["status"] == "FROZEN" and freeze["utc"] < pilot["utc"] < eyes["utc"]
    assert not nulls["eye_statistic_scored"] and eyes["eye_statistic_scored"]
    assert pilot["stage1_commit"] == nulls["stage1_commit"]
    kinds = ("natural", "random")
    case_counts = Counter()
    hits = Counter()
    tails = 0
    for case in pilot["cases"]:
        group = (case["language"], case["law"], case["reset"])
        case_counts[(*group, case["index"])] += 1
        for t in WINDOWS:
            row = case["tests"][str(t)]
            hits[(t, *group)] += tail(row, case["null_histograms"][str(t)], 1000) < ALPHA
            tails += 1
    assert case_counts == Counter((*group, kind, i) for group in GROUPS
                                  for kind in kinds for i in range(10))

    windows = {}
    for t in WINDOWS:
        cells = []
        for language, law in GROUPS:
            natural, random = (hits[t, language, law, kind] for kind in kinds)
            cells.append(dict(language=language, law=law, natural=natural, random=random,
                              passed=natural >= 8 and random <= 1))
        windows[str(t)] = dict(cells=cells, passed=all(c["passed"] for c in cells))
    assert windows == pilot["windows"]
    assert not windows["8"]["passed"] and not windows["16"]["passed"] and windows["32"]["passed"]
    assert pilot["selected"] == nulls["selected"] == eyes["cutoff"] == 32

    eye_summary = {}
    for name, hist in (("F", nulls["F"]["32"]), ("F2", nulls["F2"])):
        row = eyes["results"][name]
        p = tail(row, hist, 10_000)
        residues = row["residues"]
        assert len(residues) == freeze["read_sites"] == 27
        assert len({r["value"] for r in residues}) == 27
        assert sum(r["count"] for r in residues) == row["covered"]
        assert row["observations"] == archive["STAGE0"]["collapsed_counts"]["32"]
        assert row["covered"] / row["observations"] == row["fraction"]
        assert not row["signal"] and p >= ALPHA
        eye_summary[name] = {k: row[k] for k in ("covered", "observations", "p", "null_at_least",
                                                 "nulls", "digit_order", "direction_order", "step")}
    assert eyes["status"] == "NEGATIVE" and not archive["STAGE4"]["readable_text"]

    return dict(status="CLOSED_PRIOR_SCREEN_REPLAYED", archived_step=1802,
                archive_sha256=pins, historical_menu=menu_counts(archive["STAGE0"]),
                historical_pilot_cases=len(pilot["cases"]), historical_pilot_tails_replayed=tails,
                historical_pilot_windows=windows, historical_selected_t=32,
                historical_eye_tails_replayed=len(eye_summary), historical_eye=eye_summary,
                historical_cpu_seconds=archive["CLOSE"]["stage_and_audit_cpu_seconds"],
                fresh_eye_glyphs_read=False, read_or_language_score_run=False,
                new_menu_frozen=False, new_sheet_manifests=0, step2085_stages_run=[0],
                step2085_stages_skipped={"1": "Stage 0 ledger stop", "3": "No fresh pilot PASS"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", action="store_true", help="write the original stage 0 receipt")
    args = parser.parse_args()
    cpu_start = process_time()
    if args.checkpoint:
        start = json.loads((OUT / "START.json").read_text())
        anchor = start["clock_anchor_monotonic_seconds"] - start["pre_anchor_seconds"]
        before = monotonic() - anchor
        assert 0 <= before < start["stage0_cap_seconds"]
    result = replay()
    if args.checkpoint:
        after = monotonic() - anchor
        assert before <= after < start["stage0_cap_seconds"]
        result.update(utc=datetime.now(timezone.utc).isoformat(),
                      awake_seconds_before_replay=round(before, 3), awake_seconds=round(after, 3),
                      replay_cpu_seconds=round(process_time() - cpu_start, 6))
        with (OUT / "STAGE0.json").open("x") as output:
            output.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
