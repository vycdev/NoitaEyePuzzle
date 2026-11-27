"""Brute-force comparisons for the frontier filters and prefix ladder."""

from itertools import permutations
from random import Random

from cd1917_intake import audit, encode, support
from cd1917_run import brute, canonical
from ff1926_run import decode_case, member, modes, native


def synthetic(n, q, sites, rows, words, crib, *, names=()):
    return dict(n=n, a=len(sites), sites=sites, names=list(names), moves=[[0, rows[0]]],
                crib=crib, ciphertext=encode(sites, q, rows, words))


def checks(end):
    rng = Random(192601)
    examined = 0
    admitted = 0
    keyless = 0
    axes = []
    for i in range(24):
        n = 3 + i % 2
        legal = list(permutations(range(n)))
        identity = legal[0]
        q = rng.sample(range(n), n)
        sites = rng.sample(range(n), 3)
        rows = [list(identity), list(rng.choice(legal)), list(rng.choice(legal))]
        words = [[rng.randrange(3) for _ in range(i % 5 + 3)] for _ in range(2 + i % 3)]
        crib = [[x if rng.random() < 0.55 else None for x in body] for body in words]
        packet = synthetic(n, q, sites, rows, words, crib)
        if i % 3 == 0:
            packet["crib"][0][0] = (words[0][0] + 1) % 3
        elif i % 5 == 0:
            packet["ciphertext"][1][1] = (packet["ciphertext"][1][1] + 1) % n
        fixed = {0: rows[0]}
        clamps = {}
        if i % 4 == 1:
            fixed[2] = rows[2]
        elif i % 4 == 2:
            clamps[2] = support(rows[2])
        options = [tuple(map(tuple, [fixed[x]])) if x in fixed else
                   [row for row in legal if x not in clamps or support(row) == clamps[x]]
                   for x in range(3)]
        expected = brute(packet, q, options)
        label = f"toy_{i:02d}"
        policy = modes(packet, fixed, clamps)
        profile, _ = native("profile", packet, q, policy, label, 15, end)
        actual, witnesses = native("all", packet, q, policy, label, 15, end)
        unique = {canonical(key["T"], key["plaintext"]) for key in witnesses}
        for key in witnesses:
            audit(packet, key)
        assert unique == expected and actual["keys"] == len(unique), (label, actual)
        assert actual["status"] == ("KEY" if expected else "KEYLESS"), (label, actual)
        assert profile["status"] in {"COMPLETE", "START_CONFLICT"}
        assert all(member(rec, list(rows_key[rec["row"]]))
                   for rows_key, _ in expected for rec in profile["rows"])
        examined += len(options[1]) * len(options[2])
        admitted += len(expected)
        keyless += not expected
        axes.append(dict(deck=n, keys=len(expected), status=actual["status"],
                         domain_counts={rec["row"]: rec["count"] for rec in profile["rows"]}))

    # The first glyph is at row 1's site, but row 1 is withheld and has no
    # supplied occurrence. The recovered identity reset is fully named here
    # so no other reader can explain its first emission.
    n = 9
    q = list(range(n))
    sites = list(range(n - 1))
    rows = [q[:] for _ in sites]
    words = [[1, 0, 3, 5, 7], [0, 3, 5, 7]] * 4 + [[0, 3, 5, 7]]
    crib = [[None if x == 1 else x for x in message] for message in words]
    packet = synthetic(n, q, sites, rows, words, crib, names=enumerate(q))
    trial, key = decode_case(packet, [[row] for row in rows], "toy_hidden", 20, end)
    assert key is None and trial["status"] == "KEYLESS_PREFIX_LADDER", trial
    assert all(1 in run["dropped"] and run["menu_status"] != "LEGAL_KEY" for run in trial["rungs"])
    audit(packet, dict(q=q, T=rows, plaintext=words))
    return dict(cases=len(axes), complete_tuples=examined, legal_keys=admitted,
                keyless_cases=keyless, comparisons=axes, hidden_drop=trial)
