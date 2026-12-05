"""Audit exact-support maximizers and reverse-enumerate small trigram menus."""

from collections import Counter, defaultdict
import itertools
import math
import time

from replay import (SIZE, literal_score, readable_slice, separate_books, table_counts)
from screen import BULK, LANGUAGE, OUT, ROOT, pin, read, utc, write
from support import Capped, COUNT_CUTOFF, ERROR, Trail

REPLAY_CAP = 30


def enumerate_reverse(clean, prefix, terminal_cpu_limit=REPLAY_CAP):
    start_time = time.process_time()
    suffix = clean[prefix:]
    constraints = Counter(suffix[i:i + 3] for i in range(len(suffix) - 2))
    incoming = defaultdict(list)
    for edge in constraints:
        incoming[edge[1:]].append(edge)
    reversed_suffix = list(reversed(suffix[-2:]))
    visits = 0

    def trace(remaining):
        nonlocal visits
        visits += 1
        if visits % 2048 == 0 and time.process_time() - start_time > terminal_cpu_limit:
            raise Capped("independent reverse CPU cap")
        current_pair = reversed_suffix[-1] + reversed_suffix[-2]
        if remaining == 0:
            if current_pair == suffix[:2]:
                candidate = clean[:prefix] + "".join(reversed(reversed_suffix))
                if candidate != clean:
                    yield candidate
            return
        for edge in incoming.get(current_pair, ()):
            if constraints[edge]:
                constraints[edge] -= 1
                reversed_suffix.append(edge[0])
                yield from trace(remaining - 1)
                reversed_suffix.pop()
                constraints[edge] += 1

    yield from trace(len(suffix) - 2)


def tiny_check():
    code = {"A": 0, "B": 1}

    def weight(quad):
        a, b, c, d = quad
        return 3 * a + 15 * (a == d) + 10 * (b == c) - 7 * b * d

    def value(text):
        return sum(weight(text[i:i + 4]) for i in range(len(text) - 3))

    total, mobile, winners = 0, 0, 0
    for sequence in itertools.product("AB", repeat=9):
        body = "".join(sequence)
        original = tuple(map(code.__getitem__, body))
        trail = Trail(original, weight, prefix=1, tail=5)
        try:
            n, whole, tail = trail.search(*trail.root)
            exhaustive = [tuple(map(code.__getitem__, text)) for text in enumerate_reverse(body, 1)]
            assert n == len(exhaustive)
            if n:
                mobile += 1
                for mode, got in enumerate((whole, tail)):
                    lane = slice(0, None) if mode == 0 else slice(-5, None)
                    assert max(value(text[lane]) for text in exhaustive) == got + trail.constant[mode]
                    assert value(trail.witness(mode)[lane]) == got + trail.constant[mode]
                    winners += 1
            total += 1
        finally:
            trail.close()
    return {"roots": total, "mobile": mobile, "maxima": winners}


def ranking(rows):
    results = defaultdict(Counter)
    for row in rows:
        lang = tuple(SIZE).index(LANGUAGE[row["source"]])
        prefix = f"{row['source']}/{row['width']}"
        for arm, menu in row["menus"].items():
            if menu["status"] != "complete":
                continue
            for index, method in enumerate(("whole", "tail")):
                scalar = row["clean"][index][lang]
                other = max(v[index][lang] for v in menu["scores"])
                label = "win" if scalar > other else "tie" if scalar == other else "loss"
                results[f"{prefix}/{arm}/{method}"][label] += 1
    return results


def validate_witness(root, arm, mode, judge, cuts):
    language = LANGUAGE[root["source"]]
    known = tuple(SIZE).index(language)
    original, alternative = root["text"], arm["witness"]
    assert alternative != original and len(alternative) == len(original)
    assert alternative[:26] == original[:26] and alternative[-2:] == original[-2:]
    assert all(table_counts(alternative, k) == table_counts(original, k) for k in (1, 2, 3))
    assert judge(alternative)[mode][known] == arm["score"]
    assert arm["score"] <= arm["upper"] <= arm["score"] + 2.00001 * ERROR
    assert arm["sampled_max"] == max(
        row[mode][known] for row in root["menus"]["trigram"]["scores"]
    )
    cut = cuts[language][str(root["width"])][mode]
    assert arm["decision"] == ("crossing" if arm["score"] >= cut else "below" if arm["upper"] < cut else "unknown")


def exact_frequency(summary, rows):
    cells, full = defaultdict(list), []
    for row in rows:
        if "pass_count" not in row.get("enumeration", {}):
            continue
        key = row["id"].rsplit("/", 1)[0]
        cell = []
        for lane, count in zip(row["modes"], row["enumeration"]["pass_count"]):
            q = count / row["support"]
            p64 = -math.expm1(64 * math.log1p(-q)) if q < 1 else 1.0
            assert not (lane["decision"] == "below" and count)
            assert not (lane["decision"] == "crossing" and not count)
            cell.append([count, p64])
        cells[key].append((cell, row))
        full.append((cell, row))
    cells["all_eligible_low_support"] = full
    for key, group in cells.items():
        cell_stats = {}
        for mode, method in enumerate(("whole", "tail")):
            probs = [r[mode][1] for r, _ in group]
            expected = math.fsum(probs)
            observed = 0
            for _, row in group:
                language = LANGUAGE[row["id"].split("/")[0]]
                length = row["id"].split("/")[1]
                observed += row["modes"][mode]["sampled_max"] >= summary["cutoffs"][language][length][mode]
            cell_stats[method] = {"expected_accepts64": expected,
                                  "observed_accepts64": observed,
                                  "q64_range": [min(probs), max(probs)],
                                  "finite_zero": sum(p == 0 for p in probs),
                                  "finite_one": sum(p == 1 for p in probs)}
        summary["frequency"][key] = {"roots": len(group), "modes": cell_stats}


