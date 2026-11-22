"""Run the pinned W4 or E+P solver in one allowlisted child."""

import argparse
from dataclasses import replace
import os
from pathlib import Path
from time import process_time
from unittest.mock import patch

from ft1578_worker import initialize
from nj1606_common import awake, decode, read, replay, write


def check_parent(parent):
    if os.getppid() != parent:
        raise SystemExit("Puzzle job controller exited")


def w4(args):
    from lr1600_worker import solve
    import lr1600_worker as route

    def guarded_clock():
        check_parent(args.parent)
        return awake()

    with patch.object(route, "awake", guarded_clock):
        solve(args.packet, args.key, args.output, None, args.started, args.cap)


def l1249(args):
    from cg1426_pool import ProjectedModel
    from fm1577_worker import limit_reads
    from sc1409_replay_io import text_hash
    from sc1409_sat import FixedValues

    limit_reads([args.packet, args.root, args.key, args.output, args.output.with_suffix(".json.tmp")])
    frozen = initialize()
    packet, root = read(args.packet), read(args.root)
    case = frozen.load_case(args.packet)
    lengths = [row.index(None) for row in case.crib]
    prefixes = replace(case, crib=[row[:cut] for row, cut in zip(case.crib, lengths, strict=True)],
                       ciphertext=[row[:cut] for row, cut in zip(case.ciphertext, lengths, strict=True)])
    check_parent(args.parent)
    with frozen.Cadical300() as solver:
        solver.configure({"seed": frozen.SEED})
        model = frozen.build(solver, prefixes, root, "stock")
        check_parent(args.parent)
        formula = model.formula
        cnf = formula.counts()
        if args.key:
            truth = read(args.key)
            replay(packet, truth, "L1249")
            assumptions = frozen.assumptions(model, truth)
            assert frozen.FALSE not in assumptions and solver.solve(assumptions=assumptions)
            witness, _ = frozen.extract(model, solver, "eager")
            assert witness == dict(truth, plaintext=prefixes.crib)
            write(args.output, dict(status="SAT", initial_cnf=cnf))
            return

        solver.set_phases(formula.phases)
        values = ProjectedModel(FixedValues(solver))
        consistent, implied = solver.propagate()
        assert not implied and not solver.accum_stats()["conflicts"]
        status = "CAPPED" if consistent else "UNSAT"
        if model.names is None:
            status = "UNSAT_ROOT"
        certificates, seen = [], set()
        prefix_models = unreadable = 0
        first = first_cpu = None
        loaded = awake() - args.started
        last = awake()

        def snapshot():
            nonlocal last
            check_parent(args.parent)
            last = awake()
            write(args.output, dict(status=status, initial_cnf=cnf, current_cnf=formula.counts(),
                                    arm="E+P", topology=dict(model.topology), load_awake_seconds=loaded,
                                    elapsed=last-args.started, cpu_seconds=process_time(),
                                    first_certificate_cpu_seconds=first_cpu, sat=solver.accum_stats(),
                                    prefix_key_models=prefix_models, unreadable_prefix_keys=unreadable,
                                    certificates=certificates))

        snapshot()
        limit = args.started + args.cap - .5
        while status == "CAPPED" and awake() < limit:
            check_parent(args.parent)
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            found = solver.solve_limited()
            if found is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
                break
            if found is True:
                prefix_models += 1
                try:
                    key, pushes = frozen.eager.decode(model, values)
                    text = decode(packet, key)
                    if text is not None:
                        key["plaintext"] = text
                        replay(packet, key, "L1249")
                except (AssertionError, IndexError, KeyError, StopIteration, ValueError):
                    status = "REPLAY_ERROR"
                    snapshot()
                    raise
                if text is None:
                    unreadable += 1
                elif (digest := text_hash(text)) not in seen:
                    candidates_time = awake()
                    if first is None:
                        first, first_cpu = candidates_time, process_time()
                    seen.add(digest)
                    certificates.append(dict(witness=key, text_sha256=digest,
                                             awake_seconds=candidates_time-args.started))
                    if args.collect == 0 or len(certificates) >= 4:
                        status = "TEXT_LIMIT"
                        break
                    limit = min(limit, first + args.collect)
                    snapshot()
                with formula.section("blocking"):
                    model.block(key, pushes)
            if awake() - last >= 4:
                snapshot()
        if status == "CAPPED" and certificates:
            status = "COLLECTION_LIMIT"
        snapshot()


def main():
    import ctypes

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("law", choices=("W4", "L1249"))
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("started", type=float)
    parser.add_argument("cap", type=float)
    parser.add_argument("parent", type=int)
    parser.add_argument("--key", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--collect", type=int, default=0)
    args = parser.parse_args()
    check_parent(args.parent)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    {"W4": w4, "L1249": l1249}[args.law](args)


if __name__ == "__main__":
    main()
