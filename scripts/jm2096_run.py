"""Freeze, run, and independently grade the synthetic joint-search panels."""

from collections import deque
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import time

from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, shuffle_control, w4_control
from jm2096_runtime import (BUILD, FLAGS, OUT, PROGRAM, ROOT, SEED, WORK, awake, begin,
                           archived_case, build, checkpoint, configure, free_disk, model, pin, read, sm,
                           verify, write)
from tr2087_run import parse as parse_repair, save_case

CAP = 1800
STAGE1_BOOKS = model.DEV
EARLY_BOOKS = {"P-EN1", "P-FI1"}
GATE_EARLY_BOOKS = {"P12-EN1", "P12-FI1"}
JOBS = ROOT.parent


def compile_joint(end):
    replay = (BUILD / "br2061_reader.cpp").read_text().split("\nint main(", 1)[0]
    replay = replay.replace("namespace {", '#include "jm2096_sm_core.hpp"\n'
                            '#include "jm2096_width.hpp"\n\nnamespace {', 1)
    replay = replay.replace('#include "br2061_entry.hpp"', '#include "jm2096_entry.hpp"')
    source = BUILD / "jm2096_reader.cpp"
    source.write_text(replay + '\n#include "jm2096_main.hpp"\n')
    build.command([*FLAGS, "-I", str(BUILD), str(source), "-o", str(PROGRAM)], end)


def worker_limit():
    # The production launcher owns this advisory lock while computing. Read
    # only its exact path in each named clone, and leave the lock untouched.
    for name in ("NoitaEyePuzzle", *(f"NoitaEyePuzzle-lane{i}" for i in range(2, 16))):
        lock = JOBS / name / "results/keydeckjob_2091/generated/LOCK"
        try:
            with lock.open("rb") as stream:
                fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except FileNotFoundError:
            continue
        except OSError:
            return 1
    return 2


def pushed(end):
    path = OUT / "PROTOCOL.json"
    build.git("fetch", "origin", "main", end=end)
    remote = build.git("show", f"origin/main:{path.relative_to(ROOT)}", end=end)
    assert remote == path.read_text().strip(), "The pilot protocol must already be pushed"
    protocol = read(path)
    for item in protocol["pins"]:
        verify(item)
    return protocol


def freeze(end):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    compile_joint(end)
    intake = read(OUT / "INTAKE.json")
    paths = [
        *sorted((ROOT / "scripts").glob("jm2096_*")),
        *[ROOT / "scripts" / name for name in (
            "sm2092_v1.cpp", "sm2092_seed.hpp", "sm2092_run.py", "tr2087_score.hpp", "tr2087_naming.hpp",
            "tr2087_model.py", "tr2087_run.py", "tr2087_build.py", "tr2087_checks.py", "tm2073_sheets.py",
            "wm2068_sheets.py", "wc2048_sheets.py", "wl2011_cases.py", "dr2012_model.py",
            "ft1578_runtime.py")],
        *sorted(BUILD.iterdir()), model.GEOMETRY, model.BOOK_INDEX, model.FINNISH_BOOK,
        OUT / "START.json", OUT / "INTAKE.json", OUT / "WIDTH_TOYS.json", OUT / "STAGE0.json",
        OUT / "SOLVER_SMOKE.json",
    ]
    checkpoint("PROTOCOL", status="FROZEN", solver="jm2096-v1", seed_namespace=SEED,
               family="tm2073 two-mover Separator, 83 cards, 27 sites, one fixed advance",
               supplied=["24-scrambled deck", "space move", "m1", "space site", "second site", "advance"],
               hidden=["second move", "m2", "scramble locations", "plaintext"], known_letters=0,
               cpu_s_per_case=CAP, cpu_reserve_s=.25, worker_limit_at_freeze=worker_limit(),
               engine="Exact S2 width-changing move descent. Rank residual and random starts across sizes. "
                      "Use original and space-only repaired decks and alternate exact move descent with "
                      "tr2087 K24 deck descent. Retain competing states and repeat the seed portfolio "
                      "until the CPU cap or S2=0. Run the inherited naming search at the first zero.",
               pilot=dict(books=STAGE1_BOOKS, required_early=sorted(EARLY_BOOKS),
                          early_definition="Second mover fires on or before clock 20 in at least five bodies.",
                          baseline="One frozen tr2087-v1 K24 repair from the same scramble and seed, "
                                   "with true second move supplied. Replace a baseline miss in the same "
                                   "book and early stratum using the next ordinal.",
                          generator="Use draw labels <book>-rNN, independent settings by stage namespace, "
                                    "with no adjacent doubles. Early-stratum rejects are counted separately.",
                          control="One random legal second move of the true size from the same search seed. "
                                  "Move changes disabled. Initial tr2087 descent and K24 kicks until the same cap or first zero.",
                          required=5, control_max=2),
               gate=dict(name="P30", books=model.FRESH, required=3, required_early=sorted(GATE_EARLY_BOOKS),
                         controls=["W4", "glyph-shuffle", "random-deck"], controls_keyless=True,
                         control_parent="First plant in book order yielding W4 in up to four committed draws. "
                                        "The other two controls use that parent and the inherited generators.",
                         full_budget=True, minimum_remaining_awake_s=4200),
               rule=dict(min_matching_characters=MIN_CORRECT, all_bodies=len(LENGTHS), legal_replay=True),
               seal="Keep solver packets separate from evaluator answers. Pin the completed output set "
                    "before official comparisons; baseline screening is evaluator-side. Solver receives "
                    "only its allowed inputs, no answer paths.",
               diagnostic="Measure transposition distance for the move and Hamming distance for the reset "
                          "deck. Record earliest distance regression in a strict score improvement and "
                          "true-component crossover scores on the final incumbent.",
               pins=[*map(pin, paths), *intake["model_files"],
                     *(receipt["copy"] for receipt in intake["books"].values())])


