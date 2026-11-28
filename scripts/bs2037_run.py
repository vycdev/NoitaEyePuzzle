"""Freeze and run the step 2037 separated-reader spacing pilot."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/bankstep_2037_20261128"
WORK = OUT / "generated"
sys.dont_write_bytecode = True
for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
    os.environ[name] = str(WORK)
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
             "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

import bs2037_replay as old
from bg2036_model import displacement_audit
from bg2036_profile import brute, glyph_shuffle, profile, representatives
from bs2037_model import (LANGUAGES, MOVE_SIZES, PILOT_SPACINGS, Practice, scale_coordinates,
                          seed, spacing_geometry, track)
from bs2037_score import (FORBIDDEN, GAPS, WEIGHTS, check_weighted_variance, count_gaps,
                          independent, survival, unit)
from cz1759_model import prefix_lengths
from tz2034_model import LAYOUT, PROTOCOL, TIES, book_specs


FREEZE = OUT / "FREEZE.json"
KNOWN = ("intake/intake-SEP16-en1.json", "pilot/pilot-SEP16-fi1.json")
KNOWN_BASE = "results/tiesize_2034_20261128/generated/sheets"
BG_RECEIPT = "results/bankgap_2036_20261128/STAGE0.json"
IP_RECEIPT = "results/idprior_1319_20261111/POWER.json"
STATS = ("unit", "survival")
LEDGER = ("notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md")
RELATED = ("notes/READERSTEP_20261111.md", "notes/SHORTGAP_20261116.md",
           "notes/GAPLAYOUT_20261126.md", "notes/SEPCOMPAT_20261128.md", "notes/BANKGAP_20261128.md")


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, data, compact=False):
    assert not path.exists(), path
    tmp = WORK / f".{path.name}.writing"
    options = dict(separators=(",", ":")) if compact else dict(indent=2)
    tmp.write_text(json.dumps(data, allow_nan=False, **options) + "\n")
    tmp.replace(path)


def pin(path):
    raw = (ROOT / path).read_bytes()
    return dict(path=str((ROOT / path).relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def check():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - START["uptime_at_start"]
    if elapsed >= START["hard_awake_seconds"]:
        raise TimeoutError("Step 2037 reached the 9,000-second awake limit")
    return elapsed


def free_disk():
    free = disk_usage(ROOT).free
    if free < 6 * (1 << 30):
        raise RuntimeError("Step 2037 requires at least 6 GiB before launching work")
    return free


def cpu():
    own_children = getrusage(RUSAGE_CHILDREN)
    return process_time() + own_children.ru_utime + own_children.ru_stime


def checkpoint(name, **data):
    fields = dict(utc=utc(), awake_seconds=round(check(), 3))
    write(OUT / f"{name}.json", fields | data)
    print(name, data.get("status"), fields["awake_seconds"], flush=True)


def freeze():
    checkpoint("STAGE0_START", status="STARTED", free_bytes=free_disk())
    geometry = spacing_geometry()
    blocked = [s for s in PILOT_SPACINGS if not geometry[s]["separated"]]
    legal = [s for s in PILOT_SPACINGS if geometry[s]["separated"]]
    assert len(legal) < 7 and 4 * len(legal) < 30
    books = [spec["raw"] for spec in book_specs().values()]
    legacy_books = [b["body"] for b in read(old.SOURCES)["books"] if b["language"] == "en"]
    assert all(pin(p["path"]) == p for p in books + legacy_books)
    inputs = [LAYOUT, TIES, PROTOCOL, BG_RECEIPT, old.MANIFEST, old.GEOMETRY, old.SOURCES,
              *(f"{KNOWN_BASE}/{case}" for case in KNOWN)]
    code = [*old.CODE, "scripts/sg1328_common.py", "scripts/bg2036_model.py", "scripts/bg2036_profile.py",
            "scripts/tz2034_model.py", "scripts/wl2011_cases.py", "scripts/nj1775_model.py",
            "scripts/fm1577_common.py", "scripts/cd1917_intake.py", "scripts/ra1941_model.py",
            "scripts/bs2037_run.py", "scripts/bs2037_score.py", "scripts/bs2037_model.py", "scripts/bs2037_replay.py"]
    metadata = read("results/windowlegal_2011_20261128/EYE_ACCESS.json")["source"]
    assert metadata["path"] == read("results/schedprice_2027_20261128/EYE_ACCESS.json")["path"]
    write(FREEZE, dict(
        step=2037, version="bs2037-v1", frozen_utc=utc(), awake_budget_seconds=9000, workers=1,
        ledger_check=dict(paths=LEDGER, related=RELATED, exact_space_only_precedent=False),
        model="27 non-adjacent readers on an 83-card circle; uniformly shuffled reader assignment. "
              "Read, advance once, then permute exactly m cards only after a space. Uniform shared reset. "
              "Step 2034 source projection with its five forks and 18 literal copy windows. "
              "Step 2000 held-out pilot books, third prose quarter. Condition on universal zero doubles, "
              "and require full alphabet coverage on m>0 practice sheets.",
        seeds=dict(source="Unmodified step 2011 derivation of bs2037-v1/<label> passed to step 2034 draw_source",
                   other="First 16 SHA-256 bytes of bs2037-v1/<label>/<bank|reset|space|shuffle>, big endian.",
                   label="<arm>/m<width>/s<spacing or random>/<en|fi>/<1-based index>",
                   arms=["correctness", "calibration", "plant", "fresh-null", "shuffle", "fresh-plant"]),
        counter="Count each within-body pair of clocks once through its later shared opening node. "
                "Count opportunities and equal glyphs. No deduplication for later copy windows.",
        statistics=dict(unit="1323 unit contrast over gaps 2..82 and all 41 spacings",
                        survival="1328 weighted finite-population contrast over gaps 2..40 and all 41 "
                                 "spacings, with weights (1 - 0.17*16/83)^g and no fitted centering",
                        mask="For s=1..41, forbidden when g mod 83 is outside ±s*{0..26}.",
                        threshold="Strict exceedance of the linearly interpolated empirical 95th percentile "
                                  "of 200 null maxT values, independently for each statistic.",
                        identification="Require a unique maximum at the planted spacing, above threshold."),
        pilot=dict(calibration_per_language_per_move=20, fresh_null_per_language_per_move=4,
                   null_move_sizes=MOVE_SIZES, planted_m16=PILOT_SPACINGS, per_spacing_per_language=4,
                   descriptive_m32=[2, 3], glyph_shuffle_m16=dict(random=8, spacing3=8, per_language=4),
                   shuffle="Independent fresh keys at m=16. Shuffle each body's glyph multiset after "
                           "its last fork cell, conditional on zero doubles. Preserve fork tree and glyph counts."),
        geometry=dict(by_spacing=geometry, unit_advance_pilot_legal=legal, blocked=blocked,
                      resolution="Preserve non-adjacency and requested gate denominators. Draw and grade "
                                 "every legal arm, and record impossible arms as undrawn. No substitutions."),
        gates=dict(P="At least 30/40 correct per language and at least seven of the ten m=16 arms with at "
                     "least 6/8. Ineligible arms earn zero credit. Descriptive m=32 gets zero gate credit.",
                   F="At most 4/40 fresh null and 2/16 glyph-shuffle maxima above threshold.",
                   selection="Each statistic must pass P and F separately. Use unit if both pass."),
        stage2=dict(scope="Only after a pass. Generate eight new m=16 plants per separated s=2..41, 4/language. "
                          "Score one naming-free Eye profile, compare every common 1319 gap and its opening cuts. "
                          "The 1319 receipt contains gaps 4,7,...,40 only. No key fitting.",
                    prior_eye_information="Published body lengths, opening tree, zero doubles, 18 copy windows "
                                          "and 1319's fixed-spacing partial return vector. The unexamined prediction "
                                          "is placement of the frozen 41-spacing contrast under the new plant laws.",
                    p="(1 + number of all 240 null maxima >= Eye maxT) / 241",
                    flag="p <= 0.01 flags the argmax as exploratory for one powered follow-up.",
                    exclusion="At least 14/16 correct detections and Eye z_s below every m=16 plant's z_s. "
                              "Arms with eight total sheets cannot meet this rule."),
        inputs=[pin(path) for path in inputs] + books + legacy_books,
        code=[pin(path) for path in code], eye_commitment=metadata, legacy_eye_receipt=IP_RECEIPT,
        freeze_cpu_seconds=cpu(),
    ))
    checkpoint("FREEZE_READY", status="COMMIT_BEFORE_DRAW", free_bytes=free_disk())


def require_freeze():
    check()
    free_disk()
    name = str(FREEZE.relative_to(ROOT))
    assert subprocess.check_output(["git", "show", f"HEAD:{name}"], cwd=ROOT, timeout=30) == FREEZE.read_bytes()
    frozen = read(FREEZE)
    for spec in frozen["inputs"] + frozen["code"]:
        assert pin(spec["path"]) == spec, spec["path"]
    return frozen


def preflight():
    require_freeze()
    checkpoint("CORRECTNESS_START", status="STARTED", free_bytes=free_disk())
    archived = old.replay(ROOT, read, pin, check)
    practice = Practice(check)
    lengths = practice.layout["lengths"]
    forks = list(map(tuple, practice.layout["opening_pairs"]))
    leaders = representatives(lengths, forks)
    assert sum(lengths) == 1027 and len(forks) == 36
    assert FORBIDDEN.any(axis=1).all() and FORBIDDEN[:, :len(WEIGHTS)].any(axis=1).all()

    expected = read(BG_RECEIPT)["known"]
    archived_2036 = {}
    for path in KNOWN:
        sheet = read(f"{KNOWN_BASE}/{path}")
        rows = sheet["ciphertext"]
        counts, opportunities = count_gaps(rows, forks)
        actual = profile(rows, leaders)
        assert actual == brute(rows)
        assert np.array_equal((counts, opportunities), independent(rows))
        assert counts.tolist() == actual["exact"][2:83]
        audit = displacement_audit(sheet, leaders)
        assert all(audit[scope] == expected[sheet["label"]][scope] for scope in ("all", "short"))
        assert sum(actual["exact"]) == audit["all"]["pairs"]
        assert sum(actual["short"]) == audit["short"]["pairs"]
        archived_2036[sheet["label"]] = dict(all_returns=audit["all"]["pairs"], short_returns=audit["short"]["pairs"],
                                             gaps_2_82=int(counts.sum()), exact_count_replay=True)

    pure, separator = [], []
    scaled = None
    for lang in LANGUAGES:
        for s in (2, 3):
            sheet = practice.sheet(case_label("correctness", 0, s, lang, 1), lang, 0, s)
            audit = track(sheet, leaders, s)
            assert audit["forbidden_with_displacement"] == 0
            stats = unit(*count_gaps(sheet["ciphertext"], forks))
            assert stats["forbidden_returns"][s - 1] == 0 and stats["total_returns"] == audit["returns"]
            pure.append(dict(language=lang, spacing=s, **audit))
        sheet = practice.sheet(case_label("correctness", 16, 3, lang, 1), lang, 16, 3)
        audit = track(sheet, leaders, 3)
        counts, opportunities = count_gaps(sheet["ciphertext"], forks)
        assert np.array_equal((counts, opportunities), independent(sheet["ciphertext"]))
        stats = unit(counts, opportunities)
        assert stats["total_returns"] == audit["returns"]
        assert stats["forbidden_returns"][2] == audit["forbidden_with_displacement"] > 0
        separator.append(dict(language=lang, spacing=3, **audit))
        if lang == "en":
            transformed = scale_coordinates(sheet, 5)
            assert track(transformed, leaders, 15, 5) == audit
            scaled_counts = count_gaps(transformed["ciphertext"], forks)
            assert unit(*scaled_counts) == stats and survival(*scaled_counts) == survival(counts, opportunities)
            scaled = dict(physical_spacing=15, advance=5, normalized_spacing=3, same_vectors=True,
                          primary_z_at_spacing3=stats["z"][2], primary_argmax=stats["top_spacing"],
                          secondary_argmax=survival(*scaled_counts)["top_spacing"], **audit)
    checkpoint("STAGE0", status="PASS", archive_1323=archived, archive_2036=archived_2036,
               pure_rotations=pure, separator_16=separator, constant_advance=scaled,
               weighted_finite_placements=check_weighted_variance(), eye_glyph_reads=0, cpu_seconds=cpu())


def case_label(arm, m, s, lang, i):
    return f"{arm}/m{m}/s{s if s is not None else 'random'}/{lang}/{i}"


def pilot():
    frozen = require_freeze()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="STARTED", free_bytes=free_disk())
    design = frozen["pilot"]
    practice = Practice(check)
    forks = list(map(tuple, practice.layout["opening_pairs"]))
    leaders = representatives(practice.layout["lengths"], forks)

    def draw(arm, m, s, size):
        for lang in LANGUAGES:
            for i in range(1, size + 1):
                label = case_label(arm, m, s, lang, i)
                sheet = practice.sheet(label, lang, m, s)
                rows = sheet["ciphertext"]
                retries = None
                if arm == "shuffle":
                    shuffled, retries = glyph_shuffle(rows, forks, Random(seed(f"{label}/shuffle")), check)
                    assert prefix_lengths(shuffled) == forks
                    assert list(map(Counter, shuffled)) == list(map(Counter, rows))
                    rows = shuffled
                counts, opportunities = count_gaps(rows, forks)
                if i == 1:
                    assert counts.tolist() == profile(rows, leaders)["exact"][2:83]
                primary = unit(counts, opportunities)
                scores = {"unit": {k: primary[k] for k in ("z", "max_z", "top_spacing", "unique_top")},
                          "survival": survival(counts, opportunities)}
                yield dict(label=label, move_size=m, spacing=s, language=lang, scores=scores,
                           counts=counts.tolist(), source=sheet["source"], key_rejections=sheet["key_rejections"],
                           shuffle_rejections=retries)

    widths = design["null_move_sizes"]
    legal = frozen["geometry"]["unit_advance_pilot_legal"]
    panels = {
        "calibration": [r for m in widths for r in draw("calibration", m, None, design["calibration_per_language_per_move"])],
        "m16": [r for s in legal for r in draw("plant", 16, s, design["per_spacing_per_language"])],
        "m32": [r for s in design["descriptive_m32"] for r in draw("plant", 32, s, design["per_spacing_per_language"])],
        "fresh_null": [r for m in widths for r in draw("fresh-null", m, None, design["fresh_null_per_language_per_move"])],
        "glyph_shuffle": [r for s in (None, 3) for r in draw("shuffle", 16, s, design["glyph_shuffle_m16"]["per_language"])],
    }
    expected = dict(calibration=200, m16=48, m32=16, fresh_null=40, glyph_shuffle=16)
    assert {k: len(v) for k, v in panels.items()} == expected
    labels = [r["label"] for panel in panels.values() for r in panel]
    assert len(set(labels)) == len(labels)
    # These denominators depend only on body lengths and the opening tree.
    _, opportunities = count_gaps([list(range(n)) for n in practice.layout["lengths"]], forks)
    write(OUT / "PILOT_SCORES.json", dict(gaps=GAPS.tolist(), opportunities=opportunities.tolist(),
                                         spacing_order=list(range(1, 42)), panels=panels), compact=True)
    grades = {stat: grade(panels, stat, design["planted_m16"]) for stat in STATS}
    assert not any(g["P"] and g["F"] for g in grades.values())
    print(json.dumps(grades), flush=True)
    checkpoint("STAGE1", status="STOP_UNPOWERED", panels=expected, grades=grades,
               blocked_spacings=frozen["geometry"]["blocked"],
               eye_glyph_reads=0, cpu_seconds=cpu())


def grade(panels, stat, requested):
    threshold = float(np.quantile([r["scores"][stat]["max_z"] for r in panels["calibration"]], .95))

    def exceeds(row):
        return row["scores"][stat]["max_z"] > threshold

    def detected(row):
        score = row["scores"][stat]
        return exceeds(row) and score["unique_top"] and score["top_spacing"] == row["spacing"]

    def power(rows):
        return dict(drawn=len(rows), above_threshold=sum(map(exceeds, rows)), correct=sum(map(detected, rows)))

    by_spacing = {s: power([r for r in panels["m16"] if r["spacing"] == s]) for s in requested}
    by_language = {lang: power([r for r in panels["m16"] if r["language"] == lang]) for lang in LANGUAGES}
    hits = sum(row["correct"] >= 6 for row in by_spacing.values())
    fresh = sum(map(exceeds, panels["fresh_null"]))
    shuffles = {name: sum(exceeds(r) for r in panels["glyph_shuffle"] if r["spacing"] == s)
                for name, s in (("random_bank", None), ("spacing3", 3))}
    return dict(threshold=threshold, correct_by_language=by_language, m16_by_spacing=by_spacing,
                m32_by_spacing={s: power([r for r in panels["m32"] if r["spacing"] == s]) for s in (2, 3)},
                spacings_with_6_of_8=hits, fresh_null_false_alarms=fresh, shuffled_false_alarms=shuffles,
                P=hits >= 7 and all(r["correct"] >= 30 for r in by_language.values()),
                F=fresh <= 4 and sum(shuffles.values()) <= 2)


def stage2():
    check()
    frozen = read(FREEZE)
    pilot = read(OUT / "STAGE1.json")
    assert not any(g["P"] and g["F"] for g in pilot["grades"].values())
    checkpoint("STAGE2", status="GATED_OFF", reason="Neither statistic passed Gate P. "
               "Only six requested pilot spacings can have separated readers; Gate P requires seven.",
               eye_glyph_reads=0, eye_maxT=None, eye_argmax=None, eye_p_value=None, excluded=[], flagged=[],
               eye_untested=list(range(1, 42)), pilot_geometry_blocked=frozen["geometry"]["blocked"],
               cpu_seconds=cpu())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "0", "1", "2"))
    {"freeze": freeze, "0": preflight, "1": pilot, "2": stage2}[parser.parse_args().stage]()


if __name__ == "__main__":
    START = read(OUT / "START.json")
    main()
