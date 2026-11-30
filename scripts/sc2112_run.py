"""Reproduce and test the shared-move opening puzzle screen."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
from pathlib import Path
import subprocess
import sys
from time import process_time
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write

OUT = ROOT / "results/sharedmove_2112_20261130"
WORK = OUT / "generated"
OLD = ROOT / "results/p34gate_2109_20261130"
LIMIT = 10800
RESERVE = 180


def checkpoint(name, **data):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_s=round(elapsed, 3),
               remaining_awake_s=round(LIMIT - elapsed, 3), **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2112 measured awake deadline")


def begin(stage):
    end = read(OUT / "START.json")["start_awake"] + LIMIT - RESERVE
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end)
    return end


def pinned_json(spec):
    return read(ROOT / verify(spec)["path"])


def long_status():
    command = [str(Path.home() / "eyeloop/longjob_runner.sh"), "status"]
    result = subprocess.run(command, text=True, capture_output=True, timeout=20, check=False)
    status = result.stdout.strip()
    return dict(utc=utc(), status=status, exit=result.returncode,
                stderr=result.stderr.strip(),
                running=any(f"keydeckjob_2091 {state}" in status for state in ("running", "starting")))


def setup():
    # The legacy imports are read-only here. All workspace and cache writes
    # belong to this task, including when the old runtime attempts initialization.
    with patch.object(runtime, "environment", lambda _: None):
        import pg2109_consistency as prior
    protocol = read(OLD / "PROTOCOL.json")
    for spec in protocol["code"] + protocol["bf2107"]["files"]:
        verify(spec)
    bf = prior.load_bf()
    geometry = pinned_json(protocol["geometry"])
    tree = bf.Tree.published(geometry)
    return prior, protocol, bf, tree, geometry


def stage0():
    end = begin("STAGE0")
    start_cpu = process_time()
    prior, protocol, bf, tree, geometry = setup()
    lex = bf.Lexicon()
    previous = read(OLD / "STAGE2.json")
    verify(previous["protocol"])
    panel = pinned_json(previous["inputs"])
    rows = {}
    for label in ("P01", "P01-shuffle", "P05", "P05-shuffle"):
        check(end)
        glyphs = pinned_json(panel["cases"][label]["file"])["glyphs"]
        row = prior.search_sheet(bf, tree, lex, glyphs, end)
        old = previous["rows"][label]
        row.pop("witness")
        row["previous"] = {k: old[k] for k in ("status", "deepest_clock", "cpu_s")}
        row["match"] = all(row[k] == old[k] for k in ("status", "deepest_clock", "input_openings_sha256"))
        rows[label] = row
        print(label, row["status"], row["deepest_clock"], row["cpu_s"], flush=True)
    check(end)
    import tz2034_model as generator
    from cd1917_intake import encode
    with patch.object(generator, "remaining", lambda: check(end)):
        fixture = generator.Generator("fresh", generator.book_specs()).sheet("SEP16", "en", "2112-smoke")
    key = fixture["known_key"]
    assert encode(key["readers"], key["q"], key["moves"], fixture["plaintext"]) == fixture["ciphertext"]
    assert fixture["checks"]["doubles"] == 0 and fixture["checks"]["cells"] == 1027
    assert len(fixture["ciphertext"]) == 9
    assert sum(i != v for i, v in enumerate(key["moves"][generator.SPACE])) == 16
    path = WORK / "known.json"
    write(path, fixture)
    passed = all(row["match"] for row in rows.values())
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", old_protocol=pin(OLD / "PROTOCOL.json"),
               old_panel=previous["inputs"], old_rows=rows, known=dict(file=pin(path), **fixture["checks"]),
               stage_cpu_s=round(process_time() - start_cpu, 6), eye_reads=0)


def audit_opened(bf, tree, panel, end):
    from sc2112_model import Budget, SharedOpening, new_solver
    from sc2112_search import N, READERS, SIZES, WORD_CLASS
    from sc2112_toys import run_toys

    toys = run_toys(bf, lambda: check(end))
    checkpoint("TOYS", status="PASS", rows=toys,
               verdicts=dict(sum((Counter(row["verdicts"]) for row in toys), Counter())))
    results = {}
    for i in range(1, 11):
        label = f"P{i:02}"
        fixture = pinned_json(panel["cases"][label]["file"])
        matched = pinned_json(panel["cases"][f"{label}-shuffle"]["file"])
        true = bf.canonical(tree.gather(fixture["plain"]), bf.SPACE)
        native = bf.Refuter(tree, fixture["glyphs"])
        assert all(native(true[:k]) == 0 for k in range(1, len(true) + 1))
        wrong = bf.Refuter(tree, matched["glyphs"])
        first = next((k for k in range(1, len(true) + 1) if wrong(true[:k])), None)
        assert first is not None and wrong(true) != 0

        start = process_time()
        key = fixture["key"]
        assert key["advance"] == 1
        gauge = key["sites"][-1]
        reset = key["physical"][gauge:] + key["physical"][:gauge]
        pull = [(key["row"][(p + gauge) % N] - gauge) % N for p in range(N)]
        sites = [(p - gauge) % N for p in key["sites"]]
        glyphs = tree.gather(fixture["glyphs"])
        budget = Budget(25, end, awake)
        with new_solver() as sat:
            model = SharedOpening(tree, glyphs, N, READERS, SIZES, WORD_CLASS, sat, budget.check)
            assumptions = model.key_assumptions(reset, pull, sites)
            assumptions.extend(model.hits[j][sites[a]] for j, a in enumerate(tree.gather(fixture["plain"])))
            assumptions.extend(model.pattern_assumptions(true))
            valid, witness = model.solve(assumptions)
            assert valid and bf.canonical(witness["pattern"], bf.SPACE) == true
        results[label] = dict(true_path="SAT", true_prefixes=len(true),
                              matched_fixed_path="REFUTED_BY_BF2107",
                              matched_first_refutation_cells=first, matched_full_code=wrong(true),
                              planted_size=fixture["sizes"][0], cpu_s=round(process_time() - start, 6))
        print(label, "true path SAT", "matched path refuted at", first, flush=True)
    checkpoint("OPENED_AUDIT", status="PASS", rows=results)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1")
    from sc2112_search import GRID, screen

    prior, protocol, bf, tree, _ = setup()
    panel = pinned_json(read(OLD / "STAGE2.json")["inputs"])
    audit_opened(bf, tree, panel, end)
    lexicon = bf.Lexicon()
    order = [label for label in panel["order"] if panel["cases"][label]["role"] != "two_mover"]
    rows = {}
    for label in order:
        check(end)
        meta = panel["cases"][label]
        glyphs = pinned_json(meta["file"])["glyphs"]
        row = screen(prior, bf, lexicon, tree, glyphs, GRID[-1], end, awake)
        rows[label] = row | dict(role=meta["role"], input=meta["file"])
        write(WORK / "opened-progress.json", rows)
        print(label, row["status"], row["replayed_clock"], row["cpu_s"], flush=True)
        if row["reason"] == "AWAKE":
            break
    curve = {}
    for cap in GRID:
        by_role = {}
        for role in ("separator", "shuffle"):
            labels = ("CONSISTENT", "REFUTED", "CAPPED", "UNRUN")
            tally = dict.fromkeys(labels, 0)
            for label in order:
                if panel["cases"][label]["role"] != role:
                    continue
                row = rows.get(label)
                if row is None:
                    mark = "UNRUN"
                elif row["cpu_s"] > cap or row["status"] == "CAPPED":
                    mark = "CAPPED" if row["reason"] != "AWAKE" or cap <= row["cpu_s"] else "UNRUN"
                else:
                    mark = row["status"]
                tally[mark] += 1
            by_role[role] = tally
        curve[str(cap)] = by_role
    ready = next((cap for cap in GRID if curve[str(cap)]["separator"]["CONSISTENT"] >= 8
                  and curve[str(cap)]["shuffle"]["REFUTED"] >= 8), None)
    complete = all(label in rows and rows[label]["reason"] != "AWAKE" for label in order)
    checkpoint("STAGE1", status="PASS" if ready else "POWER_MISS" if complete else "AWAKE_LIMIT",
               toy_receipt=pin(OUT / "TOYS.json"), truth_receipt=pin(OUT / "OPENED_AUDIT.json"),
               budget_chosen_cpu_s=ready, max_budget_cpu_s=GRID[-1], curve=curve, rows=rows,
               metered_sheet_cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6), eye_reads=0)
    if ready is None:
        checkpoint("STAGE2", status="SKIPPED", reason="Stage 1 did not pass", drawn=0)
        checkpoint("STAGE3", status="SKIPPED", reason="Stage 2 did not pass", eye_reads=0)


def build():
    import pysat
    import pysolvers

    scripts = ROOT / "scripts"
    sources = ("sc2112_run.py", "sc2112_model.py", "sc2112_search.py",
               "sc2112_toys.py", "sc2112_fresh.py")
    deps = ("cp2106_model.py", "ft1578_runtime.py", "pg2109_gate.py",
            "pg2109_consistency.py", "tz2034_model.py")
    path = WORK / "build/sc2112-v1.pyz"
    path.parent.mkdir(exist_ok=True)
    if (OUT / "BUILD.json").exists():
        validate_build()
        return

    def item(name, data):
        info = ZipInfo(name, date_time=(2026, 11, 30, 0, 0, 0))
        archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)

    with ZipFile(path, "w") as archive:
        item("__main__.py", b"from sc2112_run import main\nmain()\n")
        for name in sources:
            item(name, (scripts / name).read_bytes())
    checkpoint("BUILD", status="FROZEN", id="sc2112-v1", archive=pin(path),
               sources=[pin(scripts / name) for name in (*sources, *deps)],
               python=sys.version.split()[0], pysat=pysat.__version__, solver="CaDiCaL 1.9.5",
               backend=pin(pysolvers.__file__),
               invocation="<venv>/bin/python -B with PYTHONPATH=scripts")


def validate_build():
    receipt = read(OUT / "BUILD.json")
    assert receipt["status"] == "FROZEN" and receipt["id"] == "sc2112-v1"
    for spec in (*receipt["sources"], receipt["archive"], receipt["backend"]):
        verify(spec)


def collect_long():
    runner = long_status()
    if runner["running"]:
        return dict(disposition="RUNNING", runner=runner)
    if runner["exit"]:
        return dict(disposition="STATUS_UNAVAILABLE", runner=runner)
    base = ROOT.with_name("NoitaEyePuzzle-longjob-keydeckjob_2091")
    clones = [base, *sorted(base.parent.glob(base.name + "-*"))]
    reports = []
    for clone in clones:
        directory = clone / "results/keydeckjob_2091/generated"
        paths = [directory / name for name in ("RESULT.json", "PROGRESS.json")]
        if all(p.is_file() for p in paths):
            result, progress = map(read, paths)
            if result.get("status") != "TEST_COMPLETE":
                reports.append((result["utc"], paths, result, progress))
    if not reports:
        return dict(disposition="TERMINAL_PAIR_UNAVAILABLE", runner=runner)
    _, paths, result, progress = max(reports, key=lambda row: row[0])
    keep = WORK / "keydeckjob_2091"
    keep.mkdir(exist_ok=True)
    copies = []
    for path in paths:
        copied = keep / path.name
        copied.write_bytes(path.read_bytes())
        source_pin = verify(pin(copied), path)
        copies.append(dict(source=source_pin, copy=pin(copied)))
    power = result.get("power") or {}
    fields = ("status", "eye_disposition", "eye_maximum", "k", "p_exact", "p_lower_bound",
              "nulls_planned", "reader_runs", "spent_awake_seconds", "cpu_seconds", "utc")
    return dict(disposition="COLLECTED", runner=runner, files=copies,
                result={k: result[k] for k in fields if k in result},
                progress={k: progress[k] for k in ("phase", "stage", "done", "skipped", "remaining")},
                power=dict(status=power.get("status"), thresholds=power.get("thresholds"),
                           cells={key: {x: cell[x] for x in ("plants_above", "controls_above", "passed")}
                                  for key, cell in power.get("cells", {}).items()}),
                nulls_graded=len(result.get("null_maxima", [])))


def closeout():
    started = awake() - read(OUT / "START.json")["start_awake"]
    if started >= LIMIT:
        raise TimeoutError("Closeout started after the awake limit")
    validate_build()
    long_result = collect_long()
    checkpoint("LONG_JOB", status=long_result["disposition"], receipt=long_result)
    metered = sum(read(OUT / f"{stage}.json").get("metered_sheet_cpu_s", 0)
                  for stage in ("STAGE1", "STAGE2", "STAGE3") if read(OUT / f"{stage}.json"))
    files = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file()]
    size = sum(p["bytes"] for p in files)
    removed = []
    if size > 1 << 30:
        scratch = WORK / "tmp"
        for p in files:
            path = ROOT / p["path"]
            if path.is_relative_to(scratch):
                path.unlink()
                removed.append(p)
        files = [p for p in files if p not in removed]
        size = sum(p["bytes"] for p in files)
    checkpoint("CLOSEOUT", status="COMPLETE", open_sheet_cpu_s=round(metered, 6),
               retained_bytes=size, owned_files=files, removed_scratch=removed,
               removed_bulk_bytes=sum(p["bytes"] for p in removed),
               eye_reads=(read(OUT / "STAGE3.json") or {}).get("eye_reads", 0),
               worker_count=1, score_or_letter_naming_invocations=0)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "build", "stage2", "stage3", "closeout"))
    parser.add_argument("--start")
    parser.add_argument("--book", action="append", metavar="GUTENBERG_ID:LANGUAGE", default=[])
    args = parser.parse_args()
    if args.start and args.stage != "stage0":
        parser.error("--start applies to stage0")
    if args.stage == "stage2" and not (
            len(args.book) == 4 and all(":" in item for item in args.book)):
        parser.error("stage2 takes four fresh Project Gutenberg books in EN, FI, EN, FI order")
    runtime.environment(WORK / "tmp")
    if args.start:
        anchor = datetime.fromisoformat(args.start.replace("Z", "+00:00"))
        elapsed = (datetime.fromisoformat(utc()) - anchor).total_seconds()
        path = OUT / "START.json"
        if path.exists():
            raise FileExistsError(path)
        write(path, dict(utc=args.start, start_awake=awake() - elapsed,
                         hard_awake_s=LIMIT, workers=1, long_job=long_status()))
    if args.stage == "stage0":
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=repr(error), eye_reads=0)
            raise
    elif args.stage in ("stage2", "stage3"):
        from sc2112_fresh import eye, pilot
        validate_build()
        if args.stage == "stage2":
            pilot(args.book)
        else:
            eye()
    else:
        {"stage1": stage1, "build": build, "closeout": closeout}[args.stage]()


if __name__ == "__main__":
    main()
