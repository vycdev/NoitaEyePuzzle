"""Supervise the frozen text-first practice-puzzle checks and panels."""
import os
import sys

import t38_1480_run as prior
from pf1474_common import checkpoint, children, clean, committed, job, load, pin
from t38_1480_opened import DEV, NULLS, OPENED, publish, published
from t38_1480_eval import planted_answer
from tf1485_build import instrument

ROOT, baseline, control = prior.ROOT, prior.baseline, prior.control
WORK = ROOT / "generated/tf1485"
OUT = ROOT / "results/textfirst38_1485_20261119"
TRACE = ROOT / "results/trace38_1480_20261119"
path, stream = prior.path, prior.stream
PILOT = ("dev_en1", "opened_en0")
ALL = OPENED + DEV + NULLS
SOURCE = WORK / "build/arm_T/textfirst.cpp"
BINARY = WORK / "build/arm_T/textfirst"
CHECKS = WORK / "checks/arm_T"
FLAGS = ("--entry", "--text-first")
REPORT = ROOT / "notes/TEXTFIRST38_20261119.md"


def setup():
    control.WORK, control.OUT, control.START = WORK, OUT, OUT / "START.json"
    control.LIMIT = 14400
    for name in ("TMPDIR", "TEMP", "TMP"):
        os.environ[name] = str(WORK / "tmp")
    os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
    os.environ["CLANG_MODULE_CACHE_PATH"] = str(WORK / "cache/clang")
    assert control.START.is_file()
    control.setup()


def inputs():
    return prior.intake()


def verify_inputs():
    old_pins, trace_pins = (prior.OLD / "PINS.json", TRACE / "PINS.json")
    for file in (old_pins, trace_pins, TRACE / "STAGE2.json"):
        assert committed(file, "dd86b5767")
    trace = load(trace_pins)
    old = load(old_pins)
    for item in (trace["frontier"], trace["frontier_source"], trace["trace_build"]["source"],
                 trace["trace_build"]["binary"], *trace["receipts"], old["root_export"], old["root_source"]):
        path(item)
    rules = load(path(old["freeze"]))
    for item in (*rules["implementation"], *rules["scoring"], rules["guards"]):
        path(item)
    for row in inputs().values():
        for name in ("input", "readers", "native", "clause"):
            path(row[name])
    return dict(frontier=trace["frontier"], source=trace["frontier_source"], trace=trace["trace_build"]["source"],
                previous=pin(TRACE / "STAGE2.json"), intake=pin(prior.OLD / "OPENED_INTAKE.json"),
                scoring=rules["scoring"], selector=old["freeze"], root_export=old["root_export"])


