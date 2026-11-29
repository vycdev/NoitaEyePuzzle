"""Frozen pilot runner for second-move inference on synthetic sheets."""

import os
import subprocess
import sys
import time

from dh2050_build import FLAGS
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N
from ft1578_runtime import environment, free_disk, interruptible, verify, write
import tr2087_build as old_build
import tr2087_model as model
import tr2087_run as old_run
from sm2092_intake import configure
from sm2092_runtime import (ARCHIVE, BUILD, OUT, PROGRAM, ROOT, SEED, WORK,
                            awake, begin, check, checkpoint, manifest, pin, read)

STAGE1_CAP = 900
CASE_ARMS = {"residual": "S", "random": "R", "random-true-size": "T"}
NO_SCORE = (2**31 - 1) // 4


def setup():
    environment(WORK / "tmp")
    interruptible()
    configure()
    model.ROOT_SEED = SEED


def build_solver(end):
    check(end)
    free_disk()
    BUILD.mkdir(parents=True, exist_ok=True)
    cmd = [*FLAGS, str(ROOT / "scripts/sm2092_v1.cpp"), "-o", str(PROGRAM)]
    subprocess.run(cmd, check=True, timeout=min(120, end - awake()))
    return pin(PROGRAM)


def wire(packet, arm, budget, end, size=0, n=N, readers=27, word=20):
    header = [arm, budget, end, packet["seed"], size, n, readers, word,
              len(packet["glyphs"]), packet["space"], packet["extra"]]
    rows = [header, packet["deck"], packet["space_pull"],
            *([len(body), *body] for body in packet["glyphs"])]
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def invert(row):
    inverse = list(range(len(row)))
    for q, p in enumerate(row):
        inverse[p] = q
    return inverse


def move_distance(candidate, truth):
    inv = invert(truth)
    unseen = set(range(len(truth)))
    swaps = 0
    while unseen:
        p = unseen.pop()
        q = inv[candidate[p]]
        while q != p:
            unseen.remove(q)
            q = inv[candidate[q]]
            swaps += 1
    a, b = model.pull_support(candidate), model.pull_support(truth)
    return dict(edits=swaps, changed_slots=sum(p != q for p, q in zip(candidate, truth, strict=True)),
                overlap=len(a & b), support=len(a), true_support=len(b))


def parse_search(output):
    rows = {}
    for line in output.splitlines():
        tag, *fields = line.split()
        values = list(map(int, fields)) if tag != "cpu" else [float(fields[0])]
        if tag == "residual":
            keys = ("space_only_score", "contradiction_cells", "early_contradictions", "windows",
                    "locked_prefix_sites", "prefix_compatible")
            rows[tag] = dict(zip(keys, values, strict=True))
        elif tag == "beam":
            rows.setdefault("beams", []).append(dict(zip(("width", "order", "depth"), values, strict=True)))
        elif tag == "seed":
            size, score, depth, restarts, *push = values
            pull = invert(push)
            assert len(pull) == N and sorted(push) == list(range(N)) and len(model.pull_support(pull)) == size
            rows.setdefault("seeds", {})[str(size)] = dict(score=score, depth=depth, pull=pull, restarts=restarts)
        elif tag == "final":
            score, depth, restarts, accepted, trials, capped, *push = values
            assert len(push) == N and sorted(push) == list(range(N))
            rows.update(score=score, depth=depth, descents=restarts, accepted=accepted, trials=trials,
                        capped=bool(capped), pull=invert(push))
        elif tag == "cpu":
            rows["reported_cpu_s"] = values[0]
        else:
            raise ValueError(f"Unknown native receipt row {tag}")
    assert rows["score"] <= min(seed["score"] for seed in rows["seeds"].values())
    return rows


