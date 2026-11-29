"""Run the opened-screen race, then sealed fresh practice cohorts if eligible."""

import argparse
from functools import partial
from hashlib import sha256
from random import Random
import secrets
import signal

from tm2084_run import (
    ARCHIVED_SOURCE, BULK, OUT, ROOT, awake, batch, begin, check, checkpoint,
    compile_source, draw, finish_by, grade, opened_cases, pack, pair_output, pin, read,
    throw_interrupt, verify, write,
)
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, shuffle_control
from tm2073_run import source_for_build
from tm2077_run import digest
from tm2073_sheets import BOOK_NAMES, seed, source_assets
from tm2084_race import build_source
from wc2048_sheets import wide4

PROGRAM = BULK / "tm2084-v1"
RACE_SOURCE = BULK / "tm2084-v1.cpp"
FLAGS = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
SCORE = dict(
    rule="For each candidate extra site, take the deepest first exact chronological "
         "prefix contradiction observed across partner sites and tested rows. "
         "The body order breaks ties within a clock. Each recorded orientation "
         "must allow the extra row's upper width limit. Use the opening rank "
         "to break remaining ties.",
    caveat="A contradiction refutes the tested rows, leaving the site eligible with other rows.",
    features=1,
    start_sites=64,
    retained_sites=[32, 16, 8, 4, 4],
    cumulative_search_cpu_fractions=[.78, .87, .92, .96, 1.0],
    partner_caps=["all", 10, 6, 4, 3],
    width_space=[8, 16],
    width_extra=[4, 12],
    naming_reserve_cpu_s=18,
    full_path="Promote a legal full replay with both observed moves essential. "
              "Then name letters using the archived English and Finnish models.",
)


def freeze_solver(deadline):
    verify(read(OUT / "STAGE0.json")["archived_source"], ARCHIVED_SOURCE)
    build_source(ARCHIVED_SOURCE, RACE_SOURCE)
    program = compile_source(RACE_SOURCE, PROGRAM, FLAGS, deadline)
    checkpoint("SOLVER_FREEZE", status="FROZEN", solver="tm2084-v1", program=program,
               native_source=pin(RACE_SOURCE), flags=FLAGS, score=SCORE,
               sources=[pin(path) for path in (
                   ARCHIVED_SOURCE, ROOT / "scripts/dr2012_v1.cpp",
                   ROOT / "scripts/tm2084_race.py", ROOT / "scripts/tm2084_race.inc")])


def frozen_solver():
    row = read(OUT / "SOLVER_FREEZE.json")
    for item in [row["program"], row["native_source"], *row["sources"],
                 *read(OUT / "STAGE0.json")["models"]]:
        verify(item)
    assert row["score"] == SCORE
    return row


def race_output(output):
    rows = output.read_text().splitlines()
    assert rows[:2] == ["search refutation race", "two-mover"]
    races = []
    for line in rows:
        if line.startswith("race "):
            _, turn, count, *raw = line.split()
            entries = list(zip(map(int, raw[::2]), map(int, raw[1::2]), strict=True))
            assert int(turn) == len(races) and int(count) == len(entries)
            assert len({site for site, _ in entries}) == len(entries)
            races.append(entries)
    assert len(races) == 7 and len(races[-1]) <= 4
    for prior, later in zip(races, races[1:]):
        assert {site for site, _ in later} <= {site for site, _ in prior}
    original = "\n".join(line for line in rows if not line.startswith("race ")) + "\n"
    return races, original


def grade_race(case, role, output):
    races, archived = race_output(output)

    class OriginalOutput:
        def read_text(self):
            return archived

    last = dict(races[-1])
    parsed = pair_output(archived.partition("two-mover\n")[2])
    if parsed[-1]:
        assert parsed[-1]["sites"][1] in last
    result = grade(case, OriginalOutput(), "plant" if role == "plant" else "null")
    result.update(last_four=last, race_start_count=len(races[0]))
    if role == "plant":
        true_site = case["key"]["sites"][case["movers"][1]]
        result["true_extra_in_last_four"] = true_site in last
        result["true_extra_refutation_scores"] = [dict(rung).get(true_site) for rung in races]
        result["true_extra_race_ranks"] = [next((i for i, (site, _) in enumerate(rung, 1)
                                                if site == true_site), None) for rung in races]
        lost = next((i for i, rung in enumerate(races) if true_site not in dict(rung)), None)
        if lost is not None:
            survivors = dict(races[lost])
            if lost == 0:
                reason = "outside the opening 64"
            else:
                score = dict(races[lost - 1])[true_site]
                cutoff = min((dict(races[lost - 1])[site] for site in survivors), default=None)
                reason = ("earlier tested prefix contradiction" if cutoff is not None and score < cutoff
                          else "opening rank broke a refutation-depth tie")
            result["elimination"] = dict(round=lost, reason=reason)
    return result