class Case:
    def __init__(self, directory, label, given, end, arm, pull=None, width=0, cap=CAP):
        self.path = directory / label
        self.path.mkdir(parents=True, exist_ok=True)
        self.complete = self.path / "COMPLETE.json"
        self.arm = arm
        self.site = given["extra"]
        self.cap = cap - .25
        self.child = None
        self.input = self.path / "packet.in"
        self.output = self.path / "solver.out"
        self.error = self.path / "solver.err"
        if arm == "K":
            self.command = [str(build.PROGRAM), *map(str, build.models())]
            self.data = model.wire(dict(given, extra_pull=pull), given["deck"], self.site, "K", self.cap, end)
        else:
            self.command = [str(PROGRAM), *map(str, build.models())]
            self.data = sm.wire(given, arm, self.cap, end, size=width)

    def launch(self):
        free_disk()
        self.input.write_text(self.data)
        with self.input.open("rb") as source, self.output.open("wb") as output, self.error.open("wb") as error:
            self.child = subprocess.Popen(self.command, stdin=source, stdout=output, stderr=error, cwd=self.path)

    def poll(self):
        if self.child is None:
            saved = read(self.complete)
            if saved is None:
                return None
            for file in saved["files"].values():
                verify(file)
            return pin(self.complete)
        pid, status, usage = os.wait4(self.child.pid, os.WNOHANG)
        if not pid:
            return None
        self.child.returncode = os.waitstatus_to_exitcode(status)
        if self.child.returncode:
            raise RuntimeError(f"Native {self.path.name}: {self.error.read_text()}")
        cpu = usage.ru_utime + usage.ru_stime
        assert cpu <= self.cap + .25, (self.path, cpu)
        if self.arm == "K":
            result = parse_repair(self.output, self.site, self.cap, cpu, "K", False)
        else:
            result = parse_joint(self.output)
        files = {path.name: pin(path) for path in (self.input, self.output, self.error)}
        write(self.complete, dict(chosen=result, cpu_s=cpu, files=files))
        print(self.path.name, self.arm, "score", result["score"], "cpu", round(cpu, 3), flush=True)
        self.child = None
        return pin(self.complete)

    def stop(self):
        if self.child is not None and self.child.returncode is None:
            self.child.kill()
            self.child.wait()


