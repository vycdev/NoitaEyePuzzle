"""Run and grade the role-symmetric practice reader within the measured step clock."""

import argparse
from functools import cache
from hashlib import sha256
import json
import os
from random import Random
import secrets
import signal
import subprocess
import time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write

OUT = ROOT / "results/twomoverport_2077_20261129"
OLD = ROOT / "results/twomover_2073_20261129"
BULK = OUT / "generated"
NATIVE = BULK / "tm2077-v1"
SOURCE = ROOT / "scripts/tm2077_v1.cpp"
FLAGS = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
DEVELOPMENT_CPU = 480
PILOT_CPU = 900
GATE_CPU = 1800
PORTFOLIO = 64
GATE = "P21"

# The old parsers and generator are read-only dependencies in this run.
environment(BULK / "tmp")
with patch("ft1578_runtime.environment", lambda _: None):
    from tm2073_run import (
        BOOK_NAMES, CELLS, IDENTITY, LENGTHS, MODELS, N, SPACE, compare, details, digest, draw,
        grade_native as grade_old, move_size, native_output as old_output,
        saved_candidate, seed, shuffle_control, source_assets, source_for_build, split,
        unpack_archived, verify_replay, wide4,
    )


@cache
def clock():
    return read(OUT / "START.json")


def start():
    return clock()["start_awake"]


def deadline():
    return start() + clock()["hard_awake_s"] - clock()["closeout_reserve_s"]


def check():
    if awake() >= deadline():
        raise TimeoutError("Measured awake limit reached, including the reserved closeout.")


def checkpoint(name, **row):
    receipt = dict(utc=utc(), awake_s=round(awake() - start(), 3), **row)
    write(OUT / f"{name}.json", receipt)
    print(name, receipt["awake_s"], row.get("status", ""), flush=True)
    return receipt


def begin(name):
    check()
    if (OUT / f"{name}.json").exists():
        raise FileExistsError(f"{name} is already checkpointed")
    checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake_s=deadline())


def wire(case, search_seed, cap, mode=1):
    key = case["key"]
    rows = [(mode, key["advance"], search_seed, cap, deadline()), key["physical"]]
    rows.extend([len(body), *body] for body in case["glyphs"])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def quick(incoming, program=NATIVE):
    check()
    free_disk()
    return subprocess.run([str(program), *map(str, MODELS)], input=incoming, text=True,
                          capture_output=True, timeout=45, check=True).stdout


def run_batch(stage, packets, cap, pending_archive=None):
    """Pass each worker only its wire packet and the two public language tables."""
    directory = BULK / stage
    directory.mkdir()
    pending = []
    for tag, (case, search_seed) in packets.items():
        path = directory / f"{tag}.in"
        path.write_text(wire(case, search_seed, cap))
        pending.append((tag, path))
    checkpoint(stage + "_INPUTS", cases={tag: pin(path) for tag, path in pending})
    active, completed = {}, {}
    try:
        while pending or active:
            workers = 1 if pending_archive and not pending_archive.is_file() else 2
            while pending and len(active) < workers and awake() < deadline():
                free = free_disk()
                tag, incoming = pending.pop(0)
                output, log = (incoming.with_suffix("." + suffix) for suffix in ("out", "log"))
                with incoming.open() as stream, output.open("x") as out, log.open("x") as err:
                    worker = subprocess.Popen([str(NATIVE), *map(str, MODELS)], stdin=stream,
                                              stdout=out, stderr=err, cwd=directory)
                active[tag] = (worker, output, log, free, awake())
            for tag, (worker, output, log, free, launched) in list(active.items()):
                pid, status, usage = os.wait4(worker.pid, os.WNOHANG)
                if not pid:
                    continue
                worker.returncode = os.waitstatus_to_exitcode(status)
                del active[tag]
                receipt = dict(output=pin(output), log=pin(log), exit=worker.returncode,
                               cpu_s=round(usage.ru_stime + usage.ru_utime, 6), free_before=free,
                               worker_awake_s=round(awake() - launched, 3),
                               awake_limit_at_reap=awake() >= deadline())
                completed[tag] = receipt
                checkpoint(f"{stage}_{tag}", status="FINISHED", **receipt)
            if awake() > deadline() + 2 or (not active and awake() >= deadline()):
                break
            if active:
                time.sleep(.5)
    finally:
        for tag, (worker, output, log, free, launched) in active.items():
            # The process belongs to this invocation and has not yet been reaped.
            try:
                worker.kill()
            except ProcessLookupError:
                pass
            _, status, usage = os.wait4(worker.pid, 0)
            worker.returncode = os.waitstatus_to_exitcode(status)
            completed[tag] = dict(output=pin(output), log=pin(log), exit=worker.returncode,
                                  cpu_s=round(usage.ru_stime + usage.ru_utime, 6),
                                  free_before=free, worker_awake_s=round(awake() - launched, 3),
                                  stopped_at_deadline=True)
        checkpoint(stage + "_SEAL", status="SEALED" if len(completed) == len(packets)
                   and all(row["exit"] == 0 for row in completed.values()) else "PARTIAL",
                   omitted=sorted(set(packets) - set(completed)), cases=completed)
    return completed


