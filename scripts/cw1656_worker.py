"""Continue the frozen width-five puzzle leaves without the planted key."""
from collections import Counter
from contextlib import contextmanager
import ctypes
from itertools import product
from math import prod
from pathlib import Path
import sys
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cu1651_worker import bounded, support
from cw1655_worker import condition, coordinates, lookahead, partition, prepare
from fm1577_common import awake, read, replay, write
from fm1577_encoding import witness
from fm1577_worker import limit_reads
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from wf1635_search import move_width


def configure_worker(paths):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads(paths)


@contextmanager
def timed_solver(solver, bridge):
    native = FixedValues(solver)
    pointer = ctypes.c_void_p
    connect = getattr(native.library, "_ZN10CaDiCaL3006Solver18connect_terminatorEPNS_10TerminatorE")
    disconnect = getattr(native.library, "_ZN10CaDiCaL3006Solver21disconnect_terminatorEv")
    connect.argtypes, connect.restype = [pointer, pointer], None
    disconnect.argtypes, disconnect.restype = [pointer], None
    library = ctypes.CDLL(str(bridge))
    create = library.cw1656_make_deadline
    set_deadline = library.cw1656_set_deadline
    hit = library.cw1656_deadline_hit
    delete = library.cw1656_delete_deadline
    create.argtypes, create.restype = [], pointer
    set_deadline.argtypes, set_deadline.restype = [pointer, ctypes.c_double], None
    hit.argtypes, hit.restype = [pointer], ctypes.c_bool
    delete.argtypes, delete.restype = [pointer], None
    timer = create()
    connect(native.pointer, timer)
    try:
        yield lambda stop: set_deadline(timer, stop), lambda: hit(timer)
    finally:
        disconnect(native.pointer)
        delete(timer)


def leaf_order(plan, leaves):
    def rank(bits):
        score = prod(1 + row["propagated"][1 - bit] for row, bit in zip(plan, bits, strict=True))
        return -score, bits

    return sorted(map(tuple, leaves), key=rank)


def leaf_id(bits):
    return "".join(map(str, bits))


def split_flags(pool, plan):
    return ([support(pool, letter, site) for letter, site in coordinates(plan)]
            if pool.names is not None else [TRUE] * len(plan))


def resume_partition(pool, prior):
    flags = split_flags(pool, prior["plan"])
    excluded = {bits for bits in product((0, 1), repeat=len(flags))
                if any(bits[:len(prefix)] == tuple(prefix) for prefix in prior["excluded"])}
    assert set(map(tuple, prior["leaves"])).isdisjoint(excluded)
    assert len(prior["leaves"]) + len(excluded) == 1 << len(flags)
    with pool.formula.section("prior_leaf_exclusions"):
        for prefix in prior["excluded"]:
            pool.formula.add(*(-lit for lit in condition(flags, prefix)))
    return flags, leaf_order(prior["plan"], prior["leaves"]), len(excluded)


def schedule(solver, pool, flags, order, allowances, ladder, bridge, stop,
             accept, publish):
    """Sweep the living leaves in a fixed order, with one bounded call per visit."""
    live = set(order)
    elapsed = {bits: 0. for bits in order}
    rounds, proofs = [], []
    visits = Counter()
    hits = Counter()
    found_leaf = None
    max_overrun = 0.
    last_publish = float("-inf")
    active = None

    def snapshot(force=False):
        nonlocal last_publish
        now = awake()
        if not force and now - last_publish < 4:
            return
        last_publish = now
        publish(dict(rounds=rounds, proofs=proofs, open_leaves=sorted(live),
                     found_leaf=found_leaf, leaf_seconds={leaf_id(b): t for b, t in elapsed.items()},
                     leaf_visits={leaf_id(b): visits[b] for b in order},
                     native_deadline_hits=sum(hits.values()), max_slice_overrun_seconds=max_overrun,
                     active_leaf=active))

    def run_round(row):
        nonlocal found_leaf, active, max_overrun
        allowance = row["allowance"]
        began = awake()
        for sweep in range(sys.maxsize):
            if not live or awake() >= stop:
                break
            pending = [bits for bits in order if bits in live and elapsed[bits] < allowance]
            if not pending:
                break
            if sweep == 0:
                snapshot(True)
            row["sweeps"] += 1
            for bits in pending:
                if bits not in live or awake() >= stop:
                    continue
                assumptions = condition(flags, bits)
                active = dict(bits=bits, start_awake=awake(), allowance=allowance)
                snapshot()
                start = awake()
                cutoff = min(stop, start + allowance - elapsed[bits])
                if cutoff <= start:
                    active = None
                    continue
                set_deadline(cutoff)
                level = ladder[min(visits[bits], len(ladder) - 1)]
                verdict = bounded(solver, pool, assumptions, level)
                end = awake()
                elapsed[bits] += end - start
                visits[bits] += 1
                hits[bits] += did_hit()
                max_overrun = max(max_overrun, end - cutoff)
                row["slices"] += 1
                row["seconds"] = end - began
                active = None
                if end > cutoff:
                    # A deadline poll can land after the cutoff. Only completed
                    # visits within the allowance can grade a proof or model.
                    row["overdue_calls"] += 1
                elif verdict is False:
                    core = set(solver.get_core() or ())
                    assert core <= set(assumptions)
                    size = 1 + max((i for i, lit in enumerate(assumptions) if lit in core), default=-1)
                    prefix = bits[:size]
                    closed = sorted(b for b in live if b[:size] == prefix)
                    assert bits in closed
                    live.difference_update(closed)
                    row["closed"] += len(closed)
                    proofs.append(dict(prefix=prefix, core=sorted(core), leaves=closed))
                elif verdict is True and accept(bits):
                    found_leaf = bits
                    live.remove(bits)
                    return
                snapshot()

    with timed_solver(solver, bridge) as (set_deadline, did_hit):
        for allowance in allowances:
            if not live or awake() >= stop:
                break
            row = dict(allowance=allowance, entered=len(live), sweeps=0, slices=0,
                       closed=0, seconds=0., overdue_calls=0)
            rounds.append(row)
            run_round(row)
            row["remaining"] = len(live)
            row["allowance_reached"] = sum(elapsed[bits] >= allowance for bits in live)
            snapshot(True)
            if found_leaf is not None:
                break

    assert len(live) + sum(row["closed"] for row in rounds) + (found_leaf is not None) == len(order)
    snapshot(True)
    if found_leaf is not None:
        return "SAT"
    if not live:
        return "UNSAT"
    return "PER_LEAF_CAP" if all(elapsed[b] >= allowances[-1] for b in live) else "ARM_CAP"


