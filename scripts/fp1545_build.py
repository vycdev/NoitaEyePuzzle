"""Rebuild the pinned PySAT CaDiCaL source locally with Apple clang."""
from io import BytesIO
from pathlib import Path
import re
import os
import sysconfig
import tarfile

from fp1545_run import BG_LANE, P3, PINS, job, outcome, successful
from fp1545_watch import OUT, WORK, checkpoint, supervise
from sc1409_replay_io import pin, read, verify, write

BASE = WORK / "native"
SOURCE_ARCHIVE = BG_LANE / "generated/so1519/python-sat.tar.gz"
ARCHIVE_PIN = dict(path=str(SOURCE_ARCHIVE), bytes=6113790,
                   sha256="826e9ef8a8086f5139c05eb89aaa05ebfa72f8a622cd7be429d10a2b1cbb1955")
SOURCE = BASE / "cadical300"
MODULE_NAME = "pysolvers" + sysconfig.get_config_var("EXT_SUFFIX")
FLAGS = ["-O3", "-mcpu=native", "-DNDEBUG", "-DQUIET", "-DNCLOSEFROM", "-DNBUILD", "-fPIC"]
CPP = ["-std=c++11", "-fno-strict-aliasing", "-Wno-deprecated"]


def command(stage, deadline, name, argv, cap=50, cwd=BASE):
    result = supervise([(name, cap, lambda _: argv, cwd)], deadline, stage)[name]
    if not successful(result):
        log = Path(result["log"]["path"]).read_text(errors="replace")
        raise RuntimeError(f"{name} failed: {log[-4500:]}")
    return result


def prepare(deadline):
    verify(ARCHIVE_PIN)
    if (BASE / "source-ready.json").exists():
        verify(read(BASE / "source-ready.json")["patched_makefile"])
        return
    SOURCE.mkdir(parents=True, exist_ok=True)
    with tarfile.open(SOURCE_ARCHIVE) as bundle:
        prefix = "python_sat-1.9.dev17/solvers/"
        for child in ("pysolvers.cc", "patches/cadical300.patch"):
            (BASE / Path(child).name).write_bytes(bundle.extractfile(prefix + child).read())
        packed = bundle.extractfile(prefix + "cadical300.tar.gz").read()
        with tarfile.open(fileobj=BytesIO(packed)) as archive:
            for member in archive.getmembers():
                parts = Path(member.name).parts
                selected = parts[1:] == ("scripts", "make-build-header.sh")
                if member.isfile() and len(parts) == 3 and (parts[1] == "src" or selected):
                    filename = "file0.cpp" if parts[2] == "file.cpp" else parts[2]
                    (SOURCE / filename).write_bytes(archive.extractfile(member).read())
    receipt = command("BUILD", deadline, "build-patch",
                      ["patch", "-f", "-s", "-p2", "-i", BASE / "cadical300.patch"], cwd=SOURCE)
    write(BASE / "source-ready.json", dict(public_source=ARCHIVE_PIN, patch=pin(BASE / "cadical300.patch"),
                                          patched_makefile=pin(SOURCE / "Makefile"), timing=receipt))