def parse_joint(path):
    trace = []
    named, totals, reported = None, None, None
    for line in path.read_text().splitlines():
        tag, *fields = line.split()
        if tag in ("seed", "move", "deck", "deck-kick", "fixed-seed", "fixed-repair", "final"):
            epoch, value, cpu, *rest = fields
            cards = list(map(int, rest))
            assert len(cards) == 2 * model.N
            deck, push = cards[:model.N], cards[model.N:]
            assert sorted(deck) == sorted(push) == model.IDENTITY
            trace.append(dict(tag=tag, epoch=int(epoch), score=int(value), cpu_s=float(cpu), deck=deck,
                              pull=sm.invert(push)))
        elif tag == "names":
            named = list(map(int, fields[2:]))
        elif tag == "totals":
            totals = dict(zip(("deck_scores", "move_scores", "deck_swaps", "move_steps", "kicks"),
                              map(int, fields), strict=True))
        elif tag == "cpu":
            reported = float(fields[0])
        elif tag not in ("residual", "beam"):
            raise ValueError(tag)
    final = trace.pop()
    assert final["tag"] == "final" and final["score"] == min(item["score"] for item in trace)
    return dict(**final, names=named, trace=trace, totals=totals, reported_cpu_s=reported)


def run_cases(entries, end, finished_case=None):
    pending = deque(entries)
    active = {}
    done = {}
    try:
        while pending or active:
            for label, case in list(active.items()):
                saved = case.poll()
                if saved:
                    done[label] = saved
                    del active[label]
                    if finished_case:
                        finished_case(label, saved)
            if not pending and not active:
                break
            sm.check(end)
            while pending and len(active) < worker_limit():
                label = pending.popleft()
                case = entries[label]
                saved = case.poll()
                if saved:
                    done[label] = saved
                    if finished_case:
                        finished_case(label, saved)
                else:
                    case.launch()
                    active[label] = case
            if active:
                time.sleep(.18)
    finally:
        for case in active.values():
            case.stop()
    return done


def early_bodies(sheet):
    return sum(sheet["movers"][1] in body[:20] for body in sheet["plain"])


def load(entry):
    return read(ROOT / verify(entry["packet"])["path"]), model.load_sheet(ROOT / verify(entry["answer"])["path"])


def get_case(directory, stage, book, ordinal, force_early, end):
    while True:
        sm.check(end)
        label = f"{book}-r{ordinal:02d}"
        private = directory / "evaluator" / f"{label}.json"
        if private.is_file():
            sheet = model.load_sheet(private)
        else:
            sheet = model.draw(stage, label, book, lambda: sm.check(end))
            write(private, sheet)
        count = early_bodies(sheet)
        if not force_early or count >= 5:
            given = sm.stage_packet(sheet, stage, label)
            row = save_case(directory, label, given, sheet, "plant")
            return label, row, ordinal, count
        ordinal += 1


def prepare(directory):
    for sub in ("solver", "evaluator", "graded"):
        (directory / sub).mkdir(parents=True, exist_ok=True)


def baseline(directory, end):
    attempts = {book: [] for book in STAGE1_BOOKS}
    ordinal = dict.fromkeys(STAGE1_BOOKS, 0)
    accepted = {}
    while len(accepted) < len(STAGE1_BOOKS):
        jobs, cases = {}, {}
        for book in STAGE1_BOOKS:
            if book in accepted:
                continue
            label, entry, index, early = get_case(directory, "STAGE1", book, ordinal[book], book in EARLY_BOOKS, end)
            rejected = index - ordinal[book]
            ordinal[book] = index + 1
            given, sheet = load(entry)
            pull = sheet["key"]["moves"][sheet["movers"][1]]
            jobs[book] = Case(directory / "evaluator" / "baseline", label, given, end, "K", pull=pull)
            cases[book] = (label, entry, early, rejected)

        def grade_one(book, saved):
            label, entry, early, rejected = cases[book]
            given, sheet = load(entry)
            pull = sheet["key"]["moves"][sheet["movers"][1]]
            sealed = read(ROOT / verify(saved)["path"])
            grade = model.grade(dict(given, extra_pull=pull), sealed["chosen"], sheet)
            certificate = grade.pop("certificate")
            if certificate:
                path = directory / "graded" / f"{label}-baseline.json"
                write(path, certificate)
                grade["certificate"] = pin(path)
            attempts[book].append(dict(label=label, **grade, complete=saved, early_bodies=early,
                                       early_draw_rejects=rejected, cpu_s=sealed["cpu_s"]))
            if grade["read"]:
                accepted[book] = dict(label=label, **entry)
            checkpoint("STAGE1_BASELINE_PROGRESS", status="RUNNING", accepted=accepted, attempts=attempts)
        run_cases(jobs, end, grade_one)
    rows = [row for history in attempts.values() for row in history]
    checkpoint("STAGE1_BASELINE", status="PASS", attempts=attempts, accepted=len(accepted),
               replacements=len(rows) - len(accepted), timing_rejects=sum(r["early_draw_rejects"] for r in rows),
               cpu_s=sum(r["cpu_s"] for r in rows))
    checkpoint("STAGE1_INPUTS", status="SEALED", cases=accepted)
    return accepted


