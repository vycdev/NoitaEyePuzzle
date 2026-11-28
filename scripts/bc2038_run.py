"""Freeze and run the legal-spacings Separator reader-bank scan."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from itertools import pairwise
import json
from math import ceil, floor
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/bankscan_2038_20261128"
WORK = OUT / "generated"
sys.dont_write_bytecode = True
WORK.mkdir(parents=True, exist_ok=True)
for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
    os.environ[name] = str(WORK)
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
             "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

from bc2038_model import LEGAL, MASK, STATS, VERSION, Practice, progression, seed, statistic, verify_geometry
from bg2036_profile import glyph_shuffle, representatives
from bs2037_model import LANGUAGES, MOVE_SIZES, N, track
from bs2037_score import GAPS, count_gaps, independent, survival
from bs2037_verify import score as independent_score
from cz1759_model import prefix_lengths
from tz2034_model import LAYOUT, PROTOCOL, TIES, book_specs

ANCESTOR = ROOT / "results/bankstep_2037_20261128"
EYE_META = ROOT / "results/windowlegal_2011_20261128/EYE_ACCESS.json"
TIE_EYE_META = ROOT / "results/schedprice_2027_20261128/EYE_ACCESS.json"
EYE_REFERENCE = ROOT / "results/idprior_1319_20261111/POWER.json"
EYE_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
FREEZE = OUT / "FREEZE.json"
LEDGER = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
PILOT = dict(calibration=40, fresh_null=8, m16=4, m6=2, m32=2, glyph_shuffle=4)
BLOCKED = [s for s in range(1, 42) if s not in LEGAL]


def read(path):
    return json.loads(path.read_bytes())


def write(path, data, compact=False):
    assert not path.exists(), path
    temp = WORK / f".{path.name}.writing"
    options = dict(separators=(",", ":")) if compact else dict(indent=2)
    temp.write_text(json.dumps(data, allow_nan=False, **options) + "\n")
    temp.replace(path)


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def check():
    start = read(OUT / "START.json")
    awake = clock_gettime(CLOCK_UPTIME_RAW) - start["uptime_at_start"]
    if awake >= start["hard_awake_seconds"]:
        raise TimeoutError(f"Step 2038 at {awake:.1f} awake seconds")
    return awake


def free_disk():
    free = disk_usage(ROOT).free
    if free < 6 * (1 << 30):
        raise RuntimeError("Step 2038 requires at least 6 GiB free before launches")
    return free


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + children.ru_utime + children.ru_stime, 6)


def checkpoint(name, **data):
    fields = dict(utc=utc(), awake_seconds=round(check(), 3))
    write(OUT / f"{name}.json", fields | data)
    print(name, data["status"], fields["awake_seconds"], flush=True)


def freeze():
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="STARTED", free_bytes=free_disk())
    check()
    count = verify_geometry(read(ANCESTOR / "FREEZE.json"))
    commitment = read(EYE_META)["source"]
    assert commitment["path"] == read(TIE_EYE_META)["path"] == "data/derived/trigrams.csv"
    books = [spec["raw"] for spec in book_specs().values()]
    assert all(pin(ROOT / book["path"]) == book for book in books)
    code = ("bc2038_run", "bc2038_model", "bs2037_score", "bs2037_model", "bs2037_verify",
            "bg2036_profile", "tz2034_model", "wl2011_cases", "nj1775_model", "el1774_model",
            "fm1577_common", "cd1917_intake", "ra1941_model", "cz1759_model")
    write(FREEZE, dict(
        step=2038, version=VERSION, frozen_utc=utc(), awake_budget_seconds=7200, numerical_workers=1,
        ledger=dict(paths=LEDGER, prior_legal_only_space_only_scan=False,
                    closest=["notes/READERSTEP_20261111.md", "notes/SHORTGAP_20261116.md",
                             "notes/BANKGAP_20261128.md", "notes/BANKSTEP_20261128.md"]),
        legal_normalized_spacings=LEGAL, geometrically_inadmissible=BLOCKED,
        checked_translated_banks=count, normalization="Take the least absolute residue of s/a mod 83 "
                                                     "for physical spacing s and nonzero advance a.",
        model="83 cards, 27 distinct nonadjacent reader sites, shuffled letter assignment, uniform reset. "
              "Read, then advance one, then derange exactly m cards only after a space. Condition space "
              "moves on universal no-double legality and (m>0) full sheet glyph coverage. "
              "Step 2034 source projection on third prose quarter of each step 2000 held-out pilot book, "
              "keeping all body lengths, the opening tree and 18 copy windows.",
        seeds=dict(source=f"Step 2011 draw_source receives {VERSION}/<label>.",
                   other=f"First 16 SHA-256 bytes of {VERSION}/<label>/<bank|reset|space|shuffle>, big endian.",
                   label="<arm>/m<move_size>/s<spacing or random>/<en|fi>/<1-based index>",
                   arms=["correctness", *PILOT, "replication"]),
        correctness=dict(old_counts_only="2037 PILOT_SCORES first m16 row, for exact survival z replay",
                         pure_rotation=[["en", 2], ["fi", 3]], all_sheets_verify_no_doubles=True,
                         distinct_source_seeds=True),
        statistics=dict(primary="Survival-weighted finite-population depletion z, gaps 2..40 inclusive, "
                                "weights (1 - 0.17*16/83)^g for every arm. Preserve the old floating-point "
                                "array shape with zero rows for inadmissible spacings.",
                        secondary="1323 unit-weight finite-population depletion z, gaps 2..82 inclusive",
                        counter="2037 count_gaps. Count each within-body pair once through its later "
                                "shared opening node; no copy-window deduplication.",
                        mask="For legal s, g is forbidden when g mod 83 is outside ±s*{0..26}.",
                        maxT="Maximum over the 15 legal normalized spacings only",
                        threshold="Each statistic uses the linearly interpolated empirical 95th percentile "
                                  "of 400 calibration null maxima. Exceedance is strict.",
                        detection="Strict threshold exceedance with unique argmax at the planted spacing."),
        pilot=dict(per_language_per_cell=PILOT, null_sizes=MOVE_SIZES, plant_spacings=LEGAL,
                   descriptive_moves=[6, 32],
                   glyph_shuffle="At m=16, 8 random-bank and 8 spacing-3 sheets, balanced by language. "
                                 "2037 suffix permutation after each body's last fork; preserves "
                                 "fork tree, glyph multisets and zero doubles, disrupts copy windows."),
        gates=dict(P="At m=16 each language at least 45/60 correct and at least 11 of 15 spacings at least 6/8.",
                   F="At most 8/80 fresh random-bank maxima and at most 2/16 glyph-shuffle maxima above threshold.",
                   selection="Each statistic must pass P and F independently. Use survival if it passes. "
                             "Otherwise use unit only if it passes. Otherwise stop with no Eye read."),
        stage2=dict(extra_per_spacing_per_language=4,
                    access="One read and one selected-statistic Eye return profile after the pilot passes. "
                           "Match all 13 overlapping 1319 gaps and its nine prefix cuts. No fitting.",
                    prior_eye_information="All-nine body lengths, opening tree, zero doubles, 18 copy "
                                          "windows and 1319's spacing-3 gap subset.",
                    unexamined_prediction="Placement of the legal-only maxT and z_s against new nulls "
                                          "and all fifteen m=16 plant arms.",
                    p="(1 + number of the 400 calibration null maxima >= Eye maxT) / 401",
                    flag="p <= 0.01 flags argmax as EXPLORATORY for one powered follow-up. "
                         "0.01 < p <= 0.05 is weak, without a hand-off.",
                    exclusion="At least 14/16 m=16 plants detected and Eye z_s below every corresponding "
                              "plant z_s. Widths 6 and 32 only describe transfer.",
                    eye_commitment=commitment, receipt_1319=str(EYE_REFERENCE.relative_to(ROOT))),
        inputs=[pin(path) for path in (LAYOUT, TIES, PROTOCOL, EYE_META, TIE_EYE_META, EYE_REFERENCE,
                                       ANCESTOR / "FREEZE.json", ANCESTOR / "PILOT_SCORES.json")] + books,
        code=[pin(ROOT / f"scripts/{name}.py") for name in code],
    ))
    checkpoint("FREEZE_READY", status="COMMIT_BEFORE_ANY_DRAW", cpu_seconds=cpu())


def require_freeze():
    check()
    free_disk()
    path = FREEZE.relative_to(ROOT)
    committed = subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT, timeout=30)
    assert committed == FREEZE.read_bytes()
    frozen = read(FREEZE)
    for spec in frozen["inputs"] + frozen["code"]:
        assert pin(ROOT / spec["path"]) == spec, spec["path"]
    assert tuple(frozen["legal_normalized_spacings"]) == LEGAL
    assert frozen["pilot"]["per_language_per_cell"] == PILOT
    return frozen


def label(arm, m, spacing, language, index):
    return f"{arm}/m{m}/s{spacing if spacing is not None else 'random'}/{language}/{index}"


def correctness():
    require_freeze()
    check()
    archive = read(ANCESTOR / "PILOT_SCORES.json")
    row = archive["panels"]["m16"][0]
    assert row["label"] == "plant/m16/s2/en/1"
    counts, opportunities = map(np.asarray, (row["counts"], archive["opportunities"]))
    expected = [row["scores"]["survival"]["z"][s - 1] for s in LEGAL]
    assert [survival(counts, opportunities)["z"][s - 1] for s in LEGAL] == expected
    assert statistic(counts, opportunities, "survival")["z"] == expected

    result = []
    practice = Practice(check)
    lengths = practice.layout["lengths"]
    forks = list(map(tuple, practice.layout["opening_pairs"]))
    leaders = representatives(lengths, forks)
    assert len(forks) == 36 and len(practice.layout["opening_tree"]) == 5 and sum(lengths) == 1027
    for language, spacing in (("en", 2), ("fi", 3)):
        sheet = practice.sheet(label("correctness", 0, spacing, language, 1), language, 0, spacing)
        rows = sheet["ciphertext"]
        counts, opportunities = count_gaps(rows, forks)
        assert np.array_equal((counts, opportunities), independent(rows))
        audit = track(sheet, leaders, spacing)
        forbidden = int(MASK[LEGAL.index(spacing)] @ counts)
        assert not forbidden and not audit["forbidden_with_displacement"]
        assert audit["returns"] == int(counts.sum()) and audit["returns"] > 0
        result.append(dict(language=language, spacing=spacing, forbidden_returns=forbidden, **audit))
    checkpoint("STAGE0", status="PASS", archived_label=row["label"], exact_survival_cells=len(LEGAL),
               pure_rotations=result, eye_glyph_reads=0, cpu_seconds=cpu())


def draw(practice, arm, m, spacing, size):
    forks = list(map(tuple, practice.layout["opening_pairs"]))
    for language in LANGUAGES:
        for i in range(1, size + 1):
            tag = label(arm, m, spacing, language, i)
            sheet = practice.sheet(tag, language, m, spacing)
            rows = sheet["ciphertext"]
            retries = None
            if arm == "glyph_shuffle":
                shuffled, retries = glyph_shuffle(rows, forks, Random(seed(f"{tag}/shuffle")), check)
                assert prefix_lengths(shuffled) == forks
                assert list(map(Counter, shuffled)) == list(map(Counter, rows))
                rows = shuffled
            assert all(a != b for row in rows for a, b in pairwise(row))
            counts, opportunities = count_gaps(rows, forks)
            if i == 1:
                assert np.array_equal((counts, opportunities), independent(rows))
            yield dict(label=tag, move_size=m, spacing=spacing, language=language,
                       source_seed=sheet["source"]["source_seed"], counts=counts.tolist(),
                       scores={stat: statistic(counts, opportunities, stat) for stat in STATS},
                       key_rejections=sheet["key_rejections"],
                       shuffle_rejections=retries)


def panel_grade(rows, stat, threshold):
    flagged = [r for r in rows if r["scores"][stat]["maxT"] > threshold]
    correct = [r for r in flagged if r["scores"][stat]["unique_top"]
               and r["scores"][stat]["argmax"] == r["spacing"]]
    return dict(drawn=len(rows), above_threshold=len(flagged), correct=len(correct))


def grouped(rows, key):
    return {value: [r for r in rows if r[key] == value] for value in dict.fromkeys(r[key] for r in rows)}


def grade(panels, stat):
    threshold = float(np.quantile([r["scores"][stat]["maxT"] for r in panels["calibration"]], .95))
    by_language = {lang: panel_grade(group, stat, threshold)
                   for lang, group in grouped(panels["m16"], "language").items()}
    by_m = {arm: {s: panel_grade(group, stat, threshold)
                  for s, group in grouped(panels[arm], "spacing").items()} for arm in ("m6", "m16", "m32")}
    arms_hit = sum(cell["correct"] >= 6 for cell in by_m["m16"].values())
    false_null = panel_grade(panels["fresh_null"], stat, threshold)["above_threshold"]
    false_shuffle = {str(s): panel_grade(group, stat, threshold)["above_threshold"]
                     for s, group in grouped(panels["glyph_shuffle"], "spacing").items()}
    return dict(threshold=threshold, m16_by_language=by_language, by_arm=by_m,
                spacings_at_least_6_of_8=arms_hit, random_bank_false_alarms=false_null,
                glyph_shuffle_false_alarms=false_shuffle,
                P=arms_hit >= 11 and all(v["correct"] >= 45 for v in by_language.values()),
                F=false_null <= 8 and sum(false_shuffle.values()) <= 2)


def audit_labels(panels):
    rows = [r for panel in panels.values() for r in panel]
    assert len(rows) == len({r["label"] for r in rows}) == len({r["source_seed"] for r in rows})
    for name, rows in panels.items():
        actual = Counter((r["language"], r["move_size"], r["spacing"]) for r in rows)
        if name in ("calibration", "fresh_null"):
            cells = [(m, None) for m in MOVE_SIZES]
        elif name == "glyph_shuffle":
            cells = [(16, s) for s in (None, 3)]
        else:
            m = int(name[1:]) if name != "replication" else 16
            cells = [(m, s) for s in LEGAL]
        size = PILOT[name] if name != "replication" else 4
        assert actual == {(lang, m, s): size for lang in LANGUAGES for m, s in cells}


def audit_scores(panels, opportunities, grades):
    max_error = 0.0
    rows = [r for panel in panels.values() for r in panel]
    banks = [progression(s, 0) for s in LEGAL]
    differences = [{(a - b) % N for a in bank for b in bank} for bank in banks]
    for name in STATS:
        width = 39 if name == "survival" else 81
        masks = [[int(g % N not in diffs) for g in range(2, width + 2)] for diffs in differences]
        weights = [(1 - .17 * 16 / N) ** g for g in range(2, width + 2)] if width == 39 else None
        reproduced = {}
        for row in rows:
            check()
            assert all(0 <= c <= n for c, n in zip(row["counts"], opportunities, strict=True))
            z = [independent_score(row["counts"][:width], opportunities[:width], mask, weights)
                 for mask in masks]
            saved = row["scores"][name]
            error = max(abs(a - b) for a, b in zip(z, saved["z"], strict=True))
            assert error < 1e-12
            max_error = max(max_error, error)
            best = max(z)
            top = [s for s, value in zip(LEGAL, z, strict=True) if abs(value - best) < 1e-12]
            assert saved["argmax"] in top and saved["unique_top"] == (len(top) == 1)
            reproduced[row["label"]] = best, top
        ranks = sorted(reproduced[r["label"]][0] for r in panels["calibration"])
        pos = .95 * (len(ranks) - 1)
        threshold = ranks[floor(pos)] + (pos - floor(pos)) * (ranks[ceil(pos)] - ranks[floor(pos)])
        assert abs(threshold - grades[name]["threshold"]) < 1e-12
        for row in rows:
            best, _ = reproduced[row["label"]]
            if abs(best - threshold) > 1e-12:
                assert (best > threshold) == (row["scores"][name]["maxT"] > grades[name]["threshold"])
            else:
                # Near a floating-point tie, the frozen kernel decides strict exceedance.
                assert abs(row["scores"][name]["maxT"] - grades[name]["threshold"]) < 2e-12
    return dict(scores=len(rows) * len(STATS) * len(LEGAL), max_abs_z_error=max_error)


def pilot():
    require_freeze()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="STARTED", free_bytes=free_disk())
    practice = Practice(check)
    panels = {arm: [r for m in MOVE_SIZES for r in draw(practice, arm, m, None, PILOT[arm])]
              for arm in ("calibration", "fresh_null")}
    for m in (16, 6, 32):
        arm = f"m{m}"
        panels[arm] = [r for s in LEGAL for r in draw(practice, arm, m, s, PILOT[arm])]
    panels["glyph_shuffle"] = [r for s in (None, 3)
                               for r in draw(practice, "glyph_shuffle", 16, s, PILOT["glyph_shuffle"])]
    audit_labels(panels)
    assert sum(map(len, panels.values())) == 736

    forks = list(map(tuple, practice.layout["opening_pairs"]))
    _, opportunities = count_gaps([list(range(n)) for n in practice.layout["lengths"]], forks)
    write(OUT / "PILOT_SCORES.json", dict(spacings=LEGAL, gaps=GAPS.tolist(),
                                         opportunities=opportunities.tolist(), panels=panels), compact=True)
    grades = {stat: grade(panels, stat) for stat in STATS}
    audit = audit_scores(panels, opportunities.tolist(), grades)
    selected = next((stat for stat in STATS if grades[stat]["P"] and grades[stat]["F"]), None)
    checkpoint("STAGE1", status="PASS" if selected else "STOP_UNPOWERED",
               grades=grades, selected=selected, n={name: len(rows) for name, rows in panels.items()},
               verification=audit, eye_glyph_reads=0, cpu_seconds=cpu())


def read_eyes(commitment, lengths, forks):
    assert commitment["path"] == "data/derived/trigrams.csv"
    raw = (ROOT / commitment["path"]).read_bytes()
    assert len(raw) == commitment["bytes"] and sha256(raw).hexdigest() == commitment["sha256"]
    indexed = {name: {} for name in EYE_NAMES}
    for cell in csv.DictReader(StringIO(raw.decode())):
        index, glyph = int(cell["index"]), int(cell["value"])
        body = indexed[cell["message"]]
        assert index not in body and glyph == int(cell["digits_base5"], 5) and 0 <= glyph < N
        body[index] = glyph
    rows = []
    for body, length in zip(indexed.values(), lengths, strict=True):
        assert sorted(body) == list(range(length + 1))
        rows.append([body[i] for i in range(1, length + 1)])
    assert prefix_lengths(rows) == forks
    assert all(a != b for row in rows for a, b in pairwise(row))
    return rows


def stage2():
    frozen = require_freeze()
    pilot_result = read(OUT / "STAGE1.json")
    stat = pilot_result["selected"]
    if stat is None:
        checkpoint("STAGE2", status="GATED_OFF", reason="Neither statistic passed both P and F.",
                   eye_glyph_reads=0, maxT=None, argmax=None, p_value=None, excluded=[],
                   flagged=[], eye_untested=LEGAL, geometrically_inadmissible=BLOCKED, cpu_seconds=cpu())
        return

    checkpoint("STAGE2_START", status="STARTED", statistic=stat, free_bytes=free_disk())
    practice = Practice(check)
    receipt = read(OUT / "PILOT_SCORES.json")
    panels = receipt["panels"]
    fresh = [r for s in LEGAL for r in draw(practice, "replication", 16, s,
                                           frozen["stage2"]["extra_per_spacing_per_language"])]
    audit_labels(panels | {"replication": fresh})
    assert len(fresh) == 120
    write(OUT / "REPLICATION_SCORES.json", fresh, compact=True)

    lengths = practice.layout["lengths"]
    forks = list(map(tuple, practice.layout["opening_pairs"]))
    check()
    checkpoint("EYE_ACCESS", status="ONE_FROZEN_PROFILE_AUTHORIZED", statistic=stat,
               path=frozen["stage2"]["eye_commitment"]["path"])
    rows = read_eyes(frozen["stage2"]["eye_commitment"], lengths, forks)
    counts, opportunities = count_gaps(rows, forks)
    assert np.array_equal((counts, opportunities), independent(rows))
    assert opportunities.tolist() == receipt["opportunities"]
    old = read(EYE_REFERENCE)["eye"]
    cuts = [0] * len(rows)
    for _, j, depth in forks:
        cuts[j] = max(cuts[j], depth)
    old_gaps = {d: int(counts[int(d) - 2]) for d in old["by_gap"]}
    assert len(old_gaps) == 13 and cuts == old["cuts"] and old_gaps == old["by_gap"]
    assert sum(old_gaps.values()) == old["forbidden_returns"] == 138
    eye = statistic(counts, opportunities, stat)
    null = [r["scores"][stat]["maxT"] for r in panels["calibration"]]
    tail = sum(z >= eye["maxT"] for z in null)
    p = (1 + tail) / (1 + len(null))
    threshold = pilot_result["grades"][stat]["threshold"]
    placed = {}
    for ix, (s, group) in enumerate(grouped(panels["m16"] + fresh, "spacing").items()):
        assert s == LEGAL[ix] and len(group) == 16
        z = eye["z"][ix]
        planted = [r["scores"][stat]["z"][ix] for r in group]
        detection = panel_grade(group, stat, threshold)
        placed[s] = dict(**detection, eye_z=z, plant_z_range=[min(planted), max(planted)],
                         excluded=detection["correct"] >= 14 and z < min(planted))
    excluded = [s for s, cell in placed.items() if cell["excluded"]]
    flagged = [eye["argmax"]] if p <= .01 else []
    if flagged:
        spacing = flagged[0]
        families = {tuple(sorted(progression(spacing, offset))) for offset in range(N)}
        assert len(families) == N
        write(OUT / "BANK_CONSTRAINTS.json", dict(
            status="EXPLORATORY", normalized_spacing=spacing, unique_top=eye["unique_top"],
            allowed_site_set_family=dict(coordinates="normalized by inverse of nonzero constant advance a",
                                         formula="{b + j*s mod 83 : j=0..26}, any b mod 83",
                                         physical_formula="{b + a*j*s mod 83 : j=0..26}, any b mod 83",
                                         normalized_translations=N, letter_assignment="unrestricted"),
            evidence=dict(statistic=stat, maxT=eye["maxT"], p=p, calibration_tail=tail,
                          result="STAGE2.json", correct_m16=placed[spacing]["correct"]),
            authorization="One powered follow-up, with no Eye key fitting or unconditional solver cut."))
    checkpoint("STAGE2", status="PROFILED", statistic=stat, eye_glyph_reads=1,
               **eye, counts=counts.tolist(), checked_1319=old_gaps, prefix_cuts=cuts,
               p_value=p, null_at_or_above=tail, weak=.01 < p <= .05,
               m16_by_spacing=placed, excluded=excluded, flagged=flagged,
               insufficient_for_exclusion=[s for s, cell in placed.items() if cell["correct"] < 14],
               eye_untested=[], geometrically_inadmissible=BLOCKED, cpu_seconds=cpu())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "0", "1", "2"))
    args = parser.parse_args()
    {"freeze": freeze, "0": correctness, "1": pilot, "2": stage2}[args.stage]()
