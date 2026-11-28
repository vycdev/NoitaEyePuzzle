"""Audit asymmetric packets against physical toy enumeration and archived practice."""
from hashlib import sha256
from random import Random
from unittest.mock import patch

from as2002_packets import packet, reshape, crib_vector
from jc1962_cases import replay
from jc1962_toys import exhaust, moves, toy_encode
from jl1966_cases import at_zero, pattern, rotate
import jl1966_model as joint
from sj1999_oracle import all_sat_keys, digest, signature


def toys():
    records = []
    for variant in range(4):
        for kind in range(4):
            seed = 2002000 + 10 * variant + kind
            rng = Random(seed)
            n, count, width = 5 + variant % 2, 3 + variant % 2, 2 + variant // 2
            q, sites = rng.sample(range(n), n), rng.sample(range(n), count)
            move = rng.choice(list(moves(n, width)))
            if kind == 0:
                plain, glyphs, lengths = [[0, 0], [1, 2, 0]], [[2, 2], [1, 0, 2]], [2, 1]
            else:
                size = 18 if kind == 3 else 4
                a = rng.choices(range(count), k=size)
                b = a[:1] + rng.choices(range(count), k=size - 1)
                plain = [a, b]
                glyphs = toy_encode(sites, q, move, plain)
                lengths = {1: [0, 2], 2: [3, 1], 3: [size, size - 2]}[kind]
            case = at_zero(packet(glyphs, plain, lengths, n=n, width=width, reader_count=count))
            expected = sorted(map(signature, exhaust(case)))
            found, stats = all_sat_keys(case, 0)
            assert sorted(found) == expected == sorted(set(expected)), (seed, len(found), len(expected))
            records.append(dict(seed=seed, n=n, readers=count, width=width, lengths=lengths,
                                legal_keys=len(expected), key_set_sha256=digest(expected), stats=stats))
    assert {min(row['legal_keys'], 2) for row in records} == {0, 1, 2}
    return records


def clauses(case):
    """Hash the emitted DIMACS body in order, with dimensions for the header."""
    class ClauseStream:
        def __init__(self):
            self.hash = sha256()
            self.bytes = 0

        def write(self, line):
            data = line.encode("ascii")
            self.hash.update(data)
            self.bytes += len(data)

    archive = ClauseStream()
    formula = joint.Formula
    with patch.object(joint, "Formula", lambda solver: formula(solver, archive)):
        model = joint.build(at_zero(case))
        try:
            assert isinstance(model, joint.IncrementalJoin)
            horizons = [*model.horizons[1:], model.final_horizon]
            for horizon in horizons:
                if model.active < horizon:
                    model.extend(horizon)
            return dict(header=f"p cnf {model.f.variables} {model.f.clauses}\n",
                        bytes=archive.bytes, sha256=archive.hash.hexdigest(), horizons=model.horizons)
        finally:
            model.solver.delete()


def archived_check(archived, answer):
    rebuilt = reshape(archived, answer['plaintext'], [36] * len(archived['ciphertext']))
    assert rebuilt == archived
    old_cnf, new_cnf = clauses(archived), clauses(rebuilt)
    assert old_cnf == new_cnf
    return old_cnf


def known_round_trip(archived, answer):
    ciphertext, plain = archived['ciphertext'], answer['plaintext']
    lengths, long_index = crib_vector(ciphertext, 72, 24)
    asym = reshape(archived, plain, lengths)
    space = archived['reader_count'] - 1
    _, names = pattern([row[:k] for row, k in zip(plain, lengths, strict=True)], space)
    rotated = rotate(answer, answer['sites'][-1])
    sites = rotated['sites']
    missing = sorted(set(range(space)) - names.keys(), key=sites.__getitem__)
    names.update(zip(missing, sorted(set(range(space)) - set(names.values())), strict=True))
    mapped_sites = [None] * len(sites)
    for old, new in names.items():
        mapped_sites[new] = sites[old]
    witness = dict(rotated, sites=mapped_sites, plaintext=[[names[a] for a in row] for row in plain])
    assert replay(at_zero(asym), witness) == 9
    return dict(lengths=lengths, long_index=long_index, replayed=9)
