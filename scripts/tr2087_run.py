"""Freeze and run the supplied-site pilot, site sweep, and sealed P26 panel."""

from collections import deque
import os
import subprocess
import sys
import time

from dr2012_model import N, shuffle_control, w4_control
from ft1578_runtime import environment, free_disk, pin, read, verify, write
from tr2087_build import (BR, DA, LEGACY, OUT, PROGRAM, ROOT, SW, VERSION, WORK,
                          awake, begin, check, checkpoint, models, pushed_protocol)
from tr2087_model import (BOOK_INDEX, DEV, FINNISH_BOOK, FRESH, GEOMETRY, ROOT_SEED, cold, draw, grade,
                          load_sheet, packet, seed, wire)

PILOT1_CAP = 1200
SWEEP_CAP = 1800
SHORTLIST = 26
SCOUT_CAP = 12
REPAIR_SITES = 3
W4_TRIES = 4
ACTUAL_CPU_RESERVE = 0.1
SIGNAL_RULE = "At least 1007/1027 matching characters and exact legal replay of all nine bodies."


def files(stage):
    directory = WORK / stage.lower()
    for leaf in ("solver", "evaluator", "graded"):
        (directory / leaf).mkdir(parents=True, exist_ok=True)
    return directory


def freeze(end):
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    paths = sorted((ROOT / "scripts").glob("tr2087_*"))
    dependencies = [ROOT / f"scripts/{name}" for name in
                    ("tm2073_sheets.py", "wm2068_sheets.py", "wc2048_sheets.py", "wl2011_cases.py",
                     "dr2012_model.py", "br2061_entry.hpp", "br2061_escape.hpp", "nd2059_descent.hpp")]
    build = stage0["builds"]
    anchors = [OUT / "START.json", OUT / "STAGE0.json", GEOMETRY, BOOK_INDEX, FINNISH_BOOK,
               BR / "FREEZE.json", SW / "PROTOCOL.json", DA / "FREEZE.json"]
    book_pins = [row["copy"] for row in stage0["book_copies"].values()]
    checkpoint("PROTOCOL", status="FROZEN", solver=VERSION, seed_namespace=ROOT_SEED,
               inputs=dict(family="committed tm2073 two-mover, 83 cards, advance 1, 27 sites",
                           shapes=[9, 1027], widths=[[8, 16], [4, 12]], errors=24, known_letters=0,
                           pilot_books=DEV, gate_books=FRESH),
               score="Exact forced replay with both sites, separated bank of 27 including both sites "
                     "and excluding both emitted-card post-move destinations, plus frozen S word penalties.",
               search="The original K24 conflict ranking, kick draws, descent, and acceptance. "
                      "Conflict ranking keeps its space-only trace. Only S2 determines swap scores. "
                      "After S2=0, run the inherited two-language anneal with the second mover name free.",
               stage1=dict(cpu_s=PILOT1_CAP, required=6, cases=8, baseline="true deck before starts",
                           control="identical scramble and seed, space mover only; frozen br2061-v1"),
               stage2=dict(cpu_s=SWEEP_CAP, required=5, top3_required=6, cases=8),
               gate=dict(name="P26", cpu_s=SWEEP_CAP, required=3, cases=4, min_read=SIGNAL_RULE,
                         controls=["W4", "glyph-shuffle", "random-deck"], controls_keyless=True,
                         w4_attempts_per_parent=W4_TRIES,
                         supply="Only withhold extra site if Stage 2 passes. Otherwise supply both sites."),
               sealing="Freeze rules in Git before drawing. Pin solver-facing packets and separate evaluator "
                       "files before execution. Seal every output before grading against planted names.",
               pins=[*map(pin, (*paths, *dependencies, *anchors)), *build["builds"],
                     *build["models"], *book_pins])


