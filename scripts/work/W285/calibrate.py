"""Re-run the complete quota selector on panel count-preserving relabelings."""

import hashlib
import itertools
import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from dataclasses import replace

from census import PANEL_PAIRS, RESULTS, SIGN_MENU, census
from follow285 import BIN
from replay285 import physical, physical_buckets


PANELS = ("E4", "W4", "E5")


def fast_quotas(groups, n, target, seconds=5):
    executable = [str(BIN / "unrestricted"), "quotas"]
    lengths = " ".join(str(len(group)) for group in groups)
    if seconds <= 0:
        return {"complete": False, "reason": "remaining budget", "cpu_seconds": 0}
    packet = [f"{n} {target} {lengths} {seconds:.6f}"]
    packet.extend(" ".join(map(str, edge)) for group in groups for edge in group)
    try:
        completed = subprocess.run(executable, input="\n".join(packet) + "\n", text=True, check=True,
                                   capture_output=True, timeout=max(12, 3 * seconds + 5))
    except subprocess.TimeoutExpired:
        return {"complete": False, "reason": "wall watchdog", "cpu_seconds": seconds}
    return json.loads(completed.stdout)


def policy_oracle(groups, n, target):
    good = set()
    for selected in itertools.combinations(range(n), target):
        labels = set(selected)
        choices = []
        for group in groups:
            broken = [i for i, (a, b, odd) in enumerate(group) if ((a in labels) ^ (b in labels)) != odd]
            if len(broken) > 1:
                break
            choices.append(broken or range(-1, len(group)))
        else:
            good.update(itertools.product(*choices))
    return len(good)


def qualification():
    cases = []
    for seed in range(28600, 28632):
        rng = random.Random(seed)
        n = 6 + seed % 5
        groups = []
        for _ in range(3):
            entries = []
            for _ in range(rng.randrange(1, 7)):
                a, b, odd = rng.randrange(n), rng.randrange(n), rng.randrange(2)
                entries.append((a, b, odd))
                if rng.randrange(4) == 0:
                    entries.append((b, a, odd))
            groups.append(entries)
        target = (n + 1) // 2
        checked = fast_quotas(groups, n, target)
        expected = policy_oracle(groups, n, target)
        assert checked["complete"] and checked["fit"] == expected
        cases.append({"seed": seed, "n": n, "menu": (len(groups[0]) + 1) * (len(groups[1]) + 1) * (len(groups[2]) + 1),
                      "feasible": expected})
    assert 0 < sum(case["feasible"] > 0 for case in cases) < len(cases)
    return cases


def label_pools(cells):
    tables = {}
    prefixes = {}
    for panel in PANELS:
        body = [glyph for (name, _), glyph in sorted(cells.items()) if name == panel]
        pinned = set(body[:24])
        counts = Counter(body)
        classes = defaultdict(list)
        for glyph in range(83):
            if glyph not in pinned:
                classes[counts[glyph]].append(glyph)
        tables[panel] = sorted(classes.items())
        prefixes[panel] = {"pinned": sorted(pinned), "exchange_classes": {k: len(v) for k, v in tables[panel]}}
    return tables, prefixes


def matched_draw(pools, rng):
    mapping = {}
    for panel in PANELS:
        relabel = list(range(83))
        for _, cls in pools[panel]:
            swapped = list(cls)
            rng.shuffle(swapped)
            for label, alias in zip(cls, swapped):
                relabel[label] = alias
        assert sorted(relabel) == list(range(83))
        mapping[panel] = relabel
    return mapping


def new_buckets(old, mapping):
    return tuple(tuple(replace(edge, labels=tuple(mapping[cell[0]][glyph]
                                                  for cell, glyph in zip(edge.coordinates, edge.labels)))
                       for edge in bucket) for bucket in old)


def quota_groups(buckets, signs):
    phase = dict(zip(PANELS, signs))
    return [[(*edge.labels, phase[a] ^ phase[b]) for edge in bucket]
            for (a, b), bucket in zip(PANEL_PAIRS, buckets)]


def fits(buckets, budget):
    counts = []
    for signs in SIGN_MENU:
        decision = fast_quotas(quota_groups(buckets, signs), 83, 42, min(5, budget["native"]))
        budget["native"] -= decision["cpu_seconds"]
        counts.append(decision["fit"] if decision["complete"] else None)
    return counts