def pair_output(output):
    rows = iter(output.splitlines())
    pairs, scores, stats, best, witness = [], {}, {}, None, None
    for line in rows:
        label, *fields = line.split()
        if label == "pairs":
            stats["pair_count"] = int(fields[0])
        elif label == "pair":
            pairs.append(tuple(map(int, fields[:2])))
        elif label == "pairresult":
            a, b, coverage, weighted = map(int, fields)
            scores[a, b] = (coverage, weighted)
        elif label == "portfolio":
            k, active, *ranks = map(int, fields)
            assert k == PORTFOLIO and len(ranks) == N
            stats.update(k=k, active_pairs=active, ranks=ranks)
        elif label == "portstats":
            names = ("prefix_trials", "prefix_equivalent_alternatives_carried", "completed_roles",
                     "reverse_only_completions", "full_coverage_without_legal_role")
            stats.update(zip(names, map(int, fields), strict=True))
        elif label in ("witness", "best"):
            covered, a, b, w0, w1 = map(int, fields)
            pulls = [list(map(int, next(rows).split())) for _ in range(2)]
            assert [move_size(pull) for pull in pulls] == [w0, w1]
            assert all(sorted(pull) == IDENTITY for pull in pulls)
            row = dict(coverage=covered, sites=[a, b], sizes=[w0, w1], pulls=pulls)
            if label == "best":
                best = row
            else:
                marker, lang, score, *bank = next(rows).split()
                assert marker == "names"
                row["bank"] = list(map(int, bank))
                assert row["bank"][SPACE] == a and row["bank"].index(b) != SPACE
                witness = row | dict(language=int(lang), score=float(score))
        elif label == "tmstats":
            stats["native_cpu_s"] = float(fields[0])
            stats["physical_witness"] = fields[-1] == "1"
        else:
            raise ValueError(f"Unexpected two-mover output field {label}")
    return stats, pairs, scores, best, witness


