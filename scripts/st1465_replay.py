"""Replay only opened step 1412 synthetic cases with the pinned 64-bit F1 build."""
import signal
from pathlib import Path

from lb1394_common import parse_packet
from st1465_grade import grade, rules_pin
from st1465_packets import render, replay
from st1465_runtime import BINARY, OUT, begin, checkpoint, children, committed, interrupt, load, native_path, pin, verify

FG = Path("results/freshgate716c_1412_20261118")
DL = Path("results/deckladder2_1457_20261119")
CASES = ("en0", "en1", "fi0", "fi1")
FRONTIER = 3215
CAP = 600
TERMINAL = {"ALL", "UNSAT", "CAPPED", "BEAM_EXHAUSTED"}
SUFFIXES = ("", ".certificates.jsonl", ".texts.jsonl", ".expansions.jsonl",
            ".observation.json", ".letters.json")


def opened(item):
    raw = parse_packet(Path(verify(item["input"])["path"]))
    data = load(verify(item["answer"])["path"])
    packet = dict(n=29, a=27, readers=[29 * x // 27 for x in range(27)],
                  language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                  crib=[[None if x == -1 else x for x in row] for row in raw["crib"]])
    assert data["source_id"] == item["source_id"] and packet["language"] == item["language"]
    assert len(replay(packet, data)) == 1027
    return packet, data, raw["seed"]


def pinned():
    builds = load(DL / "BUILDS.json")["files"]
    binary, = [verify(row) for row in builds if Path(row["path"]) == BINARY]
    source, = [verify(row) for row in builds if Path(row["path"]) == BINARY.with_suffix(".cpp")]
    dl = load(DL / "STAGE0.json")
    decision = rules_pin()
    assert dl["selection"] == decision and dl["arm_counts"]["F1"] == FRONTIER
    frozen = committed("141d96d7f", FG / "RUN_FREEZE.json")
    assert frozen["score"] == dict(rule="R2", top=20, agreement=.98, readability_floor=-2.46)
    assert (frozen["beam_width"], frozen["beam_bytes"], frozen["runtime_flags"]) == (20000, 256 << 20, [])
    tables = {Path(row["path"]).name: verify(row) for row in frozen["assets"] if row["path"].endswith(".bin")}
    assert set(tables) == {"S_en.bin", "S_fi.bin", "lm_en.bin", "lm_fi.bin"}
    seal = committed("141d96d7f", FG / "SEALED_INPUTS.json")
    prior = committed("58db3541a", FG / "JOB_GRADE.json")
    assert prior["status"] == "PASS" and prior["cutoffs"][0]["seconds"] == 1200
    assert prior["cutoffs"][0]["plants_passing"] == 4 and prior["cutoffs"][0]["null_clean"]
    rows = [row for row in seal["rows"] if row["case"] in CASES]
    assert tuple(row["case"] for row in rows) == CASES
    assert all(prior["cases"][row["case"]][0]["correct"] == 1027 for row in rows)
    return dict(binary=binary, source=source, C1=decision, tables=tables,
                f1_frontier=FRONTIER, historical_opened=rows,
                records=[pin(DL / "BUILDS.json"), pin(DL / "STAGE0.json"),
                         pin(FG / "SEALED_INPUTS.json"), pin(FG / "JOB_GRADE.json"),
                         pin(FG / "RUN_FREEZE.json")])


def command(tag, packet, seed, seconds):
    inp = render(tag, packet, seconds, seed)
    return tag, [BINARY, inp, native_path(tag), f"--frontier-{FRONTIER}"], seconds


def outputs(tag):
    return [pin(path) for suffix in SUFFIXES if (path := native_path(tag, suffix)).is_file()]


def terminal(tag, timing):
    if not native_path(tag).exists() or timing["watchdog"] or timing["returncode"]:
        return None
    native = load(native_path(tag))
    assert native["status"] in TERMINAL, native["status"]
    assert not native["root_consistent"] or native["frontier_cap"] == FRONTIER
    return native


def stage0():
    begin("STAGE0")
    info = pinned()
    checkpoint("PINS", status="VERIFIED", **info)
    plan = {f"replay_{row['case']}": opened(row) for row in info["historical_opened"]
            if row["case"] in {"en0", "fi0"}}
    timings = children([command(tag, p, seed, CAP) for tag, (p, _, seed) in plan.items()])
    checkpoint("REPLAY_SEAL", status="SEALED", cases={tag: outputs(tag) for tag in plan})
    receipts = {}
    for tag, (packet, truth, _) in plan.items():
        timing = timings[tag]
        native = terminal(tag, timing)
        selected = grade(tag, packet, truth, CAP, native, info["C1"]) if native else {}
        picked = selected.get("C1")
        passed = bool(picked and picked["correct"] == 1027 and picked["reencrypted_messages"] == 9)
        receipts[tag] = dict(passed=passed, timing=timing,
                             native_status=native and native["status"],
                             first_certificate_seconds=native and native["first_certificate_seconds"],
                             certificates=native and native["certified_completions"], **selected)
    passed = all(row["passed"] for row in receipts.values())
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", cases=receipts)
    if not passed:
        raise SystemExit("Stage 0 mandatory replay failed")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    try:
        stage0()
    except (Exception, KeyboardInterrupt) as exc:
        if not (OUT / "STAGE0.json").exists():
            checkpoint("STAGE0", status="FAIL", reason=f"{type(exc).__name__}: {exc}")
        raise
