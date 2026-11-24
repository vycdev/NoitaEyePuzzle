"""Dispatch the 1726/1733 practice panel with task-local size adapters."""
import ctypes
import os
from pathlib import Path
import sys

import ls1748_data as ls

GUARD = ls.ASSETS / "memory.dylib"


def adapt_prefix(case):
    text, cipher = [], []
    assert case.readers == ls.readers(case.n)
    for known, body in zip(case.crib, case.ciphertext, strict=True):
        cut = known.index(None) if None in known else len(known)
        assert len(known) == len(body) and all(x is None for x in known[cut:])
        if cut:
            text.append(known[:cut])
            cipher.append(body[:cut])
    return dict(n=case.n, a=case.a, crib=text, ciphertext=cipher, fixed_actions=case.moves)


def prefix_packet(packet):
    assert packet["sites"] == ls.readers(packet["n"])
    assert packet["a"] == len(packet["sites"])
    assert not packet["names"] and dict(packet["moves"]) == {0: list(range(packet["n"]))}
    for field in ("crib", "ciphertext"):
        assert tuple(map(len, packet[field])) == ls.LENGTHS
    prefix = {k: packet[k] for k in ("n", "a")}
    prefix["fixed_actions"] = dict(packet["moves"])
    cuts = [row.index(None) if None in row else len(row) for row in packet["crib"]]
    for row, cut in zip(packet["crib"], cuts, strict=True):
        assert all(x is None for x in row[cut:])
    for field in ("crib", "ciphertext"):
        prefix[field] = [row[:cut] for row, cut in zip(packet[field], cuts, strict=True)]
    return prefix


def bind_adapters():
    import nj1606_common
    import ss1686_moves
    import wt1694_solver
    import ms1705_moves
    import hf1715_rerank

    wt1694_solver.adapt = adapt_prefix
    ss1686_moves.adapter = hf1715_rerank.adapter = prefix_packet
    nj1606_common.replay = ls.replay
    if ms1705_moves.bridge_step.__module__ == __name__:
        return
    normal_bridge = ms1705_moves.bridge_step

    def bridge(n, probabilities, paths, groups, avoidance):
        if not paths:
            # The empty observation sum is zero. Retain the existing prior update.
            return probabilities * 0, 0.0
        return normal_bridge(n, probabilities, paths, groups, avoidance)

    ms1705_moves.bridge_step = bridge


def dispatch(mode, *args):
    assert ctypes.CDLL(str(GUARD), mode=16).lp1722_memory_limit_mib() == 5120
    if mode == "guard":
        bytearray((5 << 30) + 1)
        raise AssertionError("Oversized allocation was admitted")
    if mode == "export":
        binary = str(ls.ASSETS / "root_export")
        os.execve(binary, [binary, *args, "root"], os.environ)
    if mode == "count":
        from ls1748_count import count
        packet, directory, destination = map(Path, args)
        ls.write(destination, count(ls.read(packet), directory))
        return

    def solver_reads(event, values):
        if event == "open" and isinstance(values[0], (str, bytes, Path)):
            path = Path(os.path.abspath(os.fsdecode(values[0])))
            if path.is_relative_to(ls.PLANTS) and path.name.endswith(".key.json"):
                raise PermissionError("The practice key is outside the solver inputs")

    sys.addaudithook(solver_reads)
    import ld1719_runtime
    ld1719_runtime.ASSETS, ld1719_runtime.TMP = ls.ASSETS, ls.TMP
    from ld1719_worker import main

    bind_adapters()
    main(mode, *args)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "guarded":
        dispatch(*args)
    else:
        env = dict(os.environ, DYLD_INSERT_LIBRARIES=str(GUARD), LP1722_MEMORY_DYLIB=str(GUARD))
        os.execve(sys.executable, [sys.executable, "-B", __file__, "guarded", mode, *args], env)
