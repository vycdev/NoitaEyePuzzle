"""Compare the generalized projection with complete finite puzzle searches."""
from itertools import permutations, product
from random import Random

from fm1577_common import encrypt
from ld1828_solver import Anchors, Contradiction, Joint, paths, search
from pysat.solvers import Solver
from wd1806_data import legal
from wd1806_oracle import inverse


def check():
    rng = Random(18280011)
    comparisons = accepted = checked = joint = 0
    for n, width in ((5, 2), (6, 3)):
        identity = list(range(n))
        valid = [list(row) for row in permutations(range(n)) if legal(row, 1, n, width)]
        for trial in range(20):
            reset = rng.sample(range(n), n)
            sites = rng.sample(range(n), 3)
            row1, row2 = rng.choices(valid, k=2)
            if trial % 4 in (1, 2):
                text = [rng.choices((1, 2), k=rng.randrange(4, 8))]
            else:
                text = [rng.choices(range(3), k=rng.randrange(4, 14)) for _ in range(4)]
            if trial % 5 == 0 and len(text) > 1:
                text[1][:3] = text[0][:3]
            cipher = encrypt(text, reset, [identity, row1, row2], sites)
            if trial % 3 == 0:
                body = cipher[-1]
                index = rng.randrange(len(body))
                body[index] = (body[index] + 1) % n
            packet = dict(n=n, a=3, sites=sites, crib=text, ciphertext=cipher, moves=[[0, identity]])
            try:
                projected = paths(packet, reset, [identity] * 3, {1, 2})
            except Contradiction:
                projected = None
            if projected is not None:
                anchors = Anchors(n, width, [1, 2])
                try:
                    active = anchors.propagate(projected)
                except Contradiction:
                    active = None
                joint += active is not None and all(len(row) < n for row in anchors.push.values())
            expected = set()
            for a, b in product(valid, repeat=2):
                key = [identity, a, b]
                actual = encrypt(text, reset, key, sites) == cipher
                pushes = {1: inverse(a), 2: inverse(b)}
                holds = projected is not None and all(follows(path, pushes) for path in projected)
                assert actual == holds
                if actual:
                    expected.add((tuple(a), tuple(b)))
                comparisons += 1
            accepted += len(expected)
            result = search(packet, reset, [1, 2], len(valid)**2 + 1, 25, lambda **_: None, width=width)
            peel = search(packet, reset, [2, 1], 1, 25, lambda **_: None, peel=True, width=width)
            found = {(tuple(sol[1]), tuple(sol[2])) for sol in result["solutions"]}
            assert found == expected, (n, trial, result["status"], len(found), len(expected))
            assert result["status"] == ("ENUMERATED" if expected else "KEYLESS")
            assert peel["status"] == ("SOLVED" if expected else "KEYLESS")
            if expected:
                sol = peel["solutions"][0]
                assert (tuple(sol[1]), tuple(sol[2])) in expected
            checked += 1
    assert joint > 0
    return dict(literal_keys=comparisons, cases=40, planted_or_equivalent=accepted,
                enumeration_and_peeling_cases=checked, cases_with_two_partly_open_rows=joint)


def follows(path, pushes):
    src = path.start
    for index, x in enumerate(path.letters):
        dest = pushes[x][src]
        if index < len(path.transfers):
            src = path.transfers[index][0][dest]
    return dest == path.end


def full_width_control(packet, truth, unknown):
    """The all-rows-free clauses must preserve each complete planted witness."""
    n = packet["n"]
    identity = list(range(n))
    raw = paths(packet, truth["q"], [identity] * packet["a"], set(unknown))
    pushes = {x: inverse(truth["T"][x]) for x in unknown}
    assert all(follows(path, pushes) for path in raw)
    anchors = Anchors(n, 6, unknown)
    active = anchors.propagate(raw)
    assert all(pushes[x][src] == dest for x, row in anchors.push.items() for src, dest in row.items())
    with Solver(name="cadical195") as sat:
        engine = Joint(anchors, active, sat)
        assumptions = [options[dest] for x, edges in engine.edges.items()
                       for options, dest in zip(edges, pushes[x], strict=True)]
        assert sat.solve(assumptions=assumptions)
        rows, _ = engine.extract()
        assert rows == {x: pushes[x] for x in rows}
        assert engine.refine(rows) == 0
    return dict(paths=len(raw), anchored_arcs=anchors.count, sat_rows=len(rows), planted_constraints_pass=True)


if __name__ == "__main__":
    print(check())