def grade(case, output, role):
    archived, marker, text = output.read_text().partition("two-mover\n")
    result = dict(read=False, exact=False, legal_keys=0, second_mover=None, coverage=0)
    key = decoded = None
    if not marker:
        _, exact, _ = unpack_archived(output, case["key"]["advance"])
        if exact:
            key, decoded, miss = saved_candidate(case, exact[-1])
            assert miss is None
            result.update(legal_keys=1, coverage=CELLS, recovered_sizes=[move_size(key["moves"][SPACE])])
    else:
        assert "search " in archived
        stats, pairs, scores, best, physical = pair_output(text)
        ranks = stats.pop("ranks")
        result.update(stats)
        result["coverage"] = CELLS if physical else (best["coverage"] if best else 0)
        if role == "plant":
            planted_sites = [case["key"]["sites"][a] for a in case["movers"][:2]]
            planted_pair = tuple(sorted(planted_sites))
            rank = ranks[planted_sites[1]] or None
            true_pair_cover = scores.get(planted_pair, (None, None))[0]
            result.update(true_extra_site_rank=rank,
                          true_pair_in_portfolio=planted_pair in pairs and min(
                              ranks[a] for a in planted_pair) <= PORTFOLIO,
                          true_extra_in_top_k=rank is not None and rank <= PORTFOLIO,
                          true_pair_coverage=true_pair_cover,
                          best_pair_sites=best["sites"] if best else None,
                          best_pair_sizes=best["sizes"] if best else None,
                          wrong_extra_site_in_best_pair=bool(best and planted_sites[1] not in best["sites"]),
                          wrong_pair=bool(best and best["sites"] != list(planted_pair)))
        if physical:
            a = physical["bank"].index(physical["sites"][1])
            key = {k: case["key"][k] for k in ("physical", "advance")} | {
                "sites": physical["bank"], "moves": {SPACE: physical["pulls"][0], a: physical["pulls"][1]}}
            key, decoded, miss = saved_candidate(case, {"key": key})
            assert miss is None and sum(line.count(a) for line in decoded) >= 20
            w0, w1 = physical["sizes"]
            assert 8 <= w0 <= 16 and 4 <= w1 <= 12
            result.update(legal_keys=1, second_mover=a, recovered_sizes=[w0, w1],
                          witness_sha256=digest(key))
            if role == "plant":
                result.update(wrong_named_extra_mover=a != case["movers"][1],
                              wrong_space_role=key["sites"][SPACE] != case["key"]["sites"][SPACE],
                              roles_swapped=(physical["sites"] == planted_sites[::-1]))
    if decoded is not None and "plain" in case:
        result.update(compare(case, decoded))
        expected_law = (role == "plant" and result["second_mover"] is not None or
                        role == "separator16" and result["recovered_sizes"] == [16])
        result["exact"] &= expected_law
        result["read"] &= expected_law
    if not result["exact"] and role == "plant":
        if result["legal_keys"]:
            reason = ("one-mover witness" if result["second_mover"] is None else
                      "incorrect role or extra letter" if result["wrong_space_role"] or
                      result["wrong_named_extra_mover"] else "equivalent names or trajectory")
        elif not result.get("true_pair_in_portfolio"):
            reason = "true pair outside portfolio"
        elif result.get("true_pair_coverage") == CELLS:
            reason = "full trajectory rejected at role assignment"
        elif result.get("true_pair_coverage") is not None:
            reason = "budget expired with edges unresolved on the true pair"
        else:
            reason = "budget expired before a full-body trial on the true pair"
        result["miss"] = reason
    return result


def archive_cases(controls=False):
    prior = read(OLD / "STAGE2.json")["rows"]
    cases = {}
    for tag, row in prior.items():
        if tag.startswith("SEP16") != controls:
            continue
        case = read(ROOT / verify(row["answer"])["path"])
        case["key"]["moves"] = {int(a): move for a, move in case["key"]["moves"].items()}
        cases[tag] = case
    return cases


def rebuild():
    check()
    if (OUT / "ARCHIVE_REBUILD.json").is_file():
        return
    if not (OUT / "STAGE0_START.json").is_file():
        checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    old0, old2 = (read(OLD / name) for name in ("STAGE0.json", "STAGE2_BUILD.json"))
    builds = {}
    for name, src, spec in (("co2012-v1", "dr2012_v1.cpp", old0["binary"]),
                            ("tm2073-v1", "tm2073_v1.cpp", old2["program"])):
        free_disk()
        target = BULK / name
        subprocess.run([*FLAGS, str(ROOT / "scripts" / src), "-o", str(target)],
                       check=True, timeout=90)
        builds[name] = verify(spec, target)
    checkpoint("ARCHIVE_REBUILD", status="PASS", binaries=builds,
               models=[verify(item) for item in old0["models"]])


def archive_replay(tag, attempt=1):
    rebuild()
    check()
    program = BULK / "tm2073-v1"
    verify(read(OLD / "STAGE2_BUILD.json")["program"], program)
    row = read(OLD / "STAGE2.json")["rows"][tag]
    folder = row["run"]["output"]["path"].split("/")[-2]
    incoming_spec = read(OLD / (folder + "_INPUTS.json"))["cases"][tag]
    original = ROOT / verify(incoming_spec)["path"]
    lines = original.read_text().splitlines()
    fields = lines[0].split()
    fields[-1] = str(deadline())
    lines[0] = " ".join(fields)
    suffix = "" if attempt == 1 else f"-repeat{attempt}"
    incoming, outgoing = (BULK / f"archive-{tag.lower()}{suffix}.{ext}" for ext in ("in", "out"))
    incoming.write_text("\n".join(lines) + "\n")
    free_disk()
    with incoming.open() as stream, outgoing.open("x") as out:
        subprocess.run([str(program), *map(str, MODELS)], stdin=stream, stdout=out,
                       check=True, timeout=max(1, min(deadline() - awake(), 1200)))
    restored = grade_old(archive_cases()[tag], outgoing)
    checkpoint("ARCHIVE_REPLAY_" + tag + suffix, status="READ" if restored["read"] else "DIFFERENT",
               tag=tag, cpu_s=restored["cpu_s"], exact=restored["exact"], read=restored["read"],
               correct_chars=restored.get("correct_chars"), replayed_bodies=restored.get("replayed_bodies"),
               archived_input=pin(original), replay_input=pin(incoming), output=pin(outgoing))


