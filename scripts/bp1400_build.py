"""Task-local adapter for the frozen BANKREBUILD bank builder and conditioning."""
import json
from pathlib import Path
import types

import bp1400_run as port
from bp1400_run import (BIN, G, OLD, R, RB, ROOT, ThreadPoolExecutor, awake,
                        bankread, bankwrite, check_pin, checkpoint, clock,
                        event, extract, flat, itertools, np, os, pin, read,
                        readers, shutil, subprocess, sys, time, timed, write)

POOL_CAPS = (1200, 1200, 1200, 600, 600, 600)
PY = sys.executable
BUILDER_FILES = (
    "b2_1358_banks.cpp", "tt1298_child.py", "tt1298_search.cpp",
    "tq1283_child.py", "tq1283_common.py", "rx1254_soft.py", "nh1266_soft.py",
    "ln1350_run.py", "lb1370_run.py", "rb1388_run.py", "rb1388_pipeline.py",
    "ng1381_run.py", "fb1385_run.py", "mc1383_run.py", "fb1385_refill.cpp",
    "bf1396_refill.cpp", "ng1381_support.h",
)
extract("tq1283_child.py", {"native_input", "parse"}, globals())
extract("ln1350_run.py", {"prefix"}, globals())


def stageleft():
    return port.HARD_CAP - (awake() - read(R / "START.json")["start_awake"]) - 120


def pool_worker(tag, index, seed, assets):
    from scipy.optimize import linear_sum_assignment

    def checked_clock(stage, **_):
        return clock(f"{tag} pool {index} {stage}", launch=True)

    class Managed:
        """The outer slot owns this child's process group."""
        def __init__(self, args, **kwargs):
            self.args = args
            self.started = awake()
            self.child = subprocess.Popen(args, **kwargs)
            self.reaped = False
            event("BUILDER_CHILDREN", event="launch", label=f"{tag}_{index}",
                  pid=self.child.pid, argv=list(map(str, args)))

        def __getattr__(self, attr):
            return getattr(self.child, attr)

        def wait(self, timeout=None):
            try:
                return self.child.wait(timeout=1 if timeout is None else timeout)
            finally:
                if self.child.poll() is None:
                    self.child.kill()
                self.child.wait()
                if not self.reaped:
                    event("BUILDER_CHILDREN", event="reap", label=f"{tag}_{index}",
                          pid=self.child.pid, elapsed_seconds=awake() - self.started,
                          returncode=self.child.returncode)
                    self.reaped = True

    def checked_run(args, *, check=False, timeout, **kwargs):
        proc = Managed(args, **kwargs)
        result = subprocess.CompletedProcess(args, proc.wait(timeout))
        if check:
            result.check_returncode()
        return result

    ns = dict(vars(port), G=assets, ABC="abcdefghijklmnopqrstuvwxyz ", linear_sum_assignment=linear_sum_assignment,
              clock=checked_clock, native_input=native_input, parse=parse,
              subprocess=types.SimpleNamespace(Popen=Managed, run=checked_run))
    extract("rx1254_soft.py", {"sinkhorn", "evidence", "initialise"}, ns)
    extract("nh1266_soft.py", {"hard", "anchors", "model_banks", "bootstrap", "joint_step", "joint_relax"}, ns)
    extract("tt1298_child.py", {"prepare", "solve"}, ns)
    out = G / "outputs" / f"fresh_{tag}_pool{index}.json"
    assert not out.exists()
    os.environ["TT1298_STARTED_MONO"] = str(time.monotonic())
    ns["solve"](G / "inputs" / (tag + ".json"), out, POOL_CAPS[index], seed)
    checkpoint(f"POOL_{tag}_{index}", output=pin(out), seed=seed, cap=POOL_CAPS[index],
               seconds=read(out)["seconds"])


