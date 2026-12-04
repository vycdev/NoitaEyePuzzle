"""Extend the frozen orbit census and independently check fork-reversal symmetry."""

import argparse
from pathlib import Path
import resource
from time import process_time

from physical import cycle_canonical, graph_from_decks, outside_renamings, relabel, trace
from run import OUT, freeze, orbit_menu, payload, run, save


SWAP_LETTERS = str.maketrans("01", "10")
HEADER = "Follow-up 1 — Exact N7 and N8 menus and a fork-reversal check"


def reversal(n, receipt):
    start = process_time()
    names = list(range(n))
    names[0], names[2] = names[2], names[0]
    orbits = orbit_menu(n)
    reps = {member: cycle for cycle, members in orbits.items() for member in members}
    outcomes = receipt["representatives"]
    checks = {}
    count_traces = 0
    for label, saved in receipt["witnesses"].items():
        a, b, c = map(int, label)
        changed = cycle_canonical((names[a], names[c], names[b]))
        if n > 5:
            changed = reps[changed]
        key = "".join(map(str, changed))
        assert outcomes[label]["lag_counts"] == outcomes[key]["lag_counts"]
        checks[label] = key
        for row in saved.values():
            ordered = row["actions"][1], row["actions"][0], row["actions"][2]
            actions = tuple(relabel(action, names) for action in ordered)
            transformed_cycle = cycle_canonical((names[a], names[c], names[b]))
            _, graph = graph_from_decks(actions, cycle=transformed_cycle)
            assert len(graph) == len(row["graph"])
            for previous in row["traces"]:
                current = trace(actions, previous["word"].translate(SWAP_LETTERS))
                assert current["emissions"] == [(names[right], names[left]) for left, right in previous["emissions"]]
                count_traces += 1
    assert all(checks[checks[label]] == label for label in checks)
    return {"orbit_map": checks, "physical_transformed_traces": count_traces,
            "cpu_seconds": process_time() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N7", "N8", "check"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 1000)
    from hashlib import sha256
    protocol["followup_code_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    if args.stage == "freeze":
        save("EXTEND_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "EXTEND_FREEZE.json")["protocol"] == protocol
    if args.stage == "check":
        resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
        sizes = [n for n in range(5, 9) if (OUT / f"N{n}.json").exists()]
        save("REVERSAL.json", {"utc_start": args.utc, "sizes": {
            n: reversal(n, payload(OUT / f"N{n}.json")) for n in sizes}})
        return
    n = int(args.stage[1:])
    cap = 70 if n == 7 else 930
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    save(f"N{n}.json", run(n, 128, args.utc, cap))


if __name__ == "__main__":
    main()