def native(argv, data, folder, name, end):
    check(end)
    free_disk()
    folder.mkdir(parents=True, exist_ok=True)
    inp, out, err = (folder / f"{name}.{suffix}" for suffix in ("in", "out", "log"))
    inp.write_text(data)
    with inp.open("rb") as source, out.open("wb") as output, err.open("wb") as error:
        process = subprocess.Popen(argv, stdin=source, stdout=output, stderr=error, cwd=folder)
    try:
        while True:
            pid, status, usage = os.wait4(process.pid, os.WNOHANG)
            if pid:
                process.returncode = os.waitstatus_to_exitcode(status)
                break
            check(end)
            time.sleep(.12)
    finally:
        if process.returncode is None:
            process.kill()
            process.wait()
    if process.returncode:
        raise RuntimeError(f"Native process failed for {name}: {err.read_text()}")
    timed = dict(cpu_s=usage.ru_utime + usage.ru_stime, input=pin(inp), output=pin(out), stderr=pin(err))
    return out, timed


def repair(packet, deck, pull, seed, folder, name, cap, end, arm="K"):
    given = dict(packet, extra_pull=pull, seed=seed)
    data = model.wire(given, deck, given["extra"], arm, cap, end)
    argv = [str(old_build.PROGRAM), *map(str, old_build.models())]
    out, timing = native(argv, data, folder, name, end)
    parsed = old_run.parse(out, given["extra"], cap, timing["cpu_s"], arm, False)
    parsed.update(timing)
    return parsed


def move_search(packet, arm, folder, name, cap, end, size=0):
    out, timing = native([str(PROGRAM)], wire(packet, arm, cap, end, size), folder, name, end)
    rows = parse_search(out.read_text())
    rows.update(timing)
    return rows


def stage_packet(sheet, stage, label, **options):
    packet = model.packet(sheet, stage, label, **options)
    del packet["extra_pull"]
    assert packet.pop("sizes")[0] == len(model.pull_support(packet["space_pull"]))
    return dict(packet, m1=len(model.pull_support(packet["space_pull"])), advance=1)


def draw(stage, end):
    directory = WORK / stage.lower()
    for leaf in ("solver", "evaluator", "graded"):
        (directory / leaf).mkdir(parents=True, exist_ok=True)
    path = OUT / f"{stage}_INPUTS.json"
    if path.is_file():
        cases = read(path)["cases"]
        for row in cases.values():
            verify(row["packet"])
            verify(row["answer"])
        return directory, cases
    cases = {}
    for tag in model.DEV:
        check(end)
        sheet = model.draw(stage, tag, tag, lambda: check(end))
        given = stage_packet(sheet, stage, tag, true=stage == "STAGE1")
        cases[tag] = old_run.save_case(directory, tag, given, sheet, "plant")
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BY_HASH", cases=cases)
    return directory, cases


def baseline(directory, cases, end):
    saved = read(OUT / "STAGE1_BASELINE.json")
    if saved is not None:
        assert saved["status"] == "PASS"
        for item in saved["rows"].values():
            verify(item["output"])
        return
    rows = {}
    for tag, row in cases.items():
        given = read(ROOT / verify(row["packet"])["path"])
        # The supplied-key check is separate from the move-withheld arms.
        sheet = model.load_sheet(ROOT / verify(row["answer"])["path"])
        extra = sheet["key"]["moves"][sheet["movers"][1]]
        leaf = directory / "evaluator" / "baseline" / tag
        result = repair(given, given["deck"], extra, given["seed"], leaf, "true-move",
                        STAGE1_CAP - 0.2, end, arm="A")
        assert result["score"] == 0 and result["depth"] == CELLS and result["cpu_s"] < STAGE1_CAP
        assert model.tm.verify_replay(sheet["key"], sheet["plain"], given["glyphs"]) == LENGTHS
        rows[tag] = dict(score=result["score"], exact_bodies=len(LENGTHS), cpu_s=result["cpu_s"],
                         input=result["input"], output=result["output"])
    checkpoint("STAGE1_BASELINE", status="PASS", rows=rows, cpu_s=sum(r["cpu_s"] for r in rows.values()))


