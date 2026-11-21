"""Freeze and run FLATLAW, then evaluate fixed public Eye glyph counts."""
import argparse
import csv
from hashlib import sha256
from itertools import combinations
from math import lcm
from pathlib import Path
import random
import time

import numpy as np
from scipy import stats

from fl1563_models import (
    ARMS, CARDS, GEOMETRY, GEOMETRY_CODE, HISTORICAL, LANGS, READERS, REPAIRS,
    REDRAW_STRIDE, SCRIPTS, SOURCE_AUDITS, WIDTH, Sources, flatness, histograms, key_builders,
    opening, roundtrip,
)
from gr1563_runtime import FLAT, ROOT, START, WORK, check, checkpoint, load, pin

PROTOCOL = FLAT / "PROTOCOL.json"
PHASES = dict(check=0, pilot=1, main=2)
DRAWS = dict(pilot=50, main=500, minimum_main=250, digit_relabel=10_000)
LIMIT = .01
STATISTICS = ("full", "openings_once", "deduplicated")
PRIMARY, OPENINGS, DEDUP = range(3)
EYE_COUNTS_INPUT = ROOT / "data/derived/messages.json"
EYE_OPENING_HIST = ROOT / "results/retspec_1248_20261110/EYE_MEASUREMENTS.json"
BODY_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
DIGIT_SEED = 156304000001


def arm_label(arm):
    return "/".join(arm)


def draw(sources, builders, arm, lang, phase, index):
    law, reader, model = arm
    seed = (156300000000 + PHASES[phase] * 10_000_000 + ARMS.index(arm) * 100_000
            + LANGS.index(lang) * 10_000 + index * 4)
    work_index = random.Random(seed + 3).randrange(len(sources.rosters[lang]))
    text = sources.text(lang, work_index, seed, seed + 1, model)
    env = builders[reader]
    q, moves, _ = env["key"](law, seed + 2)
    cipher = env["encode"](text, moves, q)
    return cipher, text, q, moves, work_index


def stage_b0():
    checkpoint(FLAT, "B0_START", status="RUNNING")
    sources = Sources()
    builders, pins = key_builders()
    old = load(HISTORICAL / "STAGE4_CONTROLS_83.json")["rows"]
    historical = [sources.historical_control(old[i]) for i in (0, 1, 2)]
    permutation = list(range(CARDS))
    random.Random(156300000001).shuffle(permutation)
    checks = []
    for arm in ARMS:
        check()
        law, reader, _ = arm
        cipher, plain, q, moves, _ = draw(sources, builders, arm, "en", "check", 0)
        assert opening(cipher, sources.geometry["opening_pairs"], sources.recipe["lcp"])
        assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
        assert builders[reader]["decode"](cipher, moves, q) == plain
        roundtrip(plain, cipher, q, moves, READERS[reader])
        counts = histograms(cipher, sources)
        relabelled = [[permutation[x] for x in row] for row in cipher]
        renamed = histograms(relabelled, sources)
        assert [flatness(c) for c in counts] == [flatness(c) for c in renamed]
        assert np.array_equal(counts, renamed[:, permutation])
        checks.append(dict(arm=arm_label(arm), law=law, messages=len(cipher),
                           characters=int(counts[PRIMARY].sum()), relabel_exact=True))
    redraws_before = sources.edit_redraws
    forced = []
    for a, i, branch in ((4, 38, 304), (12, 25, 646)):
        arm = ARMS[a]
        cipher, plain, q, moves, _ = draw(sources, builders, arm, "fi", "pilot", i)
        assert sources.branch == branch
        roundtrip(plain, cipher, q, moves, READERS[arm[1]])
        forced.append(dict(arm=arm_label(arm), language="fi", draw=i, branch=branch))
    assert sources.edit_redraws - redraws_before == len(forced)
    assert len(sources.coedited_branches) == 30
    checkpoint(FLAT, "B0", status="PASS", exact_historical_controls=historical, controls=checks,
               repaired_edit_guard_checks=forced, directly_coedited_branches=len(sources.coedited_branches),
               builder_pins=pins, mask_sizes=[sum(sources.lengths), len(sources.openings), len(sources.dedup)])


