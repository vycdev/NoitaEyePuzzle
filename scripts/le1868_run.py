"""Run the letter-inference W4 practice panel with archived proposals and reader."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from shutil import copy2
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/letterem_1868"
OUT = ROOT / "results/letterem_1868_20261126"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
ARCHIVE = "results/release720_1819_20261126/INPUTS.json"
MENUS = "results/lazysuffix_1812_20261126/DEV_PROTOCOL.json"
FREEZE = "results/w4repair_1784_20261125/FREEZE.json"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
START_UTC = "2026-11-26T19:26:00+00:00"
HARD_AWAKE = 12600
TOTAL_CPU = 14000
PLANTS = ("en600-floor", "en720-floor", "en720-nonadj")
REGRESSIONS = ("fi600-floor", "fi720-nonadj")
SHUFFLES = dict(zip(("shuffle600-floor", "shuffle720-floor", "shuffle720-nonadj"), PLANTS,
                   strict=True))
VERSION = "le1868-v1.1 / wr1784@5abe84da8"


def remaining():
    return read(OUT / "le1868_START.json")["start_awake"] + HARD_AWAKE - awake()


def checkpoint(stage, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(HARD_AWAKE - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(OUT / f"le1868_{stage}.json", row)
    print(stage, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage, minimum=180):
    if remaining() <= minimum:
        raise TimeoutError(f"{stage} requires {minimum} awake seconds")
    return checkpoint(f"{stage}_START", status="RUNNING")


def setup():
    for directory in (OUT, WORK / "assets", WORK / "inputs", WORK / "solve", WORK / "logs"):
        directory.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    if not (OUT / "le1868_START.json").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "le1868_START.json", dict(utc=START_UTC, start_awake=awake() - elapsed,
              clock="CLOCK_UPTIME_RAW", step=1868, lane=2, hard_awake_seconds=HARD_AWAKE,
              total_cpu_seconds=TOTAL_CPU, worker_limit=2))
    environment(WORK / "le1868_tmp")


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", "-c", "gc.auto=0", *args],
                                   cwd=ROOT, timeout=60)


def from_commit(relative, revision):
    path = ROOT / relative
    assert path.read_bytes() == git("show", f"{revision}:{relative}"), relative
    return pin(path)


def copied(spec, target, source_root=LANE1):
    source = source_root / spec["path"]
    verify(spec, source)
    copy2(source, target)
    return verify(spec, target)


def configure_reader():
    import wr1784_rule as rule
    import wr1784_runtime as runtime
    import wr1784_run as runner

    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.setup()
    environment(WORK / "le1868_tmp")
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(Path(__file__).resolve()), "worker"]
        return argv

    runtime.stock.frozen.command = local_worker
    return runner, runtime


def worker(*args):
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    wr1784_worker.main(*args)


def check_shuffle(shuffled, plant):
    assert shuffled["crib"] == plant["crib"] and shuffled["sites"] == plant["sites"]
    changed = 0
    for crib, before, after in zip(plant["crib"], plant["ciphertext"],
                                   shuffled["ciphertext"], strict=True):
        assert all(x is None or a == b for x, a, b in zip(crib, before, after, strict=True))
        assert Counter(before) == Counter(after)
        changed += sum(a != b for a, b in zip(before, after, strict=True))
    assert changed
    return changed


def stage0():
    from lw1780_layout import check_packet, physical

    begin("STAGE0")
    ledger_paths = ["notes/IDEAS.md", "data/research-map.json"] + [
        f"notes/{stem}.md" for stem in (
            "W4LOW_20261125", "ROWREPAIR_20261126", "RELEASE720_20261126",
            "LANGRANK_20261126", "PREFIXW4_20261126", "W4SEARCH_20261126",
            "LETTERPHASE_20261107")]
    findings = dict(W4LOW="Wider statistical menus on supplied letters.",
                    ROWREPAIR="Released conflict rows into finite ranked menus.",
                    RELEASE720="Released whole rows using evaluator or blind conflict ranks.",
                    LANGRANK="Ranked one-row changes by the language score of their decoded suffix.",
                    PREFIXW4="Changed supplied-letter placement and measured row exposure.",
                    W4SEARCH="Constrained exact search by changed move entries.",
                    LETTERPHASE="Different PROUHET and affine phase models.")
    frozen = read(ROOT / FREEZE)
    code = {s["path"]: s for s in frozen["code"] + frozen["inherited_code"]}
    assert len(code) == 119 and git("rev-parse", READER).decode().strip() == READER
    for name, spec in code.items():
        verify(spec)
        from_commit(name, READER)
    versions = {revision: [from_commit(name, revision) for name in names]
                for revision, names in {
        "32cbd6d22": ("results/sealw4na2_1791_20261125/BUILD.json",
                      "results/sealw4na2_1791_20261125/PINS.json"),
        "6aa980583": ("scripts/sw1791_floor.py",),
        "940aaad91": ("scripts/sw1791_panel.py", "scripts/sw1791_oracle.py"),
        "b701f3369": ("scripts/na1790_panel.py",),
    }.items()}
    from_commit(ARCHIVE, "45972d175")
    from_commit(MENUS, "40b69b38f")
    verify(pin(ROOT / ARCHIVE), LANE1 / ARCHIVE)
    inherited = read(LANE1 / ARCHIVE)
    verify(inherited["reader_freeze"])
    panel_pins = read(ROOT / "results/sealw4na2_1791_20261125/PINS.json")
    verify(panel_pins["freeze"])
    panel_assets = read(ROOT / "results/sealw4na2_1791_20261125/BUILD.json")["files"]
    carried = read(ROOT / "results/siteprop_1862_20261126/STAGE0.json")["assets"]["files"]
    assets = {}
    for spec in panel_assets:
        name = Path(spec["path"]).name
        assert carried[name]["sha256"] == spec["sha256"]
        assets[name] = copied(carried[name], WORK / "assets" / name, ROOT)
    assert len(assets) == 18
    cases = inherited["cases"]
    previous = read(ROOT / "results/w4search_1846_20261126/PROTOCOL.json")["inputs"]
    cases["shuffle720-floor"] = previous["shuffle720-floor"] | {"supplied": 720}
    assert cases["shuffle720-floor"]["guess"] == cases["en720-floor"]["guess"]
    history = read(ROOT / MENUS)["inputs"]
    local = {}
    for tag in (*PLANTS, *REGRESSIONS, *SHUFFLES):
        case = cases[tag]
        target = {}
        for field in ("packet", "root", "guess"):
            path = WORK / "inputs" / f"le1868_{tag}.{field}.json"
            target[field] = copied(case[field], path)
        packet = read(ROOT / target["packet"]["path"])
        check_packet(packet)
        assert sum(x is not None for row in packet["crib"] for x in row) == case["supplied"]
        root = read(ROOT / target["root"]["path"])
        assert root["root_complete"] and root["root_consistent"]
        target["known_letters"] = case["supplied"]
        if tag in SHUFFLES:
            target["changed_glyphs"] = check_shuffle(
                packet, read(ROOT / local[SHUFFLES[tag]]["packet"]["path"]))
            assert target["root"]["sha256"] == local[SHUFFLES[tag]]["root"]["sha256"]
        else:
            # Held for post-decision grading; never pass the answer path to a search worker.
            target["answer_commitment"] = case["answer"]
            target["common"] = case["common"]
            target["archived_menus"] = history[tag]["all_menus"]
            assert len(target["archived_menus"]) == 19
        local[tag] = target

    control_base = ROOT / "results/siteprop_1862_20261126"
    control = read(control_base / "STAGE1_pilot-en.json")["witness"]
    control_packet = read(control_base / "STAGE1_INPUTS.json")["inputs"]["sp1862_pilot-en"]["packet"]
    known = physical(read(ROOT / verify(control_packet)["path"]),
                     read(ROOT / verify(control)["path"]), frozen_law=False)
    assert known == dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
    checkpoint("STAGE0", status="PASS", ledger=dict(duplicate=False, findings=findings,
               evidence=[pin(ROOT / file) for file in ledger_paths]), reader_commit=READER,
               reader_freeze=pin(ROOT / FREEZE), code_pins=list(code.values()),
               additional_pins=versions, assets=assets, cases=local,
               known_key=dict(packet=control_packet, key=control, replay=known),
               source_receipts=[pin(ROOT / ARCHIVE), pin(ROOT / MENUS)])


def main(*args):
    if args[0] == "worker":
        return worker(*args[1:])
    setup()
    if args[0] == "stage0":
        return stage0()
    from le1868_panel import dispatch

    return dispatch(*args)


if __name__ == "__main__":
    main(*sys.argv[1:])
