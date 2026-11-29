"""Rebuild and run the frozen step 2012 reader on synthetic step 2056 packets."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
import subprocess
import sys
from time import sleep
from unittest.mock import patch

sys.dont_write_bytecode = True

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/readerreach_2056_20261129"
WORK = OUT / "generated"
OLD = ROOT / "results/deckready_2012_20261128"
SOURCE = ROOT / "scripts/dr2012_v1.cpp"
EXE = WORK / "co2012-v1"
MODELS = WORK / "models"
BUILD = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
LIMIT, RESERVE, WORKERS = 12600, 180, 2
PILOT = [(f"{size}-{lang}-1", lang, size) for size in (12, 14) for lang in ("en", "fi")]
FRESH = [(f"{size}-{lang}-{i}", lang, size) for i in (1, 2) for size in (12, 14, 16)
         if size != 16 or i == 1 for lang in ("en", "fi")]
CONTROLS = [
    ("W4", "W4", "12-en-1"), ("shuffle", "shuffle", "12-fi-1"),
    ("wrong-en", "wrong-deck", "12-en-2"), ("wrong-fi", "wrong-deck", "12-fi-2"),
]

environment(WORK / "tmp")
# The archived driver initializes its historical output directory on import.
# Route that initialization to this step while reusing its parser and grader.
with patch("ft1578_runtime.environment", lambda _: None):
    import dr2012_run as archived
from dr2012_model import CELLS, MIN_CORRECT, corpus, draw, replay, split, support, trace
from pl1988_model import Sheets
from rr2056_sheets import BOOKS, SEED_ROOT, Practice, control, seed
from sz1996_practice import GEOMETRY, digest, geometry


@cache
def start():
    return read(OUT / "START.json")


def remaining():
    return start()["start_awake"] + LIMIT - awake()


def check():
    if remaining() <= RESERVE:
        raise TimeoutError("Measured awake limit reached its closeout reserve")


def checkpoint(name, status, **fields):
    row = dict(status=status, utc=utc(), awake_s=round(LIMIT - remaining(), 3),
               remaining_awake_s=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(f'{name} {status} at {row["awake_s"]:.3f} awake seconds', flush=True)
    return row


def begin(name):
    check()
    return checkpoint(f"{name}_START", "RUNNING", free_bytes=free_disk())


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def books():
    return {lang: pin(ROOT / path) for lang, (_, path) in BOOKS.items()}


def wire(case, budget, rng_seed, *, mode=0, deadline=None):
    key = case["key"]
    if deadline is None:
        deadline = start()["start_awake"] + LIMIT - RESERVE
    rows = [[mode, key["advance"], rng_seed, budget, deadline], key["physical"]]
    rows.extend([len(row), *row] for row in case["glyphs"])
    if mode == -1:
        rows.extend([key["sites"], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def command(binary):
    return [str(binary), *(str(MODELS / f"{lang}.lm") for lang in ("en", "fi"))]


def archived_replay(freeze):
    tag = "en1"
    packet = read(OLD / "STAGE3_SEAL.json")["cases"][tag]
    record = read(OLD / "STAGE3.json")["rows"][tag]
    spec = freeze["books"][tag]
    source = ROOT / verify(spec["raw"])["path"]
    corpus(source, spec["normalized_sha256"])
    case = draw(Sheets(geometry()["frame"], ()), spec, source,
                freeze["seeds"]["plant_labels"]["stage3"][tag], record["true_size"], check)
    assert digest(case) == packet["answer_sha256"]
    assert digest(case["glyphs"]) == packet["glyph_sha256"]
    old_start = read(OLD / "START.json")
    old_deadline = old_start["start_awake"] + old_start["hard_awake_seconds"] - 120
    original = wire(case, 1200, packet["search_seed"], deadline=old_deadline).encode()
    folder = WORK / "archive"
    folder.mkdir(exist_ok=True)
    reconstructed = folder / "en1-historical.in"
    reconstructed.write_bytes(original)
    verify(packet["input"], reconstructed)
    run = subprocess.run(command(EXE), input=wire(case, 1200, packet["search_seed"]),
                         text=True, capture_output=True, check=True,
                         timeout=min(120, remaining() - RESERVE))
    output = folder / "en1-replay.out"
    output.write_text(run.stdout)
    (folder / "en1-replay.log").write_text(run.stderr)
    stat, candidates, _ = archived.unpack(output, case["key"]["advance"])
    key = candidates[-1]["key"]
    plain = archived.verify_witness(key, case)
    assert plain == case["plain"]
    selected = folder / "en1-selected.json"
    write(selected, dict(key=key, plaintext=plain))
    return dict(tag=tag, reconstructed_input=pin(reconstructed),
                selected=verify(record["selected"], selected), expected=record["selected"],
                cpu_s=stat["cpu_s"], correct=CELLS, replayed_bodies=9, raw_replay=pin(output),
                raw_stdout_archived_sha256=packet["output"]["sha256"],
                raw_stdout_timing_fields="CPU timings are emitted by the unchanged executable")


def known_round_trip():
    case = Practice("stage0", check, books()).separator("en", 14, "known")
    run = subprocess.run(command(EXE), input=wire(case, 0, 0, mode=-1), text=True,
                         capture_output=True, check=True, timeout=10)
    summary, tokens = run.stdout.splitlines()
    assert summary.split()[:2] == ["decode", str(CELLS)]
    decoded = split(list(map(int, tokens.split())), case["glyphs"])
    assert decoded == case["plain"]
    lengths = replay(case["key"], decoded, case["glyphs"])
    path = WORK / "archive/known14.json"
    write(path, case)
    return dict(size=14, correct=CELLS, replayed_bodies=len(lengths),
                lengths=lengths, sheet=pin(path))


def stage0():
    begin("STAGE0")
    ledger = ("notes/IDEAS.md", "data/research-map.json")
    p = subprocess.run(["rg", "-ni", "co2012-v1|readerreach|reader reach", *ledger],
                       text=True, capture_output=True, check=True)
    matched = [line.split(":", 2)[:2] for line in p.stdout.splitlines()]
    freeze = read(OLD / "FREEZE.json")
    try:
        recorded_source = next(spec for spec in freeze["source_pins"] if spec["path"].endswith(SOURCE.name))
        verify(recorded_source)
        assert SOURCE.read_bytes() == git("show", f"HEAD:{SOURCE.relative_to(ROOT)}")
        subprocess.run([*BUILD, str(SOURCE), "-o", str(EXE)], check=True, timeout=60)
        binary = verify(freeze["executable"], EXE)
        MODELS.mkdir(exist_ok=True)
        with patch.object(archived, "OLD", MODELS), patch.object(archived, "check", check):
            model_pins = archived.rebuild_models()
        for lang, spec in freeze["models"].items():
            verify(spec, MODELS / f"{lang}.lm")
        replayed = archived_replay(freeze)
        known = known_round_trip()
    except (Exception, KeyboardInterrupt) as error:
        checkpoint("STAGE0", "FAIL", error=f"{type(error).__name__}: {error}")
        raise
    pilot = read(OLD / "STAGE2.json")["rows"]
    previous = {tag: {field: pilot[tag][field] for field in ("true_size", "read", "correct_chars", "cpu_s")}
                for tag in ("dev-en11", "dev-fi21", "en1", "fi1", "fi2")}
    checkpoint("STAGE0", "PASS", binary=binary, models=model_pins, replay=replayed, known=known,
               ledger_coordinates=matched, prior_pilot=previous, exact_repeat_at_12_14_16=False,
               ledger_note="2012 already read size 16 and 21 in development. Step 2056 supplies the first located fresh reader panel at the requested sizes.",
               eye_glyph_files_opened=0)


def init():
    now = datetime.now(timezone.utc)
    current = awake()
    path = OUT / "START.json"
    if not path.exists():
        write(path, dict(start_utc=now.isoformat(), start_awake=current,
                         sampled_utc=now.isoformat(), sampled_awake=current, hard_awake_s=LIMIT,
                         clock="CLOCK_UPTIME_RAW", worker_limit=WORKERS, disk_floor_bytes=6 << 30))


def timing(stat, exact, log, fixed_width=None):
    """Attribute fixed-width epochs exactly to log precision and label mixed epochs."""
    names = ("small_moves", "compatibility", "scout", "flexible", "naming_and_exit")
    phases = dict.fromkeys(names, 0.0)
    fixed, mixed = defaultdict(float), defaultdict(float)
    timeline = []
    ns = len(stat["prelude_spaces"])
    last, active_width = 0.0, None
    for line in log.read_text().splitlines():
        parts = line.split()
        if parts[:2] == ["two/three-site", "candidates"]:
            last = float(parts[4])
            phases["small_moves"] = last
            continue
        if not parts or parts[0] != "epoch":
            continue
        number, end, active_width = int(parts[1]), float(parts[3]), int(parts[5])
        spent = max(0.0, min(end, stat["cpu_s"]) - last)
        if number <= 12:
            phase = "compatibility"
        elif fixed_width is None and number <= 12 + 34 * ns:
            phase = "scout"
        else:
            phase = "flexible"
        phases[phase] += spent
        if phase != "flexible" or fixed_width is not None:
            fixed[active_width] += spent
        else:
            mixed[active_width] += spent
        timeline.append([number, phase, active_width, round(spent, 6)])
        last = min(end, stat["cpu_s"])
    phases["naming_and_exit"] = max(0.0, stat["cpu_s"] - last)
    return dict(cpu_s_by_phase={k: round(v, 6) for k, v in phases.items()},
                fixed_cpu_s_by_width={k: round(v, 6) for k, v in sorted(fixed.items())},
                flexible_cpu_s_by_ending_width={k: round(v, 6) for k, v in sorted(mixed.items())},
                width_on_exit=exact[0]["size"] if exact else active_width,
                epoch_cpu_s=timeline)


def evaluate(case, output, log, budget, selected, *, fixed_width=None):
    key = case["key"]
    stat, exact, best = archived.unpack(output, key["advance"])
    power_capped = stat["cpu_s"] >= budget
    stat.update(role=case["role"], power_capped=power_capped, max_coverage=0,
                legal_keys=len(exact), cpu_budget_s=budget)
    if best:
        best_key = best["key"]
        assert archived.legal(best_key)
        assert all(best_key[k] == key[k] for k in ("physical", "advance"))
        covered = sum(a < archived.BLANK for row in trace(best_key, case["glyphs"]) for a in row)
        assert covered == best["coverage"]
        if covered == CELLS:
            archived.verify_witness(best_key, case)
            stat["legal_keys"] = max(1, stat["legal_keys"])
        stat.update(max_coverage=covered, best_width=support(best_key))
    plant = case["role"] == "plant"
    if plant:
        replay(key, case["plain"], case["glyphs"])
        stat.update(true_size=support(key), read=False, correct_chars=None, source=case["source"])
    else:
        stat["matching"] = {k: v for k, v in case["matching"].items()
                            if k not in ("generator_key", "generator_text")}
    last_score, last_time = -float("inf"), 0.0
    for candidate in exact:
        recovered = candidate["key"]
        assert support(recovered) == candidate["size"]
        if fixed_width is not None:
            assert candidate["size"] == fixed_width
        assert candidate["coverage"] == CELLS
        assert last_time <= candidate["cpu_s"] <= budget
        assert candidate["model_bits"] > last_score
        last_score, last_time = candidate["model_bits"], candidate["cpu_s"]
        decoded = archived.verify_witness(recovered, case)
        stat.setdefault("cpu_to_first_legal_s", last_time)
        if plant:
            correct, differences = archived.agreement(decoded, case["plain"])
            qualifies = correct >= MIN_CORRECT
            if qualifies:
                stat.setdefault("cpu_to_read_s", last_time)
            stat.update(read=qualifies, correct_chars=correct, recovered_size=candidate["size"],
                        selected_cpu_s=last_time, certified_differences=differences, replayed_bodies=9)
    if exact:
        write(selected, dict(key=exact[-1]["key"], plaintext=decoded))
        stat["selected"] = pin(selected)
    stat.update(timing(stat, exact, log, fixed_width))
    if stat["awake_cap"] and not power_capped:
        stat["status"] = "AWAKE_DEADLINE"
    elif stat.get("read"):
        stat["status"] = "READ"
    elif exact:
        stat["status"] = "LEGAL_KEY"
    else:
        stat["status"] = "CAPPED" if power_capped else "KEYLESS_PRELUDE"
    return stat


def run_workers(folder, packets, binary, stage):
    check()
    pending = iter(packets)
    workers = {}
    results = {}
    started = awake()
    heartbeat = started + 60

    def launch():
        tag = next(pending, None)
        if tag is None or remaining() <= RESERVE:
            return False
        free_disk()
        incoming = ROOT / packets[tag]["input"]["path"]
        base = incoming.with_suffix("")
        output, log = base.with_suffix(".out"), base.with_suffix(".log")
        with incoming.open("rb") as inp, output.open("wb") as out, log.open("wb") as progress:
            child = subprocess.Popen(command(binary), cwd=folder, stdin=inp, stdout=out, stderr=progress)
        workers[tag] = child, output, log, awake()
        return True

    try:
        for _ in range(WORKERS):
            launch()
        while workers:
            for tag, (child, output, log, began) in list(workers.items()):
                rc = child.poll()
                if rc is None:
                    continue
                del workers[tag]
                results[tag] = dict(returncode=rc, output=pin(output), progress=pin(log),
                                    elapsed_awake_s=round(awake() - began, 3))
                print(f"{stage} finished packet {Path(packets[tag]['input']['path']).stem} "
                      f"in {results[tag]['elapsed_awake_s']:.1f} awake seconds", flush=True)
                launch()
            if awake() >= heartbeat:
                print(f"{stage} {len(results)}/{len(packets)} complete, "
                      f"{remaining():.0f} awake seconds left", flush=True)
                heartbeat = awake() + 60
            if remaining() < RESERVE - 5:
                break
            if workers:
                sleep(2)
    finally:
        for child, _, _, _ in workers.values():
            if child.poll() is None:
                child.terminate()
        for child, _, _, _ in workers.values():
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
    return results


def run_cases(stage, cases, cohort, budget, *, binary=EXE, fixed_width=None, seeds=None):
    folder = WORK / stage.lower()
    solver = folder / "solver"
    solver.mkdir(parents=True)
    packets = {}
    for index, (tag, case) in enumerate(cases.items()):
        rng_seed = seeds[tag] if seeds is not None else seed(f"{cohort}/search/{tag}")
        incoming = solver / f"case-{index:02d}.in"
        incoming.write_text(wire(case, budget, rng_seed))
        packets[tag] = dict(input=pin(incoming), search_seed=rng_seed,
                            answer_sha256=digest(case), glyph_sha256=digest(case["glyphs"]))
    checkpoint(stage + "_PACKETS", "SEALED_INPUTS", cases=packets)
    observed = run_workers(solver, packets, binary, stage)
    seal = checkpoint(stage + "_SEAL", "SEALED_BEFORE_EVALUATION",
                      cases={tag: dict(packet, **observed.get(tag, {}))
                             for tag, packet in packets.items()})
    evaluator = folder / "evaluator"
    evaluator.mkdir()
    rows = {}
    for tag, case in cases.items():
        assert digest(case) == seal["cases"][tag]["answer_sha256"]
        answer = evaluator / f"{tag}.json"
        write(answer, case)
        done = observed.get(tag)
        if not done or done["returncode"]:
            rows[tag] = dict(status="UNRUN" if done is None else "WORKER_ERROR", role=case["role"],
                             true_size=support(case["key"]) if case["role"] == "plant" else None,
                             answer=pin(answer))
            continue
        output = ROOT / verify(done["output"])["path"]
        log = ROOT / verify(done["progress"])["path"]
        row = evaluate(case, output, log, budget, evaluator / f"{tag}-selected.json",
                       fixed_width=fixed_width)
        rows[tag] = dict(row, answer=pin(answer))
    return rows


def cases_for(cohort, specs, inputs):
    practice = Practice(cohort, check, inputs)
    return {tag: practice.separator(lang, size, tag) for tag, lang, size in specs}


def summary(rows):
    counts = {}
    for row in rows.values():
        if row["role"] == "plant":
            item = counts.setdefault(row["true_size"], {"reads": 0, "complete": 0, "total": 0})
            item["total"] += 1
            item["reads"] += int(row.get("read", False))
            item["complete"] += int(row["status"] not in ("UNRUN", "WORKER_ERROR", "AWAKE_DEADLINE"))
    return dict(by_size=counts, legal_controls=sum(
        r.get("legal_keys", 0) > 0 for r in rows.values() if r["role"] != "plant"),
        controls=sum(r["role"] != "plant" for r in rows.values()),
        cpu_s=round(sum(r.get("cpu_s", 0) for r in rows.values()), 6),
        complete=all(r["status"] not in ("UNRUN", "WORKER_ERROR", "AWAKE_DEADLINE")
                     for r in rows.values()))


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    inputs = books()
    cases = cases_for("pilot", PILOT, inputs)
    rows = run_cases("STAGE1", cases, "pilot", 900)
    report = summary(rows)
    any_read = any(item["reads"] for item in report["by_size"].values())
    checkpoint("STAGE1", "POWERED" if report["complete"] and any_read else
               "UNPOWERED" if report["complete"] else "INCOMPLETE",
               rows=rows, books=inputs, generator=pin(ROOT / "scripts/oc2052_practice.py"),
               **report)


def freeze():
    pilot_receipt = read(OUT / "STAGE1.json")
    assert pilot_receipt["status"] == "POWERED"
    begin("STAGE2_FREEZE")
    prior = read(OUT / "STAGE0.json")
    prior_fragments = {fragment for row in pilot_receipt["rows"].values()
                       for fragment in row["source"]["fragments"]}
    known = read(ROOT / verify(prior["known"]["sheet"])["path"])
    prior_fragments.update(known["source"]["fragments"])
    dependencies = (
        "rr2056_run.py", "rr2056_sheets.py", "rr2056_diagnostic.py",
        "dr2012_v1.cpp", "dr2012_run.py", "dr2012_model.py",
        "oc2052_practice.py", "os2049_practice.py", "ws1993_cases.py",
        "pl1988_model.py", "sz1996_practice.py", "ra1941_practice.py",
        "el1774_model.py", "nj1775_model.py", "nj1775_run.py", "cz1760_packets.py",
        "cd1917_intake.py", "fm1577_common.py", "ft1578_runtime.py",
        "dh2050_build.py", "dh2050_run.py", "dh2050_reader.patch",
        "dh2050_search.hpp", "dh2050_replay.hpp", "dh2050_toy.cpp",
    )
    checkpoint("FREEZE", "FROZEN", step=2056, synthetic_only=True, reader="co2012-v1",
               binary=verify(prior["binary"]), models={k: verify(v) for k, v in prior["models"].items()},
               sources=[pin(ROOT / "scripts" / name) for name in dependencies], books=books(),
               framing=dict(lengths=geometry()["frame"]["lengths"], cells=CELLS,
                            forks=geometry()["frame"]["opening_pairs"], zero_doubles=True,
                            receipt=pin(ROOT / GEOMETRY)),
               freeze_reference=pin(OLD / "FREEZE.json"), pilot=pin(OUT / "STAGE1.json"),
               prior_source_fragments=sorted(prior_fragments),
               seed_rule=dict(root=SEED_ROOT, worker="uint64 big-endian first 8 SHA-256 bytes of "
                              "UTF-8 <root>/fresh/search/<tag>",
                              generator="Step 2052 labels with phase <root>/fresh and index <tag>. "
                              "Advance drawn uniformly from 1 to 82 using <root>/<key label>/advance.",
                              wrong_deck="Random.sample of 16 distinct physical slots with "
                              "<root>/<control tag>/swaps seed, paired in drawn order."),
               plant_cases=FRESH, controls=CONTROLS,
               dispatch_order=[tag for tag, _, size in FRESH if size != 16]
               + [tag for tag, _, _ in CONTROLS] + [tag for tag, _, size in FRESH if size == 16],
               specifications=dict(worker_limit=WORKERS, cpu_budget_s=1200, search_widths=[2, 35],
                                   supplied=["glyphs", "starting deck", "advance", "both language tables"],
                                   withheld=["size", "all letters", "language", "readers", "plaintext"],
                                   selection="Last improving legal witness from the frozen native reader.",
                                   match="W4 and shuffle preserve exact opening forks, zero doubles, "
                                   "advance, deck and per-body glyph counts. W4 also shares the bank. "
                                   "Each wrong-deck control keeps its parent's glyphs and swaps 8 disjoint pairs."),
               pass_rule=dict(minimum_correct_chars=MIN_CORRECT, body_count=9, reads_required={12: 3, 14: 3},
                              n_by_size={12: 4, 14: 4, 16: 2}, max_controls_with_legal_key=0,
                              certification="Both plaintexts independently re-encrypt to the same "
                              "nine ciphertext bodies under legal keys. Size 16 is descriptive."),
               blinding="Only wire packets and model paths are given to solver subprocesses. "
               "The controller holds answer objects in memory and seals every output before writing "
               "or evaluating the answers. Solver processes run from the packet directory.",
               diagnostic=dict(minimum_remaining_awake_s=2700, pass_holes=8, pass_budget_cpu_s=600,
                               fail_width=12, fail_budget_cpu_s=1200,
                               choose="On pass use the first fresh 12 English and Finnish cases. "
                               "On fail select the first capped size-12 plant from fresh then pilot."))


def verified_protocol():
    path = OUT / "FREEZE.json"
    assert git("show", f"HEAD:{path.relative_to(ROOT)}") == path.read_bytes()
    plan = read(path)
    for spec in [plan["binary"], *plan["models"].values(), *plan["books"].values(), *plan["sources"],
                 plan["framing"]["receipt"], plan["freeze_reference"], plan["pilot"]]:
        verify(spec)
    return plan


def gate():
    plan = verified_protocol()
    begin("STAGE2")
    inputs = plan["books"]
    practice = Practice("fresh", check, inputs)
    practice.source.known_fragments.update(plan["prior_source_fragments"])
    cases = {tag: practice.separator(lang, size, tag) for tag, lang, size in plan["plant_cases"]}
    for tag, role, parent in plan["controls"]:
        cases[tag] = control(role, cases[parent], tag, check)
        cases[tag]["matching"]["parent"] = parent
    assert set(plan["dispatch_order"]) == cases.keys()
    cases = {tag: cases[tag] for tag in plan["dispatch_order"]}
    by_digest = {digest(case["glyphs"]) for case in cases.values() if case["role"] != "wrong-deck"}
    assert len(by_digest) == len(cases) - 2
    budget = plan["specifications"]["cpu_budget_s"]
    rows = run_cases("STAGE2", cases, "fresh", budget)
    report = summary(rows)
    gate_rows = {tag: row for tag, row in rows.items() if row.get("true_size") != 16}
    gate_report = summary(gate_rows)
    passed = (gate_report["legal_controls"] == 0 and all(
        gate_report["by_size"][int(size)]["reads"] >= count
        for size, count in plan["pass_rule"]["reads_required"].items()))
    checkpoint("STAGE2", ("PASS" if passed else "FAIL") if gate_report["complete"] else "INCOMPLETE",
               gate_complete=gate_report["complete"], rows=rows, freeze=pin(OUT / "FREEZE.json"),
               freeze_commit=git("log", "-1", "--format=%H", "--", str(OUT / "FREEZE.json")).decode().strip(),
               **report)


def closeout():
    if remaining() <= 0:
        raise TimeoutError("Measured awake limit reached before closeout")
    checkpoint("CLOSEOUT_START", "RUNNING")
    files = sorted(p for p in WORK.rglob("*") if p.is_file() and not p.is_relative_to(WORK / "tmp"))
    retained = [pin(p) for p in files]
    sheet_bytes = sum(i["bytes"] for i in retained)
    # Only this step's temporary directory can contain disposable bulk files.
    temp = WORK / "tmp"
    temp_bytes = sum(p.stat().st_size for p in temp.rglob("*") if p.is_file())
    removed = 0
    if temp_bytes + sheet_bytes > 1 << 30:
        import shutil
        shutil.rmtree(temp)
        removed = temp_bytes
    checkpoint("LOCAL_MANIFEST", "RETAINED", files=retained, bytes=sheet_bytes,
               ignored_temp_bytes=temp_bytes - removed, removed_temp_bytes=removed)
    checkpoint("CLOSEOUT", "COMPLETE", eye_glyph_files_opened=0, eye_fits=0,
               memory_only_answers_until_seal=True, retained=pin(OUT / "LOCAL_MANIFEST.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "pilot", "freeze", "gate", "closeout"))
    args = parser.parse_args()
    interruptible()
    init()
    globals()[args.stage]()


if __name__ == "__main__":
    main()
