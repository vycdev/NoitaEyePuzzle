"""Run the supplied-site synthetic reader study with one native worker."""
import argparse
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

LANE = ROOT.with_name("NoitaEyePuzzle")
REL = Path("results/readfix_2095_20261129")
OUT = ROOT / REL
BULK = OUT / "generated"
ASSETS = BULK / "assets"
ARCHIVE = LANE / "results/twomoversite_2084_20261129"
PORT = LANE / "results/twomoverport_2077_20261129"
CEILING = BULK / "tm2077-supplied-sites"
RACE = BULK / "tm2084-v1"
FIX = BULK / "rf2095-v1"
TAGS = ("EN1-1", "EN1-2", "EN2-1", "EN2-2", "FI1-1", "FI1-2", "FI2-1", "FI2-2")
REPLAY_READ = "dev-EN1-1"
REPLAY_MISSES = ("pilot-EN1-1", "pilot-EN1-2", "pilot-EN2-1", "dev-FI1-1")
HARD_CAP = 10800
CLOSEOUT_RESERVE = 150

environment(BULK / "tmp")
# Generator and grader use archived public books and synthetic geometry only.
from tm2073_sheets import BOOK_NAMES, draw, verify_replay
from dr2012_model import CELLS, IDENTITY, SPACE, split

# tm2077's parser imports older controllers. Keep their startup reads and
# environment setup away from prior run directories.
import ft1578_runtime
original_read = ft1578_runtime.read


def import_read(path):
    if Path(path) == ROOT / "results/twomover_2073_20261129/START.json":
        now = utc()
        return dict(clock_anchor_awake_s=awake(), clock_anchor_utc=now, utc=now, hard_awake_s=0)
    return original_read(path)


with patch.object(ft1578_runtime, "environment", lambda _: None), patch.object(ft1578_runtime, "read", import_read):
    from tm2077_run import grade, pair_output