def freeze_sweep(end):
    protocol = pushed_protocol("PROTOCOL", end)
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    checkpoint("SWEEP_PROTOCOL", status="FROZEN", solver=VERSION, cases=8,
               known_letters=0, cpu_s=SWEEP_CAP, shortlist=SHORTLIST, scout_cpu_s=SCOUT_CAP,
               repair_sites=REPAIR_SITES, selection="S2 then ascending site",
               rule="The bank is hidden. Score every legal extra site on the starting deck and "
                    "shortlist the best 26. Run capped descent at each. Rank by final S2 then site. "
                    "Sites outside the shortlist remain below it in initial-score order. Run K24 "
                    "at the highest ranks with an equal share of time remaining per untried rank. "
                    "Name the first score-zero result. Report both ranks. Pass with at least 5/8 "
                    "certified reads and true site in refined top three on at least 6/8.",
               pins=[pin(OUT / "PROTOCOL.json"), pin(OUT / "STAGE1.json"), *protocol["pins"]])


def save_case(directory, label, supplied, sheet, role):
    # No evaluator data or path is sent in the native command or wire packet.
    public = directory / "solver" / f"{label}.json"
    answer = directory / "evaluator" / f"{label}.json"
    write(public, supplied)
    write(answer, sheet)
    return dict(packet=pin(public), answer=pin(answer), role=role)


def cases(stage, omit, end):
    directory = files(stage)
    manifest_path = OUT / f"{stage}_INPUTS.json"
    existing = read(manifest_path)
    if existing is not None:
        assert omit == existing["second_site_withheld"]
        for row in existing["cases"].values():
            verify(row["packet"])
            verify(row["answer"])
        return directory, existing["cases"]
    tags = FRESH if stage == "STAGE3" else DEV
    rows, sheets = {}, {}
    for label in tags:
        check(end)
        sheet = draw(stage, label, label, lambda: check(end))
        sheets[label] = sheet
        print(stage, "sampled", label, "book", sheet["book"], flush=True)
        rows[label] = save_case(directory, label, packet(sheet, stage, label, omit=omit), sheet, "plant")
        if stage == "STAGE1":
            plain_supply = packet(sheet, stage, label, true=True)
            rows[f"{label}-true"] = save_case(directory, f"{label}-true", plain_supply, sheet, "baseline")
            # The deck, input glyphs and search seed are identical to the tr2087 arm.
            supplied = packet(sheet, stage, label, omit=True)
            del supplied["extra_pull"], supplied["sizes"]
            rows[f"{label}-legacy"] = save_case(directory, f"{label}-legacy", supplied, sheet, "legacy")
    if stage == "STAGE3":
        roles, attempts = {}, []
        for label, parent in sheets.items():
            for index in range(W4_TRIES):
                try:
                    w4 = w4_control(parent, seed(ROOT_SEED, stage, label, "W4", index), lambda: check(end))
                    roles["W4"] = w4
                    roles["glyph-shuffle"] = shuffle_control(parent, seed(ROOT_SEED, stage, label, "shuffle"))
                    roles["random-deck"] = parent
                    break
                except RuntimeError as exc:
                    if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                        raise
                    attempts.append([label, index])
            if roles:
                break
        if not roles:
            raise RuntimeError("All predeclared W4 generation attempts exhausted")
        for role, sheet in roles.items():
            control = packet(parent, stage, label, random=role == "random-deck", omit=omit,
                             glyphs=sheet["glyphs"])
            rows[role] = save_case(directory, role, control, sheet, role)
            assert control["deck"] == read(ROOT / rows[label]["packet"]["path"])["deck"] or role == "random-deck"
    else:
        label, attempts = None, []
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BY_HASH", second_site_withheld=omit, cases=rows,
               controls_parent=label, w4_completion_misses=attempts)
    return directory, rows


def parse(output, site, cap, measured, prior, legacy):
    lines = output.read_text().splitlines()
    _, start, stop, moves, tests, ranks, looks, kicks, accepted, lower = lines[0].split()
    _, score, depth, hit_cap = lines[1].split()
    assert lines[2].split()[0] == "deck"
    deck = list(map(int, lines[2].split()[1:]))
    assert sorted(deck) == list(range(N)) and 0 <= int(score) <= int(start)
    names = None
    language_score = None
    for i, line in enumerate(lines[3:], 3):
        if line.startswith("names "):
            _, language, language_score, *sites = line.split()
            names = list(map(int, sites))
        if line.startswith("exact ") and legacy:
            _, _, language, _ = line.split()
            _, _, language_score = lines[i + 1].split()
            names = list(map(int, lines[i + 3].split()))
    assert not names or int(depth) == 1027
    return dict(site=site, arm=prior, initial=int(start), stop=stop, moves=int(moves), trials=int(tests),
                rankings=int(ranks), looks=int(looks), kicks=int(kicks), accepted_kicks=int(accepted),
                lower_kicks=int(lower), score=int(score), depth=int(depth), native_cap=bool(int(hit_cap)),
                deck=deck, names=names, name_model=int(language) if names else None,
                language_score=float(language_score) if names else None, cap_cpu_s=cap, cpu_s=measured)


