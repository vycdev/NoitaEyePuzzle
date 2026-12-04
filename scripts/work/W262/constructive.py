"""Decide and certify binary feasibility via ordinary string periods."""

import json
from itertools import product
from time import perf_counter, process_time

from localize import intervals
from replay import pairwise_periods, verify
from screen import OUT, load_atlas, write_report
from solver import check_limit


def prefix_table(word):
    borders = [0] * len(word)
    for i in range(1, len(word)):
        length = borders[i - 1]
        while length and word[i] != word[length]:
            length = borders[length - 1]
        borders[i] = length + (word[i] == word[length])
    return borders


def ordinary_periods(word):
    if not word:
        return ()
    borders = prefix_table(word)
    periods = []
    border = borders[-1]
    while border:
        periods.append(len(word) - border)
        border = borders[border - 1]
    periods.append(len(word))
    return tuple(periods)


def ordinary_binary_image(word):
    """The construction of Halava, Harju and Ilie, Theorem 1 and §4."""
    if not word:
        return ()
    n = len(word)
    step = ordinary_periods(word)[0]
    if step == n:
        return (0,) + (1,) * (n - 1)
    repetitions, remainder = divmod(n, step)
    if repetitions >= 2:
        prefix = ordinary_binary_image(word[:step + remainder])
        return prefix[:step] * repetitions + prefix[:remainder]

    overlap = ordinary_binary_image(word[:remainder])
    bridge = (1,) * (step - remainder - 1)
    for bit in (0, 1):
        block = overlap + bridge + (bit,)
        least = ordinary_periods(block)[0]
        if least == step or step % least != 0:
            return block + overlap
    raise AssertionError(("no primitive extension", word))


def component_word(length, positive):
    """Use graph traversals over the required ordinary-period edges."""
    neighbors = [[] for _ in range(length)]
    for p in positive:
        for i in range(length - p):
            neighbors[i].append(i + p)
            neighbors[i + p].append(i)
    labels = [None] * length
    for start in range(length):
        if labels[start] is not None:
            continue
        labels[start] = start
        stack = [start]
        while stack:
            for neighbor in neighbors[stack.pop()]:
                if labels[neighbor] is None:
                    labels[neighbor] = start
                    stack.append(neighbor)
    return labels


def binary_certificate(n, periods, deadline):
    check_limit(deadline)
    structural = component_word(n - 1, periods)
    actual = ordinary_periods(structural)
    forced = sorted(set(actual) - set(periods))
    if forced:
        result = {"status": "UNSAT", "proof": forced[0]}
    else:
        assert actual == periods
        derivative = ordinary_binary_image(structural)
        assert ordinary_periods(derivative) == actual
        bits = [0]
        for bit in derivative:
            bits.append(bits[-1] ^ bit)
        result = {"status": "SAT", "bits": "".join(map(str, bits))}
    verify(n, periods, result, deadline)
    return result


def qualify(deadline):
    totals = {"binary_words": 0, "required_last_sets": 0, "sets_checked": 0}
    for n in range(1, 13):
        oracle = {pairwise_periods((0,) + tail) for tail in product((0, 1), repeat=n - 1)}
        candidates = set()
        if 2 <= n <= 10:
            candidates = {tuple(p for p, flag in enumerate(flags, 1) if flag) + (n - 1,)
                          for flags in product((0, 1), repeat=n - 2)}
        for periods in sorted(oracle | candidates):
            assert (binary_certificate(n, periods, deadline)["status"] == "SAT") == (periods in oracle)
        totals["binary_words"] += 1 << (n - 1)
        totals["required_last_sets"] += len(candidates)
        totals["sets_checked"] += len(oracle | candidates)
    return totals


def main():
    start = perf_counter()
    cpu = process_time()
    qualification = qualify(cpu + 90)
    entries, _ = load_atlas()
    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    overlap = json.loads((OUT / "overlap.json").read_text(encoding="utf-8"))
    localized = json.loads((OUT / "localization.json").read_text(encoding="utf-8"))
    length_by_id = {entry["id"]: len(entry["signature"]) for entry in entries}
    cases = {"eye": primary["targets"]}
    for kind, report in (("iid", primary), ("overlap", overlap)):
        cases[kind] = [row for packet in report["controls"] for row in packet["slots"]]
    compared = {}
    eye_certificates = []
    for kind, rows in cases.items():
        ready = 0
        for row in rows:
            deadline = process_time() + 2
            result = binary_certificate(length_by_id[row["id"]], tuple(row["periods"]), deadline)
            assert result["status"] == row["status"]
            ready += 1
            if kind == "eye":
                eye_certificates.append({"id": row["id"], **result})
        compared[kind] = ready

    crop_checks = 0
    for entry, row in zip(entries, localized["rows"]):
        assert entry["id"] == row["id"] and not row["unresolved"]
        bad = {(failure["start"], failure["end"]) for failure in row["failures"]}
        word = entry["signature"]
        deadline = process_time() + 90
        for left, right in intervals(len(word)):
            if right - left == len(word):
                continue
            periods = pairwise_periods(word[left:right])
            result = binary_certificate(right - left, periods, deadline)
            assert (result["status"] == "UNSAT") == ((left, right) in bad)
            crop_checks += 1
    report = {"qualification": qualification, "compared": compared, "proper_crops": crop_checks,
              "eye_certificates": eye_certificates, "cpu_seconds": process_time() - cpu,
              "wall_seconds": perf_counter() - start}
    write_report("constructive.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