def stage_b1():
    checkpoint(FLAT, "B1_START", status="RUNNING")
    assert load(FLAT / "B0.json")["status"] == "PASS"
    original = load(FLAT / "B2_ABORTED.json")
    assert pin(PROTOCOL) == original["prior_protocol"]
    sources = Sources()
    _, builder_pins = key_builders()
    paths = [SCRIPTS / name for name in (*GEOMETRY_CODE, "fl1563_models.py",
                                         "fl1563_run.py", "gr1563_runtime.py")]
    pins = [pin(path) for path in [*paths, GEOMETRY, REPAIRS, WIDTH, *SOURCE_AUDITS,
                                   HISTORICAL / "STAGE4_CONTROLS_83.json",
                                   HISTORICAL / "STAGE0_INVENTORY.json", FLAT / "B0.json",
                                   FLAT / "B2_ABORTED.json"]]
    family = len(ARMS) * len(LANGS)
    checkpoint(FLAT, "PROTOCOL", status="FROZEN", start=load(START), cards=CARDS,
               lengths=sources.lengths, openings=sources.geometry["opening_pairs"],
               windows=sources.layout["windows"], readers=READERS, arms=ARMS, languages=LANGS,
               supersedes=original["prior_protocol"], original_freeze_commit=original["published_commit"],
               works=list(sources.books.values()), dependencies=pins + builder_pins,
               source=dict(geometry="1561 exact 1279 P + 18 full-copy projections and uniform ordered 940 S3 repair branch",
                           independent="1279 P tree source through shared openings, independent prose suffixes, no copy projection or repair edits",
                           sampling="Uniform with replacement over six audited opened works per language, independent streams per arm/language/phase",
                           edit_guard=f"Only when both edited cells of a direct edge draw equal replacements, retry the two replacement draws using the original edit seed plus attempt*{REDRAW_STRIDE}. Keep the same work, prose, branch and key."),
               seeds=dict(phase_ids=PHASES, offsets={"source": 0, "repair": 1, "key": 2, "work": 3},
                          draw_seed="156300000000 + phase_id*10000000 + arm_index*100000 + language_index*10000 + draw_index*4",
                          digit=DIGIT_SEED),
               counts=dict(draws=DRAWS, masks=load(FLAT / "B0.json")["mask_sizes"]),
               stats=dict(full="Normalized Simpson (1 - sum(count^2)/n^2)/(1 - 1/83) across 1027 body emissions",
                          deduplicated="Same formula over earliest (body,clock) representative of each component of all shared-opening and 18 nominal copy-window column links, ignoring repair selection in the mask; overlaps counted once; same fixed mask on all draws and eyes",
                          opening_only="Same mask but with copy edges absent, descriptive only",
                          interval="Central 95%, linear quantiles",
                          placement="q=(1+#lower+0.5*#equal)/(n+1) from lower tail and analogue from upper tail; p=min(1,2*min(q_lower,q_upper)); Holm over 40 arm/language tests separately per statistic; arm inconsistent only if corrected p<.01 in both languages for the primary",
                          resolution=dict(family=family, floor_at_500=family * 2 / 501,
                                          floor_at_250=family * 2 / 251)),
               pilot="50 draws per arm and language. Two-sided tie-adjusted asymptotic Mann-Whitney on primary flatness; continue if any arm pair has p<.01 in both languages, including matched L1249 versus C0nd contrasts. Nominal pilot structural check across all pairs.",
               main="Fresh 500 draws per arm/language if pilot-estimated duration fits remaining awake time with 600s for closeout; 250 otherwise. Pilot draws excluded.",
               verdict="FLAT-CONSTRAINS if primary meets bilingual cutoff; FLAT-UNPOWERED if pilot fails or the planned rank resolution makes this cutoff unattainable; FLAT-ALL-FIT otherwise. Complete main if the synthetic pilot passes.",
               b4=dict(eye_input=str(EYE_COUNTS_INPUT.relative_to(ROOT)),
                       access="Count only once at B4; same public body values as fact 66; no key or decoder.",
                       comparison="Select smallest absolute distance from full Eye flatness to median main full flatness pooled equally over EN and FI; fixed arm order breaks ties. Report per-glyph observed minus mean counts and flatness before/after each mask.",
                       digit="Three base-5 positions (units, fives, twenty-fives). Pearson statistic with expected count proportional to 0..82 label capacity in each digit bin. Same uniform relabelling of 83 fixed full counts at each draw for the three positions. Upper-tail plus-one with ties. Descriptive only.",
                       older_test="Check exact digit marginal and relabelling search in the IDEAS and research map before counting."),
               limits=dict(awake_seconds=12600, workers=1, memory_bytes=4 << 30,
                           minimum_free_bytes=6 << 30, drop_order=["digit_null", "3a", "W16", "deduplicated"]))


