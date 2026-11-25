"""Pin the v4w implementation, build local assets and run one guarded child."""
from pathlib import Path
from shutil import copy2
import signal
import subprocess
import sys
import time
from unittest.mock import patch

from ft1578_runtime import GIB, ROOT, awake, free_disk, pin, read, utc, verify, write
from lv1779_worker import ASSETS, WORK, install_sites
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import confirm_pushed, git, publish
import sh1723_run as frozen

OUT = ROOT / "results/layoutv4w_1779_20261125"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = ROOT / "results/sealed83_840_1739_20261124"
FREEZE = ARCHIVE / "V4W_FREEZE.json"
V4W_REV = "0bcc8255ca0eb40d3992ebe9c7e35d0269350870"
WORKERS = WORK / "workers"
WORKER = ROOT / "scripts/lv1779_worker.py"
FLOOR = [83 * x // 27 for x in range(27)]


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def tick(reserve=0):
    if awake() >= deadline() - reserve:
        raise TimeoutError("Step 1779 awake limit reached")


def checkpoint(name, **row):
    start = read(OUT / "START.json")
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - start["start_awake"], 3),
               remaining_awake_seconds=round(deadline() - now, 3), **row)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(name):
    tick(90)
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk())


def prior(spec):
    relative = Path(spec["path"])
    assert relative.parts[:2] in (("generated", "sealed83_840_1739"),
                                  ("generated", "bracket83_1749")), relative
    path = LANE1 / relative
    verify(spec, path)
    return path


def build_assets():
    from ch1704_native import build as original_build
    import ch1704_native

    start = read(OUT / "START.json")
    upstream = start["upstream"]
    assert git("merge-base", "--is-ancestor", upstream, "HEAD").returncode == 0
    assert confirm_pushed(FREEZE, upstream) == V4W_REV
    rule = read(FREEZE)
    protocol = read(ROOT / verify(rule["inherited_protocol"])["path"])
    inherited = read(ROOT / verify(protocol["inherited"])["path"])
    correction = read(ROOT / verify(protocol["memory_correction"])["path"])
    assets = inherited["assets"]
    work = read(ARCHIVE / "WORK_VERIFY.json")
    native = read(ROOT / "results/fastprop83_1737_20261124/REPRODUCTION.json")["native_build"]
    pins = [*rule["code"], rule["generator"], rule["geometry"], rule["pre_read_cutoff"],
            rule["archived_comparison"], *protocol["code"],
            *(protocol[key] for key in ("continuation", "inherited", "memory_correction",
                                         "read_compatibility", "opened_feasibility", "original")),
            *inherited["code"].values(), inherited["schedule"], *correction["code"]]
    for spec in pins:
        verify(spec)
    assert rule["reader"]["phases"] == [list(phase) for phase in frozen.PHASE_CAPS]
    assert rule["reader"]["cpu_seconds"] == frozen.READ_CPU == 1500
    built = {}

    def compile_asset(name, command, spec=None, install_names=(None,)):
        tick(90)
        target = (WORK if name in ("proposal-footprint", "kernels.dylib") else ASSETS) / name
        for install_name in install_names:
            flags = ["-Wl,-install_name," + install_name] if install_name else []
            args = [*command, *flags, "-o", str(target)]
            subprocess.run(args, check=True, timeout=90)
            actual = pin(target)
            if spec is None or actual["sha256"] == spec["sha256"]:
                break
        if spec is not None:
            verify(spec, target)
        built[name] = dict(actual=actual, original=spec, command=args)
        return target

    source = ASSETS / "ws1709_root.cpp"
    with patch.object(ch1704_native, "NATIVE_COPY", source), patch.object(ch1704_native.os, "execvp") as call:
        original_build()
    root_command = call.call_args.args[1][:-2]
    ws = "ws1709_root.dylib"
    rebuilt = compile_asset(ws, root_command, assets[ws],
                            (str(LANE1 / "generated/sealed57_1709/assets" / ws),))
    rebuilt.rename(ASSETS / f"{ws}.frozen")
    built[ws]["actual"] = pin(ASSETS / f"{ws}.frozen")
    sp = "sp1710_root.dylib"
    repair_source = ASSETS / "ch1704_root.cpp"
    copy2(source, repair_source)
    original_install = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/corehit57_1704/ch1704_root.dylib"
    repaired = compile_asset(sp, [str(repair_source) if item == str(source) else item
                                 for item in root_command], assets[sp], (str(original_install),))
    repaired.rename(ASSETS / f"{sp}.frozen")
    built[sp]["actual"] = pin(ASSETS / f"{sp}.frozen")

    source_text = source.read_text()
    old = "readers[x]=n*x/a;"
    assert source_text.count(old) == 1
    explicit = ASSETS / "explicit_root.cpp"
    explicit.write_text(source_text.replace(old, (
        'if(!(in>>readers[x])||readers[x]<0||readers[x]>=n||'
        'find(readers.begin(),readers.begin()+x,readers[x])!=readers.begin()+x)'
        'throw runtime_error("bad supplied reader");'
    )))
    compile_asset("explicit_root.dylib", [str(explicit) if item == str(source) else item
                                         for item in root_command])
    for name in ("ws1709_root.dylib", "sp1710_root.dylib"):
        copy2(ASSETS / "explicit_root.dylib", ASSETS / name)
    compile_asset("deadline.dylib", ["clang++", "-std=c++17", "-O2", "-dynamiclib",
                                    "scripts/cw1656_deadline.cpp"], assets["deadline.dylib"],
                  tuple(str(base / "generated" / folder / "deadline.dylib")
                        for folder in ("split43_1665", "hiddenengine43_1699/assets")
                        for base in (LANE1, ROOT)))
    compile_asset("rank.dylib", ["clang++", "-O3", "-std=c++17", "-dynamiclib",
                                "scripts/wt1694_rank.cpp"], assets["rank.dylib"],
                  tuple(str(base / "generated/hiddenengine43_1699/assets/rank.dylib")
                        for base in (LANE1, ROOT)))
    for spec in correction["assets"]:
        name = Path(spec["path"]).name
        flags = ["-DSH1723_LIBRARY", "-dynamiclib"] if name.endswith(".dylib") else []
        locations = tuple(str(base / spec["path"]) for base in (LANE1, ROOT)) + (spec["path"],)
        compile_asset(name, ["clang", "-O2", *flags, "scripts/sh1723_footprint.c"], spec,
                      locations if flags else (None,))
    compile_asset("proposal-footprint", ["clang", "-O2", "-Wall", "-Wextra", "-Werror",
                                         "scripts/s83_1739_footprint.c"], work["launcher"])
    compile_asset("kernels.dylib", ["clang++", "-std=c++20", "-O3", "-ffp-contract=off",
                                    "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                                    "scripts/fp1737_kernels.cpp", "scripts/fp1737_rank.cpp",
                                    "-framework", "Accelerate"], native,
                  ("generated/fastprop83_1737/kernels.tmp.dylib",))
    return dict(upstream=upstream, freeze=pin(FREEZE), freeze_commit=V4W_REV,
                verified_pins=pins, native=built,
                active_roots=[pin(ASSETS / name) for name in ("ws1709_root.dylib", "sp1710_root.dylib")],
                root_source=pin(explicit))


