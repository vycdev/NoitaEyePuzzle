"""Seal, run and grade the P32 practice gate and the opened site race."""

import json
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from random import Random
import secrets
import subprocess
import sys

import rg2098_run as control
from rg2098_run import (ARCHIVE, ASSETS, BOOK_NAMES, BULK, CPU, LENGTHS, OUT, PRIOR,
                        PROGRAM, RESERVE, ROOT, awake, begin, check, draw_sheet, grader,
                        mark, original, pin, read, remaining, runtime, verify, write)
from dr2012_model import CELLS, MIN_CORRECT, N, SPACE, w4_control
from rf2095_pilot import control as matched_control, digest
from rf2095_run import pack, pair_output, supplied
from tm2073_sheets import BASE, seed

BOOKS = dict(zip(("EN1", "EN2", "FI1", "FI2"), BOOK_NAMES, strict=True))
ROLES = ("separator16", "W4", "shuffle", "wrong-deck")
PROTOCOL = OUT / "PROTOCOL.json"
INPUT_SEAL = OUT / "INPUT_SEAL.json"
RACE_GATE = 3600


def freeze():
    build = read(OUT / "BUILD.json")
    freeze_path = PRIOR / "SOLVER_FREEZE.json"
    verify(build["program"])
    for spec in build["inputs"]:
        verify(spec)
    index = BASE / "INTAKE_BUILD.json"
    books = read(index)["inputs"]["books"]
    sources = ["rg2098_run.py", "rg2098_gate.py", "tm2073_sheets.py", "wm2068_sheets.py",
               "wc2048_sheets.py", "dr2012_model.py", "rf2095_build.py", "rf2095_pilot.py",
               "rf2095_run.py", "tm2077_run.py", "tm2073_run.py", "ft1578_runtime.py"]
    assert not PROTOCOL.exists()
    return mark("PROTOCOL", status="FROZEN", gate="P32", solver="rf2095-v1", workers=1,
                binary=build["program"], build_inputs=build["inputs"],
                prior_freeze=pin(freeze_path), sources=[pin(ROOT / "scripts" / name) for name in sources],
                books={role: books[book] for role, book in BOOKS.items()},
                framing=dict(lengths=LENGTHS, advance=1, known_letters=0,
                             supplied=["glyph bodies", "exact deck", "advance", "space site", "extra site"]),
                geometry=pin(BASE / "GEOMETRY.json"), book_index=pin(index),
                family=dict(cards=N, readers=SPACE + 1, space_width=[8, 16], extra_width=[4, 12],
                            observed_adjacent_doubles=0, reset="before every body"),
                sampling=dict(root="step2098/P32/ followed by a hidden fresh 128-bit random hex root",
                              tags=BOOKS, derivation="unchanged tm2073_sheets and wm2068_sheets.seed; "
                              "same derivation for search, control and opaque packet order",
                              commitment="case, root and input wire hashes only; push before solver launch",
                              release="all outputs hashed before grading or writing evaluator files"),
                controls={"separator16": "fresh G-EN1 one-mover plant and a seeded decoy from its nonspace readers",
                          "W4": "P26's exact-count synthetic W4 ciphertext with the EN1 plant's practice deck; "
                          "try parents EN1, EN2, FI1, FI2 in order with four W4 seeds each until completion; "
                          "keep parent sites if viable, else choose a seed-shuffled viable oriented pair, "
                          "prioritizing the parent's space site; no actual Eye inputs",
                          "shuffle": "EN1 via step 2095 matched glyph shuffle with straight prelude fixed",
                          "wrong-deck": "FI1 via step 2095 random permutation of non-prelude deck slots"},
                budget=dict(case_cpu_s=CPU, naming_reserve_cpu_s=RESERVE,
                            no_witness_expected_cpu_s=CPU - RESERVE, native_completion_cpu_tolerance_s=.15,
                            gate_controls_use_same_cap=True, total_awake_s=control.HARD_CAP),
                adjudication=dict(required_plants=3, minimum_correct=MIN_CORRECT,
                                  exact="All nine bodies independently re-encrypt under a legal supplied-input key.",
                                  residual="Every changed cell in the recovered text is certified by the same replay.",
                                  controls="No full legal or unnamed physical witness and no readable output.",
                                  retry="No solver tuning, replacement draws based on solver results, or solver reruns.",
                                  eye_permission=False),
                optional_race=dict(report_only=True, minimum_remaining_awake_s=RACE_GATE,
                                   code=read(PRIOR / "SOLVER_FREEZE.json")["optional_race"]["code"],
                                   prior_cases=pin(PRIOR / "STAGE3.json"), prior_race_available=bool(
                                       (ARCHIVE / "RACE.json").is_file()),
                                   native_mode=6, cpu_s=CPU, case_order=list(control.archived.TAGS),
                                   supplied="same opened 2095 decks, advances, space sites, and reader seeds", letters=0))


