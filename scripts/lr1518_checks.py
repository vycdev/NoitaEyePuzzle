"""Check window projection against brute force and legal 29-card witnesses."""
from dataclasses import replace
from random import Random
from pathlib import Path
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from lf1458_family import family, make_context
from lr1517_repair import ExactWindows, key_literals
from lr1518_compiled import CompiledWindow
from lr1518_runtime import OUT, PYTHON, TABLES, WORK, Job, checkpoint, pair_jobs, read, setup, write
from pysat.solvers import Cadical300
from ro25_inputs import LENGTHS, PREFIXES
from sc1409_replay_sat import FALSE

HERE = Path(__file__).resolve()
SEED = 1518007


def toy_checks(path):
    rng = Random(SEED)
    results = []
    for trial in range(16):
        readers = [0, 2, 4]
        slots = list(range(7))
        moves = [list(rng.choice(rows)) for rows in banks(7, tuple(readers))]
        q = rng.sample(slots, 7)
        text = [[1, rng.randrange(3)]] if trial < 8 else [
            [rng.randrange(3) for _ in range(length)] for length in (4, 5)]
        known = [[line[0]] + [None] * (len(line) - 1) for line in text]
        names = {i: q[i] for i in rng.sample(slots, 4)}
        case = LayoutCase(7, 3, names, {0: slots, 2: moves[2]}, encrypt(text, q, moves, readers),
                          known, "", "", readers)
        exact = brute(case)
        planted = tuple(map(tuple, text))
        assert exact[signature(q, moves)] == planted
        seed = dict(q=q, T=moves, plaintext=text)
        positions = [(j, i) for j, row in enumerate(known) for i, x in enumerate(row) if x is None]
        checks = []
        for offsets in (positions[::2], positions, positions[1::2], []):
            window = frozenset(offsets)
            expected = {row for row in exact.values()
                        if all(row[j][i] == text[j][i] for j, i in set(positions) - window)}
            actual = set()
            with Cadical300() as solver:
                model = CompiledWindow(solver, case, toy_root(case), seed, window)
                for candidate in model.neighbors(None, 0, include_seed=True):
                    row = tuple(map(tuple, candidate["plaintext"]))
                    assert row not in actual
                    actual.add(row)
            assert expected == actual, (trial, offsets, expected, actual)
            checks.append(len(actual))
        results.append(dict(trial=trial, brute_keys=len(exact), projected_completions=checks))
    assert any(max(row["projected_completions"]) > 1 for row in results)
    write(path, dict(seed=SEED, trials=results, queries=4 * len(results)))


def full_check(path):
    readers = next(r["readers"] for r in family(29, 27) if r["id"] == "stride-15")
    keygen = make_context(readers)["keygen"]
    key, _ = keygen(SEED, 29)
    rng = Random(SEED + 1)
    text = [[rng.randrange(26) if i < k else rng.randrange(27) for i in range(n)]
            for n, k in zip(LENGTHS, PREFIXES, strict=True)]
    key["plaintext"] = text
    cipher = encrypt(text, key["q"], key["T"], readers)
    crib = [row[:k] + [None] * (len(row) - k) for row, k in zip(text, PREFIXES, strict=True)]
    assert any(26 in row for row in text)
    case = LayoutCase(29, 27, {}, {0: list(range(29))}, cipher, crib,
                      str(TABLES / "lm_en.bin"), str(TABLES / "S_en.bin"), readers)
    assert len(replay(case.packet(), key)) == 1027
    prefix_cipher = [row[:k] for row, k in zip(cipher, PREFIXES, strict=True)]
    prefix_text = [row[:k] for row, k in zip(text, PREFIXES, strict=True)]
    window = frozenset((0, i) for i in range(PREFIXES[0], PREFIXES[0]+48))

    letter = 26
    # Keep the exact 410 known reads while breaking a pinned suffix read.
    for attempt in range(32):
        row = keygen(SEED + 2 + attempt, 29)[0]["T"][letter]
        if row == key["T"][letter]:
            continue
        bad = dict(key, T=key["T"][:letter] + [row])
        assert legal_row(row, letter, readers, 29)
        assert encrypt(prefix_text, key["q"], bad["T"], readers) == prefix_cipher
        decoded = decrypt(cipher, key["q"], bad["T"], readers, crib)
        if decoded is None or any(
            a != b and (j, i) not in window
            for j, (actual, expected) in enumerate(zip(decoded, text, strict=True))
            for i, (a, b) in enumerate(zip(actual, expected, strict=True))
        ):
            break
    else:
        raise AssertionError("No wrong legal row that contradicts this window query")

    partial = replace(case, names=dict(enumerate(key["q"])),
                      moves={x: row for x, row in enumerate(key["T"]) if x != letter})
    root = toy_root(partial)
    with Cadical300() as solver:
        old = ExactWindows(solver, partial, root)
        old_counts = old.formula.counts()
    with Cadical300() as solver:
        model = CompiledWindow(solver, partial, root, key, window)
        given, wrong = (key_literals(model.encoding, w) for w in (key, bad))
        assert FALSE not in given
        assert solver.solve(assumptions=given)
        assert model.decode() == key
        assert not solver.solve(assumptions=wrong)
        assert solver.solve(assumptions=given)
        assert model.decode() == key
    write(path, dict(seed=SEED, messages=9, letters=1027, known_reads=410,
                     free_letters=len(window), supplied_key="SAT", wrong_legal_row="UNSAT",
                     wrong_row_pruned_at_compile=FALSE in wrong,
                     changed_letter=letter, attempt=attempt, old_cnf=old_counts, **model.metrics))


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    jobs = []
    for label, cap in (("toys", 240), ("full", 720)):
        output = WORK / f"stage0_{label}.json"
        jobs.append(Job(WORK / f"stage0_{label}_worker", cap,
                        lambda _, label=label, output=output: [PYTHON, "-B", HERE, label, output]))
    try:
        timing = pair_jobs(*jobs)
        assert all(t["reaped"] and not t["watchdog"] for t in timing)
    except (AssertionError, RuntimeError, TimeoutError) as error:
        checkpoint("STAGE0", status="FAIL", error=str(error))
        raise
    checkpoint("STAGE0", status="PASS", toys=read(WORK / "stage0_toys.json"),
               full=read(WORK / "stage0_full.json"), workers=timing)


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    if action == "stage0":
        stage0()
    else:
        {"toys": toy_checks, "full": full_check}[action](Path(args[0]))
