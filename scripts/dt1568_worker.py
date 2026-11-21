"""Count, certify and search synthetic plants with the pinned E+P builder."""
from contextlib import nullcontext
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from dt1568_runtime import ROOT, WORK, awake, setup

setup()

import bg1565_worker as frozen_worker
import ct1544_worker as frozen
import kn25_1493_eager as eager
import w4r1482_paths as prefix_paths
from cl1466_checks import toy_root
from cl1466_engine import load_case
from dt1568_paths import add_prefix_paths
from kn25_1493_checks import assumptions
from pysat.solvers import Cadical300
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE
from sc1409_sat import CountOnly
from tw1550_checks import formula_signature


def mask_path(n, force_wide=False):
    return (patch.object(prefix_paths, "add_prefix_paths", add_prefix_paths)
            if n > 64 or force_wide else nullcontext())


def build(sink, case, root, force_wide=False):
    with mask_path(case.n, force_wide):
        return frozen.tied_builder(eager.build, [])(sink, case, root, frozen.ARM)


def count(packet, root_path, output):
    case, root = load_case(packet), read(root_path)
    start = awake()
    encoding = build(CountOnly(), case, root)
    write(output, dict(cnf=encoding.formula.counts(), families=encoding.formula.family_counts(),
                       topology=dict(encoding.topology), build_seconds=awake() - start,
                       build_rss_bytes=eager.peak_rss()))


def archive(packet, root_path, output):
    assert sys.byteorder == "little" and frozen.SEED == 1409
    case, root = load_case(packet), read(root_path)
    assert case.n == 29
    results = {}
    for width in ("frozen", "wide"):
        sink = frozen.ClauseDigest()
        encoding = build(sink, case, root, force_wide=width == "wide")
        results[width] = formula_signature(encoding, sink)
        del encoding
    assert results["frozen"] == results["wide"]
    write(output, results)


def toy(output):
    rng = Random(1568007)
    n, a = 7, 2
    readers = (0, 3)
    moves = [list(range(n)), list(rng.choice(frozen.banks(n, readers)[1]))]
    q = rng.sample(range(n), n)
    text = [[1, 0], [1, 1, 0]]
    case = frozen.Case(n, a, {}, {0: moves[0]}, frozen.encrypt(text, q, moves, readers),
                       text, "-", "-")
    root = toy_root(case)
    expected = frozen.brute(case)
    assert frozen.signature(q, moves) in expected
    results = []
    for force_wide in (False, True):
        actual = {}
        with Cadical300() as solver:
            solver.configure({"seed": frozen.SEED})
            model = build(solver, case, root, force_wide)
            while solver.solve():
                key, pushes = frozen.extract(model, solver, "eager")
                sig = frozen.signature(key["q"], key["T"])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key["plaintext"]))
                model.block(key, pushes)
        assert actual == expected
        results.append(dict(wide_masks=force_wide, keys=len(actual), texts=len(set(actual.values()))))
    start = awake()
    path = Path(output).with_suffix(".snapshot.json")
    eager.solve(case, root, path, start + 20, 0, start, start, frozen.ARM)
    raw = read(path)
    assert raw["status"] == "EXHAUSTED" and raw["replay_rejections"] == 0
    assert {r["text_sha256"] for r in raw["certificates"]} == {text_hash(text)}
    write(output, dict(cards=n, supplied_names=0, full_text=True, comparisons=results,
                       production_distinct_texts=len(raw["certificates"])))


def keyed(packet, root_path, answer, output):
    case, root, truth = load_case(packet), read(root_path), read(answer)
    assert frozen.replay(case.packet(), truth)
    with Cadical300() as solver:
        solver.configure({"seed": frozen.SEED})
        model = build(solver, case, root)
        if model.names is None:
            write(output, dict(status="UNSAT_ROOT", cnf=model.formula.counts()))
            return
        given = assumptions(model, truth)
        if FALSE in given:
            result = dict(status="UNSAT", reason="Planted assignment absent from formula domains")
        elif not solver.solve(assumptions=given):
            result = dict(status="UNSAT")
        else:
            key, _ = frozen.extract(model, solver, "eager")
            assert key == truth
            result = dict(status="SAT", exact_messages=len(case.ciphertext))
        write(output, dict(result, cnf=model.formula.counts(), sat=solver.accum_stats()))


def solve(packet, root_path, output, stop, launched, limit):
    inputs = {Path(p).resolve() for p in (packet, root_path, output, output + ".tmp")}
    assets = WORK / "assets"
    owned_inputs = WORK / "inputs"
    generated = ROOT / "generated"

    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(generated) and not (path in inputs or path.is_relative_to(assets)):
                raise PermissionError(f"Solver tried to open an unexported file: {path}")

    assert Path(packet).is_relative_to(owned_inputs) and Path(root_path).is_relative_to(owned_inputs)
    sys.addaudithook(guard)
    n = load_case(packet).n
    original = eager.solve

    def stop_at_limit(case, root, output, deadline, _limit, started, invoked, arm):
        return original(case, root, output, deadline, int(limit), started, invoked, arm)

    # The 1567 wrapper uses a relative assets directory. Build from WORK with
    # the same untied formula, native settings and first-certificate metering.
    import os
    os.chdir(WORK)
    with mask_path(n), patch.object(eager, "solve", stop_at_limit):
        frozen_worker.solve(packet, root_path, output, stop, launched, "-")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"archive": archive, "count": count, "keyed": keyed, "solve": solve, "toy": toy}[action](*args)
