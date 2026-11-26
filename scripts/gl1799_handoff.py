"""Rerank the 25 archived step 1794 practice-bank lists using full glyph profiles."""

import csv
from collections import defaultdict
from math import log
from shutil import copyfile
from statistics import median
from unittest.mock import patch

from ft1578_runtime import ROOT, environment, pin, read, verify, write
from gl1799_runtime import OUT, WORK, check_time, checkpoint, deadline, git

environment(WORK / "tmp")
import numpy as np

from gl1799_pilot import WIDTH, ready_protocol
from gl1799_profile import count_profile, score_maps
from ho1783_run import CUTS
from jr1787_stage0 import prefix
from js1789_audit import fill
from js1789_replay import seed
from js1789_run import rotated, TOL
import lr1776_data as plants

OLD = ROOT / "results/jointsites_1789_20261125"
REJECT = ROOT / "results/bankreject_1794_20261125"
ARCHIVE = ROOT / "generated/bankreject_1794"
REGEN = WORK / "handoff"
WEIGHTS = (0.0, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
N = 83


def ranked_indices(vectors, scores):
    return sorted(range(len(scores)), key=lambda i: (-round(float(scores[i]), 10), vectors[i]))


def rank(order, index):
    return order.index(index) + 1 if index is not None else None


def verified_json(spec, path):
    verify(spec, path)
    return read(path)


def setup_inputs():
    archives = (OLD / "STAGE0.json", OLD / "DEVELOPMENT.json", OLD / "STAGE1.json",
                OLD / "HOLDOUT_SEALS.json", OLD / "SEEDS.json", OLD / "DEVELOPMENT_SHUFFLES.json",
                REJECT / "LISTS.json", REJECT / "POWER.csv")
    for path in archives:
        assert path.read_bytes() == git("show", f"origin/main:{path.relative_to(ROOT)}")
    stage0, dev, fresh, seals, seeds, shuffles, lists = map(read, archives[:-1])
    assert lists["status"] == "MATCH"
    posted = {k: v["bank_list"] for k, v in (dev["cases"] | shuffles["cases"]).items()} | seals["lists"]
    assert posted.keys() == lists["cases"].keys() and len(posted) == 25
    with archives[-1].open(newline="") as stream:
        alternatives = defaultdict(list)
        for row in csv.DictReader(stream):
            alternatives[row["case"]].append(int(row["rank"]) - 1)
    assert sum(map(len, alternatives.values())) == 9926
    return dev["cases"], fresh["cases"], seeds, seals, lists["cases"], posted, stage0, alternatives


def fresh_practice():
    old_books = read(ROOT / "results/handoff_1783_20261125/FREEZE.json")["books"]
    specs = {}
    for lang, spec in old_books.items():
        name = f"pg{spec['id']}.txt"
        path = REGEN / name
        if not path.is_file():
            src = ARCHIVE / "sources" / name
            verify(spec["raw"], src)
            copyfile(src, path)
        raw = verify(spec["raw"], path)
        specs[lang] = spec | {"raw": raw}
    return plants.source_practice(specs), specs


def replay_fresh(tag, practice, source, seeds, sealed):
    with patch.object(plants, "seed", seed):
        packet, key, draw = plants.draw(practice, source, seeds["law"], seeds["layout"], tag)
    attempt = draw["attempts"] - 1
    spec = seeds["cases"][tag]
    assert (draw["seed"], draw["reader_seed"], draw["key_seed"]) == (
        spec["prose"], spec["layout"][attempt], spec["key"][attempt])
    path = REGEN / f"{tag}.practice.json"
    write(path, dict(packet=packet, key=key, draw=draw))
    commitment = verify(sealed["answer"], path)
    path.unlink()
    return packet, commitment


def full_packet(tag, stage0):
    spec = stage0["replays"][tag]["packet"] if tag in stage0["replays"] else stage0["shuffles"][tag]
    path = ARCHIVE / "inputs" / f"{tag}.packet.json"
    return verified_json(spec, path), pin(path)


def score_data(tag, lists, posted, packet, freq, verify_prefix=True):
    spec = lists[tag]["output"]
    path = ROOT / spec["path"]
    data = verified_json(spec, path)
    verify(posted[tag]["output"], path)
    fixed = verified_json(posted[tag]["input"], ARCHIVE / "inputs" / f"{tag}.fit-input.json")
    if verify_prefix:
        assert fixed["packet"] == prefix(packet, CUTS)
    else:
        assert fixed["packet"]["ciphertext"] == prefix(packet, CUTS)["ciphertext"]
    assert sum(map(len, packet["ciphertext"])) == 1027
    vectors = [row[0] for row in data["banks"]]
    if not vectors:
        raise ValueError(f"Published candidate list is empty for {tag}")
    base = np.array([row[3] for row in data["banks"]])
    assert ranked_indices(vectors, base) == list(range(len(vectors)))
    maps = [fill(vector, data["used"], packet["a"]) for vector in vectors]
    profile = count_profile(packet["ciphertext"], N)
    score = score_maps(profile, maps, freq, N, WIDTH["L1249"])
    return data, vectors, base, np.asarray(maps), profile, score


def grade(tag, meta, packet, candidates, freq, weights, prior_wrong):
    data, vectors, base, maps, profile, scores = candidates
    actual = rotated(packet, data["anchor"])
    target = [actual[x] for x in data["used"]]
    assert target == meta["true_used_sites"]
    assert data["anchor"] == meta["anchor"] and data["used"] == meta["used"]
    target_index = next((i for i, vector in enumerate(vectors) if vector == target), None)
    used = sorted({x for row in packet["crib"] for x in row})
    # All full-message readers must match, as in the archived step 1789 grades.
    full_match = np.flatnonzero(np.all(maps[:, used] == np.array(actual)[used], axis=1))
    assert len(full_match) <= 1
    full_index = int(full_match[0]) if len(full_match) else None
    truth = meta["truth_score"]
    truth_profile = float(score_maps(profile, [actual], freq, N, WIDTH["L1249"])[0])
    before_prefix = target_index + 1 if target_index is not None else None
    before_full = full_index + 1 if full_index is not None else None
    assert (before_prefix, before_full) == (meta["prefix_exact_rank"], meta["full_exact_rank"])
    assert all(base[i] >= truth - TOL for i in prior_wrong)
    ahead = base >= truth - TOL
    if full_index is not None:
        ahead[full_index] = False
    comparisons = {}
    for weight in weights:
        final = base + weight * scores
        order = ranked_indices(vectors, final)
        oracle = truth + weight * truth_profile
        below_oracle = final < oracle - TOL
        comparisons[str(weight)] = dict(
            prefix_rank=rank(order, target_index), full_rank=rank(order, full_index),
            former_wrong_leaders_below=int(np.count_nonzero(ahead & below_oracle)),
            old_top_wrong_below=bool(ahead[0] and below_oracle[0]),
            fact89_below=int(np.count_nonzero(below_oracle[prior_wrong])),
        )
    return dict(case=tag, candidates=len(vectors), before_prefix=before_prefix, before_full=before_full,
                exact_full_bank_present=full_index is not None, score_used_1027_glyphs=True,
                prior_wrong_leaders=int(np.count_nonzero(ahead)), fact89_compared=len(prior_wrong),
                truth_profile=truth_profile, comparisons=comparisons)


def kept(row, weight):
    return {k: v for k, v in row.items() if k != "comparisons"} | {"after": row["comparisons"][str(weight)]}


def run():
    limit = deadline("B3")
    proto = ready_protocol()
    assert read(OUT / "B2.json")["status"] == "PASS"
    dev, fresh, seeds, seals, lists, posted, stage0, alternatives = setup_inputs()
    REGEN.mkdir(exist_ok=True)
    freq = {lang: np.array(counts) / sum(counts) for lang, counts in proto["frequency_counts"].items()}
    checkpoint("B3_PROTOCOL", status="FROZEN_BEFORE_RERANK",
               scoring_law="L1249 across the 1789 lists with arbitrary non-adjacent readers",
               candidate_completion="Unchanged step 1789 greedy completion of unobserved sites",
               weight_menu=WEIGHTS, selection="Minimize sum of log(full rank) on 15 development decks only, "
                                             "count an absent bank as list size plus one, tie to lower weight.",
               score="Step 1789 score plus the selected weight times the step 1799 full-body log likelihood.",
               baseline_comparison="Use published 1789 prefixes and full ranks. Also compare leading wrong "
                                   "banks to the full planted oracle without inserting it in the lists.",
               pass_rule="Strict full rank improvement in at least 5 of 6 fresh cases and median rank <= 10.")
    checks = {}
    development = []
    for tag, meta in dev.items():
        check_time(limit)
        lang = "en" if "en" in tag else "fi"
        packet, checks[tag] = full_packet(tag, stage0)
        data = score_data(tag, lists, posted, packet, freq[lang])
        development.append(grade(tag, meta, packet, data, freq[lang], WEIGHTS, alternatives[tag]))
    costs = {weight: sum(log(row["comparisons"][str(weight)]["full_rank"] or row["candidates"] + 1)
                         for row in development) for weight in WEIGHTS}
    weight = min(WEIGHTS, key=lambda w: (costs[w], w))
    checkpoint("B3_WEIGHT", status="SELECTED_ON_DEVELOPMENT_ONLY", loss=costs, weight=weight,
               cases=development, checked_packets=checks)
    practice, specs = fresh_practice()
    holdouts, fresh_packets = [], {}
    for tag, meta in fresh.items():
        check_time(limit)
        lang = tag.split("-")[1]
        packet, checks[tag] = replay_fresh(tag, practice, specs[lang], seeds, seals["draws"][tag])
        data = score_data(tag, lists, posted, packet, freq[lang])
        holdouts.append(grade(tag, meta, packet, data, freq[lang], (weight,), []))
        fresh_packets[tag] = packet
    shuffles = {}
    for tag in lists.keys() - dev.keys() - fresh.keys():
        check_time(limit)
        lang = tag.split("-")[-1]
        if tag in seeds["shuffles"]:
            packet = fresh_packets[seeds["shuffles"][tag]["parent"]]
        else:
            packet, checks[tag] = full_packet(tag, stage0)
        _, vectors, base, _, _, scores = score_data(tag, lists, posted, packet, freq[lang],
                                                     verify_prefix=tag not in seeds["shuffles"])
        first = ranked_indices(vectors, base + weight * scores)[0]
        shuffles[tag] = dict(candidates=len(vectors), after_top_original_rank=first + 1,
                             score_used_1027_glyphs=True)
    retained_dev = [kept(row, weight) for row in development]
    retained_fresh = [kept(row, weight) for row in holdouts]
    fresh_rank = [row["after"]["full_rank"] for row in retained_fresh]
    rises = sum(row["after"]["full_rank"] < row["before_full"] for row in retained_fresh)
    med = median(fresh_rank)
    fact88 = sum(row["after"]["old_top_wrong_below"] for row in retained_dev if row["before_prefix"] != 1)
    fact89 = sum(row["after"]["fact89_below"] for row in retained_dev)
    result = checkpoint("B3", status="PASS" if rises >= 5 and med <= 10 else "FAIL",
                        weight=weight, lists_hash_checked_and_scored=len(lists), improved_fresh=rises,
                        fresh_median_before=median(row["before_full"] for row in retained_fresh),
                        fresh_median_after=med, fact88_top_wrong_banks_now_below= fact88,
                        fact89_wrong_banks_now_below=fact89, fact89_compared=9926,
                        development=retained_dev, fresh=retained_fresh, shuffles=shuffles,
                        checked_packets=checks, v4w_runs=0)
    print(result["status"], "weight", weight, "fresh ranks", fresh_rank, "rises", rises,
          "fact 88 top moves", fact88, "fact 89 fall below", fact89, flush=True)


if __name__ == "__main__":
    run()