def opening_viable(case, pair):
    """Mirror only the frozen opening bank feasibility check for control framing."""
    physical = case["key"]["physical"]
    advance = case["key"]["advance"]
    inverse = {glyph: site for site, glyph in enumerate(physical)}
    scale = pow(advance, -1, N)
    a, b = sorted(pair)
    if (b - a) % N in (0, 1, N - 1):
        return False
    must = {a, b}
    for body in case["glyphs"]:
        for t, glyph in enumerate(body):
            p = (inverse[glyph] * scale - t) % N
            if {(p - 1) % N, (p + 1) % N} & must:
                return False
            must.add(p)
            if p in (a, b):
                break
    if len(must) > SPACE + 1:
        return False
    for offset in range(2, N - 1):
        p = (a + offset) % N
        if len(must) == SPACE + 1:
            return True
        if not {p, (p - 1) % N, (p + 1) % N} & must:
            must.add(p)
    return len(must) == SPACE + 1


def w4_sites(case, parent, root):
    preferred = tuple(supplied(parent))
    if opening_viable(case, preferred):
        return preferred
    pairs = [(a, b) for a, b in combinations(range(N), 2) if opening_viable(case, (a, b))]
    if not pairs:
        raise ValueError("Synthetic W4 has no opening-compatible supplied pair")
    space = preferred[0]
    preferred_role = [(space, b if a == space else a) for a, b in pairs if space in (a, b)]
    return Random(seed(root, "W4", "supplied-pair")).choice(
        preferred_role or [pair for a, b in pairs for pair in ((a, b), (b, a))])


def draw_cases(root, end):
    plants = {tag: draw_sheet(root, tag, book, end) for tag, book in BOOKS.items()}
    texts = [digest(case["plain"]) for case in plants.values()]
    assert len(set(texts)) == len(BOOKS)
    assert set(texts).isdisjoint(digest(original(tag)[1]["plain"]) for tag in control.archived.TAGS)
    for sheet in plants.values():
        assert all(a != b for body in sheet["glyphs"] for a, b in pairwise(body))
        assert 8 <= sheet["sizes"][0] <= 16 and 4 <= sheet["sizes"][1] <= 12
    sep = draw_sheet(root, "separator16", BOOK_NAMES[0], end, extra=0)
    assert sep["sizes"] == [16]
    assert digest(sep["plain"]) not in texts
    sep_hints = (sep["key"]["sites"][SPACE], Random(seed(root, "separator16", "decoy")).choice(
        sep["key"]["sites"][:SPACE]))

    attempts = []
    for tag, parent in plants.items():
        for index in range(4):
            check(end)
            try:
                w4 = w4_control(parent, seed(root, "W4", tag, index), lambda: check(end))
            except RuntimeError as error:
                if str(error) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
                attempts.append([tag, index])
                continue
            break
        else:
            continue
        break
    else:
        raise RuntimeError("All 16 predeclared P26 W4 construction seeds exhausted")

    hints = w4_sites(w4, parent, root)
    shuffle, shuffle_meta = matched_control(plants["EN1"], "shuffle", seed(root, "shuffle"))
    wrong, wrong_meta = matched_control(plants["FI1"], "wrong-deck", seed(root, "wrong-deck"))
    fixtures = {tag: dict(case=case, hints=supplied(case), role="plant", book=BOOKS[tag])
                for tag, case in plants.items()} | {
        "separator16": dict(case=sep, hints=sep_hints, role="separator16", book=BOOK_NAMES[0]),
        "W4": dict(case=w4, hints=hints, role="W4", parent=tag, seed_index=index, failed_draws=attempts,
                   parent_hints=supplied(parent)),
        "shuffle": dict(case=shuffle, hints=supplied(shuffle), role="shuffle", construction=shuffle_meta),
        "wrong-deck": dict(case=wrong, hints=supplied(wrong), role="wrong-deck", construction=wrong_meta),
    }
    order = list(fixtures)
    Random(seed(root, "order")).shuffle(order)
    return {f"case-{i:02}": fixtures[tag] | dict(label=tag, search_seed=seed(root, tag, "reader"))
            for i, tag in enumerate(order, 1)}


