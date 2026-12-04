"""Exhaust the N11 lag-52 template at N12/N13 and verify its large extensions."""

import argparse
from hashlib import sha256
from pathlib import Path
import resource
import subprocess
from time import process_time

from construct import actions_of, connected_extension, insertions, key_of, verify
from physical import READERS
from run import GENERATED, OUT, freeze, payload, save
from tail import verify as check_tail
from templates import children_seconds, parse, representative_rows


HEADER = "Follow-up 15 — Complete and extend the new N11 lag-52 template"


def start_template():
    n11 = payload(OUT / "NINE_CHAIN_N11.json")["maximum_certificates"]
    highest = max(item["lag"] for item in n11.values())
    selected = min(cut for cut, item in n11.items() if item["lag"] == highest)
    witness = n11[selected]
    key = key_of(witness["cycle"], witness["actions"])
    assert witness["lag"] == 52
    moves = actions_of(key)
    exits = tuple(move[reader] for reader, move in zip(READERS, moves))
    p0 = {site: moves[0][site] for site in (*exits, *READERS[:2])}
    p2 = {site: moves[2][site] for site in (*exits, READERS[2])}
    return key[0], exits, p0, p2


def run(n, cap):
    start = process_time() + children_seconds()
    cycle, exits, first, third = start_template()
    reps, free = representative_rows(n, first, third, cycle)
    matrix = GENERATED / f"NEW_MAX_N{n}_MENU.txt"
    with matrix.open("x") as handle:
        print(n, *cycle, file=handle)
        print(*(third.get(site, -1) for site in range(n)), file=handle)
        for row, weight in reps.items():
            print(weight, *row, file=handle)
    packet = GENERATED / f"NEW_MAX_N{n}.txt"
    with matrix.open() as search_menu, packet.open("x") as handle:
        subprocess.run([GENERATED / "templates"], stdin=search_menu, stdout=handle, check=True)
    result = parse(packet, cycle, exits, first, third, reps)
    maximum = result["maximum"]
    assert maximum >= 52
    witness = result["witnesses"][maximum]
    checked_tail = check_tail(tuple(tuple(row) for row in witness["actions"]), cycle, witness["longest_live"])
    assert checked_tail is not None
    cpu = process_time() + children_seconds() - start
    assert cpu <= cap
    return {"cycle": cycle, "exits": exits, "first_partial": first, "third_partial": third, "free_sites": free,
            "verified_tail": checked_tail, "cpu_seconds": cpu, **result,
            "packet_sha256": sha256(packet.read_bytes()).hexdigest()}


def extend():
    candidates = []
    for key, row in payload(OUT / "NINE_CHAIN_N11.json")["maximum_certificates"].items():
        candidates.append((11, key, key_of(row["cycle"], row["actions"]), row))
    for n in (12, 13):
        path = OUT / f"NEW_MAX_N{n}.json"
        if path.exists():
            result = payload(path)
            row = result["witnesses"][str(result["maximum"])]
            candidates.append((n, "template", key_of(result["cycle"], row["actions"]), row))
    maximum = max(row["lag"] for _, _, _, row in candidates)
    notes = {}
    for n, label, key, row in candidates:
        if row["lag"] != maximum:
            continue
        record = verify(key, maximum)
        check_tail(tuple(tuple(action) for action in record["actions"]), key[0], record["longest_live"])
        connected = connected_extension(key, record)
        certified_sizes = []
        while len(key[1]) < 48:
            key = next(insertions(key))
            added = verify(key, maximum)
            assert added["graph"] == record["graph"]
            certified_sizes.append(len(key[1]))
        notes[f"N{n}:{label}"] = {"fixed_sizes": certified_sizes, "connected": connected, "base": record}
    return {"maximum": maximum, "earliest_attaining_size": min(n for n, _, _, row in candidates if row["lag"] == maximum),
            "extensions": notes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N12", "N13", "extend"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 250)
    inputs = [Path(__file__), Path(__file__).with_name("templates.py"), Path(__file__).with_name("templates.cpp"),
              Path(__file__).with_name("tail.py"), OUT / "NINE_CHAIN_N11.json"]
    protocol["followup_sources"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}
    if args.stage == "freeze":
        save("NEW_MAX_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "NEW_MAX_FREEZE.json")["protocol"] == protocol
    cap = {"N12": 50, "N13": 180, "extend": 20}[args.stage]
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    if args.stage == "extend":
        started = process_time()
        save("NEW_MAX_EXTENSION.json", {"utc_start": args.utc, **extend(), "cpu_seconds": process_time() - started})
    else:
        save(f"NEW_MAX_{args.stage}.json", {"utc_start": args.utc, **run(int(args.stage[1:]), cap)})


if __name__ == "__main__":
    main()
