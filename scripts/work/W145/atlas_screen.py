"""Seal chart feasibility across all reported-fault/candidate-correction pairs."""

from collections import Counter
from hashlib import sha256
from time import process_time

from screen import JOIN_LIMITS, decision
from settings import GENERATED, digest, menu, read_json, write_json

CPU_LIMIT = 280


def restricted_setup(windows, chart):
    used = sorted({glyph for window in windows for glyph in window["glyphs"]})
    positions = {glyph: i for i, glyph in enumerate(used)}
    rows = tuple(
        (positions[left], name, positions[right])
        for window in windows
        for left, name, right in zip(window["glyphs"], window["names"], window["glyphs"][1:])
    )
    correction_menu = menu({"chart": chart, "windows": windows})
    return used, positions, rows, correction_menu


def chart_restrictions(group, deadline):
    chart = next(iter(group["charts"].values()))
    p = len(chart)
    used, positions, rows, corrections = restricted_setup(group["windows"], chart)
    lookup, indexed, reports = {}, [], {}

    def record(values):
        existing = lookup.get(values)
        if existing is not None:
            return existing
        trial = decision(tuple((values[s], name, values[t]) for s, name, t in rows),
                         p, deadline, JOIN_LIMITS)
        trial.pop("nodes", None)
        trial.pop("components", None)
        position = len(indexed)
        lookup[values] = position
        indexed.append(trial)
        return position

    for tag, chart in sorted(group["charts"].items()):
        unchanged = tuple(chart[glyph] for glyph in used)
        results = [record(unchanged)]
        for used_glyph, unseen_glyph in corrections[1:]:
            i = positions[used_glyph]
            amended = unchanged[:i] + (chart[unseen_glyph],) + unchanged[i + 1:]
            results.append(record(amended))
        reports[tag] = results
    return {"menu": corrections, "charts": reports, "restrictions": indexed}


def run(public, deadline):
    reports, counts = {}, Counter()
    for tag, group in sorted(public["packets"].items()):
        result = chart_restrictions(group, deadline)
        reports[tag] = result
        counts["fault_correction_pairs"] += sum(len(indices) for indices in result["charts"].values())
        counts["reported_faults"] += len(result["charts"])
        counts.update(trial["status"] for trial in result["restrictions"])
    return {"public_sha256": digest(public), "packets": reports, "counts": dict(counts)}


def main():
    start = process_time()
    public = read_json(GENERATED / "atlas_public.json")
    result = run(public, start + CPU_LIMIT)
    result["cpu_seconds"] = process_time() - start
    path = GENERATED / "atlas_seal.json"
    write_json(path, result)
    print(f"{result['counts']} in {result['cpu_seconds']:.3f} CPU s")
    print(f"sealed atlas {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
