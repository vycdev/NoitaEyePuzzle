"""Check that post-switch tails already start inside a finite pair chain."""

import argparse
from hashlib import sha256
from pathlib import Path
import resource
from time import process_time

from bounds import READER_SET, inverse, pair_heights
from physical import READERS
from run import OUT, freeze, payload, save
from shrink import corpus
from two_sided import uniform_caps


HEADER = "Follow-up 11 — Check the post-switch tail more tightly"


def verify(actions, root, longest_live):
    n = len(actions[0])
    moves = tuple(inverse(row) for row in actions)
    exits = tuple(move[reader] for reader, move in zip(READERS, moves))
    if len(set(exits)) != 3:
        return None
    heights = pair_heights(moves, set(exits))
    marks = [None] * n
    for mark, site in enumerate(root):
        marks[site] = mark
    last_use = [-1] * 3
    state = None
    previous = None
    cutoff = len(longest_live)
    for t, letter in enumerate(map(int, longest_live)):
        chosen = marks[READERS[letter]]
        assert chosen is not None
        updated = [marks[source] for source in actions[letter]]
        switching = -1 not in last_use and chosen == min(range(3), key=last_use.__getitem__)
        last_use[chosen] = t
        covering = min(last_use) >= 0 and state is None
        if switching or covering:
            cutoff = t + 1
            latest = set(sorted(range(3), key=last_use.__getitem__)[-2:])
            previous = frozenset(site for site, mark in enumerate(marks) if mark in latest)
            state = frozenset(site for site, mark in enumerate(updated) if mark in latest)
            assert previous in heights and heights[previous] is not None
        marks = updated
    tail = len(longest_live) - cutoff
    if state is None or not state & READER_SET:
        assert tail == 0
        return {"tail": 0, "pair_rank": 0, "previous_pair_rank": int(state is not None)}
    assert state in heights and heights[previous] == heights[state] + 1
    assert tail <= heights[state] <= 8
    return {"tail": tail, "pair_rank": heights[state], "previous_pair_rank": heights[previous]}


def data():
    for label, root, actions, lag in corpus():
        if not lag:
            continue
        if label == "connected:N48":
            item = payload(OUT / "CONSTRUCT.json")["results"]["sizes"]["14"]["witness"]
        elif label.startswith("construct:"):
            n = label.split(":")[1][1:]
            item = payload(OUT / "CONSTRUCT.json")["results"]["sizes"][n]["witness"]
        elif label.startswith("N9:"):
            item = payload(OUT / "HIGH_N9.json")["maximum_certificates"][label.split(":")[1]]
        else:
            size, cycle, rank = label.split(":")
            item = payload(OUT / f"{size}.json")["witnesses"][cycle][rank]
        yield label, tuple(tuple(row) for row in actions), root, item["longest_live"]
    for n in (12, 13):
        for source in (8, 10, 12):
            path = OUT / f"TEMPLATE_N{n}_S{source}.json"
            if path.exists():
                row = payload(path)
                maximum = row["witnesses"][str(row["maximum"])]
                yield path.stem, tuple(tuple(row) for row in maximum["actions"]), tuple(row["cycle"]), maximum["longest_live"]


def run():
    caps = uniform_caps()
    caps["finite_lag_caps"][3] = 11 + caps["largest_chain_capacity"] + 8 + 1
    assert max(caps["finite_lag_caps"].values()) == 79
    cases = {}
    for label, actions, root, word in data():
        measurement = verify(actions, root, word)
        if measurement is not None:
            assert len(word) + 1 <= 79
            cases[label] = measurement
    return {"finite_lag_caps": caps["finite_lag_caps"], "cases": cases,
            "longest_observed_final_tail": max(row["tail"] for row in cases.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 15)
    paths = [Path(__file__), Path(__file__).with_name("shrink.py"), Path(__file__).with_name("two_sided.py")]
    protocol["followup_code_and_inputs"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in paths}
    if args.stage == "freeze":
        save("TAIL_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "TAIL_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    start = process_time()
    save("TAIL.json", {"utc_start": args.utc, "results": run(), "cpu_seconds": process_time() - start})


if __name__ == "__main__":
    main()
