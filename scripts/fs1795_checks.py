"""Exact small-deck enumeration and known-key practice controls."""
from functools import cache
from hashlib import sha256
from itertools import permutations
from random import Random
from time import process_time
from unittest.mock import patch

from cg1426_pool import MeteredFormula
from fm1577_common import decrypt, encrypt
from fs1795_reader import SiteReader, certify, model_assumptions
from ft1578_runtime import read, write
from sc1409_replay_io import text_hash
from sc1409_replay_sat import TRUE
from wt1694_solver import solver_for


def seed(label):
    return int.from_bytes(sha256(f"FREESITE_1795/{label}".encode()).digest()[:8], "big")


def blind_packet(packet, cuts):
    return {k: v for k, v in packet.items() if k != "sites"} | {
        "crib": [body[:cut] + [None] * (len(body) - cut)
                 for body, cut in zip(packet["crib"], cuts, strict=True)]}


def key_tuple(key):
    return tuple(key["sites"]), tuple(key["q"]), tuple(map(tuple, key["T"]))


@cache
def all_move_rows(n):
    rows = []
    for row in permutations(range(n)):
        moved = [i for i, image in enumerate(row) if i != image]
        if len(moved) in (0, 3) or len(moved) == 4 and all(row[row[i]] == i for i in moved):
            rows.append(list(row))
    return rows


def matches(text, cribs):
    return text is not None and all(given is None or given == x
                                    for body, crib in zip(text, cribs, strict=True)
                                    for x, given in zip(body, crib, strict=True))


def brute(packet):
    n = packet["n"]
    result = set()
    glyphs = set(range(n)) - {glyph for _, glyph in packet["names"]}
    for sites in permutations(range(n), 2):
        if (sites[0] - sites[1]) % n in (1, n - 1):
            continue
        for tail in permutations(glyphs):
            q = [glyph for _, glyph in packet["names"]] + list(tail)
            for row in all_move_rows(n):
                moves = [list(range(n)), row]
                text = decrypt(packet["ciphertext"], q, moves, sites)
                if matches(text, packet["crib"]):
                    result.add(key_tuple(dict(sites=sites, q=q, T=moves)))
    return result


def exhaustive():
    rng = Random(seed("tiny"))
    checks = []
    for i in range(16):
        n = 5 + i % 2
        site0 = rng.randrange(n)
        sites = [site0, (site0 + (-1 if i % 4 == 3 else 2)) % n]
        q = rng.sample(range(n), n)
        rows = [list(range(n)), rng.choice(list(all_move_rows(n)))]
        text = [[0, 1, 0, rng.randrange(2), 1], [1, 0, rng.randrange(2), 0]]
        cipher = encrypt(text, q, rows, sites)
        if i % 4 == 2:
            cipher[1][0] = cipher[0][0]
        raw = dict(n=n, a=2, names=list(enumerate(q[:n - 3])), moves=[[0, list(range(n))]],
                   ciphertext=cipher, crib=text, sites=sites)
        packet = blind_packet(raw, [3, 2])
        expected = brute(packet)
        if i % 4 in (2, 3):
            assert not expected, i
        else:
            assert key_tuple(dict(sites=sites, q=q, T=rows)) in expected
        got = set()
        with solver_for("stock") as solver:
            formula = MeteredFormula(solver)
            pool = SiteReader(formula, packet, [list(range(n))] * 2)
            pool.extend([3, 2])
            pool.link_short_paths([3, 2])
            pool.extend(list(map(len, text)))
            # Check cyclic wrap at the unmodified base before blocking keys.
            assert not solver.solve(assumptions=pool.site_pins([0, n - 1]))
            while solver.solve():
                key = pool.model_key(solver.get_model(), full=True)
                certify(packet, key)
                observed = key_tuple(key)
                assert observed not in got
                got.add(observed)
                solver.add_clause([-lit for lit in set(model_assumptions(pool, key)) if lit != TRUE])
        assert got == expected, (i, len(got), len(expected), got ^ expected)
        checks.append(dict(n=n, case=i, keys=len(got)))
    return dict(cases=checks, matching=len(checks),
                satisfiable=sum(row["keys"] > 0 for row in checks), exhaustive_keys=sum(row["keys"] for row in checks))