def verify_frozen():
    protocol = load(PROTOCOL)
    assert protocol["arms"] == [list(a) for a in ARMS] and protocol["languages"] == list(LANGS)
    for record in protocol["dependencies"]:
        assert pin(ROOT / record["path"]) == record
    for work in protocol["works"]:
        assert pin(ROOT / work["body"]["path"]) == work["body"]
    return protocol


def collect(phase, n):
    sources = Sources()
    builders, _ = key_builders()
    counts = np.zeros((len(ARMS), len(LANGS), n, len(STATISTICS), CARDS), dtype=np.uint16)
    books = np.zeros((len(ARMS), len(LANGS), n), dtype=np.uint8)
    for a, arm in enumerate(ARMS):
        for l, lang in enumerate(LANGS):
            check()
            for i in range(n):
                if i % 25 == 0:
                    check()
                cipher, _, _, _, book = draw(sources, builders, arm, lang, phase, i)
                counts[a, l, i] = histograms(cipher, sources)
                books[a, l, i] = book
        print(phase, arm_label(arm), flush=True)
    assert np.all(counts.sum(axis=-1) == [sum(sources.lengths), len(sources.openings), len(sources.dedup)])
    assert all(len(np.unique(values)) >= 3 for arm in books for values in arm)
    return counts, books, sources.edit_redraws


def scores(counts):
    return (1 - (counts.astype(np.int64)**2).sum(axis=-1) / counts.sum(axis=-1)**2) / (1 - 1/CARDS)


def save_counts(phase, counts, books):
    path = WORK / f"{phase}_counts.npz"
    np.savez_compressed(path, counts=counts, books=books)
    return pin(path)


