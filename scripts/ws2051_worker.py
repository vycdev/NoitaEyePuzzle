"""One synthetic Separator16 window-join worker with a site cube or unit probes."""
import argparse
from pathlib import Path
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
import mf1956_worker as guard
from wj1969_model import next_key

from ws2051_sites import banks_from_probe, base_view, build, initial_ranks, selectors


def unpack(packet):
    fields = ("n", "width", "reader_count", "ciphertext", "pattern")
    return at_zero({key: packet[key] for key in fields})


def sorted_witness(witness):
    """Return the same physical key in the frozen globally sorted class order."""
    sites = witness["sites"]
    order = sorted(range(len(sites) - 1), key=sites.__getitem__) + [len(sites) - 1]
    renaming = {a: i for i, a in enumerate(order)}
    return dict(witness, sites=[sites[a] for a in order],
                plaintext=[[renaming[a] for a in line] for line in witness["plaintext"]])


def solve(path, packet, case, sites):
    started = process_time()
    model = build(case, packet["windows"], sites)
    built = process_time()
    last = -5.0
    rejected = 0

    def save(status, core=None):
        row = dict(status=status, shape=model.shape(), solver=model.solver.accum_stats(),
                   rejected_relaxations=rejected, window_core=core, supplied=sites,
                   build_cpu_seconds=round(built - started, 6),
                   search_cpu_seconds=round(process_time() - built, 6), utc=utc())
        if not path.with_name("first.json").exists():
            write(path.with_name("first.json"), row)
        write(path.with_name("status.json"), row)

    def progress():
        nonlocal last
        elapsed = process_time() - built
        if elapsed - last >= 5:
            save("SEARCHING")
            last = elapsed

    def reject():
        nonlocal rejected
        rejected += 1

    try:
        found = next_key(model, progress, reject)
        if found:
            assert found["sites"][:len(sites)] == list(sites)
            write(path.with_name("witnesses.json"), [found])
        save("KEY" if found else "KEYLESS", model.core() if not found and hasattr(model, "core") else None)
    finally:
        model.solver.delete()


def probe(model, case, deadline, ranks_only=False):
    n = case["n"]
    zero = not any(case["prefixes"])
    raw = base_view(model)
    row = dict(cards=n, original_domains=raw, forced_occupied=[], forced_empty=[],
               forbidden_gap_two=[], probing="failed literals by unit propagation")
    if not raw:
        return row | dict(status="KEYLESS", reason="crib preparation", attempted={}, complete=True)
    flags = selectors(model)
    is_possible = lambda lits: model.solver.propagate(assumptions=[*flags, *lits])[0]
    if not is_possible([]):
        return row | dict(status="KEYLESS", reason="unit contradiction with window selectors",
                          attempted={}, complete=True)

    candidates = raw
    if zero:
        structural = initial_ranks(n, len(raw) - 1)
        candidates = [sorted(set(a) & set(b)) for a, b in zip(raw, structural, strict=True)]
        for a, (before, after) in enumerate(zip(raw, candidates, strict=True)):
            for p in set(before) - set(after):
                model.f.add([-model.site[a][p]])
    bank = model.bank
    forced = {0}
    empty = set(range(n)) - set(bank)
    tested = dict(rank=0, occupied=0, empty=0, gap_two=0)
    excluded = [[] for _ in raw]
    gap_exclusions = []
    bank_sites = [p for p in bank if p != 0]
    model_pairs = [(p, (p + 2) % n) for p in bank if (p + 2) % n in bank]
    ranks = [("rank", (a, p), [model.site[a][p]]) for a, domain in enumerate(candidates)
             for p in domain]
    jobs = ranks if ranks_only else (
        [("occupied", (p,), [bank[p]]) for p in bank_sites]
        + [("empty", (p,), [-bank[p]]) for p in bank_sites]
        + [("gap_two", (p, q), [bank[p], bank[q]]) for p, q in model_pairs]
        + ranks
    )

    for typ, coordinates, assumptions in jobs:
        if process_time() >= deadline:
            break
        tested[typ] += 1
        if is_possible(assumptions):
            continue
        model.f.add([-lit for lit in assumptions])
        p = coordinates[0]
        if typ == "rank":
            excluded[p].append(coordinates[1])
        elif typ == "occupied":
            empty.add(p)
        elif typ == "empty":
            forced.add(p)
        else:
            gap_exclusions.append(coordinates)
    else:
        complete = True
    if sum(tested.values()) != len(jobs):
        complete = False

    survivors = [sorted(set(domain) - set(removed) - empty)
                 for domain, removed in zip(candidates, excluded, strict=True)]
    return row | dict(status="PROBED", surviving_ranks=survivors, forced_occupied=sorted(forced),
                      forced_empty=sorted(empty), forbidden_gap_two=gap_exclusions, attempted=tested,
                      offered=len(jobs), complete=complete,
                      structural_rank_exclusions=[sorted(set(a) - set(b))
                                                  for a, b in zip(raw, candidates, strict=True)],
                      failed_rank_literals=excluded, shape=model.shape())


def run_probe(path, packet, case, seconds, ranks_only=False):
    started = process_time()
    if ranks_only:
        from unittest.mock import patch
        from pysat.solvers import Solver

        # Same clauses and assumptions, with MiniSAT's watch-based propagation.
        with patch("jl1966_model.Solver", lambda **_: Solver(name="minisat22")):
            model = build(case, packet["windows"], mode="second")
    else:
        model = build(case, packet["windows"], mode="second")
    try:
        result = probe(model, case, started + seconds, ranks_only)
        result["worker_cpu_seconds"] = round(process_time() - started, 6)
        write(path.with_name("status.json"), result)
    finally:
        model.solver.delete()


def split(path, packet, case, k, seconds):
    started = process_time()
    model = build(case, packet["windows"], mode="second")
    try:
        screening = probe(model, case, started + 55)
    finally:
        model.solver.delete()
    write(path.with_name("probe.json"), screening)

    def save(status, **extra):
        write(path.with_name("status.json"), dict(status=status, tried=tried,
              worker_cpu_seconds=round(process_time() - started, 6), **extra))

    tried = 0
    if screening["status"] == "KEYLESS":
        save("KEYLESS")
        return

    def progress():
        if process_time() - started >= seconds:
            raise TimeoutError

    for sites in banks_from_probe(screening).cubes(k):
        model = build(case, packet["windows"], sites)
        try:
            try:
                found = next_key(model, progress)
            except TimeoutError:
                save("CAPPED", pending_cube=sites)
                return
            if found:
                assert found["sites"][:k] == list(sites)
                write(path.with_name("witnesses.json"), [found])
                save("KEY", witness_cube=sites)
                return
            tried += 1
            save("SEARCHING")
        finally:
            model.solver.delete()
    save("KEYLESS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("action", choices=["solve", "probe", "probe-ranks", "split"])
    parser.add_argument("input", type=Path)
    parser.add_argument("--k", type=int)
    parser.add_argument("--seconds", type=float, default=55)
    args = parser.parse_args()
    guard.WORK = args.build
    guard.check_limit()
    packet = read(args.input)
    case = unpack(packet)
    if args.action == "solve":
        solve(args.input, packet, case, tuple(packet.get("site_cube", [])))
    elif args.action in ("probe", "probe-ranks"):
        run_probe(args.input, packet, case, args.seconds, ranks_only=args.action == "probe-ranks")
    else:
        split(args.input, packet, case, args.k, args.seconds)


if __name__ == "__main__":
    main()
