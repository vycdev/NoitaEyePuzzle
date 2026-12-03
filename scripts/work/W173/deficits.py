"""Exact support deficits for the four supplied W157 membership lists."""

from collections import Counter
from math import comb
import json
import resource
import time

from placement import BitOrbit, LENGTHS, MENU, LiteralOrbit, OUTPUT, eye_inputs, load_native, sha, stamp, write

CPU_CAP = 480


def minimum(native, literal, chosen, lower, upper):
    start_lower = lower
    while lower < upper:
        middle = (lower + upper) // 2
        if native.fits(chosen, middle) is None:
            lower = middle + 1
        else:
            upper = middle
    fitted = native.fits(chosen, lower)
    if fitted is None or fitted[0] != lower:
        raise ValueError("Threshold search did not return an exact minimum")
    if lower < start_lower:
        raise ValueError("Minimum below the verified lower endpoint")
    literal.replay(chosen, lower, fitted)
    if lower:
        literal.replay(chosen, lower - 1, None)
    return lower, fitted[1]


def qualify(library):
    checked = 0
    for length in (5, 8, 35, 37):
        for size in (1, 2, length // 2, length - 2, length):
            residue_set = {(length - 1 + x) % length for x in range(size)}
            ticks = [residue_set] * 4
            expected = min(length, size + 3)
            literal = LiteralOrbit(ticks, length)
            with BitOrbit(ticks, length, library) as native:
                observed, _ = minimum(native, literal, (0, 1, 2, 3), 0, length)
                if observed != expected:
                    raise ValueError("Exact circular-interval oracle disagrees")
                below = expected - 2
                if native.fits((0, 1, 2, 3), below) is not None:
                    raise ValueError("Control was accepted two below its floor")
                literal.replay((0, 1, 2, 3), below, None)
            checked += 1
    return checked


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + 5, CPU_CAP + 5))
    start, wall = time.process_time(), time.monotonic()
    library = load_native()
    checked = qualify(library)
    _, ticks, _ = eye_inputs()
    labels = sorted(ticks)
    indices = {label: n for n, label in enumerate(labels)}
    series = [ticks[label] for label in labels]
    path = OUTPUT / "primary.json"
    previous = json.loads(path.read_text())["rows"]
    rows = []
    for budgets, original in zip(MENU, previous):
        if tuple(original["budgets"]) != (10, *budgets):
            raise ValueError("Primary receipt unexpected split")
        for length, budget, row in zip(LENGTHS, budgets, original["groups"]):
            literal = LiteralOrbit(series, length)
            if row["quartets"] != comb(length, 4) or row["passing"] + len(row["conflicts"]) != row["quartets"]:
                raise ValueError("Primary result has incomplete quartet coverage")
            counts, strongest = Counter(), None
            worst = budget
            with BitOrbit(series, length, library) as native:
                for quartet in row["conflicts"]:
                    if time.process_time() - start >= CPU_CAP:
                        break
                    chosen = tuple(indices[label] for label in quartet)
                    required, origins = minimum(native, literal, chosen, budget + 1, length)
                    counts[required - budget] += 1
                    if required > worst:
                        strongest = {"quartet": quartet, "origins": origins, "minimum": required}
                        worst = required
            complete = sum(counts.values()) == len(row["conflicts"])
            result = {"budgets": budgets, "length": length, "budget": budget, "checked": sum(counts.values()),
                      "complete": complete, "histogram": dict(sorted(counts.items())),
                      "max_quartet_minimum": worst if complete else None, "strongest": strongest}
            rows.append(result)
            print("deficits", json.dumps(result), flush=True)
            if not complete:
                break
        if not rows[-1]["complete"]:
            break
    write(OUTPUT / "deficits.json", {"utc": stamp(), "interval_controls": checked, "rows": rows,
                                     "primary_sha256": sha(path), "source_sha256": sha(__file__),
                                     "cpu_seconds": time.process_time() - start,
                                     "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
