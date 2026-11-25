"""Rebuild the named archived crib input and check the frozen puzzle worker."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from unittest.mock import patch

import cs1767_packets as allocation
import cs1767_run as wrapper
from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1606_common import LENGTHS, replay
from sd1716_packets import plant
from se1731_panel import confirm_pushed, git

OUT = ROOT / "results/sealcrib720_1773_20261125"
WORK = ROOT / "generated/sealcrib720_1773"
ASSETS = WORK / "assets"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = ROOT / "results/cribshape83_1767_20261125"
V4W = allocation.V4W
CONTROL_SEEDS = (17730201, 17730831)
CLOSEOUT = 240


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def check_clock():
    if awake() >= deadline():
        raise TimeoutError("The four-hour awake limit has elapsed")


def checkpoint(name, **fields):
    check_clock()
    left = deadline() - awake()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def packet_pair(tag, packet, directory="packets"):
    import ws1709_worker
    from nj1606_common import check_packet
    from s83_1739_work import proposal_inputs, proposal_signature

    folder = WORK / directory
    folder.mkdir(mode=0o700, exist_ok=True)
    pair = tuple(folder / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    check_packet(packet, 83)
    write(pair[0], packet)
    ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
    ws1709_worker.export_root(*pair)
    root = read(pair[1])
    assert root["root_consistent"] and root["root_complete"]
    prefix = proposal_inputs(pair, folder / f"{tag}.prefix.packet.json")
    return dict(packet=pin(pair[0]), root=pin(pair[1]), proposal_packet=pin(prefix[0]),
                proposal_signature=proposal_signature(prefix))


def route():
    wrapper.WORK = WORK
    wrapper.WORKERS = WORK / "workers"
    wrapper.ASSETS = ASSETS
    wrapper.WORKER = ROOT / "scripts/sc1773_worker.py"
    wrapper.OUT = OUT
    wrapper.deadline = deadline
    wrapper.CLOSEOUT_SECONDS = CLOSEOUT


def historical(spec):
    relative = Path(spec["path"])
    path = ROOT / relative
    if not path.is_file():
        assert relative.parts[:2] in (("generated", "bracket83_1749"),
                                      ("generated", "sealed83_840_1739")), relative
        path = LANE1 / relative
    verify(spec, path)
    return path


def audit():
    v4w = read(V4W)
    freeze = ARCHIVE / "FREEZE.json"
    compat = ARCHIVE / "WRAPPER_COMPATIBILITY.json"
    assert confirm_pushed(V4W) == allocation.REVISION
    assert confirm_pushed(freeze).startswith("a9d730205")
    assert confirm_pushed(compat).startswith("d77b1e751")
    for spec in read(freeze)["code"]:
        raw = git("show", f"a9d730205:{spec['path']}").stdout
        assert (len(raw), sha256(raw).hexdigest()) == (spec["bytes"], spec["sha256"])
    for spec in read(compat)["code"]:
        verify(spec)
        confirm_pushed(ROOT / spec["path"], "d77b1e751")
    protocol = read(ROOT / v4w["inherited_protocol"]["path"])
    inherited = read(ROOT / protocol["inherited"]["path"])
    correction_path = ROOT / protocol["memory_correction"]["path"]
    assert confirm_pushed(correction_path).startswith("6ceee4c52")
    correction = read(correction_path)
    specs = (*v4w["code"], v4w["generator"], v4w["geometry"], v4w["pre_read_cutoff"],
             *protocol["code"], *(protocol[field] for field in ("continuation", "inherited",
                       "memory_correction", "read_compatibility", "opened_feasibility", "original")),
             *inherited["code"].values(), inherited["schedule"], *correction["code"])
    for spec in specs:
        verify(spec)
    return dict(v4w_revision=allocation.REVISION, allocation_commit=confirm_pushed(freeze),
                wrapper_commit=confirm_pushed(compat), correction_commit=confirm_pushed(correction_path),
                code_and_receipt_pins=len(specs)), inherited, correction


def build_assets(inherited, correction):
    import ch1704_native

    ASSETS.mkdir(exist_ok=True)
    ws = "ws1709_root.dylib"
    sp = "sp1710_root.dylib"
    built = {}

    def build(name, args, spec, install_names=(None,)):
        target = (WORK if name in ("proposal-footprint", "kernels.dylib") else ASSETS) / name
        for install_name in install_names:
            command = [*args, *(["-Wl,-install_name," + install_name] if install_name else []),
                       "-o", str(target)]
            subprocess.run(command, check=True, timeout=90)
            if pin(target)["sha256"] == spec["sha256"]:
                break
        actual = pin(target)
        built[name] = dict(actual=actual, original=spec, byte_identical=actual["sha256"] == spec["sha256"],
                           command=command)
        return target

    original_assets = inherited["assets"]
    source = ASSETS / "ws1709_root.cpp"
    with patch.object(ch1704_native, "NATIVE_COPY", source), patch.object(ch1704_native.os, "execvp") as launch:
        ch1704_native.build()
    command = launch.call_args.args[1][:-2]
    build(ws, command, original_assets[ws], (str(LANE1 / "generated/sealed57_1709/assets" / ws),))
    original_root = ROOT.with_name("NoitaEyePuzzle-lane3") / (
        "generated/shuffleproof43_1710/sp1710_assets/sp1710_root.dylib")
    root_receipt = ROOT / "results/hidden83_1720_20261124/FREEZE.json"
    confirm_pushed(root_receipt)
    verify(original_assets[sp], original_root)
    original_pin = pin(original_root)
    assert original_pin in read(root_receipt)["read_assets"].values()
    shutil.copyfile(original_root, ASSETS / sp)
    built[sp] = dict(actual=verify(original_assets[sp], ASSETS / sp), original=original_assets[sp],
                     byte_identical=True, copy_from=original_pin, copy_pin_receipt=pin(root_receipt))
    build("deadline.dylib", ["clang++", "-std=c++17", "-O2", "-dynamiclib", "scripts/cw1656_deadline.cpp"],
          original_assets["deadline.dylib"], tuple(str(base / directory / "deadline.dylib")
              for directory in ("generated/split43_1665", "generated/hiddenengine43_1699/assets")
              for base in (LANE1, ROOT)))
    build("rank.dylib", ["clang++", "-O3", "-std=c++17", "-dynamiclib", "scripts/wt1694_rank.cpp"],
          original_assets["rank.dylib"], tuple(str(base / original_assets["rank.dylib"]["path"].replace(
              "sealedhidden83_1723", "hiddenengine43_1699")) for base in (LANE1, ROOT)))
    for spec in correction["assets"]:
        name = Path(spec["path"]).name
        flags = ["-DSH1723_LIBRARY", "-dynamiclib"] if name.endswith(".dylib") else []
        install = tuple(str(base / spec["path"]) for base in (LANE1, ROOT)) + (spec["path"],) if flags else (None,)
        build(name, ["clang", "-O2", *flags, "scripts/sh1723_footprint.c"], spec, install)
    work = read(allocation.ARCHIVES[1739] / "WORK_VERIFY.json")
    build("proposal-footprint", ["clang", "-O2", "-Wall", "-Wextra", "-Werror",
                                "scripts/s83_1739_footprint.c"], work["launcher"])
    native = read(ROOT / "results/fastprop83_1737_20261124/REPRODUCTION.json")["native_build"]
    build("kernels.dylib", ["clang++", "-std=c++20", "-O3", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror",
          "-dynamiclib", "scripts/fp1737_kernels.cpp", "scripts/fp1737_rank.cpp", "-framework", "Accelerate"],
          native, ("generated/fastprop83_1737/kernels.tmp.dylib",))
    assert all(info["byte_identical"] for info in built.values()), [
        info for info in built.values() if not info["byte_identical"]]
    return built


def preflight():
    environment(WORK / "tmp")
    route()
    git("fetch", "origin", "main")
    data = {}
    name = "free disk"
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        data["free_bytes"] = free_disk()
        name = "v4w and concentrated-wrapper pins"
        data["pins"], inherited, correction = audit()
        name = "lane-local frozen native build"
        data["assets"] = build_assets(inherited, correction)
        name = "archived 1767 C720 FI1 packet, root and proposer input byte equality"
        old = allocation.ARCHIVES[1753]
        original = read(historical(read(old / "SEALED_INPUTS.json")["inputs"]["fi1"]["packet"]))
        oracle = read(old / "SESSION2_DIAGNOSTICS.json")["misses"]["fi1"]["true_row_reader"]
        assert oracle["correct"] == 1027 and oracle["exact_reset"]
        key = read(historical(oracle["witness"]))
        assert replay(original, key, "L1249") == oracle["physical"]
        cuts = allocation.allocations(LENGTHS)["720"]["C"]
        packet = allocation.allocate(original, key["plaintext"], cuts)
        pins = packet_pair("historical-fi1", packet, "preflight")
        expected = read(ARCHIVE / "PRE_READ_C720-1753-fi1.json")["inputs"]
        for field in ("packet", "root", "proposal_packet"):
            path = historical(expected[field])
            assert (ROOT / pins[field]["path"]).read_bytes() == path.read_bytes(), field
        assert pins["proposal_signature"] == expected["proposal_signature"]
        data["historical_rebuild"] = dict(expected=expected, rebuilt=pins, byte_identical=True)
        name = "fresh public-seed known-key round trip"
        source = ROOT / "results/near_class_replication_20261025/generated/sources/pg1400.txt"
        packet, key = plant("1773-control", source, *CONTROL_SEEDS)
        packet = allocation.allocate(packet, key["plaintext"], cuts)
        physical = replay(packet, key, "L1249")
        assert (physical["letters"], physical["messages"]) == (1027, 9)
        data["known_key"] = dict(source=pin(source), seeds=CONTROL_SEEDS, physical=physical)
        name = "5 GiB pre-exec footprint and fatal 64 MiB controls"
        data["footprint"] = wrapper.memory_probes()
        assert data["footprint"]["work-probe-5120"]["limit_bytes"] == 5 * GIB
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", failed_check=name, error=repr(error), **data)
        raise
    checkpoint("STAGE0", status="PASS", **data)


if __name__ == "__main__":
    preflight()