def trial_stream(supplied, role, cap):
    legacy = role == "legacy"
    if legacy or "extra" in supplied:
        result = yield supplied["deck"], -1 if legacy else supplied["extra"], "K", cap - ACTUAL_CPU_RESERVE
        return dict(chosen=result, ranking=[], shortlist=[], trials=[result], cpu_s=result["cpu_s"])
    t = time.process_time()
    starts = [(cold(supplied, p), p) for p in range(N) if p != supplied["space"]]
    legal = sorted(x for x in starts if x[0] >= 0)
    assert len(legal) >= SHORTLIST
    initial = [p for _, p in legal]
    initial_scores = {p: score for score, p in legal}
    scout = {}
    spent = time.process_time() - t
    screen_cpu = spent
    trials = []
    for p in initial[:SHORTLIST]:
        result = yield supplied["deck"], p, "A", SCOUT_CAP
        scout[p] = result
        spent += result["cpu_s"]
        trials.append(result)
    ranking = sorted(scout, key=lambda p: (scout[p]["score"], p)) + initial[SHORTLIST:]
    chosen = scout[ranking[0]]
    for i, p in enumerate(ranking[:REPAIR_SITES]):
        available = (cap - spent - 2.0) / (REPAIR_SITES - i)
        if available <= 0:
            break
        result = yield scout[p]["deck"], p, "K", available
        spent += result["cpu_s"]
        trials.append(result)
        if (result["score"], not result["names"]) < (chosen["score"], not chosen["names"]):
            chosen = result
        if result["score"] == 0:
            break
    return dict(chosen=chosen, ranking=ranking, shortlist=initial[:SHORTLIST], initial=initial,
                pre_scout_scores=initial_scores, scout_scores={p: row["score"] for p, row in scout.items()},
                scout_cpu_s=screen_cpu, trials=trials, cpu_s=spent)