def prepare(h, work, prior):
    from js1789_replay import seed as previous_seed

    rule = read(h.JOINT.parent / "handoff_1783_20261125/FREEZE.json")
    practice, books = h.practice(rule["books"])
    with patch.object(h.plants, "seed", previous_seed):
        tag = "fresh-en-1"
        deck, planted, info = h.plants.draw(practice, books["en"], "L1249", "no-adjacent", tag)
    answer = work / "inputs/certificate-replayed.json"
    write(answer, dict(packet=deck, key=planted, draw=info))
    from ft1578_runtime import verify

    verify(read(prior / "HOLDOUT_SEALS.json")["draws"][tag]["answer"], answer)
    witness = read(prior / "CERTIFICATES.json")[tag]
    key = {name: witness[name] for name in ("sites", "q", "T")}
    key["plaintext"] = decrypt(deck["ciphertext"], key["q"], key["T"], key["sites"])
    assert text_hash(key["plaintext"]) == witness["text_sha256"]
    assert key["plaintext"] == planted["plaintext"]
    cases = [dict(tag=tag, key=key, packet=blind_packet(deck, h.CUTS),
                  menus=[[s] for s in key["sites"]])]
    with patch.object(h.plants, "seed", seed):
        for i in range(31):
            h.require_time()
            tag = f"sound-{i:02}"
            packet, key, _ = h.plants.draw(practice, books["en" if i % 2 == 0 else "fi"],
                                           "L1249", "no-adjacent", tag)
            readers = key["sites"] = packet["sites"]
            packet = blind_packet(packet, h.CUTS)
            menus = [[s] for s in readers]
            counts = {x: sum(body.count(x) for body in packet["crib"]) for x in range(packet["a"])}
            if i:
                rng = Random(seed(tag + "/menus"))
                free = sorted(counts, key=lambda x: (counts[x], x))[:4] + rng.sample(
                    sorted(counts, key=lambda x: (counts[x], x))[4:], 3)
                for x in free:
                    menus[x] = sorted({readers[x], *rng.sample(range(packet["n"]), 23)}) \
                        if counts[x] else list(range(packet["n"]))
            cases.append(dict(tag=tag if i else "fresh-roundtrip", packet=packet, key=key, menus=menus))
    return cases


def single(entry):
    start = process_time()
    key, packet, menus = (entry[k] for k in ("key", "packet", "menus"))
    with solver_for("stock") as solver:
        formula = MeteredFormula(solver)
        pool = SiteReader(formula, packet, menus)
        prefix = [next((i for i, x in enumerate(body) if x is None), len(body)) for body in packet["crib"]]
        pool.extend(prefix)
        pool.link_short_paths(prefix)
        pool.extend(list(map(len, packet["crib"])))
        pinned = list(dict.fromkeys(lit for lit in model_assumptions(pool, key) if lit != TRUE))
        assert solver.solve(assumptions=pinned), entry["tag"]
        projected = pool.model_key(solver.get_model(), full=True)
        assert projected == key, entry["tag"]
        replay = certify(packet, projected)
    return dict(tag=entry["tag"], eligible=True, r=sum(len(m) > 1 for m in menus),
                formula=formula.counts(), cpu_seconds=process_time() - start, replay=replay,
                text_sha256=text_hash(projected["plaintext"]))


def soundness(source, output):
    rows = []
    tiny = exhaustive() if source["tiny"] else None
    for entry in source["cases"]:
        assert all(site in menu for site, menu in zip(entry["key"]["sites"], entry["menus"], strict=True))
        rows.append(single(entry))
        write(output, dict(status="RUNNING", tiny=tiny, cases=rows))
    write(output, dict(status="PASS", tiny=tiny, cases=rows))
