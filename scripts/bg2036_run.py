"""Run the frozen reader-bank profile pilot and its gated Eye placement."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
from random import Random
from shutil import disk_usage
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/bankgap_2036_20261128"
WORK = OUT / "generated"
TIES = "results/schedprice_2027_20261128/TIES.json"
EYE_RECEIPT = "results/schedprice_2027_20261128/EYE_ACCESS.json"
LAYOUT = "results/windowlegal_2011_20261128/EYE_LAYOUT.json"
EYE_PIN = "results/windowlegal_2011_20261128/EYE_ACCESS.json"
PRACTICE = "results/tiesize_2034_20261128/generated/sheets"
KNOWN = (f"{PRACTICE}/intake/intake-SEP16-en1.json", f"{PRACTICE}/pilot/pilot-SEP16-fi1.json")
BOOKS = "results/cipheronly_2000_20261128/PROTOCOL.json"
CODE = tuple(f"scripts/{name}.py" for name in ("bg2036_run", "bg2036_model", "bg2036_profile",
                                             "tz2034_model", "sp2027_model", "wl2011_cases"))
AMENDMENT = OUT / "FREEZE_AMENDMENT.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LANGS = ("en", "fi")
CONTROL_NAMES = ("glyph_shuffle", "clock_shuffle")
GIB = 1 << 30
SCOPE = {
    "prior_all_nine_facts": "Body lengths, opening tie tree, zero doubles, and 18 copy windows.",
    "predeclared_unexamined_observation": "The joint within-body tie-deduplicated h(2..20) against "
    "Separator16 reader-bank practice arms, with mod-83 residues secondary.",
    "eye_access": "Only after P passes for any arm or D passes. One body-glyph profile, no naming or fit.",
}


def setup():
    sys.dont_write_bytecode = True
    tmp = WORK / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    for name in ("TMP", "TEMP", "TMPDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[name] = str(tmp)
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"


setup()

from bg2036_model import ARMS, Generator, displacement_audit, preflight_toy, seed
from bg2036_profile import (SHORT, STATS, TARGETS, auc, brute, clock_shuffle, depleted,
                            glyph_shuffle, interval, means, profile, rank, representatives, statistics)
from cz1759_model import prefix_lengths


def utc():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, data, compact=False):
    path = ROOT / path
    if path.exists():
        raise FileExistsError(path)
    temp = WORK / f".{path.name}.writing"
    kwargs = {"separators": (",", ":")} if compact else {"indent": 2}
    temp.write_text(json.dumps(data, allow_nan=False, **kwargs) + "\n")
    temp.replace(path)


def pin(path):
    raw = (ROOT / path).read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=sha256(raw).hexdigest())


START = read(OUT / "START.json")


def check(reserve=0):
    awake = clock_gettime(CLOCK_UPTIME_RAW) - START["uptime_at_start"]
    if awake + reserve >= START["hard_awake_seconds"]:
        raise TimeoutError(f"Step 2036 at {awake:.3f} awake seconds with {reserve}s reserve")
    return awake


def disk_check():
    result = disk_usage(ROOT).free
    if result < 6 * GIB:
        raise RuntimeError("Step 2036 requires at least 6 GiB free before launches")
    return result


def record(name, **data):
    stamp = dict(utc=utc(), awake_seconds=round(check(), 3))
    write(OUT / f"{name}.json", stamp | data)
    print(name, data.get("status"), stamp["awake_seconds"], flush=True)


def begin(name):
    check(reserve=120)
    record(f"{name}_START", status="STARTED", free_bytes=disk_check())


def framing():
    tree, ties = read(LAYOUT), read(TIES)
    for field in ("opening_tree", "opening_pairs"):
        assert tree[field] == ties[field]
    lengths, forks = tree["lengths"], list(map(tuple, ties["opening_pairs"]))
    assert sum(lengths) == 1027 and len(forks) == 36
    return lengths, forks, representatives(lengths, forks)


def targets(phase):
    return Random(seed(f"{phase}/MISS-targets")).sample(TARGETS, 8)


def freeze():
    protocols = read(BOOKS)
    sources = [protocols["plant_specs"][edition]["raw"]
               for edition in protocols["plant_books"]["pilot"].values()]
    for spec in sources:
        assert pin(spec["path"]) == spec
    eye = read(EYE_PIN)["source"]
    assert eye["path"] == read(EYE_RECEIPT)["path"] == "data/derived/trigrams.csv"
    return dict(
        step=2036, version="bg2036-v1", frozen_utc=utc(), budget_awake_seconds=9000, workers=1,
        model="83 circular sites, 27 separated readers (A–Z plus space), one shared reset per "
              "sheet, unit advance after every read, only space then permutes 16 cards. Universal "
              "no doubles, all 83 glyphs used. Step 2034 opening/copy/word projection.",
        arms={
            "RANDOM": "Uniform separated sites with uniformly permuted readers.",
            "AP2": "27 steps of 2 from a uniform offset, random assignment.",
            "AP3": "27 steps of 3 from a uniform offset, random assignment.",
            "BLOCK": "Three 9-site step-2 runs; minimum three-site advance between runs, uniform "
                     "weak composition of spare gaps, uniform offset, random assignment.",
            "SYM": "Uniform reflection center and 13 separated pairs, random assignment.",
            "MISS": "Uniform separated set conditional on no signed distance d*, "
                    "via exact circular counts and rank sampling, random assignment.",
            "ORDER": "AP2 from uniform offset, a–z then space along progression.",
        },
        cases={"count_per_arm": 8, "per_language": 4,
               "pilot_quarter_zero_index": 1, "fresh_quarter_zero_index": 2,
               "source_and_key_proposal_seeds_shared_across_arms_by_replicate": True,
               "arm_bank_seeds_separate": True,
               "bank_seed_note": "Every arm has its own independent bank stream and offset; "
                                 "sources, reset and space proposal streams are paired.",
               "fresh_arms": "RANDOM plus each P-passing arm and MISS if D passes.",
               "MISS_targets_in_en_then_fi_order": {p: targets(p) for p in ("pilot", "fresh")}},
        seeds={"function": "First 16 SHA-256 bytes of bg2036-v1/<label>, big endian. "
                           "Step 2011 source law uses the bg2036-v1 namespace and the "
                           "same source label for each replicate across arms.",
               "replicate_label": "<pilot|fresh>/<en|fi><index 1..4>",
               "stream_suffixes": ["bank/<arm>", "reset", "space_move",
                                   "<arm>/glyph_shuffle", "<arm>/clock_shuffle"]},
        profile={
            "pair": "Within-body clocks t<u, test glyph equality; count only from the lowest "
                    "body sharing the history through u. No deduplication of copy-window ties.",
            "primary_actual_gaps": list(SHORT), "secondary_residues": list(range(83)),
            "clock_sign": "Undisplaced reader difference r_t - r_u == u - t mod 83.",
        },
        controls={
            "glyph_shuffle": "Independently permute each body's multiset after its last opening "
                             "fork cell, reject adjacency anywhere and retain exact counts and tree.",
            "clock_shuffle": "Permute common clock labels within identical active-body/opening "
                             "partition strata, fixing fork clocks. Use absolute new gaps, "
                             "with unchanged row membership and glyphs. No adjacency conditioning.",
        },
        statistics={
            "baseline": "Pooled eight pilot RANDOM mean h(d), used unchanged for both batches and Eyes.",
            "pearson": "Sum of squared deviations divided by per-gap baseline.",
            "minimum": "Minimum of observed h(d) / baseline h(d) over d=2..20.",
            "parity": "Absolute departure of even-gap share from RANDOM mean share.",
            "mod3": "Total variation distance of mod-3 shares from RANDOM mean shares.",
            "zero_bin": "Use denominator/expected value 0.5 only for baseline-zero bins.",
            "zero_total": "Empty observed profile has zero parity and mod-3 imbalance.",
            "pilot_self_centering": "Pilot RANDOM is used to estimate the common reference. "
                                    "Fresh RANDOM comparisons are out of sample.",
        },
        decisions={
            "bands": "Empirical inverse CDF at equal tails, inclusive. With eight rows the "
                     "central 90% and 95% bands both span observed min to max.",
            "P": "Per arm, at least one statistic has orientation-adjusted AUC >= 0.85, ties "
                 "half, and all eight values of each matched control fall inside the corresponding "
                 "RANDOM central 90% interval. Freeze passing statistic and direction in pilot. "
                 "Fresh replication requires the same statistic/direction and control rule.",
            "D": "MISS argmin of h(d)/baseline among d=2..12 (ties choose smallest d) is "
                 "correct on >=6/8. Reapply in fresh MISS if it was admitted.",
            "eye_placement": "On any Stage 1 pass, score once. Report rank counts by arm/batch "
                             "and h gaps outside pooled RANDOM empirical 95% bands, pointwise.",
            "favoured": "Same replicated P statistic/direction on both batches: Eye score in "
                        "both arm central 90% bands and beyond both RANDOM 95% bands on the arm side.",
            "excluded": "Same replicated P statistic/direction on both batches: Eye score "
                        "within both RANDOM central 90% bands and beyond both arm 95% bands "
                        "toward RANDOM. This only screens the sampled prior.",
            "solver_handoff": "Only a favoured arm produces EXPLORATORY allowed bank families. "
                              "D alone does not establish MISS presence or certify a site exclusion.",
        },
        known=[pin(path) for path in KNOWN], books=sources,
        public_metadata=[pin(path) for path in (TIES, LAYOUT, BOOKS, EYE_PIN, EYE_RECEIPT)],
        code=[pin(path) for path in CODE], eye_commitment=eye, **SCOPE,
    )


def preflight():
    started = process_time()
    begin("STAGE0")
    lengths, forks, leads = framing()
    toys = preflight_toy()
    known = {}
    for path in KNOWN:
        check()
        sheet = read(path)
        rows = sheet["ciphertext"]
        assert list(map(len, rows)) == lengths and prefix_lengths(rows) == forks
        assert profile(rows, leads) == brute(rows)
        shuffled, retries = glyph_shuffle(rows, forks, Random(seed(f"preflight/{path}/glyph")), check)
        assert prefix_lengths(shuffled) == forks
        assert list(map(Counter, rows)) == list(map(Counter, shuffled))
        assert profile(shuffled, leads) == brute(shuffled)
        clocks = clock_shuffle(leads, forks, Random(seed(f"preflight/{path}/clocks")))
        assert profile(rows, leads, clocks) == brute(rows, clocks)
        known[sheet["label"]] = {"profile_matches_brute": True, "control_profiles_match_brute": True,
                                 "glyph_shuffle_retries": retries, **displacement_audit(sheet, leads)}
    write(OUT / "FREEZE.json", freeze())
    record("STAGE0", status="PASS", toy=toys, known=known, cpu_seconds=process_time() - started,
           exact_repeat=False, related=[1323, 1328, 2009, 2015, 2016], eye_glyph_reads=0)


def require_freeze():
    path = str((OUT / "FREEZE.json").relative_to(ROOT))
    disk_check()
    committed = subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT)
    assert committed == (ROOT / path).read_bytes()
    frozen = read(path)
    code = {entry["path"]: entry for entry in frozen["code"]}
    if AMENDMENT.exists():
        amendment_path = AMENDMENT.relative_to(ROOT)
        disk_check()
        assert subprocess.check_output(["git", "show", f"HEAD:{amendment_path}"], cwd=ROOT) == AMENDMENT.read_bytes()
        amendment = read(AMENDMENT)
        assert amendment["original_freeze"] == pin(path)
        for entry in amendment["updated_code"]:
            assert entry["path"] in code
            code[entry["path"]] = entry
    for entry in list(code.values()) + frozen["public_metadata"] + frozen["books"]:
        assert pin(entry["path"]) == entry
    return frozen


def compact_profile(counts):
    return {key: counts[key] for key in ("short", "residue")}


def batch(phase, arms, frozen):
    lengths, forks, leads = framing()
    generator = Generator(phase, check)
    assert generator.layout["lengths"] == lengths
    assert [tuple(x) for x in generator.layout["opening_pairs"]] == forks
    panels = {arm: [] for arm in arms}
    source = {}
    scheduled_targets = iter(frozen["cases"]["MISS_targets_in_en_then_fi_order"][phase])
    for lang in LANGS:
        for index in range(1, 5):
            check(reserve=120)
            label = f"{phase}/{lang}{index}"
            plain, source[label] = generator.source(label, lang)
            target = next(scheduled_targets)
            for arm in arms:
                case = f"{label}/{arm}"
                rows, key_info = generator.sheet(arm, label, plain, target)
                glyphs, retries = glyph_shuffle(rows, forks, Random(seed(f"{case}/glyph_shuffle")), check)
                assert prefix_lengths(glyphs) == forks
                assert list(map(Counter, rows)) == list(map(Counter, glyphs))
                clocks = clock_shuffle(leads, forks, Random(seed(f"{case}/clock_shuffle")))
                main = profile(rows, leads)
                glyph_null = profile(glyphs, leads)
                clock_null = profile(rows, leads, clocks)
                assert sum(main["short"]) <= sum(main["residue"])
                assert sum(clock_null["residue"]) == sum(main["residue"])
                panels[arm].append(dict(case=case, language=lang, target=target if arm == "MISS" else None,
                                        profile=compact_profile(main),
                                        glyph_shuffle=compact_profile(glyph_null),
                                        clock_shuffle=compact_profile(clock_null),
                                        glyph_shuffle_retries=retries, **key_info))
    return panels, source


def grade(panels, baseline, permitted=None):
    for rows in panels.values():
        for row in rows:
            row["scores"] = {name: statistics(row[name]["short"], baseline)
                             for name in ("profile", *CONTROL_NAMES)}
    results = {}
    for arm, rows in panels.items():
        if arm == "RANDOM":
            continue
        checked = {}
        for stat in STATS:
            ref = [row["scores"]["profile"][stat] for row in panels["RANDOM"]]
            plant = [row["scores"]["profile"][stat] for row in rows]
            observed = auc(plant, ref)
            direction = permitted.get(arm, {}).get(stat) if permitted is not None else (
                "high" if observed >= 0.5 else "low")
            oriented = observed if direction == "high" else 1 - observed if direction == "low" else None
            lo, hi = interval(ref, 0.90)
            in_band = {name: sum(lo <= row["scores"][name][stat] <= hi for row in rows)
                       for name in CONTROL_NAMES}
            checked[stat] = dict(auc_high=observed, auc_oriented=oriented, direction=direction,
                                 random_central90=[lo, hi], controls_inside=in_band,
                                 passes=(oriented is not None and oriented >= 0.85
                                         and all(n == len(rows) for n in in_band.values())))
        results[arm] = checked
    miss = None
    if "MISS" in panels:
        guesses = [dict(case=row["case"], actual=row["target"],
                        predicted=depleted(row["profile"]["short"], baseline)) for row in panels["MISS"]]
        correct = sum(x["actual"] == x["predicted"] for x in guesses)
        miss = dict(correct=correct, n=len(guesses), passes=correct >= 6, guesses=guesses)
    passed = {arm: passing for arm, stats in results.items()
              if (passing := {stat: item["direction"] for stat, item in stats.items() if item["passes"]})}
    return dict(arms=results, P=passed, D=miss)


def phase1():
    started = process_time()
    repeated = (OUT / "STAGE1_START.json").exists()
    if repeated:
        assert AMENDMENT.exists() and not (OUT / "STAGE1.json").exists()
    begin("STAGE1_RESTART" if repeated else "STAGE1")
    frozen = require_freeze()
    panels, source = batch("pilot", ARMS, frozen)
    baseline = means([x["profile"]["short"] for x in panels["RANDOM"]])
    gates = grade(panels, baseline)
    write(OUT / "PILOT_PROFILES.json", dict(rows=panels, source=source), compact=True)
    record("STAGE1", status="PASS" if gates["P"] or gates["D"]["passes"] else "UNPOWERED",
           baseline=baseline, gates=gates, sheets=sum(map(len, panels.values())),
           cpu_seconds=process_time() - started, eye_glyph_reads=0)


def eligible_arms(pilot):
    arms = set(pilot["gates"]["P"]) | {"RANDOM"}
    if pilot["gates"]["D"]["passes"]:
        arms.add("MISS")
    return [arm for arm in ARMS if arm in arms]


def unpack_eyes(commitment, lengths, forks):
    assert commitment["path"] == "data/derived/trigrams.csv"
    raw = (ROOT / commitment["path"]).read_bytes()
    assert len(raw) == commitment["bytes"] and sha256(raw).hexdigest() == commitment["sha256"]
    indexed = {name: {} for name in NAMES}
    for entry in csv.DictReader(StringIO(raw.decode())):
        index, value = int(entry["index"]), int(entry["value"])
        dest = indexed[entry["message"]]
        assert index not in dest and value == int(entry["digits_base5"], 5) and 0 <= value < 83
        dest[index] = value
    rows = []
    for positions, length in zip(indexed.values(), lengths, strict=True):
        assert sorted(positions) == list(range(length + 1))
        rows.append([positions[i] for i in range(1, length + 1)])
    assert prefix_lengths(rows) == forks
    return rows


def placement(eye_counts, panels, fresh, baseline, replication):
    scores = statistics(eye_counts["short"], baseline)
    per_arm, lag_ranks = {}, {}
    for phase, family in (("pilot", panels), ("fresh", fresh)):
        per_arm[phase] = {
            arm: {stat: dict(value=value, **rank(value, [r["scores"]["profile"][stat] for r in rows]))
                  for stat, value in scores.items()} for arm, rows in family.items()
        }
        lag_ranks[phase] = {
            arm: {d: rank(eye_counts["short"][i], [r["profile"]["short"][i] for r in rows])
                  for i, d in enumerate(SHORT)} for arm, rows in family.items()
        }
    random = panels["RANDOM"] + fresh["RANDOM"]
    gaps = {}
    for i, d in enumerate(SHORT):
        observed = eye_counts["short"][i]
        ref = [r["profile"]["short"][i] for r in random]
        lo, hi = interval(ref, 0.95)
        gaps[d] = dict(observed=observed, random95=[lo, hi], **rank(observed, ref),
                       flag="depleted" if observed < lo else "enriched" if observed > hi else None)
    favoured, excluded = {}, {}
    for arm, stats in replication.items():
        for stat, direction in stats.items():
            matched, rejected = [], []
            for family in (panels, fresh):
                def values(a):
                    return [row["scores"]["profile"][stat] for row in family[a]]

                plant_lo, plant_hi = interval(values(arm), 0.9)
                random_lo, random_hi = interval(values("RANDOM"), 0.95)
                x = scores[stat]
                matched.append(plant_lo <= x <= plant_hi and
                               (x > random_hi if direction == "high" else x < random_lo))
                rejected.append(random_lo <= x <= random_hi and
                                (x < plant_lo if direction == "high" else x > plant_hi))
            if all(matched):
                favoured.setdefault(arm, []).append(stat)
            if all(rejected):
                excluded.setdefault(arm, []).append(stat)
    return dict(profile=compact_profile(eye_counts), scores=scores, tail_counts=per_arm,
                gap_tail_counts_by_arm=lag_ranks, pooled_random_gap_bands=gaps,
                favoured=favoured, excluded=excluded)


def phase2():
    started = process_time()
    begin("STAGE2")
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] == "UNPOWERED":
        record("STAGE2", status="GATED_OFF", reason="Neither P nor D passed the frozen pilot.",
               eye_glyph_reads=0, cpu_seconds=process_time() - started)
        return
    frozen = require_freeze()
    panels = read(OUT / "PILOT_PROFILES.json")["rows"]
    fresh, source = batch("fresh", eligible_arms(pilot), frozen)
    gates = grade(fresh, pilot["baseline"], pilot["gates"]["P"])
    write(OUT / "FRESH_PROFILES.json", dict(rows=fresh, source=source), compact=True)
    record("FRESH", status="PASS" if gates["P"] or (gates["D"] and gates["D"]["passes"])
           else "UNREPLICATED", sheets=sum(map(len, fresh.values())), gates=gates,
           cpu_seconds_from_stage2=process_time() - started, eye_glyph_reads=0)

    length, forks, leads = framing()
    check(reserve=120)
    record("EYE_ACCESS", status="ONE_PROFILE_AUTHORIZED", path=frozen["eye_commitment"]["path"],
           passing_pilot_arms=pilot["gates"]["P"], passing_pilot_D=pilot["gates"]["D"]["passes"])
    eyes = profile(unpack_eyes(frozen["eye_commitment"], length, forks), leads)
    placed = placement(eyes, panels, fresh, pilot["baseline"], gates["P"])
    write(OUT / "EYE_PLACEMENT.json", placed, compact=True)
    if placed["favoured"]:
        write(OUT / "BANK_CONSTRAINTS.json", dict(
            status="EXPLORATORY", allowed_bank_families=list(placed["favoured"]),
            supporting_statistics=placed["favoured"], follow_up_limit=1,
            hard_constraint=False, eye_key_fit=False, allowed_site_differences=None,
        ))
    record("STAGE2", status="PROFILED", eye_glyph_reads=1, favoured=placed["favoured"],
           excluded=placed["excluded"], cpu_seconds=process_time() - started)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=int, choices=range(3))
    (preflight, phase1, phase2)[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
