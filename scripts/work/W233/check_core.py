"""Check every slope and one-type deletion of the compact common core."""

import argparse
from collections import Counter
from itertools import combinations
import os
import resource
import subprocess
from time import monotonic

from composition_witness import composed
from w233 import (GENERATED, HERE, IDS, MENU, RESULTS, Budget, Native, Packet,
                  eye_menu, input_csv, menu_slopes, read, save, validate_chart)

NATIVE = GENERATED / "core_check"


def chart_from_output(line, packet):
    kind, ident, family, source, *numbers = line.split()
    assert (kind, ident, family) == ("W", "core", "AGL") and source in ("P", "F")
    fields = list(map(int, numbers))
    slopes, size, labels, coordinates = fields[:4], fields[4], fields[5::2], fields[6::2]
    assert len(labels) == len(coordinates) == size
    lookup = dict(zip(labels, coordinates))
    unused = iter(sorted(set(range(83)) - set(coordinates)))
    chart = [lookup[j] if j in lookup else next(unused) for j in range(83)]
    params = {}
    for i, a in zip(IDS, slopes):
        rows = packet.physical[i]
        b = (chart[rows[0][1]] - a * chart[rows[0][0]]) % 83 if rows else 0
        params[i] = a, b
    result = {"chart": chart, "params": params}
    validate_chart(packet, (), result)
    return result


def direct(packet, begin, end, budget, binary, full=False):
    payload = [(begin, end)]
    for m in IDS:
        pairs = sorted(set(packet.physical[m]))
        payload.append((len(pairs),))
        payload.extend(pairs)
    tokens = "\n".join(" ".join(map(str, row)) for row in payload) + "\n"
    cap = min(90, budget.remaining - 2)
    if cap < 0.1:
        raise TimeoutError("core stamp CPU cap")
    args = [str(binary), str(cap)] + (["full"] if full else [])
    command = subprocess.run(args, input=tokens, text=True, capture_output=True,
                             preexec_fn=Native.watchdog(cap + 1))
    if command.returncode:
        raise RuntimeError(f"core direct exit {command.returncode}: {command.stderr}")
    census, *witness = command.stdout.splitlines()
    kind, *raw = census.split()
    assert kind == "C"
    stop, inconsistencies, coincidences, exhausted, unverified, sat, *caps = map(int, raw)
    assert begin <= stop <= end
    assert stop - begin == inconsistencies + coincidences + exhausted + unverified + sat
    assert len(caps) == unverified and all(begin <= k < stop for k in caps)
    assert len(witness) == sat <= 1
    chart = chart_from_output(witness[0], packet) if witness else None
    if chart:
        assert not full or composed(chart)
        assert tuple(chart["params"][i][0] for i in IDS) == menu_slopes(stop - 1, 83, True)
    return stop, (inconsistencies, coincidences, exhausted), caps, chart


def projected_menu(core, completed, bad_paths, supplied_anchors=()):
    result = Counter()
    unknown = []
    for depth in (2, 3):
        for branch in combinations(range(94), depth):
            chosen = set(branch)
            if not all(chosen & set(trail) for trail in bad_paths):
                continue
            if supplied_anchors:
                assert sum(not chosen.intersection(tri) for tri in supplied_anchors) >= 2
            cuts = chosen & core
            assert len(cuts) <= 1
            wanted = next(iter(cuts), -1)
            if wanted in completed:
                result[str(depth)] += 1
            else:
                unknown.append(branch)
    return result, unknown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--conditional", action="store_true", help="replay using the separate composition anchors")
    mode.add_argument("--full", action="store_true", help="also apply the intercept identity")
    args = parser.parse_args()
    budget = Budget(args.cpu)
    then = monotonic()
    expected, groups, _, _, _, _, meta = eye_menu()
    csv, digest = input_csv()
    assert csv == expected.physical and digest == meta["csv_sha256"]
    certificate = ("full_relation_core.json" if args.full else
                   "conditional_core.json" if args.conditional else "minimal_core.json")
    primary = read(RESULTS / certificate)
    if "verified" not in primary:
        assert not (args.conditional or args.full)
        primary = {"verified": read(RESULTS / "common_core.json")["cores"][0]}
    support = set(primary["verified"]["rows"])
    external = tuple(map(tuple, primary["verified"]["anchors"])) if args.conditional or args.full else ()
    assert all(tri in meta["composition_anchors"] for tri in external)
    output = "full_relation_direct" if args.full else "conditional_direct" if args.conditional else "core_direct"
    binary = GENERATED / "core_full_check" if args.full else NATIVE
    assert all(not support.intersection(pair) for pair in groups)
    assert primary["verified"]["raw_arrows"] == [list(expected.types[j]) for j in sorted(support)]
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "core_check.cpp"), "-o", str(binary)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(30))
    receipt = {"input": meta, "checked_support": sorted(support), "checks": [],
               "external_anchors": external}
    decisions = set()

    def write():
        cover, unknown = projected_menu(support, decisions, meta["bad_type_paths"], external)
        receipt.update(replayed_registered_branches=cover, remaining_registered_branches=unknown,
                       cpu_seconds=budget.used, wall_seconds=monotonic() - then)
        save(output, receipt)

    for cut in (-1, *sorted(support)):
        kept = support - {cut}
        anchors = ([tri for tri in external if cut not in tri] if external else
                   [tri for tri in meta["composition_anchors"] if set(tri) <= kept])[:2]
        assert len(anchors) == 2
        physical = {i: [(x, y) for x, y in csv[i] if expected.by_arrow[i, x, y] in kept] for i in IDS}
        packet = Packet(83, physical)
        assert {expected.types[j] for j in kept} == set(packet.types)
        entry = {"cut": cut, "next": 0, "counts": [0, 0, 0], "caps": [], "anchors": anchors}
        receipt["checks"].append(entry)
        while entry["next"] < MENU and budget.remaining > 2.2:
            begin = entry["next"]
            end = min(begin + 65536, MENU)
            stop, stats, caps, chart = direct(packet, begin, end, budget, binary, args.full)
            entry["next"] = stop
            entry["counts"] = [a + b for a, b in zip(entry["counts"], stats)]
            entry["caps"].extend(caps)
            if chart:
                entry["witness"] = chart
                entry["physical_replay"] = validate_chart(expected, set(range(94)) - kept, chart)
            if chart or stop < end:
                break
        if sum(entry["counts"]) == MENU:
            assert entry["next"] == MENU and not entry["caps"]
            decisions.add(cut)
        write()
        print("core direct cut", cut, entry["next"], "of", MENU, "CPU", round(budget.used, 3), flush=True)
        if entry["next"] < MENU or "witness" in entry:
            break
    print(receipt["replayed_registered_branches"], "child peak RSS",
          resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)


if __name__ == "__main__":
    main()