def clock():
    return read(OUT / "START.json")["start_awake_s"]


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - clock(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Measured awake deadline reached")


def begin(name, cap=HARD_CAP):
    start = read(OUT / f"{name}_START.json")
    if start:
        end = start["deadline_awake_s"]
    else:
        end = min(awake() + cap, clock() + HARD_CAP - CLOSEOUT_RESERVE)
        checkpoint(name + "_START", status="RUNNING", deadline_awake_s=end,
                   cap_awake_s=cap, free_bytes=free_disk())
    check(end)
    return end


def copy_pin(spec, target=None):
    source = LANE / spec["path"]
    verify(spec, source)
    target = ASSETS / source.name if target is None else target
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return verify(spec, target)


def compile_cpp(source, output, flags, end):
    check(end)
    subprocess.run([*flags, "-I", str(ASSETS), "-I", str(ROOT / "scripts"),
                    str(source), "-o", str(output)], check=True,
                   timeout=min(90, end - awake()))
    return pin(output)


def models():
    return [ASSETS / name for name in ("en.lm", "fi.lm")]


def pack(case, mode, seed, cpu, end, *extra):
    rows = [(mode, case["key"]["advance"], seed, cpu, end), case["key"]["physical"]]
    rows.extend((len(body), *body) for body in case["glyphs"])
    rows.extend(extra)
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def supplied(case):
    return [case["key"]["sites"][a] for a in case["movers"]]


def run(name, program, packet, directory, deadline, args=()):
    import os
    import time

    check(deadline)
    free_disk()
    directory.mkdir(parents=True, exist_ok=True)
    incoming = directory / (name + ".in")
    output = directory / (name + ".out")
    log = directory / (name + ".log")
    incoming.write_text(packet)
    started = awake()
    with incoming.open() as src, output.open("w") as dst, log.open("w") as err:
        child = subprocess.Popen([program, *models(), *args], stdin=src, stdout=dst, stderr=err,
                                 cwd=directory)
        try:
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                if awake() >= deadline + .25:
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    break
                time.sleep(.2)
        finally:
            if child.returncode is None:
                child.kill()
                _, status, _ = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
    cpu = round(usage.ru_utime + usage.ru_stime, 6)
    print(name, f"{cpu:.3f} CPU s", f"exit {child.returncode}", flush=True)
    return SimpleNamespace(output=output, receipt=dict(input=pin(incoming), output=pin(output),
                           stderr=pin(log), exit=child.returncode, cpu_s=cpu,
                           awake_s=round(awake() - started, 3)))


def unpack_case(path):
    envelope = read(path)
    assert envelope["role"] == "plant"
    answer = envelope["answer"]
    answer["key"]["moves"] = {int(a): p for a, p in answer["key"]["moves"].items()}
    return answer


def intake_assets(end):
    frozen = read(ARCHIVE / "SOLVER_FREEZE.json")
    stage0 = read(ARCHIVE / "STAGE0.json")
    freezes = {name: pin(ARCHIVE / name) for name in ("SOLVER_FREEZE.json", "STAGE0.json", "STAGE1.json",
                                                      "STAGE1_INPUTS.json", "CEILING_DIAGNOSIS.json")}
    sources = [copy_pin(spec) for spec in frozen["sources"]]
    race_source = copy_pin(frozen["native_source"], RACE.with_suffix(".cpp"))
    ceiling_source = copy_pin(stage0["ceiling_source"], CEILING.with_suffix(".cpp"))
    compile_cpp(RACE.with_suffix(".cpp"), RACE, frozen["flags"], end)
    compile_cpp(CEILING.with_suffix(".cpp"), CEILING, frozen["flags"], end)
    binaries = [verify(frozen["program"], RACE), verify(stage0["ceiling_binary"], CEILING)]
    model_pins = [copy_pin(spec) for spec in stage0["models"]]
    books = read(LANE / "results/windowmove_2068_20261129/INTAKE_BUILD.json")["inputs"]["books"]
    book_pins = [copy_pin(books[name]["file"]) for name in BOOK_NAMES]
    cases = {}
    for phase, prefix in (("STAGE1", "dev"), ("STAGE2", "pilot")):
        prior = read(PORT / f"{phase}.json")["rows"]
        for tag in TAGS:
            name = f"{prefix}-{tag}"
            cases[name] = {
                "answer": copy_pin(prior[tag]["answer"], ASSETS / "evaluator" / (name + ".json")),
            }
    rows = read(ARCHIVE / "STAGE1.json")["rows"]
    packets = read(ARCHIVE / "STAGE1_INPUTS.json")["cases"]
    for name, case in cases.items():
        case["input"] = copy_pin(packets[name], ASSETS / "opened" / (name + ".in"))
        spec = rows[name]["run"]["output"]
        case["output"] = copy_pin(spec, ASSETS / "opened" / (name + ".out"))
        case["recorded"] = {k: rows[name].get(k) for k in
                            ("coverage", "read", "exact", "correct_chars", "best_pair_sizes")}
    checkpoint("INPUTS", status="PINNED", source_receipts=freezes, sources=sources,
               race_source=race_source, ceiling_source=ceiling_source, binaries=binaries,
               flags=frozen["flags"], models=model_pins, books=book_pins, cases=cases)


def draw_case(root, tag, book, end):
    # Draw with the unchanged 2073 generator and exact archived book pins.
    from tm2073_sheets import book_assets, source_assets
    from wc2048_sheets import Lexicon

    _, _, books = source_assets()
    spec = books[book]
    local = ASSETS / Path(spec["file"]["path"]).name
    verify(spec["file"], local)
    with patch("tm2073_sheets.book_assets", lambda _: (spec, Lexicon(local, spec["lex_limit"]))):
        return draw(root, tag, book, lambda: check(end))


def opened(name):
    manifest = read(OUT / "INPUTS.json")["cases"][name]
    case = unpack_case(ROOT / verify(manifest["answer"])["path"])
    incoming = (ROOT / verify(manifest["input"])["path"]).read_text()
    row = incoming.splitlines()
    mode, advance, seed, cpu, _ = row[0].split()
    assert (int(mode), int(advance), int(cpu)) == (5, case["key"]["advance"], 300)
    assert incoming.splitlines()[1:] == pack(case, 5, seed, 300, 1, supplied(case)).splitlines()[1:]
    return case, int(seed), manifest


def result(case, output, role="plant"):
    return grade(case, output, role)


def init():
    if not (OUT / "START.json").exists():
        first = datetime.fromisoformat("2026-11-29T16:19:40+00:00")
        anchor = utc()
        start = awake() - (datetime.fromisoformat(anchor) - first).total_seconds()
        write(OUT / "START.json", dict(utc=first.isoformat(), clock_anchor_utc=anchor,
              start_awake_s=start, limit_awake_s=HARD_CAP, closeout_reserve_s=CLOSEOUT_RESERVE,
              workers=1, initial_free_bytes=79_200_000 * 1024))


def intake():
    init()
    end = begin("STAGE0", 1800)
    directory = BULK / "intake"
    attempt_rows = {}
    try:
        intake_assets(end)
        root = "step2095/intake/v1"
        case = draw_case(root, "EN-audit", BOOK_NAMES[0], end)
        directory.mkdir(exist_ok=True)
        answer = directory / "EN-audit.json"
        write(answer, case)
        key = case["key"]
        result0 = run("EN-audit", RACE, pack(case, 3, 0, 30, end, key["sites"],
                      [case["movers"][1]], *(key["moves"][a] for a in case["movers"])),
                      directory, end)
        label, line = result0.output.read_text().splitlines()[-2:]
        assert result0.receipt["exit"] == 0 and label == "audit 1"
        assert split(list(map(int, line.split())), case["glyphs"]) == case["plain"]
        lengths = verify_replay(key, case["plain"], case["glyphs"])
        audit = dict(root=root, book=BOOK_NAMES[0], bodies=len(lengths), cells=sum(lengths),
                     widths=case["sizes"], answer=pin(answer), run=result0.receipt)
        checkpoint("STAGE0_AUDIT", status="PASS", **audit)
        for name in (REPLAY_READ, *REPLAY_MISSES):
            case, seed, manifest = opened(name)
            current = run(name, CEILING, pack(case, 5, seed, 300, end, supplied(case)), directory, end)
            assert current.receipt["exit"] == 0, current.receipt
            outcome = result(case, current.output)
            expected = manifest["recorded"]
            same = all(outcome[k] == expected[k] for k in ("read", "coverage"))
            attempt_rows[name] = dict(recorded=expected, reproduced=same,
                                      observed={k: outcome.get(k) for k in expected},
                                      run=current.receipt)
            checkpoint("STAGE0_REPLAYS", status="CHECKPOINT", attempts=attempt_rows)
            if name == REPLAY_READ and not same:
                raise ValueError("Successful sheet did not reproduce")
            if name != REPLAY_READ and same:
                break
        else:
            raise ValueError("No frozen miss reproduced its recorded coverage")
        checkpoint("STAGE0", status="PASS", audit=audit, replays=attempt_rows,
                   cpu_s=round(result0.receipt["cpu_s"] + sum(x["run"]["cpu_s"] for x in attempt_rows.values()), 6))
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", reason=str(error), replays=attempt_rows)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("intake",))
    options = parser.parse_args()
    globals()[options.stage]()