def reverse_audit(selected, by_id, score, cuts):
    audited = []
    for result in selected:
        root = by_id[result["id"]]
        lang = LANGUAGE[root["source"]]
        index = tuple(SIZE).index(lang)
        cutoff = cuts[lang][str(root["width"])]
        start = time.process_time()
        scores_max = [-math.inf, -math.inf]
        n, passed = 0, [0, 0]
        try:
            for alternative in enumerate_reverse(root["text"], 24):
                n += 1
                scores = score(alternative)
                for mode in range(2):
                    value = scores[mode][index]
                    scores_max[mode] = max(scores_max[mode], value)
                    passed[mode] += value >= cutoff[mode]
        except Capped:
            audited.append({"id": result["id"], "status": "capped", "leaf_count": n})
            continue
        assert n == result["support"]
        if result["status"] == "complete":
            for value, witness in zip(scores_max, result["modes"]):
                assert witness["score"] <= value <= witness["upper"]
            if "pass_count" in result.get("enumeration", {}):
                assert result["enumeration"]["pass_count"] == passed
        audited.append({"id": result["id"], "status": "complete", "leaves": n,
                        "true_maximum": scores_max, "pass_count": passed,
                        "cpu_seconds": time.process_time() - start})
    return audited


def main():
    start = time.perf_counter()
    if not (OUT / "support_seal_0.json").exists() or not (OUT / "support_seal_1.json").exists():
        raise RuntimeError("Need both sealed support shards")
    freeze_path = OUT / "support_freeze.json"
    freeze_pin = pin(freeze_path)
    for relative, expected in read(freeze_path)["code"].items():
        assert pin(ROOT / relative) == expected
    bulk = read(BULK / "primary_scores.json.gz")
    ranks = ranking(bulk["rows"])
    primary_by_id = {row["id"]: row for row in bulk["rows"]}
    assert len(primary_by_id) == 144
    books = separate_books()
    evaluator, _ = literal_score(books)
    limits = bulk["cutoffs"]
    roots, review = [], []
    for shard in range(2):
        receipt = read(OUT / f"support_seal_{shard}.json")
        assert freeze_pin == receipt["freeze"]
        path = BULK / f"trigram_support_{shard}.json.gz"
        assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
        roots.extend(read(path))
    assert {row["id"] for row in roots} == set(primary_by_id) and len(roots) == 144
    roots.sort(key=lambda result: result["id"])
    by_status, cells, metrics = Counter(), defaultdict(Counter), defaultdict(list)
    already = 0
    for result in roots:
        by_status[result["status"]] += 1
        cell = result["id"].rsplit("/", 1)[0]
        cells[cell][result["status"]] += 1
        if result["status"] != "complete":
            continue
        root = primary_by_id[result["id"]]
        n, at = root["root"]
        opening = readable_slice(books[root["source"]][n], at, 24)
        shown = set()
        primary_menu = root["menus"]["trigram"]
        reviewed_primary = {primary_menu["offers"][pick["slot"]] for pick in primary_menu["selected"]}
        for index, answer in enumerate(result["modes"]):
            validate_witness(root, answer, index, evaluator, limits)
            method = ("whole", "tail")[index]
            cells[cell][f"{method}_{answer['decision']}"] += 1
            metrics[method].append(answer["score"] - answer["sampled_max"])
            if answer["witness"] not in shown:
                if answer["witness"] in reviewed_primary:
                    already += 1
                else:
                    review.append({"id": f"{len(review) + 1:03d}", "root": result["id"],
                                   "opening": opening, "continuation": answer["witness"][24:]})
            shown.add(answer["witness"])
        if result.get("enumeration", {}).get("status") == "capped":
            cells[cell]["frequency_capped"] += 1
        elif "pass_count" in result.get("enumeration", {}):
            cells[cell]["frequency_complete"] += 1
        elif result["support"] <= COUNT_CUTOFF:
            raise AssertionError("Missing enumeration status")

    summary = {"utc": utc(), "roots": 144, "statuses": by_status, "cells": cells,
               "tiny": tiny_check(), "review_unique_new": len(review),
               "review_in_primary": already, "cutoffs": limits, "frequency": {},
               "strict_primary_ranks": ranks, "witness_minus_sampled_max": {
                   key: {"minimum": min(values), "maximum": max(values),
                         "positive": sum(v > 0 for v in values)}
                   for key, values in metrics.items()
               }}
    exact_frequency(summary, roots)
    subset = sorted(roots, key=lambda row: (row["support"], row["id"]))[:12]
    summary["independent_reverse"] = reverse_audit(subset, primary_by_id, evaluator, limits)
    summary["cpu_seconds_shards"] = math.fsum(row["cpu_seconds"] for row in roots)
    review_path = BULK / "support_review.json.gz"
    write(review_path, review)
    summary["bulk"] = {str(review_path.relative_to(ROOT)): pin(review_path)}
    summary["wall_seconds"] = time.perf_counter() - start
    write(OUT / "support_replay.json", summary)


if __name__ == "__main__":
    main()