def evaluate(stage, cases, roles, searches, cpu, deadline, fresh_root=None):
    frozen_solver()
    assert cases.keys() == roles.keys() == searches.keys()
    if fresh_root is not None:
        checkpoint(stage + "_ANSWERS", status="COMMITTED_IN_EVALUATOR_MEMORY",
                   root_sha256=sha256(fresh_root.encode()).hexdigest(),
                   cases={tag: digest((case, roles[tag])) for tag, case in cases.items()})
    packets = {tag: pack(case, 1, searches[tag], cpu, deadline) for tag, case in cases.items()}
    runs = batch(stage, packets, PROGRAM, deadline)
    rows = {}
    outputs = {tag: ROOT / verify(run["output"])["path"] for tag, run in runs.items()
               if run["exit"] == 0}
    finished = set()
    for tag, output in outputs.items():
        races, report = race_output(output)
        stats, _, _, _, witness = pair_output(report.partition("two-mover\n")[2])
        if (witness or len(races[0]) < 2 or
                stats["native_cpu_s"] >= cpu - SCORE["naming_reserve_cpu_s"] - .10):
            finished.add(tag)
    complete = finished == cases.keys()
    # An interrupted fresh batch keeps answers sealed and goes ungraded.
    for tag, case in cases.items():
        role = roles[tag] if complete or fresh_root is None else "sealed"
        row = dict(role=role, run=runs.get(tag), solver_finished=tag in finished)
        if tag in outputs and role != "sealed":
            row.update(grade_race(case, role, outputs[tag]))
        rows[tag] = row
    if fresh_root is not None:
        archive = BULK / "evaluator" / stage
        archive.mkdir(parents=True)
        write(archive / "root.json", {"root": fresh_root, "sealed_complete": complete})
        for tag, case in cases.items():
            stored = archive / f"{tag}.json"
            write(stored, {"answer": case, "role": roles[tag], "search_seed": searches[tag]})
            rows[tag]["answer"] = pin(stored)
    plants = [rows[tag] for tag in cases if roles[tag] == "plant"]
    negatives = [rows[tag] for tag in cases if roles[tag] != "plant"]
    return dict(rows=rows, cpu_budget_s=cpu, complete=complete, plants=len(plants),
                reads=sum(row.get("read", False) for row in plants),
                exact=sum(row.get("exact", False) for row in plants),
                last_four=sum(row.get("true_extra_in_last_four", False) for row in plants),
                control_witnesses=sum(bool(row.get("legal_keys")) for row in negatives),
                controls=len(negatives), total_cpu_s=round(sum(run["cpu_s"] for run in runs.values()), 6))


def development():
    ceiling = read(OUT / "STAGE1.json")
    assert ceiling and ceiling["status"] == "PASS" and ceiling["reads"] >= 10
    deadline = begin("STAGE2")
    freeze_solver(deadline)
    archive = opened_cases()
    cases = {tag: record[0] for tag, record in archive.items()}
    searches = {tag: record[1] for tag, record in archive.items()}
    result = evaluate("STAGE2", cases, dict.fromkeys(cases, "plant"), searches, 900, deadline)
    passed = result["reads"] >= 10 and result["last_four"] >= 12
    checkpoint("STAGE2", status="PASS" if passed and result["complete"] else
               "FAIL" if result["complete"] else "TIME_LIMIT", **result)


def freeze_protocol():
    deadline = begin("PROTOCOL")
    solver = frozen_solver()
    _, _, books = source_assets()
    artifacts = {*source_for_build(), ROOT / "scripts/tm2077_run.py",
                 ROOT / "scripts/tm2084_run.py", ROOT / "scripts/tm2084_stages.py"}
    for book in books.values():
        verify(book["file"])
    check(deadline)
    checkpoint("PROTOCOL", status="FROZEN", solver=pin(OUT / "SOLVER_FREEZE.json"),
               program=solver["program"], models=read(OUT / "STAGE0.json")["models"],
               sources=[pin(path) for path in sorted(artifacts)], books=books,
               geometry=pin(ROOT / "results/windowmove_2068_20261129/GEOMETRY.json"),
               supplied=["nine synthetic glyph bodies", "exact deck", "advance", "two language models"],
               known_letters=0, lengths=LENGTHS, cells=CELLS, advance=1,
               draws="Separate 128-bit roots for pilot and P25. Derive source, keys, search "
                     "seeds and opaque packet order with the unchanged SHA-256 seed function. "
                     "Keep both roots and answers in evaluator memory until the corresponding seal.",
               plants_per_book={"pilot": 2, "P25": 1}, minimum_extra_occurrences=20,
               pilot=dict(cpu_s=900, required_reads=5, report_only=["Separator16 English", "Separator16 Finnish"]),
               gate=dict(name="P25", cpu_s=1800, required_reads=3,
                         controls=["Separator16 English", "W4", "glyph shuffle", "random deck"]),
               report_only=dict(after="P25", plant="one English sheet with two extra movers", cpu_s=1800),
               grade=dict(minimum_correct=MIN_CORRECT, equivalent="Every residual belongs to a "
                          "legal named key that independently re-encrypts all nine bodies.",
                          controls="A complete legal two-mover witness counts as a control failure.",
                          gate_reveal="Grade and reveal only after every gate run returns."),
               workers=2, stop="No retuning after opening fresh packets. Cut off at the step's measured awake limit.")