def git(args, end, **kwargs):
    check(end)
    return subprocess.run(["git", *args], cwd=ROOT, text=True, timeout=min(60, end - awake()), **kwargs)


def publish_inputs(end):
    paths = [str(path.relative_to(ROOT)) for path in (PROTOCOL, INPUT_SEAL)]
    staged = git(["diff", "--cached", "--name-only"], end, check=True, capture_output=True)
    assert not staged.stdout, "Unexpected staged files before P32 publication"
    git(["add", "--", *paths], end, check=True)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"],
                   check=True, timeout=min(30, end - awake()))
    git(["commit", "-m", "Freeze and seal the P32 two-mover read gate", "--", *paths], end, check=True)
    while True:
        pushed = git(["push", "origin", "main"], end, capture_output=True)
        if pushed.returncode == 0:
            print(pushed.stderr, flush=True)
            break
        print(pushed.stderr, flush=True)
        if "[rejected]" not in pushed.stderr:
            raise RuntimeError(f"P32 seal push failed: {pushed.stderr.strip()}")
        git(["pull", "--rebase", "origin", "main"], end, check=True)
    head = git(["rev-parse", "HEAD"], end, check=True, capture_output=True).stdout.strip()
    remote = git(["rev-parse", "origin/main"], end, check=True, capture_output=True).stdout.strip()
    git(["merge-base", "--is-ancestor", head, remote], end, check=True)
    return head


def seal():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 900)
    try:
        freeze()
        root = "step2098/P32/" + secrets.token_hex(16)
        fixtures = draw_cases(root, end)
        gate_end = awake() + remaining() - control.CLOSEOUT
        manifest = {}
        for token, row in fixtures.items():
            assert opening_viable(row["case"], row["hints"])
            wire = pack(row["case"], 5, row["search_seed"], CPU, gate_end, row["hints"])
            row["wire"] = wire
            manifest[token] = dict(evaluator_sha256=digest({k: v for k, v in row.items() if k != "wire"}),
                                   wire_sha256=wire_hash(wire))
        mark("INPUT_SEAL", status="SEALED", gate="P32", order=list(fixtures), packets=manifest,
             evaluator_root_sha256=digest(root), protocol=pin(PROTOCOL))
        commit = publish_inputs(end)
        mark("STAGE1", status="PASS", commit=commit, packet_count=len(fixtures), seal=pin(INPUT_SEAL))
        return root, fixtures, gate_end
    except Exception as error:
        mark("STAGE1", status="FAIL", reason=str(error))
        raise


def wire_hash(wire):
    return sha256(wire.encode()).hexdigest()


def output_parts(output):
    report = output.read_text()
    report = "\n".join(line for line in report.splitlines() if not line.startswith("race "))
    return pair_output(report.partition("two-mover\n")[2])


