"""Run permuted eager-clause search and correctness probes on synthetic packets."""
from collections import Counter
import ctypes
from importlib import import_module
from pathlib import Path
from random import Random
import json
import sys

from st1500_common import awake, read, setup, write

setup()

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from es1487_checks import assumptions
from es1487_engine import build, decode
from sc1409_replay_io import text_hash
from sc1409_replay_sat import FALSE
from st1500_seed import Clauses, load_clauses, seeded


def wrong_row(case, encoding, truth):
    lengths = [line.index(None) for line in case.crib]
    prefixes = [line[:end] for line, end in zip(case.crib, lengths, strict=True)]
    cipher = [line[:end] for line, end in zip(case.ciphertext, lengths, strict=True)]
    sites = list(range(case.n))
    rng = Random(1500031)
    for attempt in range(12000):
        letter = 1 + attempt % (case.a - 1)
        row = sites.copy()
        a, b, c, d = rng.sample(sites, 4)
        if attempt % 2:
            c = b
        row[a], row[b] = row[b], row[a]
        row[c], row[d] = row[d], row[c]
        if row == truth["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        if any(encoding.moves[letter].inverse[new].get((old + 1) % case.n, FALSE) == FALSE
               for new, old in enumerate(row)):
            continue
        moves = truth["T"].copy()
        moves[letter] = row
        q = truth["q"]
        if decrypt(cipher, q, moves, case.readers, prefixes) == prefixes and decrypt(
                case.ciphertext, q, moves, case.readers, case.crib) is None:
            return dict(q=q, T=moves), dict(letter=letter, row=row, attempt=attempt,
                                             prefix_compatible_reads=sum(lengths))
    raise AssertionError("No prefix-compatible legal wrong row within the stored domains")


def real(label, entry, output):
    case = load_case(entry["clause"]["path"])
    root = read(entry["root"]["path"])
    truth = read(entry["answer"]["path"])
    archive_engine = import_module(entry["archive_engine"])
    archived_stream = Clauses()
    archived = archive_engine.build(archived_stream, case, root, "E+P")
    archived_signature = archived_stream.signature()
    assert archived.formula.counts() == entry["archive_cnf"]
    assert archived.formula.family_counts() == entry["archive_families"]
    assert dict(archived.topology) == entry["archive_topology"]
    del archived_stream, archived
    print(f"{label}: archived format replayed", flush=True)
    with seeded(build, case, root, 1) as (encoding, stream, mapped):
        assert stream == archived_signature
        assert encoding.formula.counts() == entry["archive_cnf"]
        print(f"{label}: mapped formula loaded", flush=True)
        bad, detail = wrong_row(case, encoding, truth)
        print(f"{label}: found prefix-compatible replacement row", flush=True)
        wrong_key = assumptions(encoding, bad, False)
        planted_key = set(assumptions(encoding, truth, False))
        common = planted_key.intersection(wrong_key)
        # Both complete assignments include these units. Fixing them here
        # makes the wrong-row proof a test of the changed row alone.
        for literal in sorted(common):
            mapped.add_clause([literal])
        wrong = mapped.map_clause([literal for literal in wrong_key if literal not in common])
        consistent, _ = mapped.solver.propagate(assumptions=wrong)
        if consistent:
            assert not mapped.solver.solve(assumptions=wrong)
        print(f"{label}: legal wrong row refuted", flush=True)
        planted = assumptions(encoding, truth, True)
        for literal in planted:
            if literal in common:
                continue
            mapped.add_clause([literal])
        assert mapped.solver.solve()
        recovered, _ = decode(encoding, mapped)
        assert recovered == {field: truth[field] for field in recovered}
        assert len(replay(case.packet(), recovered)) == 1027
        write(output, dict(case=label, seed=1, source_stream=stream, archive_stream=archived_signature,
                           archive_original_stream_saved=False, archive_engine=entry["archive_engine"],
                           archive_metadata_equal=True, stream_match="ordered binary arrays",
                           initial_cnf=entry["archive_cnf"], planted="SAT", messages=9,
                           wrong_legal_row="UNSAT", wrong_proof="solver" if consistent else "unit propagation",
                           shared_key_units=len(common), wrong_row_assumptions=len(wrong),
                           wrong_row=detail))


def check_inverse(case, root):
    source = Clauses()
    encoding = build(source, case, root, "E+P")
    expected = Counter(tuple(sorted(source.literals[a:b])) for a, b in zip(source.ends, source.ends[1:]))
    variables = encoding.formula.variables
    fingerprints = set()
    for seed in range(1, 5):
        mapped = Clauses()
        clause = []

        @ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_int)
        def capture(_, lit):
            if lit:
                clause.append(lit)
            else:
                mapped.add_clause(clause)
                clause.clear()

        forward = load_clauses(capture, None, source, seed, variables)
        assert sorted(forward) == list(range(variables + 1))
        original = {new: old for old, new in enumerate(forward)}
        restored = Counter(tuple(sorted(original[lit] if lit > 0 else -original[-lit]
                                         for lit in mapped.literals[a:b]))
                           for a, b in zip(mapped.ends, mapped.ends[1:]))
        assert expected == restored
        fingerprints.add(mapped.signature()["signed_literals_sha256"])
    assert len(fingerprints) == 4