def configure():
    from sh1727_panel import install_telemetry

    frozen.ASSETS = ASSETS
    frozen.SOLVER = WORKERS
    frozen.deadline = lambda _: deadline() + 210
    install_sites()
    base = frozen.Worker

    class Worker(base):
        def __init__(self, stem, phase, cap, args):
            self.limit = 9 * GIB // 2 if phase == "engine" else 5 * GIB
            super().__init__(stem, phase, cap, args)

        def poll(self, stop=False):
            row = super().poll(stop)
            if row is None:
                return None
            confirmed = f"FOOTPRINT_ACTIVE {self.limit}\n" in self.log.read_text()
            row.update(footprint_limit_bytes=self.limit, footprint_confirmed=confirmed)
            if row["status"] == "ERROR" and row["returncode"] == -signal.SIGKILL and confirmed:
                if 100 * row["peak_rss_bytes"] >= 95 * self.limit:
                    row["status"] = "MEMORY_CAP"
            if row["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"} and not confirmed:
                row["status"] = "ERROR"
            return row

    def command(phase, cap, *args):
        limit = str(9 * GIB // 2 if phase == "engine" else 5 * GIB)
        if phase == "native-work":
            assert cap is None
            heading = [str(WORK / "proposal-footprint"), limit]
        else:
            heading = [str(ASSETS / "sh1723_footprint"), limit, str(cap)]
        return [*heading, sys.executable, "-B", str(WORKER), limit, phase, *map(str, args)]

    frozen.Worker, frozen.command = Worker, command
    install_telemetry()


def export(tag, packet):
    import ws1709_worker
    from nj1606_common import check_packet

    check_packet(packet, 83)
    directory = WORK / "inputs"
    pair = tuple(directory / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    write(pair[0], packet)
    ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
    ws1709_worker.export_root(*pair)
    assert read(pair[1])["root_complete"]
    return pair, proposal_inputs(pair, directory / f"{tag}.prefix.packet.json")


def propose(tag, pair, on_start=None):
    from ji1728_run import choose
    from s83_1739_calibrate import check_work, collect, started

    progress = WORKERS / f"{tag}.starts.json"
    rows = read(progress) or []
    order = read(FREEZE)["start_order"]
    assert [row["index"] for row in rows] == order[:len(rows)]
    schedule = read(frozen.SCHEDULE)["starts"]
    for index in order[len(rows):]:
        tick(90)
        job = started(tag, "native-work", index, pair, rows, WORKERS)
        child = job[0]
        try:
            while (row := collect(job, deadline() - 90)) is None:
                time.sleep(.75)
        finally:
            if child.child.returncode is None:
                child.poll(True)
        if row["timing"]["status"] == "SESSION_LIMIT":
            raise TimeoutError(f"{tag} start {index} reached the awake limit")
        check_work(row, schedule)
        if on_start is not None:
            on_start(row)
        rows.append(row)
        write(progress, rows)
        print(tag, index, row["hits"], row["timing"]["cpu_seconds"], flush=True)
    return dict(selection=choose(rows), starts=rows, input_signature=proposal_signature(pair),
                cpu_seconds=round(sum(r["timing"]["cpu_seconds"] for r in rows), 6))