def state(worker, end, *, race=False):
    if worker.receipt["exit"] != 0:
        return "TIME_LIMIT" if awake() >= end else "ERROR"
    stats, _, _, _, witness = output_parts(worker.output)
    if witness or stats.get("physical_witness") or stats.get("native_cpu_s", 0) >= CPU - RESERVE - .15:
        return "COMPLETE"
    if awake() >= end:
        return "TIME_LIMIT"
    # The frozen race can finish early when its remaining portfolio has no pairs.
    return "COMPLETE" if race and "native_cpu_s" in stats else "SHORT"


def best_trial_first_wrong(case, best):
    """Locate the first exact plant-site mismatch in a keyless best-row trial."""
    if not best:
        return None
    key = case["key"]
    advance = key["advance"]
    inverse = pow(advance, -1, N)
    pulls = {site: [row[(p * inverse) % N] * advance % N for p in range(N)]
             for site, row in zip(best["sites"], best["pulls"], strict=True)}
    for i, (body, text) in enumerate(zip(case["glyphs"], case["plain"], strict=True), 1):
        deck = key["physical"].copy()
        for t, (glyph, symbol) in enumerate(zip(body, text, strict=True), 1):
            hit = deck.index(glyph) * inverse % N
            expected = key["sites"][symbol]
            if hit != expected:
                return dict(body=i, clock=t, expected_site=expected, trial_site=hit)
            deck = deck[advance:] + deck[:advance]
            if hit in pulls:
                deck = [deck[p] for p in pulls[hit]]
    return None


def gate_grade(row, output):
    role, case = row["role"], row["case"]
    stats, _, _, best, witness = output_parts(output)
    if role == "plant":
        grade = grader(case, output, role, False)
        if grade["legal_keys"]:
            changes = grade["equivalent_differences"]
            assert grade["replayed_bodies"] == 9 and grade["correct_chars"] == CELLS - len(changes)
            grade["first_wrong_cell"] = changes[0] if changes else None
        else:
            grade["correct_chars"] = 0
            grade["first_wrong_trial_site"] = best_trial_first_wrong(case, best)
        return grade

    if witness:
        # Verify an unexpected witness with the physical grader without
        # treating the control's generator text as a P32 planted answer.
        public = {k: case[k] for k in ("key", "glyphs")}
        _, marker, _ = output.read_text().partition("two-mover\n")
        assert marker and witness["sites"] == list(row["hints"])
        grade = control.archived.result(public, output, "control")
        assert grade["legal_keys"] == 1
        if role == "separator16":
            extra = witness["bank"].index(witness["sites"][1])
            key = {k: public["key"][k] for k in ("physical", "advance")} | {
                "sites": witness["bank"], "moves": {SPACE: witness["pulls"][0], extra: witness["pulls"][1]}}
            from tm2073_sheets import physical_replay
            from tm2073_run import compare
            decoded, miss = physical_replay(key, glyphs=case["glyphs"])
            assert miss is None
            grade.update(compare(case, decoded))
            grade["readable"] = grade["read"]
        else:
            grade["readable"] = None
        return grade
    return dict(legal_keys=0, readable=False, physical_witness=stats["physical_witness"],
                coverage=best["coverage"] if best else 0, native_cpu_s=stats["native_cpu_s"])


