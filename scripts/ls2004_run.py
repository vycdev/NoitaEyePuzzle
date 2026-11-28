"""Freeze and run the bounded Separator16 language-score power pilot."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from random import Random
from statistics import median, quantiles
import subprocess as sp
import sys
import time

from ft1578_runtime import awake, environment, pin, read, utc, verify, write
from ls2004_data import (BIN, CASE_CPU, CO, COMPILE, CONTROLS, CP, DEV, DRAWS, FREEZE,
                         FRESH, FRESH_ARCHIVE, FRESH_CONTROLS, JC, LANE1, LANE3, LEVELS,
                         ORACLE, OUT, ROOT, START, SU, TOYS, WORK, allowed_key, archived,
                         begin, checkpoint, deadline, dev_cases, draw_fresh, grade,
                         language, lm_path, packet, pattern, seed, verify_result, write_sheet)

SRC = ROOT / "scripts"
FILES = ("ls2004_v1.cpp", "ls2004_data.py", "ls2004_run.py", "ls2004_oracle.py",
         "ft1578_runtime.py", "cp2001_data.py", "su1981_run.py", "su1981_v1.cpp",
         "ra1941_model.py", "ra1941_practice.py", "cz1759_model.py", "cz1760_packets.py",
         "nj1775_run.py")
MOVED = 16
SU_TAG = "EN1-plant-pattern"


def write_supports(path, supports):
    with path.open("w") as stream:
        for positions in supports:
            print(*positions, file=stream)
    return path


def lines(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def timeout():
    left = deadline() - awake()
    if left <= 0:
        raise TimeoutError("Step 2004 awake deadline")
    return left


def native(wire, lang, mode, supports, folder):
    inputs = write_supports(folder / f"{mode}.supports", supports)
    output = folder / f"{mode}.jsonl"
    with inputs.open() as source, output.open("w") as target:
        sp.run([BIN, mode, wire, lm_path(lang), str(deadline())], check=True,
               timeout=timeout(), stdin=source, stdout=target)
    return lines(output), output


def startup(start_utc):
    if not START.exists():
        from datetime import datetime
        origin = datetime.fromisoformat(start_utc).timestamp()
        write(START, dict(start_utc=start_utc, start_awake=awake() - (time.time() - origin),
                          recorded_utc=utc(), hard_awake_seconds=14400, workers=2))


def baseline_inputs():
    from su1981_run import prepare, support_packet

    prior = read(ROOT / "results/sitehit_1950_20261127/STAGE0.json")["plants"]["EN1"]
    answer = read(archived(prior["answer"], ROOT, LANE1))
    raw = read(archived(prior["packets"]["plant"], ROOT, LANE1))
    moved = [p for p, src in enumerate(answer["separator_row"]) if p != src]
    data, _ = support_packet(raw["ciphertext"], answer["plaintext"], raw["n"], raw["a"],
                             moved, 24, "pattern")
    paths = prepare(WORK / "oracle" / "archived-su1981", data)
    expected = read(SU / "FREEZE.json")["inputs"][SU_TAG]["pins"]
    for kind in ("input", "wire"):
        verify(expected[kind], paths[kind])
    return dict(input=pin(paths["input"]), wire=pin(paths["wire"]),
                source_packet=pin(archived(prior["packets"]["plant"], ROOT, LANE1)),
                answer=pin(archived(prior["answer"], ROOT, LANE1)),
                original_key=read(SU / "STAGE1.json")["cases"][SU_TAG]["pins"]["keys"])


def freeze():
    assert not FREEZE.exists()
    begin("INTAKE")
    models = read(CO / "PROTOCOL.json")
    training = {lang: {book: pin(archived(spec, LANE3)) for book, spec in specs.items()}
                for lang, specs in models["training_pins"].items()}
    table_pins = {lang: verify(spec["pin"], lm_path(lang))
                  for lang, spec in models["model_pins"].items()}
    su = read(SU / "FREEZE.json")
    verify(su["binary"])
    jc = read(JC / "FREEZE.json")
    jc_sources = []
    for spec in jc["source"]:
        jc_sources.append(pin(archived(spec, ROOT, LANE1)))
    co_src = next(p for p in models["input_pins"] if p["path"] == "scripts/co2000_v1.cpp")
    co_run = next(p for p in models["input_pins"] if p["path"] == "scripts/co2000_run.py")
    co_pins = [pin(archived(spec, LANE3)) for spec in (co_src, co_run, models["executable"])]
    dev = {}
    cp = read(CP / "STAGE0.json")
    prior = read(JC / "FRESH_DRAWS.json")["cases"]
    for tag in DEV:
        row = cp["cases"][tag]
        for kind, original in (("packet", "input"), ("answer", "encoder_answer")):
            verify(row[kind])
            assert row["source_input" if kind == "packet" else "source_answer"]["sha256"] == (
                prior[tag][original]["sha256"])
        dev[tag] = dict(packet=row["packet"], answer=row["answer"],
                        book=prior[tag]["source_edition"], archived_draw=prior[tag])
    tag = "fresh-FI1-W4"
    path = CP / "generated" / "dev" / "packets" / f"{tag}.json"
    dev[tag] = dict(packet=pin(path), book=dev["fresh-FI1"]["book"])
    books = read(FRESH_ARCHIVE / "FREEZE.json")["books"]
    su_book = read(ROOT / "results/recoverafter_1941_20261127/PRACTICE_FREEZE.json")[
        "book_pins"]["EN1"]["id"]
    assert {str(x) for x in [su_book, *(v["book"] for v in dev.values()),
                            *(v["id"] for v in books.values())]}.isdisjoint(
        {book for sources in training.values() for book in sources})
    compiler = sp.check_output(["clang++", "--version"], text=True).splitlines()[0]
    sp.run([*COMPILE, SRC / "ls2004_v1.cpp", "-o", BIN], check=True, timeout=timeout())
    baseline = baseline_inputs()
    seeds = dict(overlap={tag: {level: seed(f"overlap/{tag}/{level}") for level in LEVELS}
                          for tag in (*DEV, *CONTROLS)},
                 shuffle={tag: seed(f"shuffle/{tag}") for tag in
                          ("fresh-EN1-shuffle", "EN1-shuffle")},
                 w4_reference=seed("w4-reference"),
                 toys=[seed(f"toy/{i}") for i in range(TOYS)], naming=20040301,
                 guided={f"{phase}/{tag}": seed(f"guided/{phase}/{tag}")
                         for phase, tags in (("STAGE2", (*DEV, *CONTROLS)),
                                             ("FRESH24", (*FRESH, *FRESH_CONTROLS)),
                                             ("FRESH12", (*FRESH, *FRESH_CONTROLS)))
                         for tag in tags},
                 fresh={tag: {role: seed(f"fresh/{tag}/{role}") for role in
                               ("source", "bank", "move")} for tag in FRESH},
                 fresh_control={"FI1-W4": seed("fresh/FI1/w4")})
    write(FREEZE, dict(
        status="FROZEN", task="ls2004-v1", scope="Synthetic Separator16, m=16",
        start=read(START), worker_limit=2, compiler=compiler, compile=COMPILE,
        source=[pin(SRC / name) for name in FILES], executable=pin(BIN),
        su1981=dict(protocol=pin(SU / "FREEZE.json"), binary=su["binary"], baseline=baseline,
                    baseline_book=su_book),
        jc1966=dict(protocol=pin(JC / "FREEZE.json"), draws=pin(JC / "FRESH_DRAWS.json"),
                    packets=pin(JC / "FRESH_PACKETS.json"), sources=jc_sources),
        co2000=dict(protocol=pin(CO / "PROTOCOL.json"), inputs=co_pins,
                    raw_training_books=training, tables=table_pins),
        dev=dev, fresh_books=books, fresh_frame=jc["frame"], seeds=seeds,
        coordinate_gauge="Fix the space reader at 0 by rotation only; use separated readers "
                         "as in su1981-v1. Supply only a guessed move support of the declared size.",
        case_fields=["ciphertext bodies", "pattern crib", "language", "dimensions"],
        exact_cpu_cap=0.50, crib_cpu_cap=0.25,
        completion="First legal full-body key in su1981-v1 search order. If absent, first "
                   "legal key from the same reader restricted to all crib cells. Leave "
                   "deck, readers and arrows free in both. Project every body under that "
                   "key. A glyph at a nonreader site is an erasure and takes the regular "
                   "advance. Re-encrypt any claimed full read with a separate implementation.",
        score="One total in bits from co2000-v1's interpolated 1–4-gram table. Start each "
              "body and each post-erasure span with three boundary tokens; each erasure "
              "costs log2(27). Keep space fixed, initialize ordinary names by frequency "
              "and make 8192 seeded swaps in four 2048-step annealing passes, each restarted "
              "from the best names so far, with heat 30 to 0.45 bits. Select highest score.",
        stage0="Byte-identical archived EN1 K24 su1981-v1 replay; exact key-class sets "
               "from exhaustive tiny full and crib-only enumeration; both EN1 and FI1 "
               "archived development plants read all characters after one shared "
               "crib-anchored renaming when their space-relative support is supplied.",
        stage1=dict(levels=LEVELS, draws=DRAWS, parents=DEV, controls=CONTROLS, k=24,
                    shuffle="EN1 matched suffix shuffle; preserves all crib cells, opening "
                            "tree, each body histogram and zero adjacent repeats.",
                    w4="Archived matching FI1 W4 case; independent uniform 16-site reference "
                       "because W4 has no planted Separator16 support.",
                    sampling="Uniform distinct supports at each exact overlap (20 repeated "
                             "evaluations of the sole full-overlap support). Per-call process CPU "
                             "includes both reader attempts and naming, with model loaded once.",
                    missing="Order keyless/capped-unscored calls below all actual scores for "
                            "rank summaries. Mark quantiles touching missing as undefined. "
                            "Also report finite-only summaries and missing counts.",
                    gate="At least three plant decks must show strict median increases "
                         "8<12<14<16 and nonoverlapping finite IQRs at 0 and 12 (Q3(0)<Q1(12)). "
                         "Neither control may satisfy both. Pooled median CPU <=0.5 s."),
        stage2=dict(k=24, cpu_seconds=CASE_CPU, plants=DEV, controls=CONTROLS,
                    search="Uniform start every 256 proposals; symmetric random one/two/three "
                           "exchanges with probabilities .70/.25/.05; geometric 40-to-2-bit heat. "
                           "Memoize supports. Move freely between missing scores; reject missing "
                           "from scored states until restart. Seal first full witness or cap.",
                    gate="3/4 plants read and zero full replay control keys. A read requires "
                         "all 1027 cells after one global crib-anchored relabeling and an "
                         "independent legal all-nine ciphertext replay."),
        stage3=dict(k=24, optional_k=12, cpu_seconds=CASE_CPU, plants=FRESH,
                    controls=FRESH_CONTROLS,
                    fresh_generator="Eight new seeded tree-source draws from different public "
                                    "editions. The matched EN1 shuffle parent uses the first no-repeat "
                                    "plant among up to 512 consecutive move seeds; its source and "
                                    "bank stay fixed. Grade after sealing all executed runs.",
                    gate="At least 3/4 per language, zero replayable controls. Use K12 only "
                         "if full two-worker allocation plus closeout fits after K24. No actual-input run.")))


def require_frozen():
    rel = str(FREEZE.relative_to(ROOT))
    commit = sp.check_output(["git", "log", "-1", "--format=%H", "--", rel], text=True).strip()
    if not commit or sp.check_output(["git", "status", "--porcelain", "--", rel]):
        raise RuntimeError("Commit the freeze before any solver runs")
    plan = read(FREEZE)
    errata = OUT / "INTAKE_ERRATUM.json"
    changed = {}
    if errata.is_file():
        rel = str(errata.relative_to(ROOT))
        assert sp.check_output(["git", "log", "-1", "--format=%H", "--", rel], text=True).strip()
        assert not sp.check_output(["git", "status", "--porcelain", "--", rel])
        row = read(errata)
        verify(row["freeze"])
        changed = {spec["path"]: spec for spec in row["source"]}
    for spec in (*plan["source"], plan["executable"], *plan["co2000"]["tables"].values()):
        verify(changed.get(spec["path"], spec))
    return plan, commit


def oracle(plan, commit):
    import ls2004_oracle
    from su1981_run import case_paths, command

    begin("STAGE0")
    base = plan["su1981"]["baseline"]
    folder = ROOT / base["wire"]["path"]
    paths = case_paths(folder.parent)
    if not paths["receipt"].is_file():
        sp.run(command(ROOT / plan["su1981"]["binary"]["path"], paths, 1200, deadline(), 0),
               timeout=timeout(), check=True)
    verify(base["original_key"], paths["keys"])
    (witness,) = lines(paths["keys"])
    raw = read(paths["input"])
    answer = read(ROOT / base["answer"]["path"])
    data = packet(raw["ciphertext"], answer["plaintext"], raw["n"], raw["a"], raw["width"], 24)
    allowed_key(data, witness, gauge=False)
    old = grade(data, dict(witness=witness), answer)
    assert old["read"]
    old.update(cpu_seconds=read(paths["receipt"])["first_key_cpu_seconds"],
               files={name: pin(paths[name]) for name in ("wire", "keys", "receipt")})
    if not (OUT / "TOYS.json").is_file():
        toys = ls2004_oracle.validate(native)
        checkpoint("TOYS", status="PASS", toy_cases=TOYS, comparisons=len(toys),
                   full_classes=sum(t["oracle-full"] for t in toys),
                   prefix_classes=sum(t["oracle-crib"] for t in toys), rows=toys)
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    cases, answers, refs, _ = dev_cases(plan)
    got = {}
    for tag in ORACLE:
        folder = WORK / "oracle" / tag
        wire = write_sheet(folder / "sheet.txt", cases[tag])
        (result,), out = native(wire, language(tag), "pilot", [refs[tag]], folder)
        projected = verify_result(cases[tag], result, language(tag))
        row = dict(cpu_seconds=result["cpu_seconds"], bits=result["bits"],
                   covered=result.get("covered", 0), exact_status=result["exact_status"],
                   crib_status=result["crib_status"], files=dict(sheet=pin(wire), output=pin(out)))
        if projected is not None and result["exact_status"] == "KEY_LIMIT":
            row.update(grade(cases[tag], result, answers[tag]))
        got[tag] = row
    passed = all(row.get("read", False) for row in got.values())
    return checkpoint("STAGE0", status="PASS" if passed else "FAIL", freeze_commit=commit,
                      su1981=old, supplied_support=got, toys=pin(OUT / "TOYS.json"))


def draws(data, ref, random_seed, overlap):
    inside, outside = sorted(ref), sorted(set(range(data["n"])) - set(ref))
    rng = Random(random_seed)
    picked, seen = [], set()
    for _ in range(DRAWS):
        if overlap == MOVED:
            picked.append(tuple(inside))
            continue
        while True:
            s = tuple(sorted(rng.sample(inside, overlap) + rng.sample(outside, MOVED - overlap)))
            if s not in seen:
                break
        seen.add(s)
        picked.append(s)
    return picked


def iqr(values):
    q1, _, q3 = quantiles(values, n=4, method="inclusive")
    return [q1, q3]


def level_row(rows):
    costs = [r["cpu_seconds"] for r in rows]
    finite = sorted(r["bits"] for r in rows if r["bits"] is not None)
    missing = len(rows) - len(finite)
    # Represent unavailable ranks without supplying fabricated finite scores.
    ordered = [-1e100] * missing + finite
    qs = iqr(ordered)
    m = median(ordered)
    return dict(calls=len(rows), scored=len(finite), missing=missing,
                median_bits=m if missing <= (len(rows) - 1) // 2 else None,
                iqr_bits=[q if q > -1e90 else None for q in qs],
                finite_median_bits=median(finite) if finite else None,
                finite_iqr_bits=iqr(finite) if len(finite) > 1 else None,
                median_cpu_seconds=median(costs), max_cpu_seconds=max(costs),
                median_coverage=median([r["covered"] for r in rows if "covered" in r])
                if finite else None,
                exact_status=dict(Counter(r["exact_status"] for r in rows)),
                crib_status=dict(Counter(r["crib_status"] for r in rows)))


def power_gate(levels):
    values = [levels[str(level)]["median_bits"] for level in (8, 12, 14, 16)]
    rising = all(x is not None for x in values) and all(x < y for x, y in zip(values, values[1:]))
    zero, twelve = levels["0"]["iqr_bits"], levels["12"]["iqr_bits"]
    separated = None not in zero + twelve and zero[1] < twelve[0]
    return dict(rising=rising, separated=separated, signal=rising and separated)


def run_jobs(tasks):
    """Run at most two single-threaded native processes and reap all children."""
    outputs = {}
    for i in range(0, len(tasks), 2):
        active = []
        try:
            for tag, argv, input_path, output in tasks[i:i+2]:
                timeout()
                with open(input_path or os.devnull) as source, output.open("w") as target, (
                    output.with_suffix(".log").open("w")
                ) as errors:
                    process = sp.Popen(argv, stdin=source, stdout=target, stderr=errors)
                active.append((tag, process, output))
            for tag, process, output in active:
                try:
                    rc = process.wait(timeout=max(1, deadline() - awake() + 2))
                except sp.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise TimeoutError(f"Native deadline overrun for {tag}")
                if rc:
                    raise RuntimeError(f"{tag} failed with exit {rc}; see {output.with_suffix('.log')}")
                outputs[tag] = output
        finally:
            for _, process, _ in active:
                if process.poll() is None:
                    process.kill()
                    process.wait()
    return outputs


def power(plan):
    begin("STAGE1")
    cases, _, refs, attempts = dev_cases(plan)
    tags = (*DEV, *CONTROLS)
    tasks, guesses = [], {}
    for tag in tags:
        folder = WORK / "power" / tag
        data = cases[tag]
        k = write_sheet(folder / "sheet.txt", data)
        levels = {level: draws(data, refs[tag], plan["seeds"]["overlap"][tag][str(level)], level)
                  for level in LEVELS}
        guesses[tag] = [s for level in LEVELS for s in levels[level]]
        inputs = write_supports(folder / "supports.txt", guesses[tag])
        tasks.append((tag, [BIN, "pilot", k, lm_path(language(tag)), str(deadline())],
                      inputs, folder / "calls.jsonl"))
    results = run_jobs(tasks)
    cases_out, cpu, compact = {}, [], {}
    for tag, argv, inputs, out in tasks:
        assert out == results[tag]
        rows = lines(out)
        assert len(rows) == len(guesses[tag])
        for row, guess in zip(rows, guesses[tag], strict=True):
            assert row["support"] == list(guess)
            verify_result(cases[tag], row, language(tag))
        cpu.extend(row["cpu_seconds"] for row in rows)
        levels = {str(level): level_row(rows[j*DRAWS:(j+1)*DRAWS])
                  for j, level in enumerate(LEVELS)}
        cases_out[tag] = dict(levels=levels, decision=power_gate(levels), reference=refs[tag],
                              files=dict(sheet=pin(argv[2]), supports=pin(inputs), output=pin(out)))
        compact[tag] = [[r["exact_status"], r["crib_status"], r["bits"],
                         r.get("covered"), r["cpu_seconds"]] for r in rows]
    write(OUT / "POWER_CALLS.json", dict(order=LEVELS, draws=DRAWS,
          columns=["exact_status", "crib_status", "bits", "coverage", "cpu_seconds"], cases=compact))
    passing = [tag for tag in DEV if cases_out[tag]["decision"]["signal"]]
    control_signal = [tag for tag in CONTROLS if cases_out[tag]["decision"]["signal"]]
    passed = len(passing) >= 3 and not control_signal and median(cpu) <= .5
    return checkpoint("STAGE1", status="PASS" if passed else "FAIL",
                      plant_signals=passing, control_signals=control_signal,
                      total_calls=len(cpu), median_cpu_seconds=median(cpu), total_cpu_seconds=sum(cpu),
                      shuffle_attempts=attempts, cases=cases_out, calls=pin(OUT / "POWER_CALLS.json"))


def search_dispatch(plan, phase, cases, tags):
    begin(phase)
    tasks = []
    for tag in tags:
        folder = WORK / phase.lower() / tag
        wire = write_sheet(folder / "sheet.txt", cases[tag])
        tasks.append((tag, [BIN, "guided", wire, lm_path(language(tag)), str(deadline()),
                            str(plan["seeds"]["guided"][f"{phase}/{tag}"]), str(CASE_CPU)],
                      None, folder / "trace.jsonl"))
    outputs = run_jobs(tasks)
    seals = {tag: dict(sheet=pin(argv[2]), output=pin(outputs[tag]))
             for tag, argv, _, _ in tasks}
    checkpoint(phase + "_SEAL", status="SEALED", cases=seals)
    return outputs


def search_grade(phase, cases, outputs, refs, answers):
    rows = {}
    control_keys = []
    for tag, path in outputs.items():
        calls = lines(path)
        elapsed = calls[-1]["elapsed_cpu_seconds"] if calls else 0
        record = dict(calls=len(calls), cpu_seconds=elapsed,
                      scored=sum(row["bits"] is not None for row in calls),
                      status="CAPPED" if elapsed >= CASE_CPU - 1 else "AWAKE_LIMIT")
        if tag in refs:
            times = (0, 60, 300, 600, 900, 1200, 1500, 1800)
            reference = set(refs[tag])
            highest = [max((len(reference.intersection(r["support"])) for r in calls
                            if r["elapsed_cpu_seconds"] <= t), default=None) for t in times]
            record["max_overlap_by_cpu_seconds"] = list(zip(times, highest))
            record["max_overlap"] = max((len(reference.intersection(r["support"])) for r in calls),
                                        default=None)
        if calls and calls[-1]["exact_status"] == "KEY_LIMIT":
            verify_result(cases[tag], calls[-1], language(tag))
            record["status"] = "FULL_REPLAY"
            if tag in answers:
                row = read(answers[tag]) if isinstance(answers[tag], Path) else answers[tag]
                record.update(grade(cases[tag], calls[-1], row))
            else:
                control_keys.append(tag)
        rows[tag] = record
    count = sum(row.get("read", False) for row in rows.values())
    lang = {l: sum(row.get("read", False) for tag, row in rows.items() if language(tag) == l)
            for l in ("en", "fi")}
    passed = (count >= 3 if phase == "STAGE2" else min(lang.values()) >= 3) and not control_keys
    return checkpoint(phase, status="PASS" if passed else "FAIL", cases=rows,
                      reads=count, reads_by_language=lang, control_keys=control_keys)


def fresh(plan):
    from ls2004_data import support

    begin("STAGE3")
    cases = draw_fresh(plan)
    tags = (*FRESH, *FRESH_CONTROLS)
    outputs = {"FRESH24": search_dispatch(plan, "FRESH24", cases, tags)}
    data = {"FRESH24": cases}
    if deadline() - awake() > CASE_CPU * ((len(tags) + 1) // 2) + 120:
        cases12 = {}
        for tag, case in cases.items():
            crib, _ = pattern([pre[:12] for pre in case["crib"]], case["a"] - 1)
            cases12[tag] = dict(case, crib=crib)
        data["FRESH12"] = cases12
        outputs["FRESH12"] = search_dispatch(plan, "FRESH12", cases12, tags)
    answers = {tag: WORK / "fresh" / "evaluator" / f"{tag}.json" for tag in FRESH}
    refs = {tag: support(read(path)) for tag, path in answers.items()}
    results = {phase: search_grade(phase, data[phase], output, refs, answers)
               for phase, output in outputs.items()}
    return checkpoint("STAGE3", status=results["FRESH24"]["status"], evaluated=list(results),
                      k12="RUN" if "FRESH12" in results else "INSUFFICIENT_AWAKE_ALLOCATION")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("freeze", "run"))
    cli.add_argument("--start")
    args = cli.parse_args()
    environment(WORK)
    if args.stage == "freeze":
        startup(args.start or utc())
        freeze()
        return
    plan, commit = require_frozen()
    try:
        if oracle(plan, commit)["status"] != "PASS":
            checkpoint("STOP", status="STAGE0_FAILED", guided="GATED", fresh="GATED")
            return
        if power(plan)["status"] != "PASS":
            checkpoint("STOP", status="STAGE1_FAILED", guided="GATED", fresh="GATED")
            return
        cases, answers, refs, _ = dev_cases(plan)
        outputs = search_dispatch(plan, "STAGE2", cases, (*DEV, *CONTROLS))
        if search_grade("STAGE2", cases, outputs, refs, answers)["status"] != "PASS":
            checkpoint("STOP", status="STAGE2_FAILED", fresh="GATED")
            return
        result = fresh(plan)
        checkpoint("STOP", status="COMPLETE", fresh=result["status"])
    except TimeoutError as error:
        checkpoint("STOP", status="AWAKE_LIMIT", reason=str(error))
    except Exception as error:
        checkpoint("RUN_ERROR", status="ERROR", reason=repr(error))
        raise


if __name__ == "__main__":
    sys.exit(main())