def assess(given, selected, sheet, directory, label, role):
    result = selected["chosen"]
    if role == "plant":
        true_deck = sheet["key"]["physical"]
        true_move = sheet["key"]["moves"][sheet["movers"][1]]
        grade = model.grade(dict(given, extra_pull=result["pull"]), dict(result, site=given["extra"]), sheet)
        cert = grade.pop("certificate")
        if cert:
            path = directory / "graded" / f"{label}.json"
            write(path, cert)
            grade["certificate"] = pin(path)

        def distances(row):
            return dict(wrong_cards=sum(a != b for a, b in zip(row["deck"], true_deck, strict=True)),
                        **sm.move_distance(row["pull"], true_move))

        history = [dict(tag=row["tag"], score=row["score"], epoch=row["epoch"],
                        cpu_s=row["cpu_s"], **distances(row)) for row in result["trace"]]
        first = next((dict(stage=b["tag"], cpu_s=b["cpu_s"], deck=b["wrong_cards"] > a["wrong_cards"],
                           move=b["edits"] > a["edits"])
                      for a, b in zip(history, history[1:]) if b["score"] < a["score"]
                      and (b["wrong_cards"] > a["wrong_cards"] or b["edits"] > a["edits"])), None)

        def crossover(deck, move):
            return model.reference(given["glyphs"], deck, given["space"], given["space_pull"],
                                   given["extra"], move)[0]

        grade.update(move=sm.move_distance(result["pull"], true_move),
                     first_distance_regression=first, history=history,
                     true_deck_score=crossover(true_deck, result["pull"]),
                     true_move_score=crossover(result["deck"], true_move))
    else:
        ref = model.reference(given["glyphs"], result["deck"], given["space"], given["space_pull"],
                              given["extra"], result["pull"])[0]
        assert ref == result["score"]
        grade = dict(score=ref, keyless=ref > 0 and result["names"] is None,
                     full_budget=selected["cpu_s"] >= CAP - .65, read=False, exact=False)
    return dict(**grade, role=role, cpu_s=selected["cpu_s"], native_totals=result["totals"],
                book=sheet.get("book"), early_bodies=early_bodies(sheet) if role == "plant" else None)


def panel(stage, directory, cases, end):
    jobs, entries = {}, {}
    for book, entry in cases.items():
        given, answer = load(entry)
        label = entry["label"]
        for role, arm in (("joint", "J"), ("control", "C")) if stage == "STAGE1" else (("joint", "J"),):
            key = f"{label}-{role}"
            jobs[key] = Case(directory / "solver", key, given, end, arm, width=answer["sizes"][1] if arm == "C" else 0)
            entries[key] = book, role, entry

    if stage == "STAGE1":
        # Prefer completing the joint arm before running the fixed-move controls
        # so the awake cutoff cannot conceal the primary outcome.
        jobs = dict(sorted(jobs.items(), key=lambda item: entries[item[0]][1] != "joint"))
    else:
        # Keyless cases consume full budgets. Start them while the plants queue.
        jobs = dict(sorted(jobs.items(), key=lambda item: entries[item[0]][2]["role"] == "plant"))

    def progress(label, saved):
        # Per-case sealing preserves completed work at the awake cutoff.
        path = OUT / f"{stage}_OUTPUT_PROGRESS.json"
        rows = read(path) or {}
        rows[label] = saved
        write(path, rows)

    try:
        done = run_cases(jobs, end, progress)
    except TimeoutError:
        done = read(OUT / f"{stage}_OUTPUT_PROGRESS.json") or {}
        checkpoint(f"{stage}_TIME_LIMIT", status="INCOMPLETE",
                   finished=list(done), pending=sorted(set(jobs) - set(done)))
    checkpoint(f"{stage}_SEAL", status="SEALED", outputs=done)
    rows = {}
    for label, spec in done.items():
        book, arm, entry = entries[label]
        given, answer = load(entry)
        chosen = read(ROOT / verify(spec)["path"])
        rows[label] = dict(assess(given, chosen, answer, directory, label, entry["role"]),
                           arm=arm, case=book)
    groups = {arm: sm.summarize(row for row in rows.values() if row["arm"] == arm and row["role"] == "plant")
              for arm in {arm for _, arm, _ in entries.values()}}
    if stage == "STAGE1":
        passed = groups["joint"]["reads"] >= 5 and groups["control"]["reads"] <= 2
    else:
        passed = groups["joint"]["reads"] >= 3 and all(row["keyless"] and row["full_budget"]
                                                      for row in rows.values() if row["role"] != "plant")
    checkpoint(stage, status=("PASS" if passed else "FAIL") if len(done) == len(jobs) else "INCOMPLETE",
               groups=groups, rows=rows, pending=sorted(set(jobs) - set(done)))


