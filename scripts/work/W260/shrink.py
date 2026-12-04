"""Remove sites outside a complete first-return certificate and replay it."""

import argparse
from hashlib import sha256
from pathlib import Path
import resource
from time import process_time

from bounds import READER_SET, inverse
from physical import READERS, certify, cycle_canonical, forward_ranks, graph_from_decks
from run import OUT, freeze, payload, save


HEADER = "Follow-up 8 — Delete irrelevant sites without changing a certificate"


def cycle_count(row):
    seen = set()
    count = 0
    for site in range(len(row)):
        if site in seen:
            continue
        count += 1
        while site not in seen:
            seen.add(site)
            site = row[site]
    return count


def project_row(row, kept, names):
    projected = [None] * len(kept)
    for old in kept:
        end = row[old]
        while end not in kept:
            end = row[end]
        projected[names[old]] = names[end]
    return tuple(projected)


def relocate(mask, names):
    return sum(1 << new for old, new in names.items() if mask & (1 << old))


def compress(cycle, actions, lag):
    original_initial, original_graph = graph_from_decks(actions, cycle=cycle)
    moves = tuple(inverse(tuple(row)) for row in actions)
    exits = {move[reader] for reader, move in zip(READERS, moves)}
    if lag:
        assert lag == forward_ranks(original_initial, original_graph)[0]
    used = 0
    for state in original_graph:
        used |= state
    original_n = len(actions[0])
    retained = set(READERS) | set(cycle) | exits | {site for site in range(original_n) if used & (1 << site)}
    while len(retained) < 5:
        retained.add(next(site for site in range(original_n) if site not in retained))
    names = {reader: reader for reader in READERS}
    new_nonreaders = sorted(set(range(len(retained))) - READER_SET)
    names.update(zip(sorted(retained - READER_SET), new_nonreaders))
    new_cycle = cycle_canonical(tuple(names[site] for site in cycle))
    new_moves = tuple(project_row(row, retained, names) for row in moves)
    for old, new in zip(moves, new_moves):
        if cycle_count(old) == 1:
            assert cycle_count(new) == 1
    assert tuple(new[reader] for new, reader in zip(new_moves, READERS)) == tuple(
        names[old[reader]] for old, reader in zip(moves, READERS))
    new_actions = tuple(inverse(row) for row in new_moves)
    initial, graph = graph_from_decks(new_actions, cycle=new_cycle)
    assert initial == relocate(original_initial, names)
    assert graph == {relocate(site, names): tuple(relocate(edge, names) for edge in edges)
                     for site, edges in original_graph.items()}
    proof = certify(new_actions, lag, initial, graph)
    return {"original_n": original_n, "retained_n": len(retained), "retained_sites": sorted(retained),
            "kept_site_names": names, "original_support_states": len(original_graph), "cycle": new_cycle,
            "lag": lag, "proof": proof}


def corpus():
    for n in range(6, 9):
        rec = payload(OUT / f"N{n}.json")["witnesses"]
        for root, values in rec.items():
            for lag, item in values.items():
                if lag != "0":
                    yield f"N{n}:{root}:{lag}", tuple(map(int, root)), item["actions"], int(lag)
    for root, rec in payload(OUT / "HIGH_N9.json")["maximum_certificates"].items():
        yield f"N9:{root}:{rec['lag']}", tuple(map(int, root)), rec["actions"], rec["lag"]
    constructed = payload(OUT / "CONSTRUCT.json")["results"]
    for n, value in constructed["sizes"].items():
        witness = value["witness"]
        yield f"construct:N{n}", tuple(witness["cycle"]), witness["actions"], witness["lag"]
    connected = constructed["connected_extension"]
    cycle, first, third = connected["final_key"]
    cycle = tuple(cycle)
    undo = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    moves = first, tuple(undo.get(site, site) for site in first), third
    yield "connected:N48", cycle, tuple(inverse(row) for row in moves), 46
    for n in (5, 6):
        saved = payload(OUT / f"LOOPS_N{n}.json")["results"]["witnesses"]
        for label, item in saved.items():
            yield f"N{n}:{label}", tuple(item["cycle"]), item["actions"], 0


def run():
    stats = {}
    endpoint = None
    for label, cycle, actions, lag in corpus():
        result = compress(cycle, actions, lag)
        stats[label] = {key: value for key, value in result.items() if key != "proof"}
        if label == "connected:N48":
            endpoint = result
    assert endpoint is not None and endpoint["retained_n"] < 48
    pair_reset_caps = {1: 15, 2: 57, 3: 99}
    universals = {e: 3 + 4 * e + 9 + 6 * (3 * e) + reset for e, reset in pair_reset_caps.items()}
    assert max(universals.values()) == 177
    return {"finite_certificate_site_caps": universals, "cases": stats, "connected_endpoint": endpoint}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 30)
    inputs = [Path(__file__), OUT / "HIGH_N9.json", OUT / "CONSTRUCT.json", OUT / "LOOPS_N5.json",
              OUT / "LOOPS_N6.json", *(OUT / f"N{n}.json" for n in range(6, 9))]
    protocol["followup_code_and_inputs"] = {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}
    if args.stage == "freeze":
        save("SHRINK_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "SHRINK_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    started = process_time()
    save("SHRINK.json", {"utc_start": args.utc, "results": run(), "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
