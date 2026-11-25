"""Transport a supplied reader vector through the frozen width-four pipeline."""
from contextlib import contextmanager
from inspect import getsource
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT
import w83_1758_runtime as runtime

WORK = ROOT / "generated/layoutread_1776"
OUT = ROOT / "results/layoutread_1776_20261125"
ASSETS = WORK / "assets"


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def configure():
    runtime.WORK, runtime.OUT, runtime.ASSETS = WORK, OUT, ASSETS
    import w83_1758_run as run
    import w83_1758_worker as worker

    run.WORK = WORK
    run.OUT = OUT
    run.ASSETS = worker.ASSETS = ASSETS
    run.files = lambda tag: tuple(WORK / "inputs" / f"{tag}.{kind}.json"
                                  for kind in ("packet", "root"))
    return run, worker


def build():
    from w83_1758_build import build, native_source

    def with_readers():
        code = replace_once(native_source(),
                            "readers[x]=n*x/a;",
                            'if(!(in>>readers[x])||readers[x]<0||readers[x]>=n)'
                            'throw runtime_error("bad supplied reader");')
        return code
    with patch("w83_1758_build.native_source", with_readers):
        return build()


@contextmanager
def python_readers():
    import nj1606_common
    import wt1694_solver
    from nj1775_model import separated

    def check(packet, cards=None):
        assert packet["n"] == 83 and packet["a"] == 27 and cards in (None, 83)
        readers = packet["sites"]
        assert len(readers) == 27 and all(type(r) is int and 0 <= r < 83 for r in readers)
        assert separated(readers, 83)
        # The archived check validates the geometry and glyph/letter ranges.
        check_packet(packet | {"sites": [83 * x // 27 for x in range(27)]}, cards)

    check_packet = nj1606_common.check_packet
    source = replace_once(
        getsource(wt1694_solver.adapt),
        "    assert case.readers == [case.n * x // case.a for x in range(case.a)]\n",
        "",
    )
    scope = vars(wt1694_solver).copy()
    exec(compile(source, wt1694_solver.__file__, "exec"), scope)
    with patch.object(nj1606_common, "check_packet", check), \
            patch.object(wt1694_solver, "adapt", scope["adapt"]), \
            patch("ss1686_moves.check_packet", check):
        yield


def native_request(original, width, case, destination, cap):
    original(width, case, destination, cap)
    lines = destination.read_text().splitlines()
    lines.insert(2 + case.a, " ".join(map(str, case.readers)))
    destination.write_text("\n".join(lines) + "\n")


class Worker(runtime.Worker):
    """Launch only our entry point, with the unchanged footprint/CPU guard."""

    def __init__(self, tag, args, cap, *, awake_cap=None, limit=runtime.LIMIT):
        # Reuse the archived launcher, sampling and wait4 implementation.
        entry = ROOT / "scripts/w83_1758_worker.py"
        original = runtime.subprocess.Popen

        def launch(command, **options):
            assert command[5] == str(entry)
            command[5] = str(ROOT / "scripts/lr1776_width.py")
            return original(command, **options)

        with patch.object(runtime.subprocess, "Popen", launch):
            super().__init__(tag, args, cap, awake_cap=awake_cap, limit=limit)


def main():
    _, worker = configure()
    original = worker.native_request
    runtime.check_limit(int(sys.argv[1]))
    if sys.argv[2] == "probe":
        return
    with python_readers(), patch.object(
        worker, "native_request",
        lambda width, case, dest, cap: native_request(original, width, case, dest, cap),
    ), patch.object(worker, "check_limit"):
        worker.main()


if __name__ == "__main__":
    main()