def smoke(end):
    compile_joint(end)
    _, given, sheet = archived_case("P-EN1", "residual")
    directory = WORK / "solver-smoke-final"
    prepare(directory)
    jobs = {
        "archived-exact": Case(directory, "archived-exact", given, end, "J", cap=35),
        "archived-fixed-random": Case(directory, "archived-fixed-random", given, end, "C",
                                      width=sheet["sizes"][1], cap=35),
    }
    done = run_cases(jobs, end)
    selected = {name: read(ROOT / verify(spec)["path"]) for name, spec in done.items()}
    grade = assess(given, selected["archived-exact"], sheet, directory, "archived-exact", "plant")
    assert grade["read"] and read(ROOT / grade["certificate"]["path"])["exact_bodies"] == 9
    fixed = selected["archived-fixed-random"]["chosen"]
    assert selected["archived-fixed-random"]["cpu_s"] >= 34.45
    assert all(row["pull"] == fixed["pull"] for row in fixed["trace"])
    checkpoint("SOLVER_SMOKE", status="PASS", correct=grade["correct"], fixed_move=True, outputs=done)


def pilot(end):
    pushed(end)
    directory = WORK / "stage1"
    prepare(directory)
    existing = read(OUT / "STAGE1_INPUTS.json")
    cases = existing["cases"] if existing else baseline(directory, end)
    panel("STAGE1", directory, cases, end)


def gate_inputs(directory, end):
    saved = read(OUT / "P30_INPUTS.json")
    if saved:
        return saved["cases"]
    stage = "P30"
    cases, plants, timing = {}, {}, {}
    for book in model.FRESH:
        label, entry, rejects, early = get_case(directory, stage, book, 0, book in GATE_EARLY_BOOKS, end)
        cases[book] = dict(label=label, **entry)
        plants[label] = load(entry)[1]
        timing[book] = dict(rejects=rejects, early_bodies=early)
    for label, parent in plants.items():
        for attempt in range(4):
            try:
                w4 = w4_control(parent, model.seed(SEED, stage, label, "W4", attempt), lambda: sm.check(end))
                break
            except RuntimeError as error:
                if str(error) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
        else:
            continue
        break
    else:
        raise RuntimeError("The four pinned W4 attempts per plant exhausted")
    shuffled = shuffle_control(parent, model.seed(SEED, stage, label, "shuffle"))
    for role, sheet in (("W4", w4), ("glyph-shuffle", shuffled), ("random-deck", parent)):
        given = sm.stage_packet(parent, stage, label, random=role == "random-deck", glyphs=sheet["glyphs"])
        cases[role] = dict(label=role, **save_case(directory, role, given, sheet, role))
    checkpoint("P30_INPUTS", status="SEALED", cases=cases, timing=timing, controls_parent=label,
               w4_attempt=attempt)
    return cases


def gate(end):
    pushed(end)
    if read(OUT / "STAGE1.json")["status"] != "PASS":
        checkpoint("P30", status="CLOSED", reason="Stage 1 did not pass")
        return
    if (OUT / "P30_EXECUTION.json").exists():
        raise RuntimeError("P30 already started under the frozen protocol")
    directory = WORK / "p30"
    prepare(directory)
    cases = gate_inputs(directory, end)
    remaining = end - awake()
    if remaining < 4200:
        checkpoint("P30", status="SEALED_UNRUN", remaining_awake_s=remaining, reason="Below 70-minute start bar")
        return
    checkpoint("P30_EXECUTION", status="RUNNING", remaining_awake_s=remaining, workers=worker_limit())
    panel("P30", directory, cases, end)


if __name__ == "__main__":
    configure()
    action, = sys.argv[1:]
    {"smoke": smoke, "freeze": freeze, "pilot": pilot, "gate": gate}[action](begin(action.upper()))