class Run:
    def __init__(self, directory, label, row, cap):
        self.folder = directory / "solver" / label
        self.folder.mkdir(exist_ok=True)
        self.label, self.cap = label, cap
        self.supplied = read(ROOT / verify(row["packet"])["path"])
        self.legacy = row["role"] == "legacy"
        self.stream = trial_stream(self.supplied, row["role"], cap)
        self.count = 0
        self.process = None
        self.completed = read(self.folder / "COMPLETE.json")
        if self.completed is None:
            self.request = next(self.stream)
        else:
            self.verify_completed()

    def verify_completed(self):
        for trial in self.completed["trials"]:
            verify(trial["input"])
            verify(trial["output"])
            verify(trial["stderr"])

    def next_request(self, end):
        while self.completed is None:
            check(end)
            self.count += 1
            deck, site, arm, cap = self.request
            self.paths = {suffix: self.folder / f"{self.count:03d}.{suffix}"
                          for suffix in ("in", "out", "log", "json")}
            past = read(self.paths["json"])
            if past is not None:
                assert past["site"] == site and past["arm"] == arm
                for field in ("input", "output", "stderr"):
                    verify(past[field])
                original = (ROOT / past["input"]["path"]).read_text()
                proposed = wire(self.supplied, deck, site, arm, cap, end, self.legacy)
                assert original.split()[5:] == proposed.split()[5:]
                self.accept(past)
                continue
            self.launch(deck, site, arm, cap, end)
            break

    def launch(self, deck, site, arm, cap, end):
        free_disk()
        binary = LEGACY if self.legacy else PROGRAM
        argv = [str(binary), *map(str, models())]
        self.paths["in"].write_text(wire(self.supplied, deck, site, arm, cap, end, self.legacy))
        with (self.paths["in"].open("rb") as infile, self.paths["out"].open("wb") as outfile,
              self.paths["log"].open("wb") as error):
            self.process = subprocess.Popen(argv, stdin=infile, stdout=outfile, stderr=error, cwd=self.folder)

    def poll(self):
        if self.process is None:
            return
        pid, status, usage = os.wait4(self.process.pid, os.WNOHANG)
        if not pid:
            return
        self.process.returncode = os.waitstatus_to_exitcode(status)
        code = self.process.returncode
        self.process = None
        if code:
            raise RuntimeError(f"Reader failed on {self.label}: {self.paths['log'].read_text()}")
        _, site, arm, cap = self.request
        measured = usage.ru_utime + usage.ru_stime
        trial = parse(self.paths["out"], site, cap, measured, arm, self.legacy)
        trial.update(input=pin(self.paths["in"]), output=pin(self.paths["out"]), stderr=pin(self.paths["log"]))
        write(self.paths["json"], trial)
        self.accept(trial)

    def accept(self, trial):
        try:
            self.request = self.stream.send(trial)
        except StopIteration as done:
            self.completed = done.value
            assert self.completed["cpu_s"] <= self.cap
            write(self.folder / "COMPLETE.json", self.completed)
            print("Completed", self.label, "score", self.completed["chosen"]["score"],
                  "CPU s", round(self.completed["cpu_s"], 3), flush=True)

    def terminate(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()


def group(directory, rows, cap, end):
    pending = deque(rows)
    active = {}
    finished = {}
    try:
        while pending or active:
            for label, worker in list(active.items()):
                worker.poll()
                if worker.completed is None and worker.process is None:
                    worker.next_request(end)
                if worker.completed is not None:
                    finished[label] = pin(worker.folder / "COMPLETE.json")
                    del active[label]
            check(end)
            while pending and len(active) < 2:
                label = pending.popleft()
                worker = Run(directory, label, rows[label], cap)
                active[label] = worker
                worker.next_request(end)
            if active:
                time.sleep(.2)
    finally:
        for worker in active.values():
            worker.terminate()
    return finished


def assess(stage, directory, entries, completed):
    # Evaluate only after all output bundles, including every native output,
    # have been written and hashed by the controller.
    seal_label = f"{stage}_SEAL"
    checkpoint(seal_label, status="SEALED", results=completed)
    rows = {}
    for label, sealed in completed.items():
        info = entries[label]
        supplies = read(ROOT / verify(info["packet"])["path"])
        output = read(ROOT / verify(sealed)["path"])
        for trial in output["trials"]:
            verify(trial["input"])
            verify(trial["output"])
        sheet = load_sheet(ROOT / verify(info["answer"])["path"])
        result = output["chosen"]
        role = info["role"]
        rank = shortlist_rank = None
        if role in ("plant", "legacy", "baseline"):
            checked = grade(supplies, result, sheet, legacy=role == "legacy")
            actual = sheet["key"]["sites"][sheet["movers"][1]]
            if output["ranking"]:
                rank = output["ranking"].index(actual) + 1 if actual in output["ranking"] else None
                shortlist_rank = output["initial"].index(actual) + 1 if actual in output["initial"] else None
        else:
            # Random starts have a real parent key, but the negative only passes
            # if the search produces no zero-score deck at any tested site.
            from tr2087_model import reference
            score, _, _ = reference(supplies["glyphs"], result["deck"], supplies["space"],
                                    supplies["space_pull"], result["site"], supplies["extra_pull"])
            assert score == result["score"]
            actual = None
            checked = dict(score=score, correct=None, read=False, exact=False, certificate=None)
            checked["keyless"] = all(row["score"] > 0 and row["names"] is None for row in output["trials"])
        certificate = checked.pop("certificate")
        full = directory / "graded" / f"{label}.json"
        write(full, dict(**checked, certificate=certificate, selected_deck=result["deck"]))
        rows[label] = dict(**checked, role=role, cpu_s=round(output["cpu_s"], 6), chosen_site=result["site"],
                           true_site=actual, true_site_rank=rank, true_site_initial_rank=shortlist_rank,
                           starts_score=result["initial"], kicked=result["kicks"], swaps=result["moves"],
                           named=bool(result["names"]), score_zero_trials=sum(t["score"] == 0 for t in output["trials"]),
                           final=pin(full), book=sheet.get("book"), mover_fires=sheet.get("fires"))
    return rows


def summarize(rows):
    return dict(n=len(rows), reads=sum(r["read"] for r in rows), exact=sum(r["exact"] for r in rows),
                zero=sum(r["score"] == 0 for r in rows), named=sum(r["named"] for r in rows),
                cpu_s=round(sum(r["cpu_s"] for r in rows), 3))


def run(stage, end):
    protocol = pushed_protocol("PROTOCOL", end)
    assert protocol["solver"] == VERSION
    omit = stage == "STAGE2"
    if omit:
        pushed_protocol("SWEEP_PROTOCOL", end)
    if stage == "STAGE3":
        s2 = read(OUT / "STAGE2.json")
        assert s2["status"] in ("PASS", "FAIL")
        pushed_protocol("GATE_PROTOCOL", end)
        omit = s2["status"] == "PASS"
    directory, entries = cases(stage, omit, end)
    cap = PILOT1_CAP if stage == "STAGE1" else SWEEP_CAP
    if stage == "STAGE1":
        base = {label: row for label, row in entries.items() if row["role"] == "baseline"}
        baseline = group(directory, base, cap, end)
        baseline_outputs = {label: read(ROOT / verify(seal)["path"]) for label, seal in baseline.items()}
        assert all(output["chosen"]["score"] == 0 for output in baseline_outputs.values())
        checkpoint("STAGE1_BASELINE", status="PASS", zero=len(baseline_outputs), results=baseline,
                   cpu_s=round(sum(output["cpu_s"] for output in baseline_outputs.values()), 3))
        # Start all repair trials ahead of the full-cap control arm. The
        # independent arm still gets the same cap, input deck, and seed.
        tasks = {label: row for label, row in entries.items() if row["role"] == "plant"}
        tasks.update({label: row for label, row in entries.items() if row["role"] == "legacy"})
        searched = group(directory, tasks, cap, end)
        completed = {**baseline, **searched}
    else:
        completed = group(directory, entries, cap, end)
    rows = assess(stage, directory, entries, completed)
    groups = {role: summarize([r for r in rows.values() if r["role"] == role])
              for role in sorted({r["role"] for r in rows.values()})}
    reads = groups["plant"]["reads"]
    ranks = [r["true_site_rank"] for r in rows.values() if r["role"] == "plant"]
    top3 = sum(rank is not None and rank <= 3 for rank in ranks)
    clean = all(row.get("keyless", True) for row in rows.values())
    passed = (reads >= 6 if stage == "STAGE1" else reads >= 5 and top3 >= 6 if stage == "STAGE2"
              else reads >= 3 and clean)
    checkpoint(stage, status="PASS" if passed else "FAIL", groups=groups, rows=rows,
               second_site_withheld=omit, true_site_ranks=ranks, in_top_three=top3,
               controls_keyless=clean if stage == "STAGE3" else None)


def freeze_gate(end):
    first = pushed_protocol("PROTOCOL", end)
    second = pushed_protocol("SWEEP_PROTOCOL", end)
    result = read(OUT / "STAGE2.json")
    assert result["status"] in ("PASS", "FAIL")
    omit = result["status"] == "PASS"
    checkpoint("GATE_PROTOCOL", status="FROZEN", gate="P26", second_site_withheld=omit,
               cap_cpu_s=SWEEP_CAP, books=FRESH, required_reads=3, rule=SIGNAL_RULE,
               pins=[pin(OUT / f"{name}.json") for name in ("PROTOCOL", "SWEEP_PROTOCOL", "STAGE2")]
               + list({p["path"]: p for p in first["pins"] + second["pins"]}.values()))


def main():
    environment(WORK / "tmp")
    action, = sys.argv[1:]
    end = begin(action.upper())
    try:
        if action == "freeze":
            freeze(end)
        elif action == "sweep_protocol":
            freeze_sweep(end)
        elif action == "gate_protocol":
            freeze_gate(end)
        elif action.upper() in {"STAGE1", "STAGE2", "STAGE3"}:
            run(action.upper(), end)
        else:
            raise ValueError(action)
    except Exception as exc:
        checkpoint(f"{action.upper()}_INTERRUPTION", status="INTERRUPTED", error=repr(exc))
        raise


if __name__ == "__main__":
    main()
