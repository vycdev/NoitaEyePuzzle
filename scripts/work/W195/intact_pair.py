"""Restricted two-intact-bank screen, with a literal independent replay."""

import argparse
import json
import math
import time

import numpy as np

from audit import OUT, count_tables, physical_words, rotation
from dose import GROUPS, PER_GROUP
from plant_audit import DOSE_CASES, reference_panels, replay_plant
from screen import BACK, COUNT_LOG_COUNT, CYCLE, GLYPH_BANK, RANK, TOL
from screen import counts_of, decision, plant, read_eye, rng_for, shuffled_counts, write_receipt


def gain(train, held, aligned, shift, baseline):
    rows = np.arange(len(train))[:, None]
    weights = aligned[np.arange(len(train)), shift] + 1
    glyph_ranks = np.column_stack((np.broadcast_to(RANK, (len(train), 28)), CYCLE[shift]))
    log_probabilities = np.log(weights[rows, glyph_ranks].astype(float)) - np.log(
        weights.sum(axis=-1, keepdims=True))
    return ((log_probabilities - baseline)[:, None, :] * held).sum(axis=-1)


def select_pair(panels, extras=False):
    train = panels[:, :6, :56].sum(axis=1, dtype=np.int16)
    held = panels[:, 6:, :56]
    aligned = train[:, None, :28] + train[:, 28 + BACK]
    total = train.sum(axis=1)
    scores = COUNT_LOG_COUNT[aligned].sum(axis=-1) - (total * np.log(total + 28))[:, None]
    winners = scores >= scores.max(axis=1, keepdims=True) - TOL
    shift = winners.argmax(axis=1)
    denom = np.column_stack((train[:, :28].sum(axis=1) + 28, train[:, 28:].sum(axis=1) + 28))
    baseline = np.log(train.astype(float) + 1) - np.log(denom[:, GLYPH_BANK[:56]])
    gains = gain(train, held, aligned, shift, baseline)
    if extras:
        gains_zero = gain(train, held, aligned, np.zeros(len(train), dtype=int), baseline)
    rows = []
    for i, selected in enumerate(shift):
        record = {"offset": int(selected), "train_score": float(scores[i, selected]),
                  "panel_gains": gains[i].tolist(), "gain": float(gains[i].sum())}
        if extras:
            record.update(ties=np.flatnonzero(winners[i]).tolist(),
                          zero_panel_gains=gains_zero[i].tolist(), zero_gain=float(gains_zero[i].sum()))
        rows.append(record)
    return rows


def test_packet(panels, stage, case=0):
    obs = select_pair(panels[None, :, :], extras=True)[0]
    controls = shuffled_counts(panels, rng_for(stage, case), global_charts=True)
    references = select_pair(controls)
    return obs, decision(obs, references), references