def intake():
    check()
    duplicate = []
    phrases = ("role-symmetric", "role symmetric", "second mover", "second moving", "two-mover", "tm2073")
    for i, line in enumerate((ROOT / "notes/IDEAS.md").read_text().splitlines(), 1):
        if any(word in line.lower() for word in phrases):
            duplicate.append(i)
    map_rows = [entry["id"] for entry in read(ROOT / "data/research-map.json")["nodes"]
                if any(word in json.dumps(entry).lower() for word in phrases)]
    archives = []
    first = read(OUT / "ARCHIVE_REPLAY_SEAL.json")
    if first:
        archive_output = BULK / "archive-fi2-2.out"
        verify(first["output"], archive_output)
        restored = grade_old(archive_cases()["FI2-2"], archive_output)
        archives.append(dict(tag="FI2-2", exact=restored["exact"], read=restored["read"], cpu_s=restored["cpu_s"],
                             correct_chars=restored.get("correct_chars"),
                             replayed_bodies=restored.get("replayed_bodies"),
                             roles_swapped=restored.get("best_partial", {}).get("pair_roles_swapped")))
    for path in sorted(OUT.glob("ARCHIVE_REPLAY_*.json")):
        if path.name != "ARCHIVE_REPLAY_SEAL.json":
            archives.append(read(path))
    original_row = read(OLD / "STAGE2.json")["rows"]["FI2-2"]
    original_path = BULK / "archive-original-fi2-2.out"
    original_path.write_bytes((ROOT / verify(original_row["run"]["output"])["path"]).read_bytes())
    original_case = archive_cases()["FI2-2"]
    exact = grade_old(original_case, original_path)
    assert exact["exact"] and exact["replayed_bodies"] == 9
    _, witness, _ = old_output(original_path, original_case["key"]["advance"])
    original_wire = wire(original_case, 0, 30, mode=3)
    original_wire += "\n".join(" ".join(map(str, row)) for row in
                               (witness["bank"], [witness["recovered_mover"]], *witness["pulls"])) + "\n"
    verdict, tokens = quick(original_wire, BULK / "tm2073-v1").splitlines()[-2:]
    assert verdict == "audit 1"
    assert split(list(map(int, tokens.split())), original_case["glyphs"]) == original_case["plain"]
    audit = {}
    for label, book in zip(("EN", "FI"), (BOOK_NAMES[0], BOOK_NAMES[2]), strict=True):
        case = draw("step2077/stage0/v1", label, book, check)
        key, a = case["key"], case["movers"][1]
        incoming = wire(case, 0, 30, mode=3)
        incoming += "\n".join(" ".join(map(str, row)) for row in
                               (key["sites"], [a], key["moves"][SPACE], key["moves"][a])) + "\n"
        verdict, tokens = quick(incoming, BULK / "tm2073-v1").splitlines()[-2:]
        assert verdict == "audit 1" and split(list(map(int, tokens.split())), case["glyphs"]) == case["plain"]
        audit[label] = dict(details(case), replay_bodies=len(verify_replay(key, case["plain"], case["glyphs"])))
    checkpoint("STAGE0", status="PASS", duplicate=False, ledger_hit_lines=duplicate,
               map_hits=map_rows, assessment="Step 2073 searched ordered pairs and recommended testing swapped roles. "
               "No earlier completed two-mover role-symmetric portfolio appeared.",
               replays=archives, archived_selected_key_replay=dict(tag="FI2-2", correct_chars=CELLS,
                                                                   replayed_bodies=9, original=original_row["run"]["output"]),
               known_key_checks=audit)


