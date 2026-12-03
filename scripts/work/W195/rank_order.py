"""Synthetic-only calibration of W195's shared-rank-order screen."""

import argparse
import json
import math
import time

import numpy as np
from scipy.stats import rankdata

from audit import EDGES, OUT, literal_mapping, physical_words
from order_stress import CELLS, independent_packet, shaped_packet
from plant_audit import SETTINGS, assert_truth, chart_indices, check_decision, reference_panels
from screen import BACK, BANKS, CYCLE, GLYPH_BANK, MENU, TOL
from screen import decision, grade_truth, rank_map, read_eye, rng_for, shuffled_counts, write_receipt


PROFILES = CELLS[0], CELLS[1], CELLS[3]
CASE_COUNT = 24


def unit(values):
    centered = values - values.mean(axis=-1, keepdims=True)
    norm = np.linalg.norm(centered, axis=-1, keepdims=True)
    return np.divide(centered, norm, out=np.zeros_like(centered), where=norm != 0)


def midranks(counts):
    return np.concatenate([unit(rankdata(counts[..., bank], axis=-1)) for bank in BANKS], axis=-1)


def rank_training(train):
    first = train[:, None, BANKS[0]]
    second = train[:, 28 + BACK]
    walk = (first + second)[:, :, CYCLE]
    third = train[:, None, None, BANKS[2]]
    pair = (first * second).sum(axis=-1)
    score = np.broadcast_to(pair[:, :, None, None], walk.shape).copy()
    score[..., 1:] += np.cumsum(walk[..., :-1] * third, axis=-1)
    score[..., :-1] += np.cumsum((walk[..., 1:] * third)[..., ::-1], axis=-1)[..., ::-1]
    return np.take_along_axis(score, BACK[None, None, :, :], axis=-1)


def choose(packets, capture_ties=False):
    results = []
    for start in range(0, len(packets), 16):
        counts = packets[start:start + 16]
        train = midranks(counts[:, :6, :].sum(axis=1))
        heldout = midranks(counts[:, 6:, :])
        scores = rank_training(train).reshape(-1, MENU)
        ties = scores >= scores.max(axis=1, keepdims=True) - TOL
        indices = ties.argmax(axis=1)
        settings = np.column_stack(np.unravel_index(indices, (28,) * 3))
        maps = rank_map(settings)
        rows = np.arange(len(counts))[:, None]
        total = np.zeros((len(counts), 28))
        np.add.at(total, (rows, maps), train)
        peer_count = 2 - (maps == settings[:, 2, None])
        predictions = (total[rows, maps] - train) / peer_count
        normalized = np.concatenate([unit(predictions[:, bank]) for bank in BANKS], axis=1)
        gains = np.einsum("bg,bhg->bh", normalized, heldout)
        for i, setting in enumerate(settings):
            row = {
                "setting": setting.tolist(), "train_rank_score": float(scores[i, indices[i]]),
                "panel_gains": gains[i].tolist(), "gain": float(gains[i].sum()),
            }
            if capture_ties:
                tied = np.flatnonzero(ties[i])
                coordinates = np.column_stack(np.unravel_index(tied, (28,) * 3))
                row["ties"] = coordinates.tolist()
                row["tied_maps"] = len(np.unique(rank_map(coordinates), axis=0))
            results.append(row)
    return results


def pinned_controls(panels, case, anchors):
    rng = rng_for(21, case)
    output = np.broadcast_to(panels, (399, *panels.shape)).copy()
    for bank in BANKS:
        free = np.setdiff1d(np.arange(bank.start, bank.stop), anchors)
        source = rng.permuted(np.broadcast_to(free, (399, len(free))), axis=-1)
        output[:, :, free] = np.take_along_axis(panels[None, :, :], source[:, None, :], axis=-1)
    return output


