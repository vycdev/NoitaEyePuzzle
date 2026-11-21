"""Timed child for full-length and length-incremental E+P practice searches."""

from dataclasses import replace
from pathlib import Path
from random import Random
import resource
import sys
import time

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel, peak_rss
from cl1466_checks import toy_root
from cl1466_engine import load_case
from ct1544_worker import ClauseDigest
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, replay
from kn25_1493_checks import assumptions, extract
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import Case, read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import FixedValues, SEED
from tw1550_checks import formula_signature
from wg1570_encoding import activate, build, lengths

WORK = Path("generated/wg1570")
LIMIT = 400
CPU_CAP = 1200


def practice_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(name).name)
                                  for name in (case.lm, case.source_model))
    return case


def shorten(case, sizes):
    return replace(case, crib=[line[:k] for line, k in zip(case.crib, sizes, strict=True)],
                   ciphertext=[line[:k] for line, k in zip(case.ciphertext, sizes, strict=True)])


def check(packet, root_path, answer, expected_path, cell, output):
    case, root, key = practice_case(packet), read(root_path), read(answer)
    assert (case.n, case.a, case.readers) == (29, 27, [29*i//27 for i in range(27)])
    assert not case.names and case.moves == {0: list(range(29))}
    assert len(case.ciphertext) == 9 and len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    expected = read(expected_path)["checks"][f"{cell}-check"]["formula"]

    class MeteredSolver(Cadical300):
        def __init__(self, digest):
            self.digest = digest
            super().__init__()

        def add_clause(self, clause, no_return=True):
            self.digest.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    original_digest = ClauseDigest()
    with MeteredSolver(original_digest) as solver:
        solver.configure({"seed": SEED})
        pool = eager.build(solver, case, root, "E+P")
        original = formula_signature(pool, original_digest)
        assert original == expected
        solver.set_phases(pool.formula.phases)
        given = assumptions(pool, key)
        assert FALSE not in given and solver.solve(assumptions=given)
        assert extract(pool, solver, "eager")[0] == key
    del pool

    stripped_digest = ClauseDigest()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool, guards, counts = build(solver, case, root, audit=stripped_digest)
        stripped = formula_signature(pool, stripped_digest)
        assert stripped == original
        assert "copy_ties" not in stripped["families"]
        solver.set_phases(pool.formula.phases)
        given = assumptions(pool, key)
        assert FALSE not in given and solver.solve(assumptions=guards + given)
        assert extract(pool, solver, "eager")[0] == key
    write(output, dict(status="PASS", frozen=original, stripped_guarded=stripped,
                       guard_ids=guards, clauses_by_block=counts, exact_messages=9))


def enumerate_keys(case, short, width=None, depth=None):
    result = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        if width is None:
            pool = eager.build(solver, case, toy_root(case), "E+P")
            given = []
        else:
            pool, guards, _ = build(solver, case, toy_root(case), width)
            given = activate(guards, depth)
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve(assumptions=given):
            key, pushes = pool.candidate(values)
            sig = signature(key["q"], key["T"])
            decoded = decrypt(short.ciphertext, *sig, short.readers, short.crib)
            assert decoded is not None and sig not in result
            text = [list(line) for line in decoded]
            for line, path in zip(text, pool.paths, strict=True):
                for letter, edge in zip(line, path[1:]):
                    lit = pool.letters[edge][letter]
                    assert lit == TRUE or lit in values
            assert encrypt(text, *sig, short.readers) == short.ciphertext
            result[sig] = tuple(map(tuple, text))
            pool.block(key, pushes)
    return result


def toy(output):
    seed = 1570007
    rng = Random(seed)
    n, a, readers = 7, 3, (0, 2, 4)
    sites = list(range(n))
    rows = []
    for trial in range(8):
        moves = [list(rng.choice(bank)) for bank in banks(n, readers)]
        q = rng.sample(sites, n)
        names = {i: q[i] for i in rng.sample(sites, 4)}
        if trial < 3:
            texts, cribs = [[1, 2]], [[1, None]]
            fixed = {0: sites, 2: moves[2]}
        else:
            common = [rng.randrange(a) for _ in range(4)]
            texts = [common + [rng.randrange(a) for _ in range(size)] for size in (2, 7, 9)]
            # The same edges are encountered at different depths across resets.
            cribs = [line[:k] + [None] * (len(line) - k)
                     for line, k in zip(texts, (1, 3, 2), strict=True)]
            fixed = {0: sites, 1: moves[1]}
        case = Case(n, a, names, fixed, encrypt(texts, q, moves, readers), cribs, "-", "-")
        full = brute(case)
        assert signature(q, moves) in full
        assert full == enumerate_keys(case, case)
        ladder = []
        width = 2 if trial < 7 else 3
        for depth, sizes in enumerate(lengths(case, width)):
            short = shorten(case, sizes)
            expected = brute(short)
            actual = enumerate_keys(case, short, width, depth)
            assert actual == expected, (trial, depth, len(actual), len(expected))
            ladder.append(dict(depth=depth, lengths=sizes, keys=len(actual), texts=len(set(actual.values()))))
        rows.append(dict(trial=trial, width=width, ladder=ladder))
    assert any(entry["texts"] > 1 for row in rows for entry in row["ladder"])
    assert any(row["ladder"][0]["keys"] > row["ladder"][-1]["keys"] for row in rows)
    write(output, dict(status="PASS", seed=seed, cases=rows))


def solve(packet, root_path, output, mode, awake_deadline):
    assert mode in {"chain", "one-shot"}
    # Cooperative CPU slices normally stop first. The kernel limit catches a stuck native slice.
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP + 1))
    cpu = time.process_time
    awake_limit = float(awake_deadline)
    case, root = practice_case(packet), read(root_path)
    depth_lengths = lengths(case) if mode == "chain" else [list(map(len, case.crib))]
    output = Path(output)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        if mode == "chain":
            pool, guards, by_block = build(solver, case, root)
        else:
            pool, guards, by_block = eager.build(solver, case, root, "E+P"), [], None
        formula = pool.formula
        solver.set_phases(formula.phases)
        values = ProjectedModel(FixedValues(solver))
        consistent, implied = solver.propagate()
        assert not implied and not solver.accum_stats()["conflicts"]
        curve, certs = [], []
        status = "CAPPED" if consistent else "UNSAT"
        build_cpu = cpu()
        last_snapshot = -1.0

        def snapshot():
            nonlocal last_snapshot
            last_snapshot = cpu()
            stop_reason = None
            if status == "CAPPED" and not in_budget():
                stop_reason = "cpu" if cpu() >= CPU_CAP - 0.5 else "awake-time"
            write(output, dict(status=status, mode=mode, build_cpu=build_cpu,
                               initial_families=initial_families, topology=dict(pool.topology),
                               planned_lengths=depth_lengths, clauses_by_block=by_block,
                               curve=curve, certificates=certs, sat=solver.accum_stats(),
                               initial_cnf=initial_cnf, guard_ids=guards,
                               replay_rejections=0, cpu_seconds=last_snapshot, stop_reason=stop_reason))

        def in_budget():
            return cpu() < CPU_CAP - 0.5 and awake() < awake_limit - 0.5

        def search(given):
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            return solver.solve_limited(assumptions=given)

        initial_families, initial_cnf = formula.family_counts(), formula.counts()
        for depth, sizes in enumerate(depth_lengths):
            if status != "CAPPED" or not in_budget():
                break
            full = depth == len(depth_lengths) - 1
            given = activate(guards, depth)
            start = cpu()
            before = solver.accum_stats()["conflicts"]
            entry = dict(block=depth if guards else None, lengths=sizes, status="CAPPED",
                         start_cpu=start, end_cpu=start, conflicts=0)
            curve.append(entry)
            if not curve[:-1]:
                snapshot()
            while in_budget():
                outcome = search(given)
                entry.update(end_cpu=cpu(), conflicts=solver.accum_stats()["conflicts"] - before)
                if outcome is not None:
                    entry["status"] = "SAT" if outcome else "UNSAT"
                    break
                if cpu() - last_snapshot >= 4:
                    snapshot()
            if entry["status"] == "UNSAT":
                status = "UNSAT"
            elif entry["status"] == "SAT" and not full:
                phase = [lit for lit in solver.get_model() if abs(lit) <= formula.variables]
                solver.set_phases(phase)
                entry["phase_count"] = len(phase)
            elif entry["status"] == "SAT":
                while True:
                    key, _ = eager.decode(pool, values)
                    text = key["plaintext"]
                    assert pool.text_key(text) not in pool.blocked
                    if cpu() >= CPU_CAP:
                        break
                    certs.append(dict(witness=key, seconds=cpu(), measured_awake=awake(),
                                      peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
                    if len(certs) >= LIMIT:
                        status = "TEXT_LIMIT"
                        break
                    pool.block_text(text)
                    if len(certs) == 1 or cpu() - last_snapshot >= 4:
                        snapshot()
                    outcome = None
                    while outcome is None and in_budget():
                        outcome = search(given)
                    if outcome is not True:
                        if outcome is False:
                            status = "EXHAUSTED"
                        break
            snapshot()
            if entry["status"] != "SAT":
                break
        snapshot()


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"check": check, "toy": toy, "solve": solve}[action](*args)