def pool_all(tag, seeds, assets):
    assert len(seeds) == len(POOL_CAPS)
    started = awake()

    def run(index):
        saved = R / f"POOL_{tag}_{index}.json"
        if not saved.exists():
            cap = POOL_CAPS[index]
            assert stageleft() > cap + 1230, "outer clock cannot fit pool and decode"
            timed([PY, "-B", __file__, "pool", tag, index, seeds[index], assets, R, port.HARD_CAP],
                  f"POOL_{tag}_{index}", cap + 15)
        receipt = read(saved)
        assert receipt["seed"] == seeds[index] and receipt["cap"] == POOL_CAPS[index]
        check_pin(receipt["output"])
        return receipt

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(run, range(len(POOL_CAPS))))
    checkpoint("POOLS_" + tag, status="SEALED", components=rows, wall_seconds=awake() - started,
               worker_seconds=sum(row["seconds"] for row in rows))


def build_bank(tag, packet, seeds, assets, original):
    """Run the 1388 pool schedule, six prefix expansions, repair, and parity probing."""
    assert packet["n"] == 29 and packet["a"] == 27
    assert packet["readers"] == readers(29, 27)
    assert sum(x is not None for row in packet["crib"] for x in row) == 385
    native_input(packet, G / "inputs" / (tag + ".in"))
    write(G / "inputs" / (tag + ".json"), packet)

    def serialize(p, label, cap, bp=None, key=None):
        return serialize_ns["serialize"](p, label, cap, bp, key)

    def old_clock(stage, **fields):
        return clock(stage, launch=fields.get("solver", False))

    def calls(configs):
        assert len(configs) <= 2

        def run(config):
            label = config["tag"]
            out = G / "outputs" / (label + ".json")
            assert not out.exists()
            cap = config["cap"]
            assert stageleft() > cap + 1215, "outer clock cannot fit bank conditioning and decode"
            timed([original, config["input"], out, *config.get("args", [])], label, cap + 15)
            stats = read(out)
            return dict(op=out, c=config, count=stats.get("distinct_texts", 0))

        with ThreadPoolExecutor(max_workers=len(configs)) as pool:
            return list(pool.map(run, configs))

    def inputcopy(label, source, cap, bp):
        dest = port.inputcopy(source, G / "inputs" / (label + ".txt"), cap, port.WIDTH["original"])
        lines = dest.read_text().splitlines()
        lines[-3] = str(bp)
        dest.write_text("\n".join(lines) + "\n")
        return dest

    def census(call):
        with Path(str(call["op"]) + ".texts.jsonl").open() as inp:
            for line in inp:
                row = json.loads(line)
                w = row["witness"]
                yield flat(w), w["S_unknown_mean"], row["rank"], row["seconds"]

    def expand_timed(args, label, seconds):
        # The frozen expansion sums scalar worker-seconds. Reuse a completed
        # child when the adapter stopped after its output was already written.
        events = [json.loads(line) for line in (R / "CHILDREN.jsonl").read_text().splitlines()]
        prior = [row for row in events if row["label"] == label]
        if prior:
            launch, reap = prior
            assert launch["argv"] == list(map(str, args)) and launch["pid"] == reap["pid"]
            assert reap["returncode"] == 0 and not reap["timed_out"]
            assert Path(args[5]).is_file() and Path(args[8]).is_file()
            return reap["elapsed_seconds"]
        return timed(args, label, seconds)["wall_seconds"]

    # The original serializer derives paths from G. Its model paths are
    # redirected to aliases in our own output directory before it is called.
    for lang in ("en", "fi"):
        for stem in ("lm", "S"):
            name = f"{stem}_{lang}.bin"
            dest = G / name
            if not dest.exists():
                dest.symlink_to(assets / name)
            assert dest.resolve() == (assets / name).resolve()
    tool = G / "banks_tool"
    if not tool.exists():
        tool.symlink_to(assets / "banks_tool")
    assert tool.resolve() == (assets / "banks_tool").resolve()
    serialize_ns = dict(G=G, prefix=prefix)
    extract("rb1388_run.py", {"serialize"}, serialize_ns)
    namespace = dict(globals(), clock=old_clock, calls=calls, serialize=serialize,
                     inputcopy=inputcopy, census=census, compact_native=read, timed=expand_timed)
    extract("rb1388_pipeline.py", {"expand", "universe", "relax", "repair"}, namespace)
    extract("ng1381_run.py", {"load_dom", "ds_stats", "probe_bank"}, namespace)
    pool_all(tag, seeds, assets)
    expanded = namespace["expand"](tag)
    source = serialize(packet, tag + "_SOURCE", port.DECODE_CAP, expanded)
    root_label = tag + "_ROOT"
    root_input = serialize(packet, root_label, 60, expanded)
    root = calls([dict(tag=root_label, input=root_input, cap=60, args=["--probe", "-1", "-"])])[0]
    final, repair = namespace["repair"](tag, packet, expanded, source, read(root["op"]))
    if repair["status"] != "NOT_NEEDED":
        assert len(repair["single_sweep"]) == 27, "time limit curtailed the frozen repair sweep"
        if not repair["single_candidates"]:
            assert len(repair["pairwise"]) == 3, "time limit curtailed the frozen pair repair"
    checkpoint("REPAIR_" + tag, **repair)
    probe = namespace["probe_bank"](tag + "_PROBE", source, final, 1200)
    bank = check_pin(probe["bank"])
    domains = check_pin(probe["domains"])
    ready = serialize(packet, tag + "_READY", port.DECODE_CAP, bank)
    checkpoint("BUILD_" + tag, source=pin(ready), bank=pin(bank), domains=pin(domains),
               pool_worker_seconds=read(R / f"POOLS_{tag}.json")["worker_seconds"],
               expand_worker_seconds=read(R / f"BANK_{tag}.json")["expansion_worker_seconds"],
               probe_worker_seconds=probe["worker_seconds"], repair_status=repair["status"])
    return ready, domains


