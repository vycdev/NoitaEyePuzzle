"""Run the second-mover puzzle-reader stages within the step clock."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import signal
from itertools import combinations
from random import Random
import subprocess
import time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write

OUT = ROOT / "results/twomover_2073_20261129"
WORK = OUT / "generated"
READER = ROOT / "results/deckready_2012_20261128"
REACH = ROOT / "results/readerreach_2056_20261129"
AUDIT = ROOT / "results/sitescreen_2066_20261129"
BASELINE = WORK / "co2012-v1"
NATIVE = WORK / "tm2073-v1"
LETTERS = "abcdefghijklmnopqrstuvwxyz "
SOURCE = ROOT / "scripts/tm2073_v1.cpp"
START = read(OUT / "START.json")
START_AWAKE = START["clock_anchor_awake_s"] - (
    datetime.fromisoformat(START["clock_anchor_utc"]) - datetime.fromisoformat(START["utc"])
).total_seconds()
DEADLINE = START_AWAKE + START["hard_awake_s"] - 180
MODELS = [AUDIT / "generated" / f"{name}.lm" for name in ("en", "fi")]

environment(WORK / "tmp")
with patch("ft1578_runtime.environment", lambda _: None):
    from dr2012_run import unpack as unpack_archived
from dr2012_model import CELLS, IDENTITY, LENGTHS, MIN_CORRECT, N, SPACE, shuffle_control, split
from el1774_model import universal_no_double
from rr2056_sheets import Practice, seed as reach_seed
from sz1996_practice import digest
from tm2073_sheets import BOOK_NAMES, draw, physical_replay, seed, source_assets, verify_replay
from wc2048_sheets import wide4


def check():
    if awake() >= DEADLINE:
        raise TimeoutError("Reached the measured awake deadline with three minutes reserved for closeout")


def checkpoint(name, **details):
    row = dict(utc=utc(), awake_s=round(awake() - START_AWAKE, 3), **details)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_s"], details.get("status", ""), flush=True)
    return row


def begin(name):
    check()
    checkpoint(f"{name}_START", free_disk_bytes=free_disk(), deadline_awake_s=DEADLINE,
               status="RUNNING")


def wire(case, search_seed, budget, deadline=DEADLINE, mode=0):
    key = case["key"]
    rows = [[mode, key["advance"], search_seed, budget, deadline], key["physical"]]
    rows.extend([len(body), *body] for body in case["glyphs"])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def run_batch(stage, program, packets, budget, mode=0, allow_partial=False):
    section = WORK / stage
    section.mkdir(exist_ok=True)
    if any((section / f"{tag}.in").exists() for tag in packets):
        raise FileExistsError(f"Existing {stage} packet. Preserve the old trial.")
    pending = []
    for tag, (case, search_seed) in packets.items():
        incoming = section / f"{tag}.in"
        incoming.write_text(wire(case, search_seed, budget, mode=mode))
        pending.append((tag, incoming))
    checkpoint(f"{stage}_INPUTS", cases={tag: pin(path) for tag, path in pending})
    active, receipts = {}, {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < DEADLINE:
                check()
                free = free_disk()
                tag, incoming = pending.pop(0)
                output, log = (section / f"{tag}.{suffix}" for suffix in ("out", "log"))
                with incoming.open() as stream, output.open("x") as out, log.open("x") as err:
                    proc = subprocess.Popen([str(program), *map(str, MODELS)], stdin=stream, stdout=out,
                                            stderr=err, cwd=section)
                active[tag] = (proc, output, log, free, awake())
            for tag, (proc, output, log, free, started) in list(active.items()):
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if not pid:
                    continue
                proc.returncode = os.waitstatus_to_exitcode(status)
                del active[tag]
                receipt = dict(output=pin(output), log=pin(log), exit=proc.returncode, free_before=free,
                               cpu_s=round(usage.ru_utime + usage.ru_stime, 6),
                               worker_awake_s=round(awake() - started, 3))
                receipts[tag] = receipt
                checkpoint(f"{stage}_{tag}", status="FINISHED", **receipt)
                if proc.returncode:
                    raise RuntimeError(f"{tag} exited {proc.returncode}. See {log}.")
            if active and awake() >= DEADLINE + 2:
                if not allow_partial:
                    raise TimeoutError("Child exceeded the measured awake allowance")
                break
            if not active and awake() >= DEADLINE:
                break
            if active:
                time.sleep(.5)
    finally:
        for proc, *_ in active.values():
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    completed = len(receipts) == len(packets)
    checkpoint(f"{stage}_SEAL", status="SEALED" if completed else "PARTIAL",
               omitted=[tag for tag in packets if tag not in receipts], cases=receipts)
    if not completed and not allow_partial:
        raise TimeoutError(f"{stage} exceeded the measured awake allowance")
    return receipts


def saved_candidate(case, candidate):
    key = candidate["key"]
    if "moves" not in key:
        key = {name: key[name] for name in ("physical", "sites", "advance")} | {
            "moves": {SPACE: key["row"]}}
    assert all(key[a] == case["key"][a] for a in ("physical", "advance"))
    result, miss = physical_replay(key, glyphs=case["glyphs"])
    if miss is None:
        verify_replay(key, result, case["glyphs"])
    return key, result, miss


def grade_archived(case, output, archived=False):
    stats, exact, best = unpack_archived(output, case["key"]["advance"])
    selected = exact[-1] if exact else best
    stats.update(read=False, exact=False, legal_keys=len(exact), coverage=best["coverage"] if best else 0)
    if selected:
        key, decoded, miss = saved_candidate(case, selected)
        stats["candidate_space_size"] = move_size(key["moves"][SPACE])
        stats["candidate_space_site"] = key["sites"][SPACE]
        stats["first_bank_miss"] = miss
        if miss and "plain" in case:
            i, j = miss["body"] - 1, miss["clock"] - 1
            miss["planted_letter"] = LETTERS[case["plain"][i][j]]
        if decoded is not None and "plain" in case:
            stats.update(compare(case, decoded))
            if not archived:
                stats["law_space_size_ok"] = 8 <= stats["candidate_space_size"] <= 16
                stats["read"] &= stats["law_space_size_ok"]
    if "plain" in case and len(case["key"]["moves"]) > 1:
        key = case["key"] | {"moves": {SPACE: case["key"]["moves"][SPACE]}}
        ablation, _ = physical_replay(key, plain=case["plain"])
        stats["planted_key_without_second_move_first_changed_glyph"] = next(
            (dict(body=i + 1, clock=j + 1, letter=LETTERS[case["plain"][i][j]],
                  wanted=expected, observed=actual)
             for i, (truth, trial) in enumerate(zip(case["glyphs"], ablation, strict=True))
             for j, (expected, actual) in enumerate(zip(truth, trial, strict=True))
             if expected != actual), None)
    return stats


def move_size(row):
    return sum(i != p for i, p in enumerate(row))


def first_changed_prefix_rows(case, horizon=20):
    """Count active pull edges traversed by observed cards under the planted key."""
    key = case["key"]
    sites, rows = key["sites"], key["moves"]
    used = {a: set() for a in rows}
    for body in case["plain"]:
        for t, read in enumerate(body[:horizon]):
            p = sites[read]
            for a in reversed(body[:t]):
                if a in rows:
                    used[a].add(p)
                    p = rows[a][p]
                p = (p + 1) % N
    active = {a: {p for p, v in enumerate(row) if p != v} for a, row in rows.items()}
    alternatives = {}
    for a, row in rows.items():
        for x, y in combinations(sorted(active[a] - used[a]), 2):
            changed = row[:]
            changed[x], changed[y] = changed[y], changed[x]
            if move_size(changed) != move_size(row) or not universal_no_double(changed, a, sites):
                continue
            alt = key | {"moves": rows | {a: changed}}
            cipher, _ = physical_replay(alt, plain=case["plain"])
            if all(a[:horizon] == b[:horizon] for a, b in zip(cipher, case["glyphs"], strict=True)):
                alternatives[a] = [x, y]
                break
    return dict(horizon=horizon, exposed=[len(used[a] & active[a]) for a in case["movers"]],
                equal_prefix_edge_swap=[alternatives.get(a) for a in case["movers"]])


def native_output(output, advance):
    old_text, marker, text = output.read_text().partition("two-mover\n")
    old_path = output.with_suffix(".single.out")
    old_path.write_text(old_text)
    stat, single, coverage = unpack_archived(old_path, advance)
    if not marker:
        return dict(cpu_s=stat["cpu_s"], single_cpu_s=stat["cpu_s"],
                    single_keys=len(single), legal_keys=len(single), pairs=[]), (
                        single[-1] if single else None), None
    assert not single
    pairs, pair_results, best, witness = [], {}, None, None
    rows = iter(text.splitlines())
    assert next(rows).startswith("pairs ")
    for line in rows:
        label, *fields = line.split()
        if label == "pair":
            pairs.append(list(map(int, fields)))
        elif label == "pairresult":
            space, second, coverage, weighted = map(int, fields)
            pair_results[space, second] = [coverage, weighted]
        elif label in ("witness", "best"):
            covered, space, second, m1, m2 = map(int, fields)
            pulls = [list(map(int, next(rows).split())) for _ in range(2)]
            assert [move_size(row) for row in pulls] == [m1, m2]
            assert all(sorted(row) == IDENTITY for row in pulls)
            entry = dict(coverage=covered, space=space, second=second, sizes=[m1, m2], pulls=pulls)
            if label == "best":
                best = entry
            else:
                _, lang, score, *bank = next(rows).split()
                bank = list(map(int, bank))
                assert bank[SPACE] == space and bank.index(second) != SPACE
                witness = entry | dict(bank=bank, recovered_mover=bank.index(second),
                                       model=int(lang), score=float(score))
        elif label == "tmstats":
            cpu, proposals, evaluated, tried, accepted, epochs, maximum, full, physical = fields
            return dict(cpu_s=float(cpu), single_cpu_s=stat["cpu_s"], single_keys=0,
                        legal_keys=int(witness is not None), pairs=pairs, pair_results=pair_results,
                        proposals=int(proposals), evaluations=int(evaluated),
                        edge_repairs=int(tried), accepted_edge_repairs=int(accepted),
                        epochs=int(epochs), max_prefix_coverage=int(maximum), pairs_with_full_evaluation=int(full),
                        physical_witness=physical == "1"), witness, best
        else:
            raise ValueError(f"Unexpected native output: {label}")
    raise ValueError("Missing final two-mover receipt")


def grade_native(case, output):
    stat, witness, best = native_output(output, case["key"]["advance"])
    pairs = stat.pop("pairs")
    pair_results = stat.pop("pair_results", {})
    stat.update(read=False, exact=False, pair_count=len(pairs),
                coverage=(best["coverage"] if best else 0), second_mover=None)
    is_plant = "plain" in case
    if is_plant and len(case["movers"]) > 1:
        key = case["key"]
        truth = [key["sites"][a] for a in case["movers"][:2]]
        stat["true_pair_rank"] = next((i for i, row in enumerate(pairs, 1) if row[:2] == truth), None)
        stat["true_pair_survives_screen"] = stat["true_pair_rank"] is not None
        ranked = sorted(pair_results, key=lambda pair: pair_results[pair][1], reverse=True)
        if tuple(truth) in pair_results:
            stat["true_pair_score_rank"] = ranked.index(tuple(truth)) + 1
            stat["true_pair_coverage"] = pair_results[tuple(truth)][0]
        if best:
            proposed = [best["space"], best["second"]]
            stat["best_partial"] = dict(sites=proposed, sizes=best["sizes"],
                                        correct_space_site=proposed[0] == truth[0],
                                        correct_second_site=proposed[1] == truth[1],
                                        pair_roles_swapped=proposed == truth[::-1],
                                        correct_active_edges=[
                                            sum(p != target and target == pred[p]
                                                for p, target in enumerate(key["moves"][a]))
                                            for a, pred in zip(case["movers"], best["pulls"])])
        stat["oracle_prefix"] = first_changed_prefix_rows(case)
    if witness:
        if "key" in witness:
            key, decoded, miss = saved_candidate(case, witness)
            assert miss is None
            stat["recovered_sizes"] = [move_size(key["moves"][SPACE])]
            same_law = is_plant and len(case["movers"]) == 1 and stat["recovered_sizes"] == [16]
        else:
            a = witness["recovered_mover"]
            extra, space = witness["pulls"][1], witness["pulls"][0]
            key = {k: case["key"][k] for k in ("physical", "advance")} | {
                "sites": witness["bank"], "moves": {SPACE: space, a: extra}}
            key, decoded, miss = saved_candidate(case, {"key": key})
            assert miss is None and sum(line.count(a) for line in decoded) >= 20
            sizes = witness["sizes"]
            assert 8 <= sizes[0] <= 16 and 4 <= sizes[1] <= 12
            stat.update(second_mover=LETTERS[a], recovered_sizes=sizes,
                        correct_mover_letter=(a == case["movers"][1] if is_plant and
                                              len(case["movers"]) >= 2 else None),
                        witness_key_sha256=digest(key))
            same_law = is_plant and len(case["movers"]) == 2
        stat["coverage"] = CELLS
        if is_plant:
            stat.update(compare(case, decoded))
            stat["exact"] &= same_law
            stat["read"] &= same_law
    return stat


def compare(case, decoded):
    changes = [[i + 1, j + 1, a, b] for i, (given, found) in
               enumerate(zip(case["plain"], decoded, strict=True)) for j, (a, b) in
               enumerate(zip(given, found, strict=True)) if a != b]
    return dict(correct_chars=CELLS - len(changes), exact=not changes,
                read=CELLS - len(changes) >= MIN_CORRECT, equivalent_differences=changes,
                replayed_bodies=9)


def details(case):
    return {field: case[field] for field in ("book", "sizes", "movers", "fires", "move_draws")} | {
        "answer_sha256": digest(case), "glyph_sha256": digest(case["glyphs"]),
        "eligible_count": len(case["eligible"]),
        "outer_source_retries": case["source"]["outer_source_retries"]}


def stage0():
    begin("STAGE0")
    freeze = read(READER / "FREEZE.json")
    ledger = (ROOT / "notes/IDEAS.md").read_text().splitlines()
    research_map = read(ROOT / "data/research-map.json")
    terms = ("second mover", "two-mover", "multi-mover", "multiple movers", "1897-rows", "1899-rows",
             "deck-supplied reader", "reader reach", "space-site screen")
    ledger_matches = [n for n, line in enumerate(ledger, 1) if any(t in line.lower() for t in terms)]
    map_matches = [node["id"] for node in research_map["nodes"]
                   if any(t in json.dumps(node).lower() for t in terms)]
    print("Prior-work check", ledger_matches, map_matches, flush=True)
    free_disk()
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    free_disk()
    subprocess.run([*freeze["build"], str(ROOT / "scripts/dr2012_v1.cpp"), "-o", str(BASELINE)],
                   check=True, timeout=60)
    program = verify(freeze["executable"], BASELINE)
    models = [verify(freeze["models"][lang], path)
              for lang, path in zip(("en", "fi"), MODELS, strict=True)]
    archived = read(REACH / "FREEZE.json")
    practice = Practice("fresh", check, archived["books"])
    practice.source.known_fragments.update(archived["prior_source_fragments"])
    case = None
    for tag, language, size in archived["plant_cases"]:
        case = practice.separator(language, size, tag)
        if tag == "16-en-1":
            break
    assert tag == "16-en-1" and case is not None
    old = read(REACH / "STAGE2_SEAL.json")["cases"][tag]
    old_deadline = read(REACH / "START.json")["start_awake"] + 12600 - 180
    search_seed = reach_seed(f"fresh/search/{tag}")
    old_wire = wire(case, search_seed, 1200, old_deadline)
    assert sha256(old_wire.encode()).hexdigest() == old["input"]["sha256"]
    assert digest(case) == old["answer_sha256"]
    section = WORK / "ARCHIVED"
    output = section / f"{tag}.out"
    if output.exists():
        input_lines = (section / f"{tag}.in").read_text().splitlines()
        assert input_lines == wire(case, search_seed, 1200).splitlines()
        result = grade_archived(case, output, archived=True)
        run = dict(output=pin(output), log=pin(section / f"{tag}.log"),
                   cpu_s=result["cpu_s"], recovered_after="Completed native run. Receipt field collision fixed.")
        checkpoint("ARCHIVED_SEAL", status="SEALED", cases={tag: run})
    else:
        run = run_batch("ARCHIVED", BASELINE, {tag: (case, search_seed)}, 1200)[tag]
        result = grade_archived(case, output, archived=True)
    assert result["read"]
    audit = {name: details(draw("step2073/intake", name, name, check))
             for name in (BOOK_NAMES[0], BOOK_NAMES[2])}
    _, _, books = source_assets()
    checkpoint("STAGE0", status="PASS", duplicate=False, ledger_hit_lines=ledger_matches,
               map_hits=map_matches, prior_assessment="1897 and 1899 are shared-row counts and diagnostics. "
               "2012, 2056 and 2066 are one-mover readers or audits.",
               compiler=compiler, binary=program, models=models, books=books,
               archive=dict(tag=tag, result=result, run=run, original_seal=old["input"]),
               new_known_key_audits=audit, audited_bodies=18)


def plant_batch(stage, program, count, budget, native=False):
    begin(stage)
    root = f"step2073/{stage.lower()}/v1"
    answers = {}
    for i in range(count):
        j = i % 4
        tag = f"{BOOK_NAMES[j][2:]}-{i // 4 + 1}"
        answers[tag] = draw(root, tag, BOOK_NAMES[j], check)
    assert len({digest(case["plain"]) for case in answers.values()}) == count
    plant_tags = tuple(answers)
    if native:
        for j in (0, 2):
            tag = f"SEP16-{BOOK_NAMES[j][2:]}"
            answers[tag] = draw(root, tag, BOOK_NAMES[j], check, extra=0)
    order = sorted(answers, key=lambda tag: (not tag.startswith("SEP16-"), tag))
    packets = {tag: (answers[tag], seed(root, tag, "search")) for tag in order}
    checkpoint(f"{stage}_ANSWERS", commitments={tag: digest(case) for tag, case in answers.items()})
    runs = run_batch(stage, program, packets, budget, mode=1 if native else 0, allow_partial=True)
    directory = WORK / "evaluator" / stage
    directory.mkdir(parents=True, exist_ok=True)
    for tag, case in answers.items():
        write(directory / f"{tag}.answer.json", case)
    grade = grade_native if native else grade_archived
    rows = {tag: details(case) | grade(case, ROOT / runs[tag]["output"]["path"]) |
            {"run": runs[tag], "answer": pin(directory / f"{tag}.answer.json")}
            for tag, case in answers.items() if tag in runs}
    scored_plants = [rows[tag] for tag in plant_tags if tag in rows]
    reads, exact = (sum(row[field] for row in scored_plants) for field in ("read", "exact"))
    controls = [r for tag, r in rows.items() if tag not in plant_tags]
    control_reads = sum(r["read"] and r["second_mover"] is None for r in controls)
    passed = exact >= 5 and control_reads == 2 if native else reads >= 3
    status = "INCOMPLETE_AT_AWAKE_LIMIT" if len(rows) < len(answers) else "PASS" if passed else "FAIL"
    checkpoint(stage, status=status, rows=rows, exact=exact, reads=reads,
               tested=len(scored_plants), planned=count, budget_cpu_s=budget, separator_controls=len(controls),
               separator_control_reads=control_reads,
               plant_cpu_s=round(sum(row["cpu_s"] for row in scored_plants), 6),
               total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))
    return passed



def diagnose_baseline():
    begin("BASELINE_DIAGNOSIS")
    stage = read(OUT / "STAGE1.json")
    rows = {}
    for tag, row in stage["rows"].items():
        answer = read(ROOT / row["answer"]["path"])
        answer["key"]["moves"] = {int(a): p for a, p in answer["key"]["moves"].items()}
        stats = grade_archived(answer, ROOT / row["run"]["output"]["path"])
        fields = ("candidate_space_site", "first_bank_miss",
                  "planted_key_without_second_move_first_changed_glyph")
        rows[tag] = {k: stats.get(k) for k in fields} | {
            "true_space_site": answer["key"]["sites"][SPACE],
            "outer_source_retries": answer["source"]["outer_source_retries"]}
    checkpoint("BASELINE_DIAGNOSIS", status="FINISHED", cases=rows)

def source_for_build():
    return [ROOT / "scripts" / name for name in (
        "tm2073_run.py", "tm2073_sheets.py", "tm2073_v1.cpp", "dr2012_v1.cpp",
        "dr2012_model.py", "dr2012_run.py", "rr2056_sheets.py", "wm2068_sheets.py",
        "wm2068_build.py", "wc2048_sheets.py", "wl2011_cases.py", "el1774_model.py",
        "ra1941_model.py", "nj1775_model.py", "cd1917_intake.py", "ft1578_runtime.py")]


def build():
    begin("STAGE2_BUILD")
    flags = read(READER / "FREEZE.json")["build"]
    subprocess.run([*flags, str(SOURCE), "-o", str(NATIVE)], check=True, timeout=60)
    audits = {}
    for i, name in enumerate(BOOK_NAMES):
        check()
        case = draw("step2073/native-audit/v1", name, name, check)
        key = case["key"]
        q = key["physical"]
        # Exercise non-unit coordinate conversion without changing any glyphs.
        advance = (1, 7, 32, 61)[i]
        key["advance"] = advance
        key["physical"] = [q[p * pow(advance, -1, N) % N] for p in IDENTITY]
        verify_replay(key, case["plain"], case["glyphs"])
        second = case["movers"][1]
        incoming = wire(case, 0, 30, mode=3)
        incoming += "\n".join(" ".join(map(str, row)) for row in
                              (key["sites"], [second], key["moves"][SPACE], key["moves"][second])) + "\n"
        free_disk()
        result = subprocess.run([str(NATIVE), *map(str, MODELS)], input=incoming, text=True,
                                capture_output=True, check=True, timeout=30)
        verdict, tokens = result.stdout.splitlines()[-2:]
        assert verdict == "audit 1" and split(list(map(int, tokens.split())), case["glyphs"]) == case["plain"]
        audits[name] = dict(advance=advance, bodies=LENGTHS, glyph_sha256=digest(case["glyphs"]),
                            answer_sha256=digest(case), pipe_sha256=sha256(incoming.encode()).hexdigest())
    checkpoint("STAGE2_BUILD", status="PASS", program=pin(NATIVE), build=flags,
               sources=[pin(path) for path in source_for_build()], supplied_key_audits=audits)


def freeze():
    begin("STAGE3")
    baseline = read(OUT / "STAGE1.json")["reads"] >= 3
    assert baseline or read(OUT / "STAGE2.json")["status"] == "PASS"
    _, _, books = source_assets()
    program = BASELINE if baseline else NATIVE
    verify(read(OUT / ("STAGE0.json" if baseline else "STAGE2_BUILD.json"))[
        "binary" if baseline else "program"], program)
    write(OUT / "FREEZE.json", dict(step=2073, solver="co2012-v1" if baseline else "tm2073-v1",
          program=pin(program), sources=[pin(path) for path in source_for_build() if path.is_file()],
          models=[pin(path) for path in MODELS], geometry=pin(ROOT / "results/windowmove_2068_20261129/GEOMETRY.json"),
          books=books, labels=list(BOOK_NAMES), root="step2073/P17/fresh/v1",
          framing=dict(lengths=LENGTHS, advance=1, space_size=[8, 16], secondary_size=[4, 12],
                       minimum_second_occurrences=20, no_adjacent_doubles=True, shared_opening_tree=True),
          supplied=["nine glyph bodies", "exact reset deck", "unit advance", "both n-gram tables"],
          withheld=["space site", "both move rows and sizes", "second mover", "all named letters",
                    "reader bank", "book and language", "source windows and ties"],
          budget=dict(cpu_s_per_case=1800, workers=2, awake_deadline_s=12600, closeout_reserve_s=180,
                      native_compatibility_cpu_s=125, native_naming_reserve_cpu_s=18),
          selection="Native single-mover witness or highest language score of the first full physical "
                    "two-mover trajectory. For the baseline fallback, independently certify a hidden "
                    "lawful second row on at least four untouched slots before answer reveal.",
          threshold=dict(minimum_matching=MIN_CORRECT, required_reads=3, plants=4,
                         required_replay_bodies=9, all_differences_exact_replay_certified=True,
                         separator16_without_extra=2, keyless_nulls=3),
          nulls=["W4 under first plant's deck and bank", "histogram-preserving glyph shuffle",
                 "independent uniform random starting deck"],
          evaluator="Hold answers in controller memory, commit hashes before search, and seal solver "
                    "outputs and baseline certificates before writing out the answer files."))
    checkpoint("STAGE3", status="READY_FOR_COMMIT_AND_PUSH", protocol=pin(OUT / "FREEZE.json"))


def verify_pushed_freeze():
    spec = OUT / "FREEZE.json"
    free_disk()
    ref = subprocess.check_output(["git", "show", f"origin/main:{spec.relative_to(ROOT)}"], cwd=ROOT)
    assert ref == spec.read_bytes(), "Commit and push the frozen P17 protocol before drawing packets"
    frozen = read(spec)
    for asset in [frozen["program"], frozen["geometry"], *frozen["sources"], *frozen["models"],
                  *(row["file"] for row in frozen["books"].values())]:
        verify(asset)
    return frozen


def certify_baseline(case, output):
    """Find a legal hidden row whose moved slots never touch a required glyph path."""
    _, witnesses, _ = unpack_archived(output, case["key"]["advance"])
    if not witnesses:
        return None
    key, text, miss = saved_candidate(case, witnesses[-1])
    if miss or not 8 <= move_size(key["moves"][SPACE]) <= 16:
        return None
    used = {a: set() for a in range(SPACE)}
    counts = [sum(line.count(a) for line in text) for a in range(SPACE)]
    for line in text:
        for t, read in enumerate(line):
            p = key["sites"][read]
            for a in reversed(line[:t]):
                if a == SPACE:
                    p = key["moves"][SPACE][p]
                else:
                    used[a].add(p)
                p = (p + 1) % N
    for a in range(SPACE):
        available = sorted(set(IDENTITY) - used[a] - {(key["sites"][a] - 1) % N})
        if counts[a] < 20 or len(available) < 4:
            continue
        chosen = available[:4]
        row = IDENTITY[:]
        for to, src in zip(chosen, chosen[1:] + chosen[:1], strict=True):
            row[to] = src
        key["moves"][a] = row
        verify_replay(key, text, case["glyphs"])
        return dict(key=key, plaintext=text, second_mover=a)
    return None


def gate():
    if (WORK / "P17").exists():
        raise FileExistsError("P17 has an existing packet directory")
    begin("P17")
    spec = verify_pushed_freeze()
    baseline = spec["solver"] == "co2012-v1"
    program = BASELINE if baseline else NATIVE
    root = spec["root"]
    answers = {name: draw(root, name, name, check) for name in spec["labels"]}
    roles = {name: "plant" for name in answers}
    for suffix, book in (("EN", BOOK_NAMES[0]), ("FI", BOOK_NAMES[2])):
        tag = f"SEP16-{suffix}"
        answers[tag] = draw(root, tag, book, check, extra=0)
        roles[tag] = "separator16"
    parent = answers[BOOK_NAMES[0]]
    key = {name: parent["key"][name] for name in ("physical", "advance")}
    geometry, _, _ = source_assets()
    glyphs, matching = wide4(geometry, dict(sites=parent["key"]["sites"], q=key["physical"],
                                           plaintext=parent["plain"]), root, "W4", check)
    answers["W4"] = dict(glyphs=glyphs, key=key, matching=matching)
    answers["shuffle"] = shuffle_control(parent, seed(root, "shuffle"))
    answers["random-deck"] = dict(glyphs=parent["glyphs"], key=key | {
        "physical": Random(seed(root, "random-deck")).sample(range(N), N)})
    roles.update({role: role for role in ("W4", "shuffle", "random-deck")})
    names = list(answers)
    Random(seed(root, "packet-order")).shuffle(names)
    packets, sealed_truth = {}, {}
    for i, name in enumerate(names):
        tag = f"case-{i:02}"
        answer = answers[name]
        packet = {k: answer[k] for k in ("glyphs", "key")}
        packet["key"] = {k: packet["key"][k] for k in ("advance", "physical")}
        packets[tag] = packet, seed(root, name, "search")
        sealed_truth[tag] = answer, roles[name]
    assert len({digest(case["plain"]) for case, _ in sealed_truth.values() if "plain" in case}) == 6
    checkpoint("P17_ANSWERS", status="COMMITTED_IN_MEMORY",
               commitments={tag: digest(value) for tag, value in sealed_truth.items()})
    runs = run_batch("P17", program, packets, spec["budget"]["cpu_s_per_case"],
                     mode=0 if baseline else 1, allow_partial=True)
    certs = {}
    if baseline:
        for tag, run in runs.items():
            packet, _ = packets[tag]
            cert = certify_baseline(packet, ROOT / run["output"]["path"])
            if cert:
                certs[tag] = cert
    checkpoint("P17_CERTIFICATES", status="SEALED", certificates={tag: digest(cert) for tag, cert in certs.items()})
    out = WORK / "evaluator/P17"
    out.mkdir(parents=True, exist_ok=True)
    rows = {}
    for tag, (answer, role) in sealed_truth.items():
        truth_path = out / f"{tag}.answer.json"
        write(truth_path, {"answer": answer, "role": role})
        if tag not in runs:
            continue
        run = runs[tag]
        native_output_path = ROOT / run["output"]["path"]
        row = (grade_archived if baseline else grade_native)(answer, native_output_path)
        if baseline and role == "separator16":
            row["read"] &= row.get("candidate_space_size") == 16
        if baseline and role == "plant":
            row["read"] = row["exact"] = False
            if tag in certs:
                certificate = certs[tag]
                write(out / f"{tag}.certificate.json", certificate)
                row.update(compare(answer, certificate["plaintext"]))
                row["baseline_certificate"] = pin(out / f"{tag}.certificate.json")
        rows[tag] = row | dict(role=role, answer=pin(truth_path), run=run)
        if "plain" in answer:
            rows[tag].update(details(answer))
    plants = [r for r in rows.values() if r["role"] == "plant"]
    positives = [r for r in rows.values() if r["role"] == "separator16"]
    negatives = [r for r in rows.values() if r["role"] in ("W4", "shuffle", "random-deck")]
    reads = sum(r["read"] for r in plants)
    retained = sum(r["read"] and r.get("second_mover") is None for r in positives)
    legal = sum(r["legal_keys"] > 0 for r in negatives)
    complete = len(rows) == len(packets)
    passed = complete and reads >= 3 and retained == 2 and legal == 0
    checkpoint("P17", status="PASS" if passed else "FAIL" if complete else "INCOMPLETE_AT_AWAKE_LIMIT",
               tested=len(plants), reads=reads, exact=sum(r["exact"] for r in plants),
               separator_control_reads=retained, separator_controls=len(positives),
               nulls_keyless=len(negatives) - legal, nulls=len(negatives), rows=rows,
               total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))

def third_mover():
    if DEADLINE - awake() < 2200:
        checkpoint("THIRD_MOVER", status="SKIPPED", reason="Less than 2,200 awake seconds remain.")
        return
    begin("THIRD_MOVER")
    spec = verify_pushed_freeze()
    baseline = spec["solver"] == "co2012-v1"
    program = BASELINE if baseline else NATIVE
    root, tag = "step2073/third-mover/v1", "third"
    case = draw(root, tag, BOOK_NAMES[1], check, extra=2)
    runs = run_batch("THIRD_MOVER", program, {tag: (case, seed(root, tag, "search"))},
                     spec["budget"]["cpu_s_per_case"], mode=0 if baseline else 1, allow_partial=True)
    path = WORK / "evaluator/third-mover.answer.json"
    write(path, case)
    if not runs:
        checkpoint("THIRD_MOVER", status="INCOMPLETE_AT_AWAKE_LIMIT", answer=pin(path))
        return
    run = runs[tag]
    grade = grade_archived if baseline else grade_native
    checkpoint("THIRD_MOVER", status="REPORT_ONLY", answer=pin(path), planted=details(case),
               result=grade(case, ROOT / run["output"]["path"]), run=run)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    signal.signal(signal.SIGTERM, throw_interrupt)
    parser.add_argument("stage", choices=("intake", "baseline", "baseline-diagnosis", "build", "pilot",
                                                  "freeze", "gate", "third-mover"))
    stage = parser.parse_args().stage
    if stage == "intake":
        stage0()
    elif stage == "baseline":
        assert read(OUT / "STAGE0.json")["status"] == "PASS"
        plant_batch("STAGE1", BASELINE, 4, 600)
    elif stage == "baseline-diagnosis":
        diagnose_baseline()
    elif stage == "build":
        assert read(OUT / "STAGE1.json")["reads"] < 3
        build()
    elif stage == "pilot":
        build_receipt = read(OUT / "STAGE2_BUILD.json")
        assert build_receipt["status"] == "PASS"
        for spec in [build_receipt["program"], *build_receipt["sources"]]:
            verify(spec)
        passed = plant_batch("STAGE2", NATIVE, 8, 900, native=True)
        if not passed:
            checkpoint("STAGE3", status="GATED", reason="Pilot requires five exact two-mover reads "
                       "and two single-mover reads with no second mover.")
            checkpoint("P17", status="GATED", tested=0, reads=0, exact=0, separator_controls=0,
                       separator_control_reads=0, nulls=0, nulls_keyless=0, rows={}, total_cpu_s=0)
    elif stage == "freeze":
        freeze()
    elif stage == "gate":
        gate()
    else:
        assert (OUT / "P17.json").is_file()
        third_mover()


if __name__ == "__main__":
    main()