def build(pins):
    from t38_1480_build import instrument as trace_hook

    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    traced = trace_hook(path(pins["source"]).read_text())
    assert traced == path(pins["trace"]).read_text()
    SOURCE.write_text(instrument(traced))
    child, = children(job(SOURCE.parent / "compile", 90,
                          ["/usr/bin/clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                           "-I", ROOT / "scripts", SOURCE, "-o", BINARY]))
    clean(child)
    return dict(source=pin(SOURCE), binary=pin(BINARY), child=child)


def packet_for(spec, target, cap, planted=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = path(spec).read_text().splitlines()
    header = lines[0].split()
    header[3] = str(cap)
    lines[0] = " ".join(header)
    assert lines[-1] == "- 0 frequent"
    if planted is not None:
        lines[1] = " ".join(map(str, planted["q"]))
        for i, move in enumerate(planted["T"], 2):
            lines[i] = " ".join(map(str, move))
    target.write_text("\n".join(lines) + "\n")
    return target


def frontier(tag, row, base, cap, *, planted=None, trace=False, texts=None, binary=BINARY, flags=FLAGS):
    native = base / tag / "frontier/native.json"
    packet = packet_for(row["native"], native.parent.parent / "input.txt", cap, planted)
    extra = ("--decision-trace", "--text-trace") if trace else ()
    if texts is not None:
        extra += ("--text-limit", str(texts))
    return job(native.parent, cap + 3, [binary, packet, native, "--reader-layout", path(row["readers"]),
                                       *flags, *extra]), native


def completed(task):
    return (task.directory / "child.json").is_file()


def run_one(task):
    if completed(task):
        return load(task.directory / "child.json")
    return (yield task)


def stage0_build():
    if not (OUT / "STAGE0_START.json").is_file():
        checkpoint("STAGE0_START", status="RUNNING", free_floor_bytes=6 << 30)
    pins = verify_inputs()
    checkpoint("PINS", **pins)
    checkpoint("BUILD", **build(pins))


def stage0_checks():
    from tf1485_checks import regression, supplied, toys

    path(load(OUT / "BUILD.json")["binary"])
    rows = inputs()
    checks = {}
    for name, run in (("toys", toys), ("supplied", lambda: supplied(rows)),
                      ("archived_regression", regression)):
        receipt = OUT / f"{name.upper()}.json"
        result = load(receipt) if receipt.is_file() else run()
        checks[name] = pin(receipt)
        if result["status"] != "PASS":
            checkpoint("STAGE0", status="FAIL", failed=name, **checks)
            return
    checkpoint("STAGE0", status="PASS", **checks)


def freeze():
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    files = [ROOT / "scripts" / f"tf1485_{name}"
             for name in ("arm.h", "build.py", "checks.py", "fresh.py", "panels.py", "run.py")]
    stage0 = ("START", "STAGE0_START", "PINS", "BUILD", "STAGE0", "TOYS", "SUPPLIED",
              "ARCHIVED_REGRESSION", "REGRESSION_INTAKE", "REGRESSION_PRELIMINARY")
    files += [OUT / f"{name}.json" for name in stage0]
    built = load(OUT / "BUILD.json")
    pins = load(OUT / "PINS.json")
    stage = checkpoint("FREEZE", status="FROZEN", source=built["source"], binary=built["binary"],
                       implementation=[pin(file) for file in files if file.parent.name == "scripts"],
                       intake=pins["intake"], scoring=pins["scoring"], selector=pins["selector"],
                       root_export=pins["root_export"], law="L1249", cards=29, readers="supplied floor",
                       known=385, pilot=PILOT, pilot_seconds=600,
                       pilot_rule="Continue on a planted hidden read or any legal certificate at 1007/1027 in either case.",
                       opened=OPENED, development=DEV, nulls=NULLS,
                       panel_seconds=1200, panel_texts=400, minimum_correct=1007, minimum_C1_per_set=3,
                       minimum_silent_nulls=2, reencrypt_messages=9, proof_seconds=600, max_proofs=3,
                       root_seconds=90, workers=2, watchdog_bytes=4 << 30, disk_floor_bytes=6 << 30,
                       branch="At zero reads impose playable sites on all first hidden endpoints and propagate the shared deck and move domains. Choose fewest sites, then message order. Try sites by frozen five-gram score. Score singleton endpoints until the ordinary reader has hidden text. Once it does, use its unchanged arm A decisions and scoring.",
                       exactness="Candidates are exact in the propagated endpoint domains. Each chosen site is a hard assignment and propagated again. Global completion is tested by the existing legal certificate path.",
                       null_rule="Both selectors abstain and no pool text meets the frozen four-gram floor.",
                       fresh="Only after an opened and development pass. Two unused public English and two Finnish passages, one matched shuffle, same settings; publish packet and answer commitments before search.")
    revision = publish([*files, OUT / "FREEZE.json"], "Freeze TEXTFIRST38 first-hidden reader search")
    checkpoint("PUBLISHED", revision=revision, freeze=pin(OUT / "FREEZE.json"))
    assert stage["status"] == "FROZEN"


def main():
    setup()
    stage = sys.argv[1]
    if stage == "build":
        stage0_build()
    elif stage == "check":
        stage0_checks()
    elif stage == "freeze":
        freeze()
    elif stage == "union":
        from tf1485_union import collect

        collect()
    elif stage in ("pilot", "panel"):
        from tf1485_panels import panel, pilot

        frozen = OUT / "FREEZE.json"
        assert published(frozen)
        spec = load(frozen)
        for item in (spec["source"], spec["binary"], spec["intake"], spec["selector"],
                     spec["root_export"], *spec["scoring"], *spec["implementation"]):
            path(item)
        (pilot if stage == "pilot" else panel)(spec)
    else:
        raise SystemExit(f"Unknown stage {stage}")


if __name__ == "__main__":
    sys.modules["tf1485_run"] = sys.modules[__name__]
    main()