def design():
    begin("DESIGN")
    free_disk()
    subprocess.run([*FLAGS, str(SOURCE), "-o", str(NATIVE)], timeout=90, check=True)
    ranks = {}
    for tag, case in archive_cases().items():
        stats, pairs, *_ = pair_output(quick(wire(case, 0, 30, mode=2)))
        sites = [case["key"]["sites"][a] for a in case["movers"]]
        assert tuple(sorted(sites)) in pairs
        ranks[tag] = stats["ranks"][sites[1]]
    assert sum(rank <= PORTFOLIO for rank in ranks.values()) >= 7

    # Reuse the sealed development-only physical candidate that exposed the role bug.
    # Its output is copied locally since the archived parser writes a companion file.
    tag = "EN1-2"
    case = archive_cases()[tag]
    prior = read(OLD / "STAGE2.json")["rows"][tag]["run"]["output"]
    prior_file = BULK / "archived-role-fixture.out"
    prior_file.write_bytes((ROOT / verify(prior)["path"]).read_bytes())
    _, _, physical = old_output(prior_file, case["key"]["advance"])
    sites = [physical["space"], physical["second"]]
    audit = wire(case, 0, 30, mode=4)
    audit += "\n".join(" ".join(map(str, row)) for row in (sites, *physical["pulls"])) + "\n"
    verdict = next(line for line in quick(audit).splitlines() if line.startswith("completion "))
    assert verdict == f"completion 1 {sites[1]} {sites[0]} 10 6"
    checkpoint("DESIGN", status="PASS", program=pin(NATIVE), source=pin(SOURCE), flags=FLAGS,
               opening_extra_site_ranks=ranks, k=PORTFOLIO,
               archived_role_regression=dict(tag=tag, original_widths=physical["sizes"],
                                             nine_body_replay=True, verdict=verdict))


def evaluate(stage, answers, roles, order, searches, cap, root, pending_archive=None):
    packets = {tag: (answers[tag], searches[tag]) for tag in order}
    checkpoint(stage + "_ANSWERS", status="COMMITTED_IN_MEMORY",
               root_sha256=sha256(root.encode()).hexdigest(),
               commitments={tag: digest((answers[tag], roles[tag])) for tag in order})
    runs = run_batch(stage, packets, cap, pending_archive)
    folder = BULK / "evaluator" / stage
    folder.mkdir(parents=True)
    rows = {}
    for tag in order:
        case, role = answers[tag], roles[tag]
        answer = folder / f"{tag}.json"
        write(answer, dict(answer=case, role=role))
        record = dict(role=role, answer=pin(answer), cpu_s=0, read=False, exact=False, legal_keys=0)
        if tag in runs:
            run = runs[tag]
            record.update(run=run, cpu_s=run["cpu_s"])
            if run["exit"] == 0:
                record.update(grade(case, ROOT / run["output"]["path"], role))
                if run.get("awake_limit_at_reap") and run["cpu_s"] < cap - 18.05 and not record["legal_keys"]:
                    record["miss"] = "awake deadline before the reader exhausted its CPU budget"
                    record["shortened_at_awake_limit"] = True
            else:
                record["miss"] = "awake deadline" if run.get("stopped_at_deadline") else "native process exited"
        else:
            record["miss"] = "awake deadline before launch"
        if "plain" in case:
            record["planted"] = details(case)
        rows[tag] = record
    grouped = {role: [r for r in rows.values() if r["role"] == role] for role in set(roles.values())}
    plants = grouped.get("plant", [])
    sep = grouped.get("separator16", [])
    negative = grouped.get("null", [])
    complete = (len(runs) == len(order) and all(row["exit"] == 0 for row in runs.values()) and
                not any(row.get("shortened_at_awake_limit") for row in rows.values()))
    exact = sum(row["exact"] for row in plants)
    reads = sum(row["read"] for row in plants)
    sep_reads = sum(row["read"] and row["second_mover"] is None for row in sep)
    no_keys = sum("coverage" in row and not row["legal_keys"] for row in negative)
    if stage == GATE:
        passed = reads >= 3 and sep_reads == 2 and no_keys == 3
    elif stage == "STAGE2":
        passed = exact >= 5
    else:
        passed = sep_reads == 2
    status = "INCOMPLETE_AT_AWAKE_LIMIT" if not complete and awake() >= deadline() else (
        "INCOMPLETE_NATIVE_EXIT" if not complete else
        "REPORT_ONLY" if stage == "THIRD_MOVER" else "PASS" if passed else "FAIL")
    return checkpoint(stage, status=status, root=root, rows=rows, cap_cpu_s=cap, k=PORTFOLIO,
                      exact=exact, reads=reads, plants=len(plants),
                      tested_plants=sum("coverage" in row for row in plants),
                      separator_reads=sep_reads, separator_controls=len(sep),
                      nulls_keyless=no_keys, nulls=len(negative),
                      total_cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6))


