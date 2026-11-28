"""Partition the unmodified js2005-v1 join by a crib reader's site."""
from contextlib import contextmanager, nullcontext
from itertools import chain
from time import process_time

from jc1962_cases import replay
from jl1966_cases import at_zero, pattern, rotate
from jl1966_model import next_key
from sb2005_model import build

BANDS = 8
ORDER = (0, 4, 2, 6, 1, 5, 3, 7)


class CpuCap(Exception):
    """The sheet ran out of CPU time before this cube closed."""


def split(case):
    """Use the first nonspace token and balanced contiguous non-space sites."""
    space = case["reader_count"] - 1
    token = next((a for a in chain.from_iterable(case["prefixes"]) if a != space), 0)
    sites = [p for p in range(case["n"]) if p != case["space_site"]]
    count = min(BANDS, len(sites))
    return token, [sites[i * len(sites) // count:(i + 1) * len(sites) // count]
                   for i in ORDER if i < count]


@contextmanager
def restrict(model, token, band):
    """Guard membership with a SAT assumption at every warm and full horizon."""
    solver = model.solver
    if not hasattr(model, "site"):
        yield
        return
    options = [model.site[token][p] for p in band if p in model.site[token]]
    guard = model.f.new()
    model.f.add([-guard, *options])
    original = solver.solve_limited

    def assumed(*args, **kwargs):
        return original(*args, assumptions=[guard], **kwargs)

    solver.solve_limited = assumed
    try:
        yield
    finally:
        solver.solve_limited = original


def complement_refuted(model, token, band, heartbeat=lambda: None):
    """A prefix UNSAT proof makes the band's guard redundant at all horizons."""
    if not hasattr(model, "site"):
        return False
    outside = [-lit for p, lit in model.site[token].items() if p in band]
    limit = process_time() + 5
    while process_time() < limit:
        heartbeat()
        model.solver.conf_budget(1000)
        answer = model.solver.solve_limited(assumptions=outside)
        if answer is not None:
            return not answer
    return False


@contextmanager
def cube_model(case, mode, token, band, heartbeat=lambda: None):
    model = build(case, mode)
    try:
        redundant = complement_refuted(model, token, band, heartbeat)
        if redundant:
            # The proof is external to the fresh join so it cannot change its
            # phase or learned state when selecting an otherwise identical key.
            original = model
            model = None
            original.solver.delete()
            model = build(case, mode)
        with nullcontext() if redundant else restrict(model, token, band):
            yield model, redundant
    finally:
        if model is not None:
            model.solver.delete()


def search(case, token, band, deadline, heartbeat=lambda: None):
    started = process_time()
    built = started
    witness, stats, shape, redundant = None, {}, {}, False

    def progress():
        heartbeat()
        if process_time() >= deadline:
            raise CpuCap

    try:
        with cube_model(case, "first", token, band, progress) as (model, redundant):
            built = process_time()
            try:
                witness = next_key(model, progress)
            finally:
                stats = model.solver.accum_stats()
                shape = model.shape()
            if witness is not None:
                assert witness["sites"][token] in band
                assert replay(case, witness) == len(case["ciphertext"])
            status = "KEY" if witness is not None else "UNSAT"
            if process_time() >= deadline:
                status, witness = "CAPPED", None
    except CpuCap:
        status = "CAPPED"
    return dict(status=status, witness=witness, stats=stats, shape=shape,
                complement_refuted=redundant,
                cpu_seconds=round(process_time() - started, 6),
                build_and_probe_cpu_seconds=round(built - started, 6))


def canonical_truth(packet, truth):
    """Express a plant in the exact gauge and token IDs of its solver packet."""
    space = packet["reader_count"] - 1
    crib, naming = pattern([row[:len(pre)] for row, pre in
                            zip(truth["plaintext"], packet["pattern"], strict=True)], space)
    assert crib == packet["pattern"]
    unseen = sorted(set(range(space)) - set(naming))
    tokens = sorted(set(range(space)) - set(naming.values()))
    naming.update(zip(unseen, tokens, strict=True))
    bank = [None] * (space + 1)
    for name, token in naming.items():
        bank[token] = truth["sites"][name]
    canonical = dict(truth, sites=bank,
                     plaintext=[[naming[a] for a in row] for row in truth["plaintext"]])
    canonical = rotate(canonical, bank[-1], name_order=tokens)
    assert replay(at_zero(packet), canonical) == len(packet["ciphertext"])
    return canonical


def key_parts(witness):
    return tuple(tuple(witness[field]) for field in ("q", "sites", "separator_row"))
