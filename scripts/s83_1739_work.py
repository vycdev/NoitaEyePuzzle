"""Replace v4's proposal clocks with its existing complete work schedule."""
import ctypes
import inspect
from pathlib import Path
import resource
import signal
import subprocess
import sys
from textwrap import dedent

from ft1578_runtime import ROOT, pin, read, write
from s83_1739_checks import WORK
import sh1723_run as frozen

LAUNCHER = WORK / "proposal-footprint"


def build_launcher():
    source = ROOT / "scripts/s83_1739_footprint.c"
    subprocess.run(["clang", "-O2", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(LAUNCHER)],
                   check=True, timeout=25)
    return pin(LAUNCHER)


def replace(function, edits):
    """Apply checked edits only to the named function from the frozen source."""
    source = dedent(inspect.getsource(function))
    for old, new in edits:
        assert source.count(old) == 1, (function.__name__, old)
        source = source.replace(old, new)
    scope = dict(function.__globals__)
    exec(compile(source, inspect.getfile(function), "exec"), scope)
    return scope[function.__name__]


def install_work():
    import ji1728_continue as continuation
    import ji1728_joint as joint
    import ji1728_transport as transport
    import wt1694_solver as ranking

    # The fallback annealer's three restarts each run 160 iterations.
    # Its elapsed fields still record timing, but never determine its work.
    ranking.SMOOTH_SECONDS = float("inf")
    joint.search = replace(joint.search, (
        ("            if time.process_time() >= cpu_end and completed:\n                break\n", ""),
        ("        if time.process_time() >= cpu_end:\n            break\n", ""),
    ))
    continuation.polish = replace(transport.polish, (
        ("            if time.process_time() >= cpu_end:\n                break\n", ""),
        ("if not changes or time.process_time() >= cpu_end:", "if not changes:"),
    ))
    continuation.run = replace(continuation.run, (
        ("if (iteration + 1) % 24 and time.process_time() < 73:", "if (iteration + 1) % 24:"),
        ("        if time.process_time() >= 73:\n            break\n", ""),
    ))


def configure(directory, end):
    from fp1737_propose import configure as archived_configure

    archived_configure(directory)
    frozen.deadline = lambda _: end + 300
    command = frozen.command

    def launch(phase, cap, *args):
        if phase in {"stock-work", "native-work"}:
            assert cap is None
            memory = 5 * (1 << 30)
            return [str(LAUNCHER), str(memory), sys.executable, "-B", str(Path(__file__).resolve()),
                    str(memory), phase, *map(str, args)]
        return command(phase, cap, *args)

    frozen.command = launch


def check_limit(limit):
    library = ctypes.CDLL(str(frozen.ASSETS / "sh1723_footprint.dylib"))
    footprint = library.sh1723_footprint_limit
    footprint.restype = ctypes.c_uint64
    assert footprint() == limit
    assert not any(signal.getitimer(signal.ITIMER_PROF))
    assert resource.getrlimit(resource.RLIMIT_CPU) == (resource.RLIM_INFINITY,) * 2
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    print(f"FOOTPRINT_ACTIVE {limit}", flush=True)


def worker(limit, mode, packet, root, output, index, *base):
    check_limit(int(limit))
    from ji1728_precheck import ARCHIVE
    import he1699_engine
    import ji1728_continue
    import ji1728_joint
    import ms1705_worker
    from wt1713_worker import proposal

    packet, root, output = map(Path, (packet, root, output))
    index = int(index)
    ms1705_worker.ASSETS = he1699_engine.ASSETS = frozen.ASSETS
    if mode == "native-work":
        from fp1737_native import install

        install()
    install_work()
    if index < 16:
        proposal(packet, root, frozen.SCHEDULE, output, index)
    elif index < 18:
        ji1728_joint.run(packet, root, output, ji1728_joint.STARTS[index - 16],
                         float("inf"), ARCHIVE / "assets/rank.dylib")
    else:
        ji1728_continue.run(packet, root, *map(Path, base), output)


def proposal_inputs(pair, output):
    """Export the physical proposal input with a constant hidden suffix."""
    packet, root = pair
    data = read(packet)
    data["ciphertext"] = [[glyph if known is not None else 0 for known, glyph in zip(crib, body, strict=True)]
                          for crib, body in zip(data["crib"], data["ciphertext"], strict=True)]
    write(output, data)
    return output, root


def proposal_signature(pair):
    return {name: {k: value for k, value in pin(path).items() if k != "path"}
            for name, path in zip(("proposal_packet", "root"), pair, strict=True)}


if __name__ == "__main__":
    if sys.argv[2] == "probe":
        from sh1723_guarded_worker import probe

        check_limit(int(sys.argv[1]))
        probe()
    else:
        worker(*sys.argv[1:])