def stage1_output(given, folder, arm, end, size=0):
    existing = read(folder / "COMPLETE.json")
    if existing is not None:
        for trial in existing["runs"]:
            for key in ("input", "output", "stderr"):
                verify(trial[key])
        return pin(folder / "COMPLETE.json")
    search = move_search(given, arm, folder, "search", STAGE1_CAP - .4, end, size=size)
    chosen = dict(deck=given["deck"], score=search["score"], pull=search["pull"], names=None)
    runs = [search]
    budget = STAGE1_CAP - .15 - search["cpu_s"]
    if chosen["score"] == 0 and budget > .15:
        result = repair(given, given["deck"], chosen["pull"], given["seed"], folder, "naming", budget,
                        end)
        assert result["score"] == 0 and result["deck"] == given["deck"]
        chosen["names"] = result["names"]
        runs.append(result)
    used = sum(run["cpu_s"] for run in runs)
    assert used <= STAGE1_CAP
    path = folder / "COMPLETE.json"
    write(path, dict(chosen=chosen, moves=search, runs=runs, cpu_s=used))
    print(folder.parent.name, folder.name, chosen["score"], round(used, 3), flush=True)
    return pin(path)


def grade_case(given, sealed, sheet):
    chosen = sealed["chosen"]
    expected = sheet["key"]["moves"][sheet["movers"][1]]
    native_result = dict(chosen, site=given["extra"])
    graded = model.grade(dict(given, extra_pull=chosen["pull"]), native_result, sheet)
    graded.update(cpu_s=sealed["cpu_s"], final_move=move_distance(chosen["pull"], expected))
    if "moves" in sealed:
        search = sealed["moves"]
        seeds = search["seeds"]
        _, selected = min(seeds.items(), key=lambda item: (item[1]["score"], -item[1]["depth"], invert(item[1]["pull"])))
        by_size = seeds.get(str(len(model.pull_support(expected))))
        graded.update(descents=search["descents"], exact_score_trials=search["trials"],
                      seed_best_score=selected["score"], seed_best_depth=selected["depth"],
                      seed_best=move_distance(selected["pull"], expected),
                      seed_true_width=move_distance(by_size["pull"], expected) if by_size else None,
                      seed_true_width_score=by_size["score"] if by_size else None,
                      residual=search.get("residual"), beams=search.get("beams"),
                      final_matches_plant=chosen["pull"] == expected)
    return graded


def stage1(end):
    pushed("PROTOCOL", end)
    directory, cases = draw("STAGE1", end)
    baseline(directory, cases, end)
    outputs = {}
    for tag, row in cases.items():
        given = read(ROOT / verify(row["packet"])["path"])
        for label, arm in CASE_ARMS.items():
            size = 0
            if arm == "T":
                answer = model.load_sheet(ROOT / verify(row["answer"])["path"])
                size = answer["sizes"][1]
            leaf = directory / "solver" / tag / label
            outputs[f"{tag}/{label}"] = stage1_output(given, leaf, arm, end, size)
    checkpoint("STAGE1_SEAL", status="SEALED", outputs=outputs)

    rows = {arm: {} for arm in CASE_ARMS}
    for tag, row in cases.items():
        given = read(ROOT / verify(row["packet"])["path"])
        sheet = model.load_sheet(ROOT / verify(row["answer"])["path"])
        for arm in CASE_ARMS:
            sealed = read(ROOT / verify(outputs[f"{tag}/{arm}"])["path"])
            graded = grade_case(given, sealed, sheet)
            certificate = graded.pop("certificate")
            path = directory / "graded" / f"{tag}-{arm}.json"
            write(path, dict(**graded, certificate=certificate))
            rows[arm][tag] = dict(graded, certificate_file=pin(path) if certificate else None,
                                  book=sheet["book"], m2=sheet["sizes"][1], fires=sheet["fires"][1])
    groups = {role: summarize(arm.values()) for role, arm in rows.items()}
    counts = {label: group["reads"] for label, group in groups.items()}
    passed = counts["residual"] >= 6 and all(counts["residual"] - counts[arm] >= 3
                                            for arm in ("random", "random-true-size"))
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", groups=groups, rows=rows)