def stage_b2(commit):
    protocol = verify_frozen()
    begin = checkpoint(FLAT, "B2_START", status="RUNNING", protocol=pin(PROTOCOL), pushed_at=commit)
    counts, books, edit_redraws = collect("pilot", protocol["counts"]["draws"]["pilot"])
    full = scores(counts)[..., PRIMARY]
    rows = []
    for i, j in combinations(range(len(ARMS)), 2):
        p = [float(stats.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic").pvalue)
             for x, y in zip(full[i], full[j], strict=True)]
        rows.append(dict(a=arm_label(ARMS[i]), b=arm_label(ARMS[j]), MW_p=dict(zip(LANGS, p, strict=True)),
                         bilingual=min(p) < LIMIT and max(p) < LIMIT))
    separate = [r for r in rows if r["bilingual"]]
    planted = [r for r in rows if r["a"].startswith("L1249/") and r["b"] == r["a"].replace("L1249", "C0nd")]
    seconds = check()["awake_seconds"] - begin["awake_seconds"]
    checkpoint(FLAT, "B2", status="POWER-PASS" if separate else "FLAT-UNPOWERED", counts=save_counts("pilot", counts, books),
               total_draws=int(np.prod(full.shape)), edit_pair_redraws=edit_redraws,
               comparisons=rows, bilingual=len(separate),
               strongest=min(rows, key=lambda r: max(r["MW_p"].values())), planted_contrasts=planted,
               measured_awake_seconds=seconds, estimated_main_awake_seconds=seconds * 10)


def summaries(values):
    return dict(central95=np.quantile(values, [.025, .975]).tolist(),
                median=float(np.median(values)), min=float(np.min(values)), max=float(np.max(values)))


def stage_b3():
    protocol = verify_frozen()
    pilot = load(FLAT / "B2.json")
    assert pilot["status"] == "POWER-PASS"
    now = check()["awake_seconds"]
    draw_plan = protocol["counts"]["draws"]
    main_n = draw_plan["main"]
    if now + pilot["estimated_main_awake_seconds"] + 600 >= protocol["limits"]["awake_seconds"]:
        main_n = draw_plan["minimum_main"]
    checkpoint(FLAT, "B3_START", status="RUNNING", draws_per_arm_language=main_n)
    counts, books, edit_redraws = collect("main", main_n)
    per_draw = FLAT / "MAIN_SCORES.csv"
    with per_draw.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["arm_index", "language", "index", "work_index", *(f"{k}_sum_squares" for k in STATISTICS)])
        q = (counts.astype(np.int64)**2).sum(axis=-1)
        for a in range(len(ARMS)):
            for l, lang in enumerate(LANGS):
                writer.writerows((a, lang, i, books[a, l, i], *q[a, l, i]) for i in range(main_n))
    values = scores(counts)
    rows = {arm_label(arm): {
        lang: {name: summaries(values[a, l, :, s]) for s, name in enumerate(STATISTICS)}
        for l, lang in enumerate(LANGS)} for a, arm in enumerate(ARMS)}
    checkpoint(FLAT, "B3", status="COMPLETE", counts=save_counts("main", counts, books),
               compact_scores=pin(per_draw), intervals=rows, total_draws=len(ARMS) * len(LANGS) * main_n,
               draws_per_arm_language=main_n, edit_pair_redraws=edit_redraws)


def holm(probabilities):
    p = np.asarray(probabilities)
    order = np.argsort(p, kind="stable")
    adjusted = np.empty_like(p)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(p[order] * np.arange(p.size, 0, -1)))
    return adjusted.tolist()


def placement(values, eye):
    less = int(np.count_nonzero(values < eye))
    equal = int(np.count_nonzero(values == eye))
    greater = len(values) - less - equal
    lower = (1 + less + .5 * equal) / (len(values) + 1)
    upper = (1 + greater + .5 * equal) / (len(values) + 1)
    return dict(less=less, equal=equal, greater=greater,
                percentile=100 * (less + .5 * equal) / len(values),
                plus_one_lower_midrank_percentile=100 * lower, p=min(1, 2 * min(lower, upper)))


def count_eyes(sources):
    messages = load(EYE_COUNTS_INPUT)["messages"]
    rows = [messages[name]["values"][1:] for name in BODY_NAMES]
    assert list(map(len, rows)) == sources.lengths
    assert all(0 <= x < CARDS for row in rows for x in row)
    counts = histograms(rows, sources)
    expected = load(HISTORICAL / "STAGE4.json")["eye"]["features"]["glyph_flatness"]
    assert flatness(counts[PRIMARY]) == expected
    assert counts[OPENINGS].tolist() == load(EYE_OPENING_HIST)["histogram"]
    return counts


