"""Pin and run the bounded synthetic FAILMEMO practice trial."""
import argparse
from hashlib import sha256
from itertools import islice
import shutil

from lb1394_common import FLOOR, GIB, ROOT, load, pin, verify_pin, write
from pt1436_gate import need, physical, unpack
import pt1436_watch as watch

WORK = ROOT / "generated/fm1449"
OUT = ROOT / "results/failmemo_1449_20261119"
BASE = ROOT / "generated/nc1393"
PREVIOUS = ROOT / "generated/pt1436"
HISTORY = ROOT / "results/pass716to38_1436_20261118"
R2_RUN = ROOT / "results/r2bound_1447_20261119"
PRACTICE = ("EN_a", "EN_c", "en1", "fi0")
NULL = "gate_null"
HARD_CASES = ("EN_c", "en1")
LIMITS = dict(EN_a=1200, EN_c=2400, en1=2400, fi0=1200, gate_null=1200)
HIST_TAG = dict(EN_a="S1_EN_a", EN_c="S2_EN_c", en1="S2_en1", fi0="S1_fi0",
                gate_null="S1_gate_null")
RECORDS = 150
watch.WORK, watch.OUT, watch.HARD = WORK, OUT, 12600
checkpoint = watch.checkpoint


def begin(stage):
    need((OUT / "START.json").is_file(), "Record UTC and awake start before launching")
    checkpoint(f"{stage}_START")
    need(watch.elapsed() < watch.HARD - watch.CLOSEOUT, "No remaining awake time")
    need(shutil.disk_usage(ROOT).free >= 6*GIB, "6 GiB disk floor")


def output(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def runtime(case, tag, cap, limit=0, original=None):
    original = original or PREVIOUS / "inputs" / f"S1_{case}.txt"
    lines = original.read_text().splitlines()
    header, tail = lines[0].split(), lines[-1].split()
    header[3], tail[1] = str(cap), str(limit)
    lines[0], lines[-1] = " ".join(header), " ".join(tail)
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def call(tag, source, cap, *, binary=None, flags=()):
    return tag, [binary or WORK / "fast", source, output(tag), *flags], cap + 18


def children(calls):
    done = watch.children(calls)
    for tag, receipt in done.items():
        need(receipt.get("returncode") == 0 and not receipt.get("watchdog"),
             f"{tag} child did not finish: {receipt}")
    return done


def prefix(path):
    with path.open("rb") as stream:
        records = list(islice(stream, RECORDS))
    need(len(records) == RECORDS, f"Truncated trace: {path}")
    return b"".join(records)


def replay(tag, binary):
    packet = runtime("EN_c", tag, 120, RECORDS)
    child = children([call(tag, packet, 120, binary=binary)])[tag]
    expected = prefix(PREVIOUS / "runs/S1_EN_c.json.expansions.jsonl")
    actual = prefix(output(tag, ".expansions.jsonl"))
    native = load(output(tag))
    return dict(pass_=expected == actual and native["expanded"] == RECORDS and
                native["frontier_cap"] == 3911, records=RECORDS, bytes=len(expected),
                expected_sha256=sha256(expected).hexdigest(), actual_sha256=sha256(actual).hexdigest(),
                width=native["frontier_cap"], packet=pin(packet), child=child)


def stage0():
    begin("STAGE0")
    historical = HISTORY / "PROTOCOL.json"
    plan = load(historical)
    build_path = ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json"
    build = load(build_path)
    r2_plan = load(R2_RUN / "PROTOCOL.json")
    r2_trace = load(R2_RUN / "STAGE1_REPLAY.json")
    pins = [pin(historical), pin(build_path), pin(R2_RUN / "PROTOCOL.json"),
            pin(R2_RUN / "STAGE1_REPLAY.json"), verify_pin(build["source"]),
            *map(verify_pin, build["headers"]), verify_pin(r2_trace["binary"]),
            verify_pin(r2_trace["source"]), *map(verify_pin, r2_plan["scripts"])]
    pins.extend(verify_pin(spec) for spec in (*plan["assets"].values(), plan["engine_freeze"],
                plan["selector"]["r2"], plan["selector"]["guard"]))
    pins.append(verify_pin(plan["assets"]["refill"], BASE / "fast"))
    pins.extend(pin(ROOT / "scripts" / name) for name in
                ("lb1394_common.py", "fg1412_grade.py", "pt1436_gate.py", "pt1436_watch.py"))
    cases = {}
    for case in (*PRACTICE, NULL):
        spec = plan["cases"][case]
        assets = {key: verify_pin(spec[key]) for key in ("input", "source", "tracker", "witness")
                  if spec[key] is not None}
        tag = HIST_TAG[case]
        assets.update(timed_packet=pin(PREVIOUS / f"inputs/{tag}.txt"),
                      original_grade=pin(PREVIOUS / f"runs/{tag}.grade.json"),
                      native_history=pin(PREVIOUS / f"runs/{tag}.json"))
        packet = unpack(ROOT / assets["input"]["path"])
        if case != NULL:
            need(len(physical(load(ROOT / assets["witness"]["path"]), packet)) == 1027,
                 f"Practice witness did not independently replay: {case}")
        assets["cap"] = int((ROOT / assets["timed_packet"]["path"]).read_text().split()[3])
        need(assets["cap"] == LIMITS[case], f"Step 1436 cap drift for {case}")
        cases[case] = assets
    pins.append(pin(PREVIOUS / "runs/S1_EN_c.json.expansions.jsonl"))
    result = replay("replay_original", BASE / "fast")
    checkpoint("STAGE0", **result, pins=pins, cases=cases, floor=FLOOR,
               null_origin="Existing step-1400 null port in the pinned step-1436 packet")
    need(result["pass_"], "First 150 step-1436 EN_c records changed")


def stage1():
    from fm1449_audits import preflight
    from fm1449_build import compile_args
    from fm1449_toys import run

    begin("BUILD")
    need(load(OUT / "STAGE0.json")["pass_"], "Original trace replay is required")
    built = children([("compile_frozen", compile_args(), 120)])["compile_frozen"]
    checkpoint("BUILD", child=built, binary=pin(WORK / "fast"), source=pin(WORK / "fast.cpp"))
    begin("TOYS")
    checkpoint("TOYS", **run())
    preflight()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1"))
    args = parser.parse_args()
    watch.setup()
    globals()[args.stage]()


if __name__ == "__main__":
    main()