def toys(output):
    rng = Random(1483007)
    cases = []
    for trial in range(12):
        n, a = 7, 2 if trial % 3 == 0 else 3
        sites = list(range(n))
        readers = [n * x // a for x in range(a)]
        q = rng.sample(sites, n)
        rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        moves = {0: sites} if a == 2 else {0: sites, 1: rows[1]}
        names = {site: q[site] for site in rng.sample(sites, n - (2 if trial % 4 == 0 else 3))}
        used = a - 1 if trial % 4 == 0 else a
        sizes = [rng.randint(15, 25) for _ in range(1 + trial % 2)]
        text = [[rng.randrange(used) for _ in range(size)] for size in sizes]
        crib = [[x if i in (0, 1, 2, 7, len(line) - 3) else None for i, x in enumerate(line)]
                for line in text]
        if trial == 5:
            moves, text, crib = {0: sites, 2: rows[2]}, [[1, 2]], [[1, None]]
        case = LayoutCase(n, a, names, moves, encrypt(text, q, rows, readers), crib, "", "", readers)
        root = toy_root(case)
        if trial == 5:
            check_inverse(case, root)
        expected = brute(case)
        assert signature(q, rows) in expected
        for seed in range(1, 5):
            with seeded(build, case, root, seed) as (encoding, _, mapped):
                actual = {}
                while mapped.solver.solve():
                    key, pushes = decode(encoding, mapped)
                    sig = signature(key["q"], key["T"])
                    assert sig not in actual
                    actual[sig] = tuple(map(tuple, key["plaintext"]))
                    encoding.block(key, pushes)
                assert actual == expected, (trial, seed, len(actual), len(expected))
        cases.append(dict(trial=trial, keys=len(expected), texts=len(set(expected.values()))))
    write(output, dict(status="PASS", cards=7, seeds=[1, 2, 3, 4], cases=cases,
                       inverse_clause_multisets_equal=4,
                       keys=sum(row["keys"] for row in cases), texts=sum(row["texts"] for row in cases),
                       proof="For every Boolean assignment A, set A'(pi(i))=A(i). Each signed literal and each clause then has the same truth value. Variable, literal and clause permutations are bijective, including for auxiliary variables. Phases and solver seed only order search. Every blocking clause uses the same pi."))


def search(packet, root, output, journal, begin, deadline, seed, limit, arm):
    case, root_data = load_case(packet), read(root)
    with seeded(build, case, root_data, seed, arm) as (encoding, stream, mapped):
        built = awake() - begin
        formula = encoding.formula
        solver = mapped.solver
        consistent, implied = solver.propagate()
        assert not implied
        status = "CAPPED" if consistent else "UNSAT"
        if encoding.names is None:
            status = "UNSAT_ROOT"
        initial = formula.counts()
        first = None
        count = 0
        last = 0.0

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, seed=seed, arm=arm, initial_cnf=initial,
                               source_stream=stream, build_seconds=built, elapsed=last - begin,
                               first_model_seconds=first, certificates=count, sat=solver.accum_stats()))

        snapshot()
        with journal.open("x") as sink:
            while status == "CAPPED" and awake() < deadline - .3:
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * formula.variables))
                result = solver.solve_limited()
                elapsed = awake() - begin
                if result is False:
                    status = "EXHAUSTED" if count else "UNSAT"
                elif result is True:
                    if first is None:
                        first = elapsed
                    key, _ = decode(encoding, mapped)
                    text = key["plaintext"]
                    assert encoding.text_key(text) not in encoding.blocked
                    sink.write(json.dumps(dict(witness=key, seconds=elapsed, text_sha256=text_hash(text)),
                                          separators=(",", ":")) + "\n")
                    sink.flush()
                    count += 1
                    if count == limit:
                        status = "TEXT_LIMIT"
                    else:
                        encoding.block_text(text)
                    snapshot()
                if awake() - last >= 4:
                    snapshot()
        snapshot()


def main():
    kind, *args = sys.argv[1:]
    if kind == "toys":
        toys(Path(args[0]))
    elif kind == "real":
        label, inputs, output = args
        real(label, read(inputs)["cases"][label], Path(output))
    else:
        assert kind == "search"
        packet, root, output, journal, begin, deadline, seed, limit, arm = args
        search(packet, root, Path(output), Path(journal), float(begin), float(deadline), int(seed), int(limit), arm)


if __name__ == "__main__":
    main()
