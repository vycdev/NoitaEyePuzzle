"""Allocate W4 prefix supply from detected copy coordinates alone."""

from statistics import mean
from time import process_time

import cp1876_pilot as pilot
from ctw1873_practice import copy_letters, random_prefixes, seed
from ft1578_runtime import awake, pin, read, write
from se1731_panel import checked, confirm_pushed

QUOTAS = (600, 480)
STARTS = 12
CONTROLS = 20
TIME_LIMIT = 1200


def prefix_masks(lengths, windows):
    offsets = [sum(lengths[:m]) for m in range(len(lengths))]
    linked = [[0] * n for n in lengths]
    for m, i, other, j, width in windows:
        for t in range(width):
            linked[m][i+t] |= 1 << (offsets[other] + j+t)
            linked[other][j+t] |= 1 << (offsets[m] + i+t)
    supplied, offered = [], []
    for offset, edges in zip(offsets, linked, strict=True):
        reach = [0]
        for edge in edges:
            reach.append(reach[-1] | edge)
        offered.append(reach)
        supplied.append([((1 << k) - 1) << offset for k in range(len(edges) + 1)])
    return supplied, offered


def any_bits(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def allocate(lengths, windows, quota):
    """Keep the best fixed-start greedy climb over two-prefix reallocations."""
    supplied, offered = prefix_masks(lengths, windows)
    pairs = [(a, b) for a in range(len(lengths)) for b in range(a + 1, len(lengths))]
    best = None
    for index in range(STARTS):
        cuts = random_prefixes(lengths, quota, seed(f"N{quota}", f"cp1876/allocation/{index}"))
        score = (any_bits(m[k] for m, k in zip(offered, cuts, strict=True)) &
                 ~any_bits(m[k] for m, k in zip(supplied, cuts, strict=True))).bit_count()
        while True:
            better, move = score, None
            for a, b in pairs:
                known = any_bits(supplied[m][k] for m, k in enumerate(cuts) if m not in (a, b))
                targets = any_bits(offered[m][k] for m, k in enumerate(cuts) if m not in (a, b))
                total = cuts[a] + cuts[b]
                low, high = max(1, total - lengths[b]), min(lengths[a], total - 1)
                for ka in range(low, high + 1):
                    kb = total - ka
                    value = ((targets | offered[a][ka] | offered[b][kb]) &
                             ~(known | supplied[a][ka] | supplied[b][kb])).bit_count()
                    if value > better:
                        better, move = value, (a, b, ka, kb)
            if move is None:
                break
            a, b, ka, kb = move
            cuts[a], cuts[b] = ka, kb
            score = better
        candidate = score, tuple(cuts)
        if best is None or (-score, tuple(cuts)) < (-best[0], best[1]):
            best = candidate
    return best


def plan(tag, lengths, windows, quota):
    value, cuts = allocate(lengths, windows, quota)
    random = [random_prefixes(lengths, quota, seed(tag, f"cp1876/random/N{quota}/{i}"))
              for i in range(CONTROLS)]
    return dict(quota=quota, optimal_local_cuts=cuts, predicted_added=value, random_cuts=random)


def apply(text, windows, cuts):
    assert all(1 <= k <= len(row) for k, row in zip(cuts, text, strict=True))
    crib = [row[:k] + [None] * (len(row)-k) for row, k in zip(text, cuts, strict=True)]
    tied, added, contested, conflict = copy_letters(crib, windows)
    wrong = sum(text[m][i] != x for m, i, x in added)
    return crib, tied, dict(added=len(added), wrong=wrong, contested=len(contested),
                            supplied_conflicts=len(conflict))


def freeze():
    protocol = pilot.checkpoint("ALLOCATION_RULE", status="FROZEN_BEFORE_MEASUREMENT",
        code=pin(pilot.ROOT / "scripts/cp1876_allocate.py"), prior_draw=pin(pilot.PREVIOUS / "ctw1873_DRAW_RULE.json"),
        quotas=QUOTAS, stage1_protocol=pin(pilot.receipt("PROTOCOL")), start_count=STARTS, random_count=CONTROLS,
        stages=("Plan with trimmed offsets only", "Record allocations", "Regenerate synthetic texts and grade each allocation"),
        objective="Count distinct unsupplied cells with at least one supplied window twin. "
                  "Scan every redistribution of the same combined quota across each pair of messages. "
                  "Take the first largest improvement in ascending message pair and proposed first cut order. "
                  "Repeat until no pair can improve. Pick the best of 12 starts, breaking ties lexicographically.",
        starts="1873 prefix draw with tag N<quota> and purpose cp1876/allocation/<0-based start>",
        random="20 separate 1873 prefix draws per deck/quota with purpose cp1876/random/N<quota>/<0-based trial>",
        cap_awake_seconds=TIME_LIMIT)
    commit = pilot.push("Freeze the step 1876 ciphertext-only copy allocation",
                        [pilot.receipt("ALLOCATION_RULE"), pilot.ROOT / "scripts/cp1876_allocate.py"])
    assert confirm_pushed(pilot.receipt("ALLOCATION_RULE")) == commit
    return protocol


def stage2():
    started = process_time()
    protocol = read(pilot.receipt("ALLOCATION_RULE"))
    commit = confirm_pushed(pilot.receipt("ALLOCATION_RULE"))
    assert pin(pilot.ROOT / "scripts/cp1876_allocate.py") == protocol["code"]
    pilot.begin("STAGE2", protocol_commit=commit, cap_awake_seconds=TIME_LIMIT)
    end = awake() + min(TIME_LIMIT, pilot.remaining() - pilot.AWAKE_RESERVE)
    plans, geometry = {}, {}
    for tag in pilot.TAGS:
        packet = read(checked(pilot.input_pin(tag, "untied")))
        windows = read(checked(pilot.input_pin(tag, "windows")))["trimmed"]
        lengths = list(map(len, packet["ciphertext"]))
        geometry[tag] = windows
        plans[tag] = {str(n): plan(tag, lengths, windows, n) for n in QUOTAS}
    assert awake() < end
    write(pilot.local("inputs", "allocation-plan.json"), plans)
    grades = {}
    for tag, selected in plans.items():
        windows = geometry[tag]
        _, key = pilot.replay_1873(tag)
        text = key["plaintext"]
        grades[tag] = {}
        for n, entry in selected.items():
            primary = apply(text, windows, entry["optimal_local_cuts"])[2]
            assert primary["added"] <= entry["predicted_added"]
            random = [apply(text, windows, cuts)[2] for cuts in entry["random_cuts"]]
            gains = [primary["added"] - r["added"] for r in random]
            grades[tag][n] = dict(entry, chosen=primary, random=random,
                                  random_mean=mean(r["added"] for r in random), mean_gain=mean(gains),
                                  gain_range=[min(gains), max(gains)])
    assert awake() < end
    totals = {}
    for n in map(str, QUOTAS):
        rows = [grades[tag][n] for tag in pilot.TAGS]
        totals[n] = dict(mean_gain=mean(row["mean_gain"] for row in rows),
                         paired_gain_range=[min(row["gain_range"][0] for row in rows),
                                            max(row["gain_range"][1] for row in rows)],
                         deck_mean_gain_range=[min(row["mean_gain"] for row in rows),
                                               max(row["mean_gain"] for row in rows)],
                         chosen_added=[row["chosen"]["added"] for row in rows],
                         chosen_wrong=sum(row["chosen"]["wrong"] for row in rows),
                         random_wrong=sum(x["wrong"] for row in rows for x in row["random"]))
    cpu = process_time() - started
    pilot.checkpoint("STAGE2", status="COMPLETE", frozen_commit=commit, grades=grades, totals=totals,
                     cpu_seconds=round(cpu, 6), plan=pin(pilot.local("inputs", "allocation-plan.json")))


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["freeze"]:
        freeze()
    elif sys.argv[1:] == ["run"]:
        stage2()
    else:
        raise ValueError("Use freeze or run")