def build(kind, extra, deadline):
    reported_flags = FLAGS + extra
    build_dir = BASE / kind
    build_dir.mkdir(exist_ok=True)
    paths = re.search(r"^SOURCES\s*:= (.+)$", (SOURCE / "Makefile").read_text(), re.M)[1].split()
    paths = [*(SOURCE / name for name in paths), SOURCE / "kitten.c", BASE / "pysolvers.cc"]
    objects = []
    logs = []
    for path in paths:
        obj = build_dir / (path.stem + ".o")
        objects.append(obj)
        key = f"build-{kind}-{path.stem}"
        timing_path = WORK / "outputs" / (key + ".timing.json")
        if obj.exists() and timing_path.exists() and successful(read(timing_path)):
            logs.append(read(timing_path))
            continue
        if path.suffix == ".c":
            argv = ["clang", *reported_flags]
        elif path.name == "pysolvers.cc":
            # Keep the native binding unprofiled. Only the puzzle search core uses PGO.
            argv = ["clang++", *CPP, "-O3", "-DNDEBUG", "-DWITH_CADICAL300", "-I", BASE,
                    "-I", sysconfig.get_path("include")]
        else:
            argv = ["clang++", *CPP, *reported_flags, "-I", SOURCE]
        logs.append(command("BUILD", deadline, key, [*argv, "-c", path, "-o", obj]))
    module = build_dir / MODULE_NAME
    key = f"build-{kind}-link"
    timing_path = WORK / "outputs" / (key + ".timing.json")
    if not module.exists() or not timing_path.exists() or not successful(read(timing_path)):
        link_flags = [flag for flag in extra if flag.startswith(("-flto", "-fprofile-instr-generate"))]
        link = command("BUILD", deadline, key, ["clang++", *link_flags, "-bundle", "-undefined",
                       "dynamic_lookup", *objects, "-o", module], cap=180)
    else:
        link = read(timing_path)
    logs.append(link)
    return dict(module=pin(module), native_flags=reported_flags, jobs=len(logs),
                all_reaped=all(row["reaped"] for row in logs),
                sum_child_seconds=sum(row["awake_seconds"] for row in logs),
                max_rss=max(row["peak_rss_bytes"] for row in logs))


def train(deadline):
    instrumented = build("instrumented", ["-fprofile-instr-generate"], deadline)
    assert instrumented["all_reaped"]
    profile = BASE / "p3-fixed192.profraw"
    checkpoint("TRAINING_RETRY_START", status="RUNNING", root=P3, calls=192, instrumented=instrumented)
    base = os.environ["PYTHONPATH"]
    os.environ["PYTHONPATH"] = str(Path(instrumented["module"]["path"]).parent) + os.pathsep + base
    os.environ["LLVM_PROFILE_FILE"] = str(profile)
    try:
        spec = read(PINS)["cases"][P3]
        timing = supervise([job("pgo-p3-fixed192", 300, "search", spec, 192, "benchmark")],
                           deadline, "TRAINING")["pgo-p3-fixed192"]
    finally:
        os.environ["PYTHONPATH"] = base
        del os.environ["LLVM_PROFILE_FILE"]
    assert successful(timing) and profile.stat().st_size > 0, f"PGO training did not exit with counters: {timing}"
    measured = outcome("pgo-p3-fixed192", ".profile.json")
    assert measured["calls"] == 192 and measured["ended"] == "probe_complete"
    assert measured["module"]["sha256"] == instrumented["module"]["sha256"]
    profile_data = BASE / "p3.profdata"
    merge = command("TRAINING", deadline, "pgo-merge",
                    ["xcrun", "llvm-profdata", "merge", "-o", profile_data, profile])
    checkpoint("TRAINING", status="PASS", root=P3, calls=192, timing=timing, merge=merge, counters=measured["counters"],
               source_profile=pin(profile), profile=pin(profile_data), instrumented=instrumented)
    return profile_data


def candidates(deadline, kind):
    prepare(deadline)
    version = command("BUILD", deadline, "build-compiler", ["clang++", "--version"])
    compiler = Path(version["log"]["path"]).read_text().splitlines()[:3]
    extra = ["-flto"]
    if kind == "pgo-lto":
        receipt = WORK / "native/p3.profdata"
        if receipt.exists() and (OUT / "TRAINING.json").exists():
            verify(read(OUT / "TRAINING.json")["profile"])
        else:
            receipt = train(deadline)
        extra.append(f"-fprofile-instr-use={receipt}")
    else:
        assert kind == "lto"
    return dict(kind=kind, compiler=compiler, source=ARCHIVE_PIN, **build(kind, extra, deadline))