def primary_counts(table):
    if not all(row["complete"] for row in table):
        return None
    return [sum(counts[2] for counts in row["by_deletion_mask"]) for row in table]


def follow_cpu(trim):
    with (RESULTS / f"cut_trim{trim}.json").open() as handle:
        cut = json.load(handle)
    return sum(case.get(k, {}).get("cpu_seconds", 0)
               for case in cut["cases"] for k in ("minimum", "verification", "unrestricted"))


def calibrate():
    started = time.monotonic()
    checks = qualification()
    print(f"Native quota selector agreed on {len(checks)} synthetic packets", flush=True)
    cells, legs = physical.physical_labels(), physical.leg_pairs()
    original = {trim: physical_buckets(legs, cells, trim) for trim in (0, 4)}
    budgets = {}
    observed = {}
    for trim in original:
        eye = json.loads((RESULTS / f"eye_trim{trim}.json").read_text())
        replay = json.loads((RESULTS / f"replay_trim{trim}.json").read_text())
        consumed = eye["cpu_seconds"] + replay["cpu_seconds"] + follow_cpu(trim)
        if trim == 4:
            endpoints = json.loads((RESULTS / "endpoints.json").read_text())
            consumed += endpoints["cpu_seconds"]
        budgets[trim] = {"native": min(150, 0.3 * (900 - consumed)), "replay": 0.7 * (900 - consumed)}
        counts = fits(original[trim], budgets[trim])
        assert counts == primary_counts(eye["census"])
        observed[trim] = counts

    gauge = random.Random(28581)
    common = []
    for _ in range(3):
        names = list(range(83))
        gauge.shuffle(names)
        mapping = dict.fromkeys(PANELS, names)
        current = {trim: fits(new_buckets(arm, mapping), budgets[trim]) for trim, arm in original.items()}
        assert current == observed
        common.append(current)

    pools, pins = label_pools(cells)
    rng = random.Random(28580)
    draws = []
    audited = []
    for ticket in range(199):
        mapping = matched_draw(pools, rng)
        row = {"draw": ticket, "permutation_sha256": hashlib.sha256(
            bytes(label for panel in PANELS for label in mapping[panel])).hexdigest()}
        counts = {}
        for trim, arm in original.items():
            changed = new_buckets(arm, mapping)
            counts[trim] = fits(changed, budgets[trim])
            if ticket < 2:
                before = time.process_time()
                confirm = census(changed, cap=max(0, budgets[trim]["replay"] / (2 - ticket)))
                spent = time.process_time() - before
                budgets[trim]["replay"] -= spent
                replay_counts = primary_counts(confirm)
                if replay_counts is not None and None not in counts[trim]:
                    assert replay_counts == counts[trim]
                audited.append({"draw": ticket, "trim": trim, "verified": replay_counts is not None and
                                None not in counts[trim], "counts": replay_counts, "cpu_seconds": spent})
        row["counts"] = counts
        draws.append(row)
        if any(None in values for values in counts.values()):
            break
        if ticket in (1, 49, 99, 149, 198):
            print(f"Completed matched draws {ticket + 1}/199", flush=True)

    complete = (len(draws) == 199 and all(None not in values for row in draws for values in row["counts"].values())
                and len(audited) == 4 and all(row["verified"] for row in audited))
    payload = {"complete": complete, "observed": observed, "pools": pins,
               "qualification": checks, "common_controls": common, "independent_replays": audited,
               "draws": draws, "budgets_remaining": budgets,
               "wall_seconds": time.monotonic() - started}
    if complete:
        scores = [tuple(sum(row["counts"][trim]) for trim in (0, 4)) for row in draws]
        eye_score = tuple(sum(observed[trim]) for trim in (0, 4))
        at_least = sum(score >= eye_score for score in scores)
        payload.update({"scores": [{"rank": score, "draws": count} for score, count in sorted(Counter(scores).items())],
                        "eye_score": eye_score, "at_least_observed": at_least, "inclusive_tail": (1 + at_least) / 200})
    (RESULTS / "calibration.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in payload.items() if key not in {"draws", "qualification", "scores"}}))


if __name__ == "__main__":
    calibrate()