def stage3():
    at = clock("stage 3 start")
    remaining = port.HARD_CAP - at
    assert (R / "STAGE1.json").exists() and (R / "STAGE2.json").exists()
    if remaining < 4500:
        checkpoint("STAGE3", status="NOT_RUN_TIME_LIMIT", remaining_awake_seconds=remaining,
                   required_awake_seconds=4500)
        return
    settings = port.verify_freeze()
    for spec in read(RB / "DEPENDENCIES.json")["pins"]:
        check_pin(spec)
    for beam in port.BEAMS:
        check_pin(settings["beams"][beam]["binary"])
    handoff = read(ROOT / "results/bank2_1358_20261117/FRESH_HANDOFF.json")
    input_seal = next(row["input"] for row in handoff["cases"] if row["tag"] == "EN_c")
    packet = read(check_pin(input_seal))
    builder = read(RB / "FROZEN_BUILDER_PINS.json")
    assert list(POOL_CAPS) == builder["pool_budgets"]
    for spec in builder["source_pins"] + [builder["worker_source"]]:
        check_pin(spec)
    checkpoint("STAGE3_RESUME" if (R / "POOLS_EN_c.json").exists() else "STAGE3_START",
               remaining_awake_seconds=remaining, input=input_seal,
               sources=[pin(ROOT / "scripts" / name) for name in BUILDER_FILES],
               builder=pin(RB / "FROZEN_BUILDER_PINS.json"))
    try:
        ready, domains = build_bank("EN_c", packet, builder["pool_seeds"]["EN_c"], OLD, BIN["original"])
        row = port.decode_case("EN_c", ready, domains, lambda: port.dev_answer("EN_c"))
    except (AssertionError, RuntimeError) as exc:
        if "clock" not in str(exc) and "time limit" not in str(exc) and "awake limit" not in str(exc):
            raise
        checkpoint("STAGE3", status="INCOMPLETE_TIME_LIMIT", detail=str(exc))
        return
    checkpoint("STAGE3", status="DONE", row=row)


if __name__ == "__main__":
    if sys.argv[1] == "stage3":
        stage3()
    elif sys.argv[1] == "pool":
        _, _, tag, index, seed, asset_dir, receipts, hard_cap = sys.argv
        R = port.R = Path(receipts)
        port.HARD_CAP = int(hard_cap)
        pool_worker(tag, int(index), int(seed), Path(asset_dir))