def development(pending_archive=None):
    begin("STAGE1")
    verify(read(OUT / "DESIGN.json")["program"], NATIVE)
    root = "step2077/development/v1"
    cases = archive_cases()
    roles = dict.fromkeys(cases, "plant")
    for tag, book in (("SEP16-EN", BOOK_NAMES[0]), ("SEP16-FI", BOOK_NAMES[2])):
        cases[tag] = draw(root, tag, book, check, extra=0)
        roles[tag] = "separator16"
    order = sorted(cases, key=lambda name: (roles[name] != "separator16", name))
    searches = {tag: seed("step2073/stage2/v1" if roles[tag] == "plant" else root, tag, "search")
                for tag in cases}
    return evaluate("STAGE1", cases, roles, order, searches, DEVELOPMENT_CPU, root, pending_archive)


def compatibility():
    begin("STAGE1_COMPAT")
    assert read(OUT / "STAGE1.json")["status"] == "FAIL"
    verify(read(OUT / "DESIGN.json")["program"], NATIVE)
    root = "step2073/stage2/v1"
    cases = archive_cases(controls=True)
    searches = {tag: seed(root, tag, "search") for tag in cases}
    return evaluate("STAGE1_COMPAT", cases, dict.fromkeys(cases, "separator16"),
                    sorted(cases), searches, DEVELOPMENT_CPU, root)


def pilot():
    begin("STAGE2")
    development = read(OUT / "STAGE1.json")
    regression = read(OUT / "STAGE1_COMPAT.json")
    assert development["status"] == "PASS" or (
        development["status"] == "FAIL" and regression and regression["status"] == "PASS")
    verify(read(OUT / "DESIGN.json")["program"], NATIVE)
    root = "step2077/pilot/v1"
    cases = {}
    for repeat in (1, 2):
        for name in BOOK_NAMES:
            tag = f"{name[2:]}-{repeat}"
            cases[tag] = draw(root, tag, name, check)
    assert len({digest(case["plain"]) for case in cases.values()} |
               {digest(case["plain"]) for case in archive_cases().values()}) == 16
    searches = {tag: seed(root, tag, "search") for tag in cases}
    return evaluate("STAGE2", cases, dict.fromkeys(cases, "plant"), list(cases),
                    searches, PILOT_CPU, root)


def freeze():
    begin("STAGE3")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    verify(read(OUT / "DESIGN.json")["program"], NATIVE)
    _, _, books = source_assets()
    artifacts = {SOURCE, ROOT / "scripts/tm2077_run.py", *source_for_build()}
    protocol = dict(solver="tm2077-v1", gate=GATE, step=2077, k=PORTFOLIO, program=pin(NATIVE),
                    sources=[pin(path) for path in sorted(artifacts)], build=FLAGS,
                    models=[pin(path) for path in MODELS], books=books,
                    geometry=pin(ROOT / "results/windowmove_2068_20261129/GEOMETRY.json"),
                    framing=dict(lengths=LENGTHS, advance=1, space_width=[8, 16], extra_width=[4, 12],
                                 minimum_extra_occurrences=20, source="Unchanged step 2073 generator"),
                    supplied=["nine glyph bodies", "exact deck", "advance", "two public language tables"],
                    withheld=["reader sites", "mover identities", "rows", "widths", "all named letters",
                              "source windows", "copy ties", "book", "language", "case type"],
                    draw="Use a fresh 128-bit random root after verification of the pushed freeze. "
                         "Derive source, shuffled case IDs and search seeds from the root. "
                         "Keep root and answers in evaluator memory and publish commitments before search.",
                    selection="First full physical pair with a legal orientation and exact nine-body "
                              "forward replay, followed by language selection across legal orientations.",
                    budget=dict(cpu_seconds_per_case=GATE_CPU, workers=2, hard_awake_seconds=12600),
                    success=dict(plants=4, minimum_reads=3, minimum_matching_chars=1007,
                                 residual="Each difference belongs to a legal exact nine-body replay",
                                 separator16_reads_without_extra=2, nulls_without_legal_key=3),
                    controls=["Two fresh Separator16 sheets", "W4 with first plant's supplied deck",
                              "histogram-preserving glyph shuffle", "first plant with independent random deck"],
                    stop="No tuned rerun. Report pending cases if the hard awake deadline is reached.")
    write(OUT / "FREEZE.json", protocol)
    checkpoint("STAGE3", status="READY_TO_PUSH", protocol=pin(OUT / "FREEZE.json"))


