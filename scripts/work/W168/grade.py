"""Grade sealed packets and independently replay every true encoder and decision."""

import argparse
import itertools
import math
import time
import unicodedata
from collections import Counter, defaultdict

from common import BOOK, GENERATED, LABELS, RESULTS, WIDTHS, digest, dump, load, utc

ARMS = ("insertion", "contextual", "drift")
ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def independent_runes():
    raw = BOOK.read_text(encoding="utf-8-sig")
    raw = unicodedata.normalize("NFC", unicodedata.normalize("NFC", raw).upper())
    lines = raw.splitlines()
    start = next(index for index, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "))
    text_by_rune = defaultdict(list)
    physical_starts = defaultdict(list)
    rune = 0
    skip_title = False
    offset = 0
    for line in lines[start + 1:]:
        stripped = line.rstrip()
        if stripped.startswith("RUNE ") and stripped.endswith(".") and set(stripped[5:-1]) <= set("IVXL"):
            rune += 1
            if rune == 42:
                break
            skip_title = True
            offset = 0
            continue
        if rune == 0:
            continue
        words = ["".join(chars) for letters, chars in itertools.groupby(line, ALPHABET.__contains__) if letters]
        if not words:
            continue
        if skip_title:
            skip_title = False
            continue
        physical_starts[rune].append(offset)
        text_by_rune[rune].extend(words)
        offset += sum(len(word) + 1 for word in words)
    return {rune: " ".join(words) for rune, words in text_by_rune.items()}, physical_starts


def independent_menu(runes):
    counts = Counter()
    for rune in range(1, 11):
        text = runes[rune]
        counts.update(text[start:start + 2] for start in range(len(text) - 1))
    by_rank = sorted(((count, key) for key, count in counts.items()), key=lambda pair: (-pair[0], pair[1]))
    return [key for _, key in by_rank[:19]]


def replay_body(body, arm, chart, reserve, tags, swaps, heldout):
    text = body["text"]
    cipher = body["glyphs"][arm]
    forward_swap = dict(itertools.chain(swaps, ((b, a) for a, b in swaps))) if arm == "drift" and heldout else {}
    clean = [forward_swap.get(label, label) for label in cipher]
    decoded = {label: letter for letter, bank in chart.items() for label in bank}
    positions = [position for position, glyph in enumerate(clean) if glyph not in reserve]
    expected_marks = dict(body["markers"]["contextual" if arm == "contextual" else "insertion"])
    assert positions == body["positions"][arm]
    assert "".join(decoded[clean[i]] for i in positions) == text
    assert all(left != right for left, right in zip(cipher, cipher[1:]))
    assert len(cipher) == len(text) + len(expected_marks)
    assert positions[0] == 0 and positions[-1] == len(cipher) - 1
    assert all(right - left in (1, 2) for left, right in zip(positions, positions[1:]))
    observed_marks = {i: clean[left + 1] for i, (left, right) in enumerate(zip(positions, positions[1:]))
                      if right - left == 2}
    assert observed_marks == expected_marks
    if arm == "contextual":
        assert all(gap > 0 and text[gap - 1:gap + 1] in tags and glyph == tags[text[gap - 1:gap + 1]]
                   for gap, glyph in observed_marks.items())
    rings = {letter: itertools.cycle(bank) for letter, bank in chart.items()}
    encoded = []
    for index, char in enumerate(text):
        encoded.append(next(rings[char]))
        if index in expected_marks:
            encoded.append(expected_marks[index])
    assert [forward_swap.get(label, label) for label in encoded] == cipher
    return set(range(len(cipher))) - set(positions)


def check_full_maps(answers, training, holdout):
    runes, starts = independent_runes()
    contexts = independent_menu(runes)
    assert contexts == training["contexts"]
    held = {record["id"]: record["bodies"] for record in holdout["packets"]}
    pairs = {packet["pair"]: packet for packet in answers["pairs"]}
    windows = {record["id"]: record["cribs"] for record in training["packets"]}
    occupied = defaultdict(list)
    true_positions = {}
    counts = Counter()
    for pair, packet in pairs.items():
        chart = packet["chart"]
        reserve = set(packet["reserve"])
        assert {letter: len(bank) for letter, bank in chart.items()} == WIDTHS
        assert sorted(list(itertools.chain.from_iterable(chart.values())) + list(reserve)) == list(LABELS)
        assert sorted(packet["context_tags"]) == sorted(contexts)
        assert set(packet["context_tags"].values()) == reserve
        assert len({glyph for swap in packet["swaps"] for glyph in swap}) == 8
        assert all(left in reserve and right not in reserve for left, right in packet["swaps"])
        for body in packet["bodies"]:
            rune, start, stop = body["location"]
            assert 11 <= rune <= 41 and start in starts[rune]
            assert runes[rune][start:stop] == body["text"]
            assert 120 <= stop - start <= 128
            assert stop == len(runes[rune]) or runes[rune][stop] == " "
            assert all(right <= start or stop <= left for left, right in occupied[rune])
            occupied[rune].append((start, stop))
            assert 1 <= body["attempt"] <= 64
            assert len(body["gaps"]) == len(body["context_gaps"])
            assert [i for i, _ in body["markers"]["insertion"]] == body["gaps"]
            assert [i for i, _ in body["markers"]["contextual"]] == body["context_gaps"]
            counts["source_windows"] += 1
    for ident, (pair, arm) in answers["ids"].items():
        packet = pairs[pair]
        chart = packet["chart"]
        reserve = set(packet["reserve"])
        by_body = defaultdict(list)
        for window in windows[ident]:
            by_body[window["body"]].append(window)
        assert set(by_body) == set(range(4))
        for index, body in enumerate(packet["bodies"]):
            cipher = body["glyphs"][arm]
            marks = replay_body(body, arm, chart, reserve, packet["context_tags"], packet["swaps"], index >= 4)
            true_positions[ident, index] = marks
            counts["full_body_reencodes"] += 1
            counts["ciphertext_tokens"] += len(cipher)
            if index >= 4:
                assert held[ident][index - 4] == cipher
                continue
            for window in by_body[index]:
                first, last = window["start"], window["stop"] - 1
                positions = body["positions"][arm]
                assert first in positions and last in positions
                begin, end = positions.index(first), positions.index(last)
                text = body["text"]
                assert 0 < begin < end < len(text) - 1
                assert text[begin - 1] == " " and text[end + 1] == " "
                assert text[begin:end + 1] == window["text"]
                assert cipher[first:last + 1] == window["glyphs"]
                if training["seed"] == 168000 and len(by_body[index]) == 1:
                    assert sum(letter != " " for letter in window["text"]) == 24
                counts["training_spans_replayed"] += 1
    return counts, true_positions


def replay_decision(fit, decision, bodies):
    if fit["status"] != "complete":
        assert decision == {"status": "UNKNOWN", "qualified": False}
        return
    selected = set(fit["forced"])
    lengths = [len(body) for body in bodies]
    histograms = [Counter(body) for body in bodies]
    hits = [sum(histogram[label] for label in selected) for histogram in histograms]
    total = sum(lengths)
    target = (3 * (total - len(bodies))) / (28 * total)
    density = sum(hits) / total
    size_pass = fit["solutions"] > 0 and len(selected) >= 16
    in_band = abs(density - target) <= 0.04
    assert decision["hits"] == hits and decision["lengths"] == lengths
    assert math.isclose(target, decision["target"], abs_tol=1e-14)
    assert math.isclose(density, decision["density"], abs_tol=1e-14)
    assert decision["density_pass"] == in_band
    assert decision["without_context_veto"] == (size_pass and in_band)
    assert decision["qualified"] == (size_pass and in_band and fit["context_solutions"] == 0)


def verified_grade(prefix):
    start = utc()
    started = time.process_time()
    paths = {part: GENERATED / f"{prefix}_{part}.json"
             for part in ("training", "holdout", "answers", "fits", "sealed", "replay")}
    # Verify the seal against the solver outputs before opening the evaluator artifact.
    seal = load(paths["sealed"])
    assert seal["fits"] == digest(paths["fits"]) and seal["holdout"] == digest(paths["holdout"])
    fit_data = load(paths["fits"])
    assert fit_data["training"] == digest(paths["training"])
    audit = load(paths["replay"])
    assert audit["training"] == fit_data["training"]
    load_time = utc()
    assert load_time >= seal["end"]
    answers = load(paths["answers"])
    training = load(paths["training"])
    holdout = load(paths["holdout"])
    assert answers["book"] == digest(BOOK) == training["book"]
    assert answers["protocol"] == training["protocol"]
    counts, true_positions = check_full_maps(answers, training, holdout)
    pairs = {packet["pair"]: packet for packet in answers["pairs"]}
    fits = fit_data["fits"]
    held = {record["id"]: record["bodies"] for record in holdout["packets"]}
    cribs = {record["id"]: record["cribs"] for record in training["packets"]}
    receipt = {arm: [] for arm in ARMS}
    for ident, (pair, arm) in sorted(answers["ids"].items()):
        cipher = held[ident]
        fit = fits[ident]
        blind = seal["decisions"][ident]
        audit_status = audit["packets"][ident]["status"]
        replay_decision(fit, blind, cipher)
        row = {"id": ident, "pair": pair, "fit_status": fit["status"], "replay_status": audit_status,
               "nodes": fit["nodes"], "fit_cpu_seconds": fit["cpu_seconds"], "decision": blind}
        packet = pairs[pair]
        reserve = set(packet["reserve"])
        selected = set(fit.get("forced", []))
        visible_original = reserve.intersection(glyph for window in cribs[ident] for glyph in window["glyphs"])
        counts["classifications_replayed"] += 1
        if fit["status"] == "complete":
            assert fit["solutions"] > 0
            assert selected <= reserve <= set(fit["possible"])
            if arm == "contextual":
                assert fit["context_solutions"] > 0
            classified_markers = 0
            held_true = 0
            for body_index, body in enumerate(cipher, 4):
                true_marks = true_positions[ident, body_index]
                classified_markers += sum(body[index] in selected for index in true_marks)
                held_true += len(true_marks)
            row.update({
                "forced": fit["forced"], "possible": fit["possible"], "solutions": fit["solutions"],
                "context_solutions": fit["context_solutions"], "local_counts": fit["local_counts"],
                "true_visible_reserves": len(visible_original),
                "precision": len(selected & reserve) / len(selected) if selected else None,
                "recall": len(selected & reserve) / 19,
                "held_marker_positions": held_true, "held_marker_hits": classified_markers,
                "held_marker_coverage": classified_markers / held_true if held_true else None,
                "qualified_correct": bool(blind["qualified"] and audit_status == "match"
                                          and len(selected & reserve) >= 16
                                          and len(selected & reserve) * 5 >= len(selected) * 4),
            })
        receipt[arm].append(row)
    summary = {}
    for arm, rows in receipt.items():
        complete = [row for row in rows if row["fit_status"] == "complete"]
        summary[arm] = {
            "rows": len(rows),
            "complete": len(complete),
            "exact_replays": sum(row["replay_status"] == "match" for row in rows),
            "at_least_16": sum(len(row["forced"]) >= 16 for row in complete),
            "context_possible": sum(row["context_solutions"] > 0 for row in complete),
            "density_pass": sum(row["decision"]["density_pass"] for row in complete),
            "without_context_veto": sum(row["decision"]["without_context_veto"] for row in complete),
            "qualified": sum(row["decision"]["qualified"] for row in complete),
            "qualified_correct": sum(row["qualified_correct"] for row in complete),
        }
    unique_fit_time = fit_data["cpu_seconds"]
    output = {
        "start": start, "end": utc(), "answer_reveal": load_time, "protocol": training["protocol"],
        "book": training["book"], "inputs": {name: digest(path) for name, path in paths.items()},
        "source_windows": training["windows"], "generation_failures": training["failures"],
        "contexts": training["contexts"], "seed": training["seed"], "checks": dict(counts),
        "seconds": {"generate_cpu": training["generation_cpu_seconds"], "fit_cpu": unique_fit_time,
                    "replay_cpu": audit["cpu_seconds"], "seal_cpu": seal["cpu_seconds"],
                    "grade_cpu": time.process_time() - started},
        "summary": summary, "rows": receipt, "seal_time": seal["end"], "unique_inputs": fit_data["unique_inputs"],
    }
    dump(RESULTS / f"{prefix}.json", output)
    print(summary)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prefix", default="primary")
    verified_grade(cli.parse_args().prefix)