def run_gate(root, fixtures, end):
    check(end)
    mark("STAGE2_START", status="RUNNING", deadline_awake_s=end,
         remaining_awake_s=round(remaining(), 3), input_commit=read(OUT / "STAGE1.json")["commit"])
    manifest = read(INPUT_SEAL)
    rows = {}
    for name in manifest["order"]:
        if awake() >= end:
            break
        packet = fixtures[name]["wire"]
        assert wire_hash(packet) == manifest["packets"][name]["wire_sha256"]
        worker = control.native(name, packet, "gate", end)
        assert worker.receipt["input"]["sha256"] == wire_hash(packet)
        rows[name] = dict(run=worker.receipt, status=state(worker, end))
        mark("STAGE2_PROGRESS", status="RUNNING", rows=rows)
    complete = len(rows) == len(fixtures) and all(row["status"] == "COMPLETE" for row in rows.values())
    mark("OUTPUT_SEAL", status="SEALED" if complete else "PARTIAL", rows=rows,
         input_seal=pin(INPUT_SEAL), omitted=sorted(fixtures.keys() - rows.keys()))
    if not complete:
        return mark("STAGE2", status="INCOMPLETE", rows=rows, cpu_s=cpu_total(rows),
                    reason="One or more gate calls failed to complete; evaluator answers remain sealed")

    evaluator = BULK / "evaluator"
    evaluator.mkdir()
    write(evaluator / "root.json", root)
    answer_pins = []
    for name, fixture in fixtures.items():
        case = {k: v for k, v in fixture.items() if k != "wire"}
        assert digest(case) == manifest["packets"][name]["evaluator_sha256"]
        path = evaluator / f"{name}.json"
        write(path, case)
        answer_pins.append(pin(path))
        row = rows[name]
        output = ROOT / verify(row["run"]["output"])["path"]
        row.update(label=fixture["label"], role=fixture["role"], book=fixture.get("book"),
                   hints=fixture["hints"])
        row.update({k: fixture[k] for k in ("construction", "parent", "parent_hints", "seed_index",
                                            "failed_draws") if k in fixture})
        row.update(gate_grade(fixture, output))
    plants = [row for row in rows.values() if row["role"] == "plant"]
    reads = sum(row["read"] for row in plants)
    controls = [row for row in rows.values() if row["role"] != "plant"]
    clear = all(not row["legal_keys"] and not row["physical_witness"] and row["readable"] is False
                for row in controls)
    return mark("STAGE2", status="PASS" if reads >= 3 and clear else "FAIL", reads=reads,
                exact=sum(row["exact"] for row in plants),
                by_language={lang: sum(row["read"] for row in plants if row["label"].startswith(lang))
                             for lang in ("EN", "FI")},
                controls_clear=clear, rows=rows, cpu_s=cpu_total(rows),
                evaluator_root=pin(evaluator / "root.json"), evaluator=answer_pins)


def cpu_total(rows):
    return round(sum(row["run"]["cpu_s"] for row in rows.values()), 6)


def run_race():
    if remaining() < RACE_GATE:
        return mark("STAGE3", status="NOT_RUN", remaining_awake_s=round(remaining(), 3),
                    reason="Less than 60 minutes of measured awake time remained")
    end = begin("STAGE3")
    verify(read(OUT / "BUILD.json")["program"])
    rows = {}
    for tag in control.archived.TAGS:
        if awake() >= end:
            break
        _, case, search_seed = original(tag)
        wire = pack(case, 6, search_seed, CPU, end, supplied(case)[:1])
        worker = control.native(tag, wire, "race", end)
        row = rows[tag] = dict(run=worker.receipt, status=state(worker, end, race=True))
        if worker.receipt["exit"] == 0:
            row.update(grader(case, worker.output, "plant", True))
            if row["status"] != "COMPLETE":
                row["read"] = False
        mark("STAGE3_PROGRESS", status="RUNNING", rows=rows, cpu_s=cpu_total(rows))
    done = sum(row["status"] == "COMPLETE" for row in rows.values())
    return mark("STAGE3", status="COMPLETE" if done == 8 else "PARTIAL", completed=done,
                reads=sum(row.get("read", False) for row in rows.values()), cpu_s=cpu_total(rows),
                rows=rows, omitted=[tag for tag in control.archived.TAGS if tag not in rows])


if __name__ == "__main__":
    runtime.interruptible()
    trial_root, packets, deadline = seal()
    run_gate(trial_root, packets, deadline)
    run_race()
