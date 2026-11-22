"""Independently construct legal prefixes at the measured width-stop depths.

This audit follows the frozen pilot and never feeds the solver. It uses the
stronger condition that every update in the opening trie has its own row,
so there is no need for SAT or for the solver's recursive leaf reduction.
"""
from collections import defaultdict
from itertools import permutations
from math import perm

from fm1577_common import decrypt, encrypt, legal, read, write
from pr1597_runtime import OUT, WORK, checkpoint, setup
from rc1596_run import PACKETS


def prepare(packet, depth):
    observations = defaultdict(dict)
    for body, line in zip(packet["crib"], packet["ciphertext"], strict=True):
        for at, (letter, glyph) in enumerate(zip(body[:depth], line[:depth], strict=True)):
            history = tuple(body[:at])
            assert observations[history].setdefault(letter, glyph) == glyph
    paths = sorted(observations, key=lambda route: (len(route), route))
    rows_used = [route[-1] for route in paths if route]
    assert not packet["moves"] and not packet["names"]
    assert len(set(rows_used)) == len(rows_used)
    assert all(len(observations[route]) <= 2 for route in paths if route)
    assert all(len(set(outputs.values())) == len(outputs) for outputs in observations.values())
    return [(path, observations[path]) for path in paths], rows_used


def complete(mapping, n, a):
    open_slots = iter(sorted(set(range(n))-set(mapping.values())))
    return [mapping[x] if x in mapping else next(open_slots) for x in range(a)]


def place(dest_to_source, n):
    """Complete a specified partial bijection on the union of its sites."""
    sources, destinations = set(dest_to_source.values()), set(dest_to_source)
    assert len(sources) == len(destinations)
    row = list(range(n))
    for dest, src in dest_to_source.items():
        row[dest] = src
    for dest, src in zip(sorted(sources-destinations), sorted(destinations-sources), strict=True):
        row[dest] = src
    return row


def witness(n, a, routes, readers):
    decks = {}
    moves = [list(range(n)) for _ in range(a)]
    for path, outputs in routes:
        if not path:
            named = {readers[x]: glyph for x, glyph in outputs.items()}
            slots = iter(sorted(set(range(n))-set(named.values())))
            q = [named[i] if i in named else next(slots) for i in range(n)]
            decks[()] = q
            continue
        parent = decks[path[:-1]]
        advanced = parent[1:] + parent[:1]
        requested = {readers[x]: advanced.index(glyph) for x, glyph in outputs.items()}
        move = place(requested, n)
        assert legal(move, path[-1], readers, "W4", n)
        moves[path[-1]] = move
        decks[path] = [advanced[src] for src in move]
    return q, moves


def audit(packet, receipt, depths):
    n, a = packet["n"], packet["a"]
    anchor = receipt["anchor"]
    results = []
    for row in receipt["curve"]:
        k = row["k"]
        if k not in depths:
            continue
        routes, used = prepare(packet, k)
        letters = tuple(row["letters"])
        assert set(letters) == {letter for _, output in routes for letter in output}
        text = [line[:k] for line in packet["crib"]]
        cipher = [line[:k] for line in packet["ciphertext"]]
        exact_count = perm(n-1, len(letters)-(anchor in letters))
        assert row["lower"] <= exact_count <= row["upper"] == row["universe"]
        groups = []
        for start in range(0, len(letters), 2):
            group = letters[start:start+2]
            free = tuple(x for x in group if x != anchor)
            checked = 0
            for sites in permutations(range(1, n), len(free)):
                readers = complete({anchor: 0} | dict(zip(free, sites, strict=True)), n, a)
                q, moves = witness(n, a, routes, readers)
                assert encrypt(text, q, moves, readers) == cipher
                assert decrypt(cipher, q, moves, readers) == text
                checked += 1
            assert checked == perm(n-1, len(free))
            groups.append(dict(letters=group, legal_group_maps=checked, replayed_messages=9*checked))
        results.append(dict(k=k, letters=letters, exact_joint_maps=exact_count, unique_update_rows=used,
                            group_counts=groups, checked_marginal_witnesses=sum(
                                group["legal_group_maps"] for group in groups)))
    assert {row["k"] for row in results} == depths
    return results


def main():
    setup()
    checkpoint("WIDTH_AUDIT_START", status="RUNNING")
    packet_paths = {"fi0": PACKETS["fi0"], "shuffle-fi0": PACKETS["shuffle"],
                    "random-fi0": WORK / "random-fi0.json"}
    audited = {}
    depths = {row["k"] for row in read(OUT / "CASE_fi0.json")["worker"]["curve"]}
    for tag, path in packet_paths.items():
        receipt = read(OUT / f"CASE_{tag}.json")["worker"]
        audited[tag] = audit(read(path), receipt, depths)
    write(OUT / "WIDTH_AUDIT.json", dict(status="PASS", cases=audited, auxiliary_to_frozen_pilot=True,
                                        total_replayed_witnesses=sum(
                                            row["checked_marginal_witnesses"] for rows in audited.values()
                                            for row in rows)))
    checkpoint("WIDTH_AUDIT_END", status="PASS")


if __name__ == "__main__":
    main()