def digit_null(counts, draws):
    rng = random.Random(DIGIT_SEED)
    size = len(counts)
    total = int(np.sum(counts))
    permutations = np.array([rng.sample(range(size), size) for _ in range(draws)], dtype=np.intp)
    remapped = counts[permutations]
    labels = np.arange(size)
    results = []
    for pos in range(3):
        check()
        digits = labels // 5**pos % 5
        capacities = np.bincount(digits, minlength=5)
        active = [(digits == d, int(c)) for d, c in enumerate(capacities) if c]
        denom = lcm(*(c for _, c in active))
        bins = np.array([int(counts[mask].sum()) for mask, _ in active])
        simulated = np.stack([remapped[:, mask].sum(axis=1) for mask, _ in active], axis=1)
        weights = np.array([denom // cap for _, cap in active])
        expected = np.array([cap * total for _, cap in active])
        observed = int(((size * bins - expected)**2 * weights).sum())
        null = ((size * simulated - expected)**2 * weights).sum(axis=1)
        tail = int(np.count_nonzero(null >= observed))
        results.append(dict(place=5**pos, counts=bins.tolist(), capacities=capacities.tolist(),
                            chi2=observed / (denom * size * total), exceedances_with_ties=tail,
                            p=(1 + tail) / (1 + draws)))
    return results


def stage_b4():
    protocol = verify_frozen()
    main = load(FLAT / "B3.json")
    assert main["status"] == "COMPLETE"
    checkpoint(FLAT, "B4_START", status="RUNNING", main=pin(FLAT / "B3.json"))
    sources = Sources()
    observed = count_eyes(sources)
    expected = main["counts"]
    assert pin(ROOT / expected["path"]) == expected
    with np.load(ROOT / expected["path"]) as f:
        counts = f["counts"]
    simulated = scores(counts)
    eye = [flatness(counts) for counts in observed]
    intervals_and_placements = main["intervals"]
    for s, name in enumerate(STATISTICS):
        placements = [(a, l, placement(simulated[a, l, :, s], eye[s]))
                      for a in range(len(ARMS)) for l in range(len(LANGS))]
        adjusted = holm([r["p"] for _, _, r in placements]) if s != OPENINGS else [None] * len(placements)
        for (a, l, row), p in zip(placements, adjusted, strict=True):
            intervals_and_placements[arm_label(ARMS[a])][LANGS[l]][name].update(row, holm_p=p)
    exclusions = [arm for arm, languages in intervals_and_placements.items()
                  if all(languages[lang]["full"]["holm_p"] < LIMIT for lang in LANGS)]
    closest = min(range(len(ARMS)), key=lambda a: abs(np.median(simulated[a, :, :, PRIMARY]) - eye[PRIMARY]))
    medians = np.median(simulated[closest], axis=(0, 1))
    hist_mean = counts[closest].mean(axis=(0, 1))
    hist_lower, hist_upper = np.quantile(counts[closest], [.025, .975], axis=(0, 1))
    digits = digit_null(observed[PRIMARY], protocol["counts"]["draws"]["digit_relabel"])
    for r, p in zip(digits, holm([r["p"] for r in digits]), strict=True):
        r["holm3_p"] = p
    residuals = FLAT / "GLYPH_RESIDUALS.csv"
    with residuals.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["glyph", "mask", "eye_count", "closest_arm_mean", "residual", "central95_low", "central95_high"])
        for s, name in enumerate(STATISTICS):
            writer.writerows((g, name, observed[s, g], hist_mean[s, g], observed[s, g] - hist_mean[s, g],
                              hist_lower[s, g], hist_upper[s, g]) for g in range(CARDS))
    n = main["draws_per_arm_language"]
    minimum_adjusted = min(1, len(ARMS) * len(LANGS) * 2 / (n + 1))
    verdict = ("FLAT-CONSTRAINS" if exclusions else
               "FLAT-UNPOWERED" if minimum_adjusted >= LIMIT else "FLAT-ALL-FIT")
    checkpoint(FLAT, "B4", status="COMPLETE", verdict=verdict, exclusions=exclusions,
               lowest_possible_corrected_p=minimum_adjusted, all_rows=intervals_and_placements,
               eye=dict(zip(STATISTICS, eye, strict=True)), counted_deduplicated_cells=len(sources.dedup),
               closest_arm=arm_label(ARMS[closest]), closest_arm_medians=dict(zip(STATISTICS, medians, strict=True)),
               eye_minus_median=dict(zip(STATISTICS, eye - medians, strict=True)),
               glyph_residuals=pin(residuals), digit_null=digits,
               public_crosschecks=dict(fact_66_full=True, step_1248_opening_histogram=True),
               puzzle_fit_or_decode=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("b0", "b1", "b2", "b3", "b4"))
    parser.add_argument("--commit")
    args = parser.parse_args()
    check()
    if args.stage == "b2":
        assert args.commit and len(args.commit) == 40
        stage_b2(args.commit)
    else:
        {"b0": stage_b0, "b1": stage_b1, "b3": stage_b3, "b4": stage_b4}[args.stage]()