def run_rank(cpu_cap, pinned=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    tapes = tuple(GLYPH_BANK[word] for word in words)
    anchors = sorted({pre for pre, tape in zip(predecessors, tapes, strict=True)
                      if GLYPH_BANK[pre] == tape[0]})
    assert anchors == [1, 11, 49]
    rows = []
    for shared in (True, False):
        for name, training, holdout, _ in PROFILES:
            cases = []
            stage = 18 if shared else 19
            for case in range(CASE_COUNT):
                if time.process_time() - cpu0 > cpu_cap:
                    break
                panels, truth = shaped_packet(predecessors, tapes, training, holdout, shared, case, stage)
                selected = choose(panels[None, :, :], capture_ties=True)[0]
                if pinned:
                    controls = pinned_controls(panels, case, anchors)
                else:
                    controls = shuffled_counts(panels, rng_for(20, case), global_charts=True)
                cases.append({"case": case, "selected": selected, "decision": decision(selected, choose(controls)),
                              "truth_grade": grade_truth(selected, truth)})
            if cases:
                rows.append({"name": name, "shared": shared, "training": training,
                             "holdout": holdout, "cases": cases})
                print(f"{name}, shared={shared}: {len(cases)} cases, "
                      f"{time.process_time() - cpu0:.1f} CPU seconds", flush=True)
    write_receipt("rank_pinned.json" if pinned else "rank_order.json", {
        "cells": rows, "capped": sum(len(row["cases"]) for row in rows) != 6 * CASE_COUNT,
        "pinned_labels": anchors if pinned else [],
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


def literal_unit(values):
    mean = math.fsum(values) / len(values)
    centered = [value - mean for value in values]
    norm = math.sqrt(math.fsum(value * value for value in centered))
    return [value / norm if norm else 0. for value in centered]


def literal_ranks(values):
    table = {}
    left = 0
    for value in sorted(set(values)):
        count = values.count(value)
        table[value] = left + (count - 1) / 2
        left += count
    return literal_unit([table[value] for value in values])


def literal_training(panels):
    counts = [sum(column) for column in zip(*panels[:6], strict=True)]
    return [v for a, b in zip(EDGES[:-1], EDGES[1:], strict=True) for v in literal_ranks(counts[a:b])]


def literal_gains(panels, train, setting):
    mapping = literal_mapping(setting)
    spans = tuple(zip(EDGES[:-1], EDGES[1:], strict=True))
    glyph_for_rank = [{mapping[g]: g for g in range(a, b)} for a, b in spans]
    predicted = []
    for i, (a, b) in enumerate(spans):
        rank_values = []
        for g in range(a, b):
            r = mapping[g]
            peers = [train[lookup[r]] for j, lookup in enumerate(glyph_for_rank) if i != j and r in lookup]
            rank_values.append(math.fsum(peers) / len(peers))
        predicted.append(literal_unit(rank_values))
    return [math.fsum(x * y for (a, b), pred in zip(spans, predicted, strict=True)
                     for x, y in zip(literal_ranks(panel[a:b]), pred, strict=True)) for panel in panels[6:]]


def literal_select(train, indices):
    """Direct bank gathers, independent of the omitted-position prefix sums."""
    i2, i3 = indices
    trained = np.column_stack((train, np.zeros(len(train))))
    results = []
    for start in range(0, len(trained), 8):
        chunk = trained[start:start + 8]
        one = chunk[:, None, :28]
        two, three = chunk[:, i2], chunk[:, i3]
        scores = ((two + three) * one + two * three).sum(axis=-1)
        near = scores >= scores.max(axis=1, keepdims=True) - TOL
        for score, tied in zip(scores, near, strict=True):
            keys = np.flatnonzero(tied)
            results.append((float(score[keys[0]]), [SETTINGS[k] for k in keys]))
    return results


def pinned_replay(panels, case, anchors):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([19520261203, 21, case])))
    source_to_destination = np.tile(np.arange(83), (399, 1))
    for a, b in zip(EDGES[:-1], EDGES[1:], strict=True):
        movable = [g for g in range(a, b) if g not in anchors]
        mapped = rng.permuted(np.tile(movable, (399, 1)), axis=-1)
        for i, source_row in enumerate(mapped):
            source_to_destination[i, source_row] = movable
    result = []
    for relabeling in source_to_destination:
        assert all(relabeling[g] == g for g in anchors)
        packet = np.zeros((9, 83), dtype=np.int16)
        packet[:, relabeling] = panels
        result.append(packet.tolist())
    return result


def audit_rank(cpu_cap, pinned=False):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    full_words = physical_words()
    indices = chart_indices()
    prior = json.loads((OUT / "rank_order.json").read_text())["cells"]
    if pinned:
        cells = json.loads((OUT / "rank_pinned.json").read_text())["cells"]
        anchors = sorted({raw[24] for raw in full_words if any(
            lo <= raw[24] < hi and lo <= raw[25] < hi
            for lo, hi in zip(EDGES[:-1], EDGES[1:], strict=True))})
        assert anchors == [1, 11, 49]
    else:
        cells = prior
    cases = 0
    audits = []
    error = 0.
    capped = False
    for original, cell in zip(prior, cells):
        assert original["name"] == cell["name"] and original["shared"] == cell["shared"]
        shared = cell["shared"]
        for row in cell["cases"]:
            if time.process_time() - cpu0 > cpu_cap:
                capped = True
                break
            case = row["case"]
            if pinned:
                original_row = original["cases"][case]
                assert row["selected"] == original_row["selected"]
                assert row["truth_grade"] == original_row["truth_grade"]
            panels, truth = independent_packet(full_words, cell["training"], cell["holdout"],
                                               shared, case, 18 if shared else 19)
            obs = row["selected"]
            assert_truth(row, truth)
            check_decision(row)
            training = literal_training(panels)
            holdout = literal_gains(panels, training, obs["setting"])
            error = max(error, *(abs(a - b) for a, b in zip(holdout, obs["panel_gains"], strict=True)))
            cases += 1
            if case == 0 and (not pinned or not shared or cell["name"] == "stationary"):
                if pinned:
                    controls = pinned_replay(panels, case, anchors)
                else:
                    controls = reference_panels(panels, True, 20, case).tolist()
                panel_tables = [panels, *controls]
                fits = [literal_training(packet) for packet in panel_tables]
                settings = literal_select(fits, indices)
                largest, tied = settings[0]
                assert obs["ties"] == [list(s) for s in tied]
                assert abs(largest - obs["train_rank_score"]) < TOL
                scores = [math.fsum(literal_gains(packet, train, ties[0]))
                          for packet, train, (_, ties) in zip(panel_tables, fits, settings, strict=True)]
                hits = sum(score >= scores[0] - TOL for score in scores[1:])
                assert hits == row["decision"]["upper_hits"]
                assert np.allclose(np.quantile(scores[1:], [0, .05, .5, .95, 1]),
                                   row["decision"]["null_quantiles"], atol=TOL, rtol=0)
                audits.append([cell["name"], shared, hits])
        if capped:
            break
    assert error < TOL
    write_receipt("rank_pinned_audit.json" if pinned else "rank_audit.json", {
        "whole_menu_replays": audits, "cases": cases, "maximum_score_error": error, "capped": capped,
        "cpu_seconds": time.process_time() - cpu0, "wall_seconds": time.perf_counter() - wall0,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "audit", "pinned-run", "pinned-audit"))
    parser.add_argument("--cpu-cap", type=float)
    args = parser.parse_args()
    pinned = args.stage.startswith("pinned")
    if args.stage.endswith("run"):
        run_rank(args.cpu_cap or (110 if pinned else 199), pinned=pinned)
    else:
        audit_rank(args.cpu_cap or (32 if pinned else 64), pinned=pinned)