def pushed_freeze():
    path = OUT / "FREEZE.json"
    free_disk()
    actual = subprocess.check_output(["git", "show", f"origin/main:{path.relative_to(ROOT)}"], timeout=30)
    assert actual == path.read_bytes(), "Push the frozen protocol before drawing fresh sheets."
    protocol = read(path)
    for item in [protocol["program"], protocol["geometry"], *protocol["sources"], *protocol["models"],
                 *(book["file"] for book in protocol["books"].values())]:
        verify(item)
    return protocol


def gate():
    begin(GATE)
    pushed_freeze()
    root = "step2077/P21/" + secrets.token_hex(16)
    cases = {name: draw(root, name, name, check) for name in BOOK_NAMES}
    roles = dict.fromkeys(cases, "plant")
    for tag, book in (("SEP16-EN", BOOK_NAMES[0]), ("SEP16-FI", BOOK_NAMES[2])):
        cases[tag] = draw(root, tag, book, check, extra=0)
        roles[tag] = "separator16"
    parent = cases[BOOK_NAMES[0]]
    public_key = {name: parent["key"][name] for name in ("physical", "advance")}
    geometry, _, _ = source_assets()
    glyphs, matching = wide4(geometry, dict(sites=parent["key"]["sites"], q=public_key["physical"],
                                           plaintext=parent["plain"]), root, "W4", check)
    cases["W4"] = dict(glyphs=glyphs, key=public_key, matching=matching)
    cases["shuffle"] = shuffle_control(parent, seed(root, "shuffle"))
    cases["random-deck"] = dict(glyphs=parent["glyphs"], key=public_key | {
        "physical": Random(seed(root, "random-deck")).sample(range(N), N)})
    roles.update(dict.fromkeys(("W4", "shuffle", "random-deck"), "null"))
    names = list(cases)
    Random(seed(root, "packet-order")).shuffle(names)
    ids = {name: f"case-{i:02}" for i, name in enumerate(names)}
    report = evaluate(GATE, {ids[name]: cases[name] for name in names},
                      {ids[name]: roles[name] for name in names}, list(ids.values()),
                      {ids[name]: seed(root, name, "search") for name in names}, GATE_CPU, root)
    checkpoint("P21_CASE_TYPES", status="REVEALED", ids=ids)
    return report


def third_mover():
    begin("THIRD_MOVER")
    pushed_freeze()
    assert (OUT / "P21.json").is_file()
    if deadline() - awake() < GATE_CPU + 180:
        checkpoint("THIRD_MOVER", status="SKIPPED", reason="Insufficient remaining awake time")
        return
    root = "step2077/third-mover/" + secrets.token_hex(16)
    case = draw(root, "third", BOOK_NAMES[1], check, extra=2)
    evaluate("THIRD_MOVER", {"third": case}, {"third": "report-only"}, ["third"],
             {"third": seed(root, "third", "search")}, GATE_CPU, root)


def main():
    signal.signal(signal.SIGTERM, throw_interrupt)
    stages = dict(intake=intake, design=design, development=development, compatibility=compatibility,
                  pilot=pilot, freeze=freeze, gate=gate, third_mover=third_mover)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*stages, "archive"))
    parser.add_argument("--case", choices=("EN2-1", "FI2-2"), default="FI2-2")
    parser.add_argument("--attempt", type=int, choices=(1, 2), default=1)
    parser.add_argument("--pending-archive", choices=("EN2-1",), help="Reserve one worker for the named replay.")
    args = parser.parse_args()
    if args.stage == "archive":
        archive_replay(args.case, args.attempt)
    elif args.stage == "development":
        pending = OUT / f"ARCHIVE_REPLAY_{args.pending_archive}.json" if args.pending_archive else None
        development(pending)
    else:
        stages[args.stage]()


if __name__ == "__main__":
    main()
