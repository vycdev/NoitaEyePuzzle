"""Use the v4w work schedule with packet-sound L1249 masks and rounding."""
import ast
import ctypes
from pathlib import Path

from ft1578_runtime import ROOT, read
from sd1786_rule import ASSETS, WORK, landing_bans, legal, observations


def install(packet):
    import ds1484_packets
    import ji1728_continue
    import ji1728_joint
    import numpy as np
    import wt1694_solver
    from s83_1739_work import replace

    pairs = observations(packet["crib"], packet["ciphertext"], packet["a"])
    readers = packet["sites"]
    forbidden = [np.asarray(landing_bans(packet["n"], readers, pairs, x), dtype=np.intc)
                 for x in range(packet["a"])]

    native = ctypes.CDLL(str(ASSETS / "sound-rank.dylib")).sd1786_rank
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ints, ctypes.c_int,
                       doubles, ctypes.c_int, ints, ctypes.POINTER(ctypes.c_int), ints,
                       ctypes.POINTER(ctypes.c_int)]
    native.restype = ctypes.c_int

    def rank(n, letter, sites, a, weights, limit, mode, seed, truth, output, count):
        assert mode == 0 and a == len(readers) and list(sites) == readers
        banned = forbidden[letter]
        reference = ctypes.c_int()
        return native(n, letter, (sites[letter] - 1) % n, banned, len(banned),
                      weights, limit, output, count, truth, ctypes.byref(reference))

    def init(self):
        self.rank = rank

    def compatible(row, x, sites, n):
        return legal(row, x, sites, n, pairs)

    wt1694_solver.NativeRanking.__init__ = init
    ds1484_packets.legal_row = ji1728_continue.legal_row = compatible
    source_path = ROOT / "scripts/rx1254_soft.py"
    node = next(node for node in ast.parse(source_path.read_text()).body
                if isinstance(node, ast.FunctionDef) and node.name == "initialise")
    source = ast.unparse(node).replace(
        "list(range(0, 81, 3)) if (n, a) == (83, 27) else [n * i // a for i in range(a)]",
        "model_banks(n, a)")
    old = "mask[j, rs, rs[j]] = 0"
    assert source.count(old) == 1
    code = compile(source.replace(old, "mask[j, forbidden[j], rs[j]] = 0"),
                   str(source_path), "exec")

    def bind(scope):
        scope["forbidden"] = forbidden
        exec(code, scope)
        return scope

    old_scope = ji1728_joint.floor_scope
    ji1728_joint.floor_scope = ji1728_continue.floor_scope = lambda case: bind(old_scope(case))

    adapted_smooth = replace(wt1694_solver.smooth, ((
        '    exec(text.replace(old, "model_banks(n, a)"), scope)', "    bind(scope)"),))
    adapted_smooth.__globals__["bind"] = bind

    def smooth(case, destination):
        adapted_smooth.__globals__["SMOOTH_SECONDS"] = wt1694_solver.SMOOTH_SECONDS
        return adapted_smooth(case, destination)

    wt1694_solver.smooth = smooth
    # The bootstrap projector consumes the exact native root masks. The
    # scope's soft initializer uses the same observed-pair mask as rounding.
    return bind


def work(limit, packet, *args):
    import cs1767_worker
    import fp1737_native
    import wt1713_worker
    from s83_1739_work import replace

    frozen_install = fp1737_native.install
    frozen_proposal = wt1713_worker.proposal

    from s83_1739_work import check_limit
    import he1699_engine
    import ji1728_precheck
    import ji1728_continue
    import ji1728_joint
    import ms1705_worker
    import s83_1739_work
    import sh1723_run

    root, output, index, *base = args
    cs1767_worker.WORK, cs1767_worker.ASSETS = WORK, ASSETS
    cs1767_worker.allow_empty_prefixes()
    ji1728_precheck.ARCHIVE = ji1728_continue.ARCHIVE = WORK
    fp1737_native.WORK = ASSETS
    sh1723_run.ASSETS = he1699_engine.ASSETS = ms1705_worker.ASSETS = ASSETS
    check_limit(limit)
    frozen_install()
    bind = install(read(packet))
    s83_1739_work.install_work()
    proposal = replace(frozen_proposal, ((
        '        exec(compile(source.replace(old, "model_banks(n, a)"), str(initializer), "exec"), scope)',
        "        bind(scope)"),))
    proposal.__globals__["bind"] = bind
    packet, root, output = map(Path, (packet, root, output))
    index = int(index)
    if index < 16:
        proposal(packet, root, sh1723_run.SCHEDULE, output, index)
    elif index < 18:
        ji1728_joint.run(packet, root, output, ji1728_joint.STARTS[index-16],
                         float("inf"), ASSETS / "rank.dylib")
    else:
        ji1728_continue.run(packet, root, *map(Path, base), output)
