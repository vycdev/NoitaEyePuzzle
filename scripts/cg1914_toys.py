"""Compare every step 1914 decision against independently enumerated toy keys."""
from itertools import combinations
from random import Random
from time import process_time

from pysat.solvers import Cadical195

from cg1914_intake import WORK, begin, checkpoint, setup
from cg1914_solver import ROUND_WIDTH, deadline_timer, distinct_pairs, solve
from ft1578_runtime import awake
from jm1896_toys import encode, exhaustive, legal_moves, make_packet
from wr1784_rule import bans, row_legal

BRIDGE = WORK / "cg1914_deadline.dylib"


def backend():
    with Cadical195(bootstrap_with=[[-1], [-2, 3], [-2, -3]]) as solver, deadline_timer(solver, BRIDGE) as set_time:
        set_time(process_time() + 5, awake() + 5)
        assert solver.solve_limited(assumptions=[1, 2]) is False
        assert set(solver.get_core()) == {1}
        assert solver.solve_limited(assumptions=[2]) is False
        assert set(solver.get_core()) == {2}
        assert solver.solve_limited(assumptions=[]) is True
    with Cadical195(bootstrap_with=[[]]) as solver, deadline_timer(solver, BRIDGE) as set_time:
        set_time(process_time() + 5, awake() + 5)
        assert solver.solve_limited(assumptions=[1]) is False
        assert not solver.get_core()
    with Cadical195() as solver, deadline_timer(solver, BRIDGE) as set_time:
        # Ten pigeons, nine holes. An already expired native deadline must
        # return UNKNOWN without the solver deciding the impossible placement.
        for p in range(10):
            solver.add_clause([p * 9 + h + 1 for h in range(9)])
        for h in range(9):
            for a, b in combinations(range(10), 2):
                solver.add_clause([-(a * 9 + h + 1), -(b * 9 + h + 1)])
        set_time(process_time() - .001, awake() + 30)
        assert solver.solve_limited() is None
    return dict(exact_nonempty_cores=2, exact_empty_core=1, native_timeout=True)


def checked(packet, menus, text):
    n, a = packet["n"], packet["a"]
    mask = [[int(x is not None) for x in line] for line in packet["crib"]]
    moves = legal_moves(n)
    known = bans(packet["crib"], packet["ciphertext"], a)
    native = [[row for row in moves if row_legal(row, x, packet["sites"], n, known[x])]
              for x in range(a)]
    full = exhaustive(packet, native)
    missing = {key: {x for x, row in enumerate(key[1]) if list(row) not in menus[x]} for key in full}

    def admissible(held):
        return {key for key in full if set(held).isdisjoint(missing[key])}

    result = solve(packet, menus, mask, 30, awake() + 100, BRIDGE)
    assert result["status"] != "CAPPED", result
    held = set(range(a))
    exposure = distinct_pairs(packet, mask)
    for step in result["rounds"]:
        assert set(step["assumed"]) == held
        if step["status"] == "LEGAL_KEY":
            assert admissible(held)
            continue
        assert not admissible(held)
        core = set(step["raw_core"])
        assert core <= held and not admissible(core)
        for deletion in step["deletion"]:
            x = deletion["row"]
            assert x in core and deletion["result"] != "CAPPED"
            satisfiable = bool(admissible(core - {x}))
            assert deletion["result"] == ("SAT" if satisfiable else "UNSAT")
            if not satisfiable:
                core.remove(x)
        assert core == set(step["core"]) and not admissible(core)
        assert all(admissible(core - {x}) for x in core)
        expected = sorted(core, key=lambda row: (exposure[row], row))[:ROUND_WIDTH]
        assert expected == step["released"]
        held.difference_update(expected)
    if full:
        assert result["status"] == "LEGAL_KEY"
        key = result["key"]
        actual = (tuple(key["q"]), tuple(map(tuple, key["T"])))
        assert actual in admissible(held)
        assert encode(key["plaintext"], key["q"], key["T"], packet["sites"]) == packet["ciphertext"]
    else:
        assert result["status"] == "PROVED_KEYLESS"
    return dict(full_keys=len(full), rounds=len(result["rounds"]), releases=result["released"],
                checks=sum(len(row.get("deletion", ())) for row in result["rounds"]),
                suffix_extended=bool(result.get("lengths") and any(
                    any(x is None for x in line[:count]) for line, count in
                    zip(packet["crib"], result["lengths"], strict=True))),
                exact_text=bool(full and result["key"]["plaintext"] == text),
                minimum_releases=min(map(len, missing.values()), default=None))


def checks():
    rng = Random(19140001)
    rows = []
    for i in range(48):
        n, sites = (4 if i % 2 else 5), [0, 2]
        identity = list(range(n))
        move = rng.choice(legal_moves(n))
        reset = rng.sample(identity, n)
        text = [[rng.randrange(2) for _ in range(length)] for length in (4, 7, 9)]
        crib = [[x if j < i % 4 or rng.random() < .28 else None for j, x in enumerate(line)] for line in text]
        fixed = [[0, identity]] + ([[1, move]] if i % 5 == 0 else [])
        packet = make_packet(sites, reset, text, [identity, move], crib,
                             [[0, reset[0]]] if i % 2 else [], fixed)
        if i % 4 == 1:
            packet["ciphertext"][1][-1] = (packet["ciphertext"][1][-1] + 1) % n
        menus = [[identity], rng.sample(legal_moves(n), i % 4)]
        if i % 3 == 0 and move not in menus[1]:
            menus[1].append(move)
        rows.append(checked(packet, menus, text))
    coupled = []
    for count in (2, 3):
        n = 4
        sites = list(range(count + 1))
        identity = list(range(n))
        for _ in range(32):
            reset = rng.sample(identity, n)
            moves = [identity, *rng.sample(legal_moves(n)[1:], count)]
            text = [[rng.randrange(count + 1) for _ in range(length)] for length in (27, 29, 31)]
            packet = make_packet(sites, reset, text, moves, text, list(enumerate(reset)), [[0, identity]])
            known = bans(packet["crib"], packet["ciphertext"], packet["a"])
            other = [[row for row in legal_moves(n) if row != moves[x]
                      and row_legal(row, x, sites, n, known[x])] for x in range(1, count + 1)]
            if all(other):
                menus = [[identity], *[[rng.choice(domain)] for domain in other]]
                result = checked(packet, menus, text)
                if result["minimum_releases"] == count:
                    assert result["exact_text"] and sorted(result["releases"]) == list(range(1, count + 1))
                    coupled.append(dict(required_rows=count, **result))
                    break
        else:
            raise AssertionError(f"No jointly required {count}-row widening case")
    assert any(row["suffix_extended"] for row in rows)
    assert any(not row["full_keys"] for row in rows)
    assert any(row["checks"] for row in rows)
    return dict(total_decks=len(rows) + len(coupled), exact_brute_force=True, seed=19140001,
                rounds=sum(row["rounds"] for row in rows + coupled),
                loose_deck_keyless=sum(not row["full_keys"] for row in rows),
                multi_key=sum(row["full_keys"] > 1 for row in rows),
                lazy_suffix_decks=sum(row["suffix_extended"] for row in rows),
                deletion_checks=sum(row["checks"] for row in rows + coupled), coupled=coupled)


if __name__ == "__main__":
    setup()
    begin("STAGE1_TOYS")
    checkpoint("TOYS", status="PASS", backend=backend(), **checks())