def run_pair(cpu_cap):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    tapes = tuple(GLYPH_BANK[word] for word in words)
    obs, result, refs = test_packet(counts_of(words), 13)
    write_receipt("pair_eye.json", {"observed": obs, "decision": result, "references": refs})
    print(json.dumps({"observed": obs, "decision": result}), flush=True)
    cases = []
    for case in range(PER_GROUP * len(GROUPS)):
        if time.process_time() - cpu0 > cpu_cap:
            break
        law, exponent = GROUPS[case // PER_GROUP]
        stage = {"rotated": 7, "independent": 8, "arbitrary": 9}[law]
        panels, truth = plant(tapes, predecessors, exponent, law == "rotated",
                              rng_for(stage, case), arbitrary=law == "arbitrary")
        observed, decision_row, _ = test_packet(panels, 10, case)
        cases.append({
            "case": case, "law": law, "exponent": exponent, "observed": observed,
            "decision": decision_row, "truth_offset": None if truth is None else int(truth[0]),
        })
    write_receipt("pair_plants.json", {
        "cases": cases, "capped": len(cases) != PER_GROUP * len(GROUPS),
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


def literal_pair(panels, zero=False):
    train = [sum(counts) for counts in zip(*panels[:6], strict=True)][:56]
    all_scores = []
    all_weights = []
    normalizer = sum(train) + 28
    for start in range(28):
        weights = [value + 1 for value in train[:28]]
        for rank, count in zip(rotation(start), train[28:], strict=True):
            weights[rank] += count
        all_weights.append(weights)
        all_scores.append(math.fsum((weight - 1) * math.log(weight) for weight in weights))
    maximum = max(all_scores)
    near = [i for i, score in enumerate(all_scores) if score >= maximum - 1e-8]
    products = [math.prod(weight ** (weight - 1) for weight in all_weights[i]) for i in near]
    ties = [i for i, integer in zip(near, products, strict=True) if integer == max(products)]
    assert ties == [i for i, score in enumerate(all_scores) if score >= maximum - TOL]
    start = 0 if zero else ties[0]
    mapping = rotation(0) + rotation(start)
    gains = []
    for panel in panels[6:]:
        terms = []
        for bank in (range(28), range(28, 56)):
            separate_total = 28 + sum(train[g] for g in bank)
            for g in bank:
                ratio = all_weights[start][mapping[g]] * separate_total / (normalizer * (train[g] + 1))
                terms.append(panel[g] * math.log(ratio))
        gains.append(math.fsum(terms))
    score = all_scores[start] - sum(train) * math.log(normalizer)
    return start, ties, gains, score


def audit_packet(panels, record, stage, case, references=None):
    seen = record["observed"]
    start, ties, gains, train = literal_pair(panels)
    assert seen["offset"] == start and seen["ties"] == ties
    assert abs(seen["train_score"] - train) < TOL
    _, _, zero, _ = literal_pair(panels, zero=True)
    assert np.allclose(zero, seen["zero_panel_gains"], atol=TOL, rtol=0)
    assert np.allclose(gains, seen["panel_gains"], atol=TOL, rtol=0)
    gains_null = []
    for i, control in enumerate(reference_panels(panels, True, stage, case)):
        s, _, ng, tr = literal_pair(control.tolist())
        gains_null.append(math.fsum(ng))
        if references is not None:
            assert s == references[i]["offset"] and abs(tr - references[i]["train_score"]) < TOL
            assert np.allclose(ng, references[i]["panel_gains"], atol=TOL, rtol=0)
    hits = sum(null >= math.fsum(gains) - TOL for null in gains_null)
    assert hits == record["decision"]["upper_hits"]
    return hits


def audit_pair():
    wall0, cpu0 = time.perf_counter(), time.process_time()
    full_words = physical_words()
    eye = json.loads((OUT / "pair_eye.json").read_text())
    eye_hit = audit_packet(count_tables([word[25:] for word in full_words]), eye, 13, 0, eye["references"])
    plants = json.loads((OUT / "pair_plants.json").read_text())["cases"]
    plant_hits = []
    for row in plants:
        case, law, exponent = row["case"], row["law"], row["exponent"]
        decision = row["decision"]
        assert decision["tail"] == (decision["upper_hits"] + 1) / 400
        gains = row["observed"]["panel_gains"]
        positives = sum(g > TOL for g in gains)
        assert decision["positive_panels"] == positives
        assert decision["call"] == (math.fsum(gains) > TOL and positives >= 2 and decision["tail"] <= .05)
        if case in DOSE_CASES:
            stage = {"rotated": 7, "independent": 8, "arbitrary": 9}[law]
            panels, truth = replay_plant(full_words, exponent, law, case, stage)
            assert row["truth_offset"] == (None if truth is None else truth[0])
            plant_hits.append([case, audit_packet(panels, row, 10, case)])
    write_receipt("pair_audit.json", {
        "eye_hits": eye_hit, "plants": plant_hits, "plant_count": len(plants),
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "audit"))
    parser.add_argument("--cpu-cap", type=float, default=70)
    args = parser.parse_args()
    if args.stage == "audit":
        audit_pair()
    else:
        run_pair(args.cpu_cap)
