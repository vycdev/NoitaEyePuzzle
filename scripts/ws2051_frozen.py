"""Run the frozen step 1972 hard-oracle formula on one practice packet."""
import argparse
from pathlib import Path
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
import mf1956_worker as guard
from wj1969_model import WindowJoin, build as oracle_build, next_key


def build(case, windows, mode, separated=False):
    model = oracle_build(case, windows, mode)
    if separated and hasattr(model, "bank"):
        for p, literal in model.bank.items():
            neighbor = model.bank.get((p + 1) % model.n)
            if neighbor is not None:
                model.f.add([-literal, -neighbor])
    return model


def solve(path, separated):
    started = process_time()
    packet = read(path)
    case = at_zero({k: v for k, v in packet.items() if k != "windows"})
    model = build(case, packet["windows"], "first", separated)
    built = process_time()
    last = -5.0
    rejects = 0

    def save(status, core=None):
        write(path.with_name("status.json"), dict(
            status=status, utc=utc(), shape=model.shape(),
            build_cpu_seconds=round(built - started, 6),
            search_cpu_seconds=round(process_time() - built, 6),
            rejected_relaxations=rejects, solver=model.solver.accum_stats(), window_core=core,
            engine="wc2048-v1", separated_readers=separated))

    def progress():
        nonlocal last
        if process_time() - built - last >= 5:
            save("SEARCHING")
            last = process_time() - built

    def reject():
        nonlocal rejects
        rejects += 1

    try:
        witness = next_key(model, progress, reject)
        if witness:
            write(path.with_name("witnesses.json"), [witness])
        core = model.core() if witness is None and isinstance(model, WindowJoin) else None
        save("KEY" if witness else "KEYLESS", core)
    finally:
        model.solver.delete()


def separated_toys(path):
    from random import Random

    from jc1962_cases import replay
    from jc1962_toys import toy_encode
    from jl1966_cases import hide
    from nj1775_model import separated
    from wj1969_toys import exhaustive

    rows = []
    for trial in range(4):
        rng = Random(2048000 + trial)
        n, readers = 6, 3
        sites = [4, 2, 0] if trial % 2 == 0 else [1, 2, 0]
        q = rng.sample(range(n), n)
        a, b = rng.sample(range(n), 2)
        move = list(range(n))
        move[a], move[b] = b, a
        text = [rng.choices(range(readers), k=14) for _ in range(2)]
        text[1][3:10] = text[0][4:11]
        cipher = toy_encode(sites, q, move, text)
        window = [(0, 4, 1, 3, 7)]
        for k in (0, 7):
            case = at_zero(hide(dict(n=n, width=2, reader_count=readers, ciphertext=cipher,
                                     prefixes=[line[:k] for line in text])))
            expected = {tuple(w["sites"]) for w in exhaustive(case, window) if separated(w["sites"], n)}
            model = build(case, window, "second", separated=True)
            try:
                found = next_key(model)
                assert bool(found) == bool(expected)
                if found:
                    assert tuple(found["sites"]) in expected
                    replay(case, found)
            finally:
                model.solver.delete()
            rows.append(dict(trial=trial, pattern_cells=k, satisfiable=bool(found)))
    assert {row["satisfiable"] for row in rows} == {True, False}
    write(path, dict(status="PASS", checks=rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("action", choices=["oracle", "solve", "toys", "separated-toys"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    guard.WORK = args.build
    guard.check_limit()
    if args.action == "toys":
        from unittest.mock import patch

        import wj1969_toys as toys

        with patch.object(toys, "build", build):
            toys.validate(args.path)
    elif args.action == "separated-toys":
        separated_toys(args.path)
    else:
        solve(args.path, separated=args.action == "solve")
