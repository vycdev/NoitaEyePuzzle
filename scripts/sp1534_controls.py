"""Audit the exported clauses against physical replay and finite brute force."""
from pathlib import Path
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ds1484_checks import banks, brute, signature
from ds1484_packets import decrypt, encrypt, legal_row, replay
from sc1409_replay_io import Case, pin, read, text_hash, verify, write
from sp1534_formula import CASES, OUT, TOY_BACKENDS, WORK, Projection, export, files, models
from sp1534_watch import Job, awake, checkpoint, run_jobs


def toy_control():
    rng = Random(1493_000_000)
    n = 7
    results = []
    for trial in range(10):
        a = 2 + trial % 2
        readers = tuple(n * x // a for x in range(a))
        sites = list(range(n))
        moves = [list(rng.choice(bank)) for bank in banks(n, readers)]
        fixed = {0: sites} if a == 2 else {0: sites, 1: moves[1]}
        q = rng.sample(sites, n)
        names = {site: q[site] for site in rng.sample(sites, 3 + trial % 2)}
        sizes = (5, 10) if trial < 6 else (10, 15)
        text = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        prefixes = [size * 2 // 5 for size in sizes]
        crib = [line[:k] + [None] * (len(line) - k)
                for line, k in zip(text, prefixes, strict=True)]
        case = Case(n, a, names, fixed, encrypt(text, q, moves, readers), crib, "-", "-")
        label = f"toy{trial:02d}"
        spec = export(label, case, toy_root(case))
        expected = brute(case)
        assert signature(q, moves) in expected
        backend_keys = {}
        for backend in TOY_BACKENDS:
            keys = {}
            for key in models(label, case, backend, block_keys=True):
                sig = signature(key["q"], key["T"])
                assert sig not in keys
                keys[sig] = tuple(map(tuple, key["plaintext"]))
            assert keys == expected, (label, backend, len(keys), len(expected))
            backend_keys[backend] = len(keys)
        results.append(dict(trial=trial, sizes=sizes, crib=prefixes, keys=len(expected),
                            texts=len(set(expected.values())), backends=backend_keys,
                            clauses=spec["counts"]["clauses"]))
    assert any(row["texts"] > 1 for row in results)
    assert any(row["keys"] > row["texts"] for row in results)
    write(WORK / "toy.control.json", dict(status="PASS", seed=1493_000_000, trials=results))


def plant_control():
    label = "360_P1"
    case = load_case(files(label)[0])
    plant_path = Path("generated/fd1530/answers/P1.json")
    planted = read(plant_path)
    archived = read("results/findesc29_1530_20261120/STAGE0.json")["archived_FI0"]["witness"]
    archived_key = read(verify(archived)["path"])
    assert replay(case.packet(), archived_key) == replay(case.packet(), planted)
    literals = list(Projection(label, case).key_literals(planted))
    for backend in ("cadical195", "kissat404"):
        with next_model(label, case, backend, literals) as key:
            assert key == {field: planted[field] for field in ("q", "T", "plaintext")}
    write(WORK / "plant.control.json", dict(status="PASS", case=label,
          whole_export_with_key_units={"cadical195": "SAT", "kissat404": "SAT"},
          archived_certificate=archived, plant=pin(plant_path), messages_replayed=9,
          archived_text_sha256=text_hash(archived_key["plaintext"])))


class next_model:
    def __init__(self, label, case, backend, units):
        self.iterator = models(label, case, backend, units=units)

    def __enter__(self):
        try:
            return next(self.iterator, None)
        except BaseException:
            self.iterator.close()
            raise

    def __exit__(self, *_):
        self.iterator.close()


def wrong_control():
    label = "385_wrong_control"
    case = load_case(files(label)[0])
    base = read("generated/fd1530/answers/P2.json")
    prior = read("results/findesc29_1530_20261120/STAGE0.json")["checks"]["wrong_row"]
    letter, alternate = prior["letter"], prior["alternative_row"]
    moves = base["T"].copy()
    assert moves[letter] != alternate and legal_row(alternate, letter, case.readers, case.n)
    moves[letter] = alternate
    sizes = [line.index(None) for line in case.crib]
    prefix = [line[:n] for line, n in zip(case.crib, sizes, strict=True)]
    cipher = [line[:n] for line, n in zip(case.ciphertext, sizes, strict=True)]
    assert decrypt(cipher, base["q"], moves, case.readers, prefix) == prefix
    assert decrypt(case.ciphertext, base["q"], moves, case.readers, case.crib) is None
    project = Projection(label, case)
    with next_model(label, case, "cadical195", project.key_literals(base)) as key:
        assert key is not None and key["plaintext"] == base["plaintext"]
    bad = project.key_literals(dict(q=base["q"], T=moves))
    with next_model(label, case, "cadical195", bad) as key:
        assert key is None
    write(WORK / "wrong.control.json", dict(status="PASS", case=label, letter=letter,
          alternative_row=alternate, known_prefix_replayed=sum(sizes),
          whole_export_with_key_units="UNSAT", backend="cadical195"))


def export_stage():
    start = read(OUT / "START.json")
    deadline = start["awake_clock"] + start["stage0_cap_seconds"]
    assert awake() < deadline
    checkpoint("STAGE0_START", status="RUNNING", stage_awake_cap_seconds=start["stage0_cap_seconds"])

    def result(job, timing):
        folder = WORK / job.name
        assert timing["reaped"] and timing["returncode"] == 0 and timing["watchdog"] is None, job.name
        suffix = ".export.json" if job.name in CASES else ".control.json"
        return dict(data=read(folder.with_suffix(suffix)), timing=timing)

    first = [Job("toy", 240, "sp1534_controls.py", ("toy",))]
    first.extend(Job(label, 240, "sp1534_formula.py", ("export", label)) for label in CASES)
    exports = run_jobs(first, result, deadline=deadline)
    controls = run_jobs([Job(name, 240, "sp1534_controls.py", (name,))
                         for name in ("plant", "wrong")], result, deadline=deadline)
    checkpoint("STAGE0", status="PASS", export="eager CNF, no native callbacks or replay refinements",
               roots=exports, controls=controls, stage_awake_cap_seconds=start["stage0_cap_seconds"])


if __name__ == "__main__":
    {"export": export_stage, "toy": toy_control, "plant": plant_control,
     "wrong": wrong_control}[sys.argv[1]]()
