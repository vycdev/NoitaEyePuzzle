"""Local clock, pinned assets and guarded child launches for step 1772."""
import ctypes
from pathlib import Path
import shutil
import sys

from ft1578_runtime import (GIB, ROOT, awake, environment, free_disk, interruptible, pin, read,
                            task_info, utc, verify, write)
from se1731_panel import checked, confirm_pushed, git, publish
import sh1723_run as frozen

WORK = ROOT / "generated/hiddenw4_1772"
OUT = ROOT / "results/hiddenw4_1772_20261125"
ASSETS = WORK / "assets"
V4W = ROOT / "results/sealed83_840_1739_20261124"
WIDTH = ROOT / "results/width83_1758_20261125"
SEAL = ROOT / "results/sealw4_1763_20261125"
STARTS = tuple(read(V4W / "V4W_FREEZE.json")["start_order"])
CUTS = tuple(read(V4W / "V4W_FREEZE.json")["cuts"])
RESERVE = 300


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name):
    if remaining() <= RESERVE:
        raise TimeoutError("Hard awake closeout reserve reached")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk())


def pinned_assets():
    v4w_path = V4W / "V4W_FREEZE.json"
    w4_path = WIDTH / "FREEZE.json"
    for path, revision in ((v4w_path, "0bcc8255c"), (w4_path, "914cb3be0")):
        assert confirm_pushed(path, revision) == confirm_pushed(path)
    v4w, w4 = read(v4w_path), read(w4_path)
    assert tuple(map(tuple, v4w["reader"]["phases"])) == frozen.PHASE_CAPS
    assert v4w["reader"]["cpu_seconds"] == frozen.READ_CPU
    checks = read(V4W / "STAGE0.json")
    work = read(V4W / "WORK_VERIFY.json")
    protocol = read(checked(v4w["inherited_protocol"]))
    legacy = read(checked(protocol["inherited"]))
    guard = read(checked(protocol["memory_correction"]))
    code = [*v4w["code"], v4w["generator"], *w4["code"], *protocol["code"],
            *legacy["code"].values(), *guard["code"], work["inherited_schedule"]]
    for spec in code:
        verify(spec)
    inherited = {
        **legacy["assets"],
        "kernels.dylib": checks["rebuilt"],
        "proposal-footprint": work["launcher"],
    }
    inherited.update({Path(s["path"]).name: s for s in guard["assets"]})
    inherited.update({"w4-" + Path(s["path"]).name: s for s in w4["assets"]})
    assets = {}
    for name, spec in inherited.items():
        target = ASSETS / name
        source = checked(spec)
        if not target.exists():
            shutil.copy2(source, target)
        assets[name] = verify(spec, target)
    assert assets["kernels.dylib"]["sha256"] == checks["native_build"]["sha256"]
    revisions = {
        "v4w_native": ("9c9236f13", ("fp1737_native.py", "fp1737_kernels.cpp", "fp1737_rank.cpp")),
        "w4_generator": ("914cb3be0", ("wd1259_model.py", "sd1716_packets.py", "mb1405_decode.cpp")),
        "w4_repair": ("914cb3be0", ("eh1708_solver.py", "rr1702_solver.py", "sp1710_search.py")),
    }
    extra = []
    for rev, names in revisions.values():
        for name in names:
            path = ROOT / "scripts" / name
            assert path.read_bytes() == git("show", f"{rev}:scripts/{name}").stdout
            extra.append(pin(path))
    seal_check = SEAL / "STAGE0.json"
    prior = read(seal_check)["checks"]
    carried = ("w83_1758_common.py", "w83_1758_rank.cpp", "w83_1758_sat.py", "eh1708_solver.py")
    for name in carried:
        path = f"scripts/{name}"
        verify(dict(prior[path], path=path))
    return dict(v4w=pin(v4w_path), w4=pin(w4_path), whole_text_seal_check=pin(seal_check),
                code=[*code, *extra], assets=assets)


def configure():
    environment(WORK / "tmp")
    interruptible()
    for folder in ("assets", "inputs", "evaluator", "solve", "sources", "logs"):
        (WORK / folder).mkdir(exist_ok=True)
    (WORK / "evaluator").chmod(0o700)
    frozen.SOLVER = WORK / "logs"

    def command(phase, cap, *args):
        # The engine inherits v4w's tighter pre-exec cap. All other runs get 5 GiB.
        limit = 9 * GIB // 2 if phase == "engine" else 5 * GIB
        entry = [sys.executable, "-B", ROOT / "scripts/hw1772_worker.py", limit, phase, *args]
        if cap is None:
            return list(map(str, [ASSETS / "proposal-footprint", limit, *entry]))
        return list(map(str, [ASSETS / "sh1723_footprint", limit, cap, *entry]))

    frozen.command = command


class Worker(frozen.Worker):
    def __init__(self, stem, phase, cap, args):
        self.free = free_disk()
        self.usage = (ctypes.c_uint64 * 64)()
        self.peak = self.threads = 0
        self.limit = 9 * GIB // 2 if phase == "engine" else 5 * GIB
        super().__init__(stem, phase, cap, args)

    def poll(self, stop=False):
        from sh1727_panel import footprint

        self.peak = max(self.peak, footprint(self.child.pid, self.usage))
        self.threads = max(self.threads, task_info(self.child.pid)[2])
        result = super().poll(stop or remaining() <= RESERVE)
        if result is None:
            return None
        log = (ROOT / result["log"]["path"]).read_text()
        confirmed = f"FOOTPRINT_ACTIVE {self.limit}\n" in log
        if result["status"] == "ERROR" and result["returncode"] == -9 and confirmed:
            if 10 * max(self.peak, result["peak_rss_bytes"]) >= 9 * self.limit:
                result["status"] = "MEMORY_CAP"
        result.update(footprint_confirmed=confirmed, footprint_limit_bytes=self.limit,
                      peak_sampled_lifetime_footprint_bytes=self.peak, peak_sampled_threads=self.threads,
                      free_bytes_before=self.free)
        if result["status"] == "FINISHED" and not confirmed:
            result["status"] = "ERROR"
        return result
