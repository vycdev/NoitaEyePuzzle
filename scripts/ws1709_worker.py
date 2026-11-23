"""Adapt selected proposals to the two frozen solvers without changing search."""
from contextlib import contextmanager
import inspect
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

from ft1578_runtime import ROOT, read, write

ASSETS = ROOT / "generated/sealed57_1709/assets"
NATIVE = ASSETS / "ws1709_root.dylib"
FROZEN_LOAD = '''    with np.load(soft, allow_pickle=False) as data:
        q = data["q"].tolist()
        ranking, menu_counts = NativeRanking().rows(case, data["moves"], mode=int(arm == "random"))
    guess = dict(q=q, T=[row[0] for row in ranking])
'''
PROPOSAL_LOAD = '''    proposal = read(soft)
    ranking, menu_counts = proposal["rankings"], proposal["menu_counts"]
    q = proposal["q"]
    guess = dict(q=q, T=proposal["T"])
    assert len(ranking) == len(menu_counts) == case.a
    assert all(rows[0] == first and len(rows) == min(size, LEVELS[-2])
               for rows, first, size in zip(ranking, guess["T"], menu_counts, strict=True))
'''


@contextmanager
def empty_emission_guard(stock):
    from ck1571_transport import CompactCopyPool

    class EmptyEmission(Exception):
        pass

    original_emit, original_build = CompactCopyPool.emit, stock.build

    def emit(pool, edge):
        choices = original_emit(pool, edge)
        if not choices:
            # The frozen emitter has already added exactly_one([]), an empty
            # SAT clause. This build has no model and no suffix route to form.
            raise EmptyEmission(pool.formula)
        return choices

    def build(solver, case, root, variant):
        try:
            return original_build(solver, case, root, variant)
        except EmptyEmission as error:
            return SimpleNamespace(names=None, formula=error.args[0])

    with patch.object(CompactCopyPool, "emit", emit), patch.object(stock, "build", build):
        yield


def ranked(packet, root, selected, output, end, parent):
    import wt1694_solver as frozen
    from fm1577_worker import limit_reads

    paths = [packet, root, selected, output, output.with_suffix(".json.tmp")]
    frozen.limit_search_reads(paths)
    limit_reads(paths)
    source = inspect.getsource(frozen.search)
    assert source.count(FROZEN_LOAD) == 1
    scope = vars(frozen).copy()
    exec(compile(source.replace(FROZEN_LOAD, PROPOSAL_LOAD), frozen.__file__, "exec"), scope)
    with empty_emission_guard(frozen.stock):
        scope["search"](frozen.stock.load_case(packet), read(root), "compact", selected,
                        "ranked", end, output, parent)


def exact(packet, root, first, settings, output, journal, end, parent):
    import eh1708_inputs as frozen_inputs
    from eh1708_solver import run
    from fm1577_worker import limit_reads
    from wt1694_solver import stock

    frozen_inputs.NATIVE = NATIVE
    native_tmp = output.with_suffix(".native")
    limit_reads([packet, root, first, settings, output, output.with_suffix(".json.tmp"),
                 journal, NATIVE, native_tmp.with_suffix(".prefix"),
                 native_tmp.with_suffix(".root.json")])
    with empty_emission_guard(stock):
        run(packet, root, first, settings, output, journal, None, parent, end)


def export_root(packet, root):
    from ch1704_native import NativeRoot
    import ch1704_native
    from wt1694_solver import stock

    ch1704_native.NATIVE_LIBRARY = NATIVE
    native = NativeRoot(root.with_name(root.stem + ".export"))
    case = stock.load_case(packet)
    result = native.propagate(case, [], (), cap=90)
    if not result:
        raise RuntimeError("Native root export capped")
    write(root, {k: result[k] for k in ("status", "root_complete", "root_consistent", "root_domains")})


def known(packet, root, evaluator, output):
    from ch1704_inputs import audit_domains
    from nj1606_common import replay
    from wt1694_solver import stock

    key = read(evaluator)
    physical = replay(read(packet), key, "L1249")
    masks = audit_domains(stock.load_case(packet), read(root), key)
    write(output, dict(status="PASS", physical=physical, masks=masks))


def build():
    import ch1704_native
    ch1704_native.NATIVE_LIBRARY = NATIVE
    ch1704_native.NATIVE_COPY = ASSETS / "ws1709_root.cpp"
    ch1704_native.build()


def main():
    mode, *args = sys.argv[1:]
    if mode == "build":
        build()
    elif mode in {"ranked", "exact"}:
        target = ranked if mode == "ranked" else exact
        target(*map(Path, args[:-2]), float(args[-2]), int(args[-1]))
    elif mode == "root":
        export_root(*map(Path, args))
    elif mode == "known":
        known(*map(Path, args))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