def run(output, deadline, packet, frozen, bridge, tag, matched):
    # The matched control needs coordinates and scores only. Its allowlist
    # excludes the plant's full result, which may contain a recovered key.
    matched_plan = matched.with_suffix(".split.json") if matched else None
    public_plan = output.with_suffix(".split.json") if tag == "FI1" else None
    temporary_plan = public_plan.with_suffix(".json.tmp") if public_plan else None
    configure_worker([packet, frozen, bridge, matched_plan, public_plan, temporary_plan,
                      output, output.with_suffix(".json.tmp")])
    started, cpu_started = awake(), process_time()
    freeze = read(frozen)
    data, case = read(packet), load_case(packet)
    assert not case.names and not case.moves and sum(map(len, case.crib)) == 1027
    assert all(None not in body for body in case.crib)
    letters = freeze["split_settings"]["letters"][tag.removesuffix("-shuffle")]
    counts = Counter(x for body in case.crib for x in body)
    assert sorted(counts, key=lambda x: (-counts[x], x))[:3] == letters

    certificate, verification_seconds, status = None, None, "RUNNING"
    receipt, plan, order, filters = {}, [], [], {}
    with move_width(5), CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool, opening = prepare(solver, case)
        values = ProjectedModel(FixedValues(solver))
        built = awake() - started

        def publish(update=None):
            if update is not None:
                receipt.update(update)
            write(output, dict(status=status, split=plan, order=order, filters=filters,
                               elapsed_seconds=awake()-started, cpu_seconds=process_time()-cpu_started,
                               build_seconds=built, peak_rss_bytes=peak_rss(), cnf=pool.formula.counts(),
                               solver=solver.accum_stats(), verification_seconds=verification_seconds,
                               certificate=certificate, **receipt))

        def accept(bits):
            nonlocal certificate, verification_seconds
            key = witness(pool, values)[0]
            assert all((key["T"][x][site] != site) == bit
                       for (x, site), bit in zip(coordinates(plan), bits, strict=True))
            assert replay(data, key, "W5") == len(case.ciphertext)
            certificate = key
            verification_seconds = awake() - started
            return True

        publish()
        if tag in freeze["continuations"]:
            prior = freeze["continuations"][tag]
            plan = prior["plan"]
            flags, order, excluded = resume_partition(pool, prior)
            assert order == list(map(tuple, prior["frozen_order"]))
            filters = dict(leaves=1 << len(flags), previously_closed=excluded)
        else:
            if matched_plan:
                shared = read(matched_plan)
                assert shared.keys() == {"split"}
                plan = shared["split"]
            elif pool.names is not None and solver.propagate()[0]:
                plan, _ = lookahead(solver, pool, letters, freeze["split_settings"])
            if public_plan:
                write(public_plan, dict(split=plan))
            flags, survivors, prefixes, drops, filters = partition(solver, pool, opening, letters, plan)
            order = leaf_order(plan, survivors)
            filters.update(propagation_prefixes=prefixes, row_rejected_leaves=sorted(drops))
        publish()
        # Leave the wrapper time to publish before the hard process watchdog.
        status = schedule(solver, pool, flags, order, freeze["allowances"],
                          freeze["split_settings"]["conflict_ladder"], bridge,
                          deadline - freeze["seal_margin_seconds"], accept, publish)
        publish()


if __name__ == "__main__":
    out, stop, packet, frozen, bridge, tag, matched = sys.argv[1:]
    run(Path(out), float(stop), Path(packet), Path(frozen), Path(bridge), tag,
        None if matched == "-" else Path(matched))