def check_protocol():
    protocol = read(OUT / "PROTOCOL.json")
    for item in [protocol["solver"], protocol["program"], protocol["geometry"], *protocol["models"],
                 *protocol["sources"], *(book["file"] for book in protocol["books"].values())]:
        verify(item)
    frozen_solver()
    return protocol


def sealed_stage(stage):
    development_result = read(OUT / "STAGE2.json")
    assert development_result and development_result["status"] == "PASS"
    gate = stage == "P25"
    if gate:
        pilot = read(OUT / "STAGE3.json")
        assert pilot and pilot["status"] == "PASS"
    elif not (OUT / "PROTOCOL.json").exists():
        freeze_protocol()
    protocol = check_protocol()
    deadline = begin(stage)
    root = f"step2084/{stage}/" + secrets.token_hex(16)
    guard = partial(check, deadline)
    repeat = protocol["plants_per_book"]["P25" if gate else "pilot"]
    cases = {f"{book}-{i}": draw(root, f"{book}-{i}", book, guard)
             for i in range(repeat) for book in BOOK_NAMES}
    separator_books = (BOOK_NAMES[0],) if gate else (BOOK_NAMES[0], BOOK_NAMES[2])
    diagnostic = {f"SEP16-{book}": draw(root, f"SEP16-{book}", book, guard, extra=0)
                  for book in separator_books}
    if gate:
        geometry, _, _ = source_assets()
        parent = cases[f"{BOOK_NAMES[0]}-0"]
        key = parent["key"]
        shared = {k: key[k] for k in ("physical", "advance")}
        glyphs, info = wide4(geometry, dict(sites=key["sites"], q=key["physical"],
                                           plaintext=parent["plain"]), root, "W4", guard)
        diagnostic["W4"] = dict(glyphs=glyphs, key=shared, matching=info)
        diagnostic["shuffle"] = shuffle_control(parent, seed(root, "shuffle"))
        diagnostic["random-deck"] = dict(glyphs=parent["glyphs"], key=shared | {
            "physical": Random(seed(root, "random-deck")).sample(range(N), N)})
    all_cases = cases | diagnostic
    previous = [record[0] for record in opened_cases().values()]
    if gate:
        for row in pilot["rows"].values():
            previous.append(read(ROOT / verify(row["answer"])["path"])["answer"])
    prior_plaintexts = {digest(case["plain"]) for case in previous}
    new_plaintexts = [digest(case["plain"]) for case in all_cases.values() if "plain" in case]
    assert len(set(new_plaintexts)) == len(new_plaintexts) and prior_plaintexts.isdisjoint(new_plaintexts)
    # Keep the planted and report-only roles out of wire identifiers.
    order = list(all_cases)
    Random(seed(root, "packet-order")).shuffle(order)
    ids = {name: f"case-{i+1:02}" for i, name in enumerate(order)}
    cohort = {ids[name]: all_cases[name] for name in order}
    roles = {ids[name]: "plant" if name in cases else name for name in order}
    searches = {ids[name]: seed(root, name, "search") for name in order}
    budget = protocol["gate" if gate else "pilot"]
    run = evaluate(stage, cohort, roles, searches, budget["cpu_s"], deadline, fresh_root=root)
    passed = run["reads"] >= budget["required_reads"] and (not gate or not run["control_witnesses"])
    checkpoint(stage, status="PASS" if passed and run["complete"] else "FAIL" if run["complete"] else "TIME_LIMIT",
               **run)


def optional_third():
    gate = read(OUT / "P25.json")
    assert gate and gate["complete"]
    cpu = check_protocol()["report_only"]["cpu_s"]
    if finish_by() - awake() < cpu + 120:
        checkpoint("THIRD_MOVER", status="SKIPPED", reason="Remaining awake time cannot cover the control.")
        return
    deadline = begin("THIRD_MOVER")
    root = "step2084/third-mover/" + secrets.token_hex(16)
    tag = "case-01"
    case = draw(root, tag, BOOK_NAMES[0], partial(check, deadline), extra=2)
    run = evaluate("THIRD_MOVER", {tag: case}, {tag: "two-extra-movers"},
                   {tag: seed(root, tag, "search")}, cpu, deadline, fresh_root=root)
    checkpoint("THIRD_MOVER", status="REPORT_ONLY" if run["complete"] else "TIME_LIMIT", **run)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("development", "pilot", "gate", "third"))
    args = parser.parse_args()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, throw_interrupt)
    if args.stage == "development":
        development()
    elif args.stage == "third":
        optional_third()
    else:
        sealed_stage("P25" if args.stage == "gate" else "STAGE3")


if __name__ == "__main__":
    main()
