"""Run the frozen 1705 proposal with a checked native Sinkhorn port."""

import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import read, write
from mp1711_runtime import ASSETS

RANK = ASSETS / "rank.dylib"
NORMALIZE = ASSETS / "mp1711_sinkhorn.dylib"


def native_sinkhorn():
    import numpy as np

    normalize = ctypes.CDLL(str(NORMALIZE)).mp1711_normalize
    normalize.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    normalize.restype = None

    def sinkhorn(x, mask=None, iterations=12):
        # The archived .copy() produces C order even for transposed input.
        z = np.maximum(x, 1e-250, order="C")
        assert z.dtype == np.float64 and z.shape in {(37, 37), (43, 43)}
        if mask is not None:
            z *= mask
        normalize(z.ctypes.data, len(z), iterations)
        return z

    return sinkhorn


def verify_normalization(output):
    import numpy as np
    from ms1705_moves import archived_scope
    from types import SimpleNamespace

    rng = np.random.default_rng(1711001)
    fast = native_sinkhorn()
    checks = 0
    for n in (37, 43):
        reference = archived_scope(SimpleNamespace(n=n, a=27, readers=[]))["sinkhorn"]
        for _ in range(48):
            data = np.exp(rng.uniform(-700, 700, (n, n)))
            mask = rng.random((n, n)) > .45
            mask[0] = 0
            for x in (data, data.T):
                for allowed in (None, mask, mask.T):
                    for rounds in (5, 12, 20, 30):
                        expected = reference(x, allowed, rounds).view(np.uint64)
                        got = fast(x, allowed, rounds).view(np.uint64)
                        assert np.array_equal(expected, got)
                        checks += 1
    write(output, dict(status="PASS", bitwise_comparisons=checks, seed=1711001))


def start(packet, root, schedule, output, index):
    import he1699_engine
    import ms1705_moves
    from ms1705_worker import candidate, restrict

    spec = read(schedule)["starts"][index]
    original_scope = ms1705_moves.archived_scope
    normalize = native_sinkhorn()

    def scope(case):
        archived = original_scope(case)
        archived["sinkhorn"] = normalize
        return archived

    # The archive start still uses its original wall cap and exact implementation.
    he1699_engine.ASSETS = ASSETS
    restrict(packet, root, output, output.with_suffix(".json.tmp"), output.with_suffix(".npz"), RANK)
    # candidate expects the archived rank basename.
    with patch.object(ms1705_moves, "archived_scope", scope):
        candidate(packet, root, output, spec)


def ending_score(packet, raw, output, paths, stop):
    from mp1711_stock_ending import select_in_child

    select_in_child(packet, raw, output, paths, stop)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "start":
        start(*map(Path, args[:-1]), int(args[-1]))
    elif mode == "check":
        verify_normalization(Path(args[0]))
    elif mode == "ending":
        ending_score(*map(Path, args[:-1]), float(args[-1]))
    else:
        raise ValueError(mode)