def summarize(rows):
    rows = list(rows)
    return dict(cases=len(rows), reads=sum(row["read"] for row in rows),
                score_zero=sum(row["score"] == 0 for row in rows),
                exact=sum(row.get("exact", False) for row in rows),
                cpu_s=round(sum(row["cpu_s"] for row in rows), 6))


def pushed(label, end):
    path = OUT / f"{label}.json"
    remote = old_build.git("show", f"origin/main:{path.relative_to(ROOT)}", end=end)
    if remote != path.read_text().strip():
        raise RuntimeError(f"{label} differs from the last pushed origin/main")
    frozen = read(path)
    for spec in frozen["pins"]:
        verify(spec)
    return frozen


def freeze(end):
    stage0 = read(OUT / "STAGE0_CHECKS.json")
    toys = read(OUT / "TOYS.json")
    assert stage0["status"] == toys["status"] == "PASS"
    p26 = read(OUT / "P26.json")
    assert p26["status"] in ("PASS", "FAIL")
    source = ("sm2092_v1.cpp", "sm2092_seed.hpp", "sm2092_runtime.py", "sm2092_run.py",
              "sm2092_intake.py", "sm2092_check.py", "tr2087_score.hpp", "tr2087_run.py",
              "tr2087_model.py", "tr2087_build.py", "tm2073_sheets.py", "wm2068_sheets.py",
              "wc2048_sheets.py", "dr2012_model.py", "wl2011_cases.py", "ft1578_runtime.py")
    paths = [*(ROOT / "scripts" / name for name in source), OUT / "START.json",
             OUT / "STAGE0_CHECKS.json", OUT / "P26.json", OUT / "TOYS.json", PROGRAM,
             model.GEOMETRY, model.BOOK_INDEX, model.FINNISH_BOOK, ARCHIVE / "PROTOCOL.json"]
    checkpoint("PROTOCOL", status="FROZEN", solver="sm2092-v1", seed_namespace=SEED,
               family="tm2073 two-mover Separator, 83 cards, advance 1, spaces and one other letter move",
               known_letters=0, supplied=["deck", "space pull", "m1", "space site", "second site", "advance"],
               widths=[4, 12], new_cases=8, books=model.DEV, maximum_cpu_s_per_arm=STAGE1_CAP,
               baseline="True move and exact deck first, independent nine-body replay",
               seed="Replay space only. Anchor the two sites in the residual bank. Back-project the "
                    "first post-extra conflict windows through the shadow space schedule. Weight each "
                    "directed displacement. Extend partial mappings in a bounded, bank-constrained "
                    "prefix beam where the clean prefixes fit. Complete legal starts at every width.",
               search="Same exact S2 descent from every arm's starts, with fixed-width destination "
                      "swaps and support substitutions. Up to 72 trajectories, 18 sweeps each. "
                      "Score zero stops later restarts after the first sweep across widths. "
                      "The frozen reader names the winning key.",
               controls=dict(random="Eight random starts each width 4 through 12, ranked by S2",
                             random_true_size="72 random starts of supplied planted width, ranked by S2"),
               rule=dict(min_characters=MIN_CORRECT, bodies=len(LENGTHS), required=6, margin_over_each_control=3),
               sealing="Only packets and the declared positive/control inputs enter native processes. "
                       "All 24 outputs are pinned before case grades or distances are computed.",
               pins=[*manifest(paths), *stage0["frozen_builds"].values(), *stage0["build"]["models"],
                     *(row["copy"] for row in stage0["books"].values())])


if __name__ == "__main__":
    setup()
    actions = {"build": build_solver, "freeze": freeze, "stage1": stage1}
    action, = sys.argv[1:]
    try:
        actions[action](begin(action.upper()))
    except Exception as error:
        checkpoint(f"{action.upper()}_ERROR", status="ERROR", error=repr(error))
        raise
