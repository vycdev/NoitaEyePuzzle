"""Replay, freeze and run the step 1997 synthetic Separator16 schedules."""

from argparse import ArgumentParser
from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random, SystemRandom
import shutil
import subprocess
from statistics import median
from time import sleep

from bc1958_run import PRACTICE, SITEHIT, command, pushed_commit, wire, zero_ranks
from cc1976_followup import FRESH_LABELS
from cc1976_run import check_witness, crib_case, explicit_clues, frozen_prior
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

from ra1941_practice import (
    A, FRAME, N, WIDTH, encode, key, packet, parse_body, practice_recipe, prefix_lengths, tokens, witness,
)
from sf1965_run import agreement
from sr1994_diagnose import plant_choices
from ss1992_panels import shuffle_repeats

OUT = ROOT / "results/spaceorder_1997_20261128"
WORK = OUT / "generated"
ARCHIVE = ROOT / "results/siteround_1994_20261128"
TOYS = ROOT / "results/spaces12_1992_20261128"
HARD = 10_800
TRUE_CAP = 600
WRONG_CAP = 120
ROUND_CAP = 2400
TRACE = WORK / "archive/cc1992-v1-site-trace"
BASELINE = WORK / "archive/cc1992-v1"
BINARY = WORK / "so1997-v1"
PATCH = ROOT / "scripts/so1997_order.patch"
OPTIONS = {"LDS": ("lds",), "Luby": ("random", "19971128", "128")}
PRIOR = ROOT / "results/cribcontent_1976_20261128"
DEV = {"EN1": 14, "FI1": 21}
REFERENCE_EN = 209.23
SEED_ROLES = ("source", "bank", "move", "shuffle", "wrong_sites")
ROUND_FIRST_CPU = 1
COMPILER_FLAGS = ("-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")


def clock():
    now = awake()
    return dict(utc=utc(), awake=now, elapsed_awake=round(now - read(OUT / "CLOCK.json")["awake"], 3),
                free_bytes=shutil.disk_usage(ROOT).free)


def begin(stage, limit=None):
    stamp = clock()
    deadline = read(OUT / "CLOCK.json")["awake"] + (HARD - 180 if limit is None else limit)
    if stamp["awake"] >= deadline:
        raise TimeoutError(f"{stage} awake deadline")
    free_disk()
    write(OUT / f"{stage}_START.json", stamp | {"deadline_awake": deadline})
    return deadline


def checkpoint(stage, status, **fields):
    write(OUT / f"{stage}.json", dict(status=status, checkpoint=clock(), **fields))
    print(f"{utc()} {stage} {status}", flush=True)


def local_copy(spec, destination):
    source = ROOT / verify(spec)["path"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    return verify(spec, destination)


def paths_for(group, tag):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    return {role: folder / filename for role, filename in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}


def launch(binary, paths, cap, end, options=(), key_limit=0, node_cap=None):
    env = os.environ.copy()
    env.pop("SS1992_PAIR_TABLE", None)
    env.pop("SO1997_NODE_CAP", None)
    if node_cap is not None:
        env["SO1997_NODE_CAP"] = str(node_cap)
    args = command(binary, paths, cap, end)
    args[-1] = str(key_limit)
    with paths["errors"].open("w") as errors:
        return subprocess.Popen([*args, *options], cwd=ROOT, env=env, stderr=errors)


def stop_child(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def execute(binary, paths, cap, end, options=(), key_limit=0, node_cap=None):
    child = launch(binary, paths, cap, end, options, key_limit, node_cap)
    try:
        if child.wait(timeout=max(1, end - awake() + 3)):
            raise RuntimeError(paths["errors"].read_text())
    finally:
        stop_child(child)
    return read(paths["receipt"])


def save_case(paths, case):
    write(paths["input"], case)
    wire(paths["wire"], case, zero_ranks(case))


def with_site(case, site):
    assert case["sites"][-1] == -1
    return case | {"sites": case["sites"][:-1] + [site]}


def build(end):
    folder = WORK / "build"
    pins = read(OUT / "STAGE0.json")["copied"]
    src = folder / "order.cpp"
    local_copy(pins["source"], src)
    header = folder / "ss1992_paths.hpp"
    local_copy(pins["header"], header)
    with PATCH.open("rb") as stream:
        subprocess.run(["patch", "-s", str(src)], stdin=stream, cwd=folder,
                       check=True, timeout=min(30, end - awake()))
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    subprocess.run(["clang++", *COMPILER_FLAGS, str(src), "-o", str(BINARY)], cwd=ROOT,
                   check=True, timeout=min(90, end - awake()))
    return dict(compiler=compiler, flags=COMPILER_FLAGS, patch=pin(PATCH),
                source=pin(src), header=pin(header), binary=pin(BINARY))


def intake(started_utc):
    started = datetime.fromisoformat(started_utc)
    elapsed = max(0, (datetime.now(timezone.utc) - started).total_seconds())
    assert not (OUT / "CLOCK.json").exists()
    write(OUT / "CLOCK.json", dict(utc=started.isoformat(), recorded_utc=utc(),
          awake=awake() - elapsed, hard_awake_seconds=HARD, free_bytes=free_disk()))
    begin("STAGE0", 1200)
    try:
        build = read(ARCHIVE / "TRACE_ORACLE.json")["build"]
        copied = {role: local_copy(build[role], WORK / "archive" / Path(build[role]["path"]).name)
                  for role in ("binary", "source", "header")}
        for role in ("base", "patch"):
            verify(build[role])
        copied["baseline"] = local_copy(read(ARCHIVE / "STAGE0.json")["binary"], BASELINE)
        for binary in (TRACE, BASELINE):
            binary.chmod(0o755)
        plan = read(ARCHIVE / "PILOT_PLAN.json")
        sealed = read(ARCHIVE / "STAGE1_SEALED.json")["outputs"]
        dev = {}
        for row in plan["cases"]:
            if row["wrong"]:
                continue
            label = row["deck"]
            paths = paths_for("dev-inputs", label)
            dev[label] = {role: local_copy(spec, paths[role]) for role, spec in row["inputs"].items()}
        paths = paths_for("intake", "EN1")
        for role, spec in dev["EN1"].items():
            local_copy(spec, paths[role])
        for role in ("keys", "receipt"):
            copied[f"EN1_{role}"] = local_copy(sealed["EN1-true"][role], paths[role])
        case, key, receipt = (read(paths[role]) for role in ("input", "keys", "receipt"))
        assert case["sites"][-1] == key["sites"][-1] == 14
        assert receipt["nodes"] == 9560 and receipt["mechanical_keys"] == 1
        check_witness(case, key, set())
        characters = sum(map(len, key["plaintext"]))
        assert len(key["plaintext"]) == 9 and characters == 1027
        assert clock()["elapsed_awake"] < 1200
        checkpoint("STAGE0", "PASS", copied=copied, dev_inputs=dev, site=14,
                   messages_reencrypted=9, characters=characters,
                   archived_nodes=receipt["nodes"], archived_cpu=receipt["first_key_cpu_seconds"])
    except Exception as error:
        checkpoint("STAGE0", "FAIL", error=f"{type(error).__name__}: {error}")
        raise


def fresh_sources():
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    sources = {}
    for label in FRESH_LABELS:
        book = books[label]
        path = SITEHIT / "generated" / f"pg{book['id']}.txt"
        try:
            sources[label] = verify(book["raw"], path)
        except FileNotFoundError:
            # Keep the archived pin. On a passing pilot the input stage can
            # restore the public source under this step's own generated area.
            sources[label] = book["raw"]
    return sources


def fresh_seeds():
    previous = (read(PRIOR / "FRESH_SEEDS.json")["seeds"], read(TOYS / "FREEZE.json")["fresh_seeds"])
    used = {value for panel in previous for bundle in panel.values() for value in bundle.values()}
    rng = SystemRandom()
    bundles = {}
    for label in FRESH_LABELS:
        bundle = bundles[label] = {}
        for role in SEED_ROLES:
            value = rng.getrandbits(64)
            while value in used:
                value = rng.getrandbits(64)
            bundle[role] = value
            used.add(value)
    return bundles


def freeze():
    begin("STAGE1_FREEZE")
    assert not (OUT / "START.json").exists()
    oracle = read(OUT / "ORACLE.json")
    assert oracle["status"] == "PASS"
    verify(oracle["build"]["binary"], BINARY)
    stage0 = read(OUT / "STAGE0.json")
    baseline = stage0["copied"]["baseline"]
    verify(baseline, BASELINE)
    prior = frozen_prior()
    controls = read(TOYS / "FREEZE.json")["stage2_inputs"]["EN1-W4"]
    w4 = {role: controls[role] for role in ("input", "wire")}
    for spec in w4.values():
        verify(spec)
    script_names = ("so1997_run.py", "so1997_oracle.py", "so1997_round.py", "so1997_order.patch",
                    "ft1578_runtime.py", "cc1976_run.py", "cc1976_followup.py", "ss1992_panels.py",
                    "sr1994_diagnose.py", "sf1965_run.py", "bc1958_run.py", "bi1954_run.py",
                    "ra1941_practice.py", "ra1941_model.py", "ra1941_sources.py",
                    "cz1760_packets.py", "nj1775_run.py")
    files = [pin(ROOT / "scripts" / name) for name in script_names]
    files += [pin(path) for path in (OUT / "CLOCK.json", OUT / "STAGE0.json", OUT / "ORACLE.json",
             ROOT / FRAME, PRACTICE / "PRACTICE_FREEZE.json", SITEHIT / "STAGE0.json",
             PRIOR / "FRESH_SEEDS.json", TOYS / "FREEZE.json", ARCHIVE / "STAGE1.json",
             ARCHIVE / "DIAGNOSTICS.json")]
    start = dict(
        clock=read(OUT / "CLOCK.json"), solver="so1997-v1 on cc1992-v1-site-trace",
        synthetic_only=True, k=12, distinct_crib_cells=39, workers=2, unit="process CPU seconds",
        supplied=["space move", "space site (except the round-robin)", "spaces in the 12-cell crib"],
        rank_scores="Zeroes", binary=oracle["build"]["binary"], baseline=baseline,
        options=OPTIONS, input_pins=stage0["dev_inputs"], files=files, archived_w4=w4,
        dev_answer_pins={label: prior["plants"][label]["answer"] for label in DEV},
        algorithm={
            "LDS": "Exact discrepancy layers 0, 1, ... over space-or-ordinary decisions only. "
                   "Spend a discrepancy shallowly first within a layer. Distance is from the "
                   "unchanged cc1992-v1 heuristic. Exhaust once no decision deferred an alternate.",
            "Luby": "A fair seeded swap at each binary space-or-ordinary branch. Luby cutoffs "
                    "count propagated node entries. Reinitialize from the root on each restart. "
                    "Attempt RNG seed is seed + 0x9e3779b97f4a7c15 times restart index modulo 2^64. "
                    "Count each mechanical representative once.",
            "common": "Use the original variable selection, reset-value order, propagation, "
                      "completion and naming. Seed 0 with zero restart unit uses baseline order.",
        },
        stage2=dict(sites=DEV, cpu_cap=TRUE_CAP, first_legal_key=True,
                    grade="Independently replay all nine messages and require 1027/1027 "
                          "after one global ordinary-letter renaming fixing space.",
                    pick="Most exact dev reads, then lowest summed CPU time including capped "
                         "runs, using first-key time for a read. Final tie goes to LDS.",
                    gate=f"Picked option reads FI1 or reads EN1 by {REFERENCE_EN / 4} CPU seconds."),
        stage3=dict(labels=FRESH_LABELS, source_pins=fresh_sources(), seed_roles=SEED_ROLES,
                    seeds=fresh_seeds(),
                    seed_rule="Freeze independent 64-bit seeds now, excluding prior 1976 and 1992 "
                              "seeds. After a passing pilot, publish the release receipt before "
                              "generating the cohort.",
                    generation="Use the 1976 generator's books, source draw, framing and "
                               "Separator16 key draw. Give both solvers the identical true-site wire.",
                    cpu_cap=TRUE_CAP, run_rule="First legal key on plants. Full ceiling or "
                      "finite exhaustion on controls. Any control key fails. Seal before grading.",
                    control_rule="One archived EN1 W4 copy supplied the EN1 Separator16 parent move "
                                 "and space site. One new run-preserving shuffle of fresh EN1 "
                                 "with its original space clues, move and site.",
                    gate="At least 3/4 exact picked-option reads and zero keys in both controls.",
                    wrong_site_rule="After a complete fresh panel, draw six wrong sites per "
                                    "plant from all root-viable space sites, excluding the true "
                                    "site, with its own frozen seed. If fewer than six are "
                                    "root-viable, use the remaining draws from root-rejected sites.",
                    wrong_sites_per_plant=6, wrong_site_cpu_cap=WRONG_CAP),
        stage4=dict(cpu_cap=ROUND_CAP, minimum_exact=3, first_slice_cpu=ROUND_FIRST_CPU,
                    gate="Stage 3 passes and every plant's 2 * root-unresolved-sites * pooled "
                         "median successful picked-option first-read time is at most 2400 CPU s.",
                    schedule="Withhold the site. Enumerate root-viable sites in ascending order. "
                             "Give each active site one from-root run per round, initially one CPU "
                             "second and double each successive round. Exclude exhausted sites. "
                             "Record slice and replay before advancing. Charge and retry an "
                             "interrupted slice within the total budget.",
                    stop="Stop at the first independently replayed legal key or at the allowance. "
                         "Seal each plant's result before using the answer to grade its read. "
                         "No planted key or plaintext steers site or branch order.",
                    resume_test="Interrupt the toy controller with SIGKILL after a durable capped "
                                "slice. Compare the resumed and uninterrupted slice verdicts, "
                                "nodes and witness stream by deterministic node ceilings."),
    )
    write(OUT / "START.json", start)
    checkpoint("STAGE1", "PASS", freeze=pin(OUT / "START.json"), oracle=pin(OUT / "ORACLE.json"))


def frozen():
    plan = read(OUT / "START.json")
    for spec in [*plan["files"], plan["binary"], plan["baseline"]]:
        verify(spec)
    return plan, pushed_commit(OUT / "START.json")


def task(tag, inputs, option, cap=TRUE_CAP, key_limit=1):
    return dict(tag=tag, inputs=inputs, option=option, cap=cap, key_limit=key_limit)


def batch(group, tasks, end):
    pending, running, sealed = deque(tasks), {}, {}
    partial = WORK / f"{group}_PARTIAL.json"
    try:
        while pending or running:
            while pending and len(running) < 2 and awake() < end:
                row = pending.popleft()
                paths = paths_for(group, row["tag"])
                for role, spec in row["inputs"].items():
                    local_copy(spec, paths[role])
                option = row["option"]
                binary = BASELINE if option == "baseline" else BINARY
                child = launch(binary, paths, row["cap"], end, OPTIONS.get(option, ()),
                               row["key_limit"])
                running[child] = (row, paths)
            if not running:
                break
            for child, (row, paths) in list(running.items()):
                code = child.poll()
                if code is None:
                    if awake() >= end + 5:
                        raise TimeoutError(f"Owned reader exceeded awake deadline: {row['tag']}")
                    continue
                del running[child]
                tag = row["tag"]
                if code:
                    raise RuntimeError(f"{tag}: {paths['errors'].read_text()}")
                status = read(paths["receipt"])
                sealed[tag] = {role: pin(paths[role]) for role in ("keys", "receipt", "progress")}
                write(partial, sealed)
                print(f"{utc()} {tag}: {status['status']}, {status['nodes']} nodes, "
                      f"{status['cpu_seconds']:.6f} CPU s", flush=True)
            if running:
                sleep(0.5)
    finally:
        for child in running:
            stop_child(child)
    checkpoint(f"{group.upper()}_SEALED", "SEALED", outputs=sealed,
               unstarted=[row["tag"] for row in pending])
    return sealed


def grade(group, rows, sealed, answers=None):
    results = {}
    for row in rows:
        tag = row["tag"]
        if tag not in sealed:
            continue
        paths = paths_for(group, tag)
        for role, spec in sealed[tag].items():
            verify(spec, paths[role])
        case, status = (read(paths[role]) for role in ("input", "receipt"))
        answer_pin = (answers or {}).get(tag)
        answer = read(ROOT / verify(answer_pin)["path"]) if answer_pin else None
        correct, replayed, first = None, 0, None
        trajectories = set()
        for line in paths["keys"].open():
            found = json.loads(line)
            check_witness(case, found, trajectories)
            if first is None:
                first = found
            replayed += 1
        assert replayed == status["mechanical_keys"]
        if first is not None and answer is not None:
            correct = agreement(explicit_clues(case), first, answer)[0]
        results[tag] = dict(option=row["option"], cpu_seconds=status["cpu_seconds"],
                            first_key_cpu_seconds=status["first_key_cpu_seconds"] or None,
                            first_key_correct=correct, read=correct == 1027,
                            site=case["sites"][-1], status=status["status"],
                            nodes=status["nodes"], keys=replayed, cap_reason=status["cap_reason"],
                            exhausted=status["exhausted"], independent_replay_messages=len(
                                case["ciphertext"]) if replayed else 0)
    return results


def complete(results, rows):
    return len(results) == len(rows) and all(r["cap_reason"] != "AWAKE" for r in results.values())


def pilot_frontier(paths, answer):
    status = read(paths["receipt"])
    case = read(paths["input"])
    keep = ("lds_bound", "lds_deferred_this_layer", "cap_discrepancy", "restarts_completed",
            "nodes_in_active_iteration", "active_restart_node_budget", "first_action_visits",
            "cap_phase", "max_depth", "decision_counts")
    report = {field: status[field] for field in keep}
    report["iteration_log"] = [r for line in paths["progress"].open()
                               if (r := json.loads(line)).get("iteration")]
    if status["cap_reason"]:
        check_witness(case, answer, set())
        true_path = plant_choices(case, answer)
        cap_path = status["cap_path"]
        tightest = status["tightest_reset"]
        report.update(cap_path=cap_path, cap_reset_entries=sum(status["cap_reset_domain_sizes"]),
                      tightest_reset_entries=sum(tightest["reset_sizes_by_glyph"]) if tightest else None)
        report["first_divergence_on_active_path"] = next(
            (dict(frame, depth=depth, planted_value=true_path[frame["kind"]][frame["variable"]])
             for depth, frame in enumerate(cap_path, 1)
             if frame["active"] >= 0 and frame["kind"] in true_path and
             frame["active"] != true_path[frame["kind"]][frame["variable"]]), None)
    return report


def pilot():
    end = begin("STAGE2")
    plan, commit = frozen()
    assert not (OUT / "STAGE2.json").exists()
    rows = [task(f"{label}-{option}", plan["input_pins"][label], option)
            for option in OPTIONS for label in DEV]
    answers = {row["tag"]: plan["dev_answer_pins"][row["tag"].split("-")[0]] for row in rows}
    sealed = batch("dev", rows, end)
    results = grade("dev", rows, sealed, answers)
    for tag, row in results.items():
        answer = read(ROOT / verify(answers[tag])["path"])
        row["progress"] = pilot_frontier(paths_for("dev", tag), answer)
    options = {}
    for option in OPTIONS:
        observed = [row for row in results.values() if row["option"] == option]
        options[option] = dict(reads=sum(row["read"] for row in observed), summed_cpu_s=sum(
            row["first_key_cpu_seconds"] if row["read"] else row["cpu_seconds"] for row in observed))
    done = complete(results, rows)
    picked = min(options, key=lambda o: (-options[o]["reads"], options[o]["summed_cpu_s"], o))
    english, finnish = (results.get(f"{label}-{picked}", {}) for label in DEV)
    passed = done and (finnish["read"] or
                       (english["read"] and english["first_key_cpu_seconds"] <= REFERENCE_EN / 4))
    old = read(ARCHIVE / "STAGE1.json")["results"]
    checkpoint("STAGE2", ("PASS" if passed else "FAIL") if done else "INCOMPLETE",
               freeze_commit=commit, picked=picked if done else None, scores=options, cases=results,
               archived={label: {field: old[f"{label}-true"]["solver"][field] for field in
                                 ("nodes", "cpu_seconds", "first_key_cpu_seconds", "cap_reason")}
                         for label in DEV}, gate_threshold_en=REFERENCE_EN / 4)
    if not passed:
        reason = f"Stage 2 {'missed the pilot gate' if done else 'reached the awake time limit'}."
        checkpoint("STAGE3", "GATED", reason=reason, plants_run=0, controls_run=0, wrong_sites_run=0)
        checkpoint("STAGE4", "GATED", reason=reason, plants_run=0)


def draw():
    begin("FRESH_SEEDS")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    plan, commit = frozen()
    assert not (OUT / "FRESH_SEEDS.json").exists()
    checkpoint("FRESH_SEEDS", "SEALED", freeze_commit=commit, seeds=plan["stage3"]["seeds"])


def repo_inputs(group, tag, case):
    paths = paths_for(group, tag)
    save_case(paths, case)
    return {role: pin(paths[role]) for role in ("input", "wire")}


def restore_source(book, spec):
    name = f"pg{book['id']}.txt"
    path = SITEHIT / "generated" / name
    if path.exists():
        verify(spec, path)
        return path
    from urllib.request import urlopen
    if (ROOT / spec["path"]).exists():
        return ROOT / verify(spec)["path"]
    path = WORK / "sources" / name
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        # This is the public Gutenberg edition pinned by the inherited study.
        with urlopen(book["fetch_url"], timeout=45) as response:
            path.write_bytes(response.read())
    verify(spec, path)
    return path


def fresh_inputs(plan, seeds, commit, seed_commit, end):
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    books = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    answers = WORK / "fresh-answers"
    answers.mkdir(exist_ok=True)
    seen = [read(ROOT / verify(spec)["path"]) for spec in plan["dev_answer_pins"].values()]
    plants, controls, metadata, wrong_rows = {}, {}, {}, []
    for label in FRESH_LABELS:
        seed = seeds[label]
        book = books[label]
        source = restore_source(book, plan["stage3"]["source_pins"][label])
        body = parse_body(source.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        sample = tokens(body[len(body) // 4:3 * len(body) // 4])
        plain, offsets = recipe["tree_source"](sample, seed["source"], "P")
        q, rows, sites = key("Separator16", seed["bank"], seed["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == openings
        assert all(plain != other["plaintext"] and q != other["q"] for other in seen)
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        seen.append(answer)
        answer_path = answers / f"{label}.json"
        write(answer_path, answer)
        base = packet(N, A, WIDTH, cipher, [])
        assert witness(base | {"crib": plain}, answer) == 1027
        case = crib_case(base, answer, 12, "space", label)
        site = sites[-1]
        root_paths = paths_for("fresh-root", label)
        save_case(root_paths, case)
        root = execute(BINARY, root_paths, WRONG_CAP, end, ("root",))
        assert root["status"] == "ROOT_ONLY" and root["crib_cells"] == 39
        candidates = root["root_space_site_values"]
        assert site in candidates
        rng = Random(seed["wrong_sites"])
        remaining = [p for p in candidates if p != site]
        wrong = rng.sample(remaining, min(6, len(remaining)))
        if len(wrong) < 6:
            wrong += rng.sample([p for p in range(N) if p not in candidates], 6 - len(wrong))
        for p in wrong:
            tag = f"{label}-site-{p:02d}"
            wrong_rows.append(dict(tag=tag, inputs=repo_inputs("fresh-wrong-inputs", tag,
                with_site(case, p))))
        plants[label] = repo_inputs("fresh-inputs", label, with_site(case, site))
        metadata[label] = dict(book=book["id"], source=pin(source), offsets=offsets,
                               answer=pin(answer_path), site=site, candidates=candidates,
                               wrong_sites=wrong, root=pin(root_paths["receipt"]),
                               unforced_input=pin(root_paths["input"]),
                               unforced_wire=pin(root_paths["wire"]))
        if label == "EN1":
            shuffled, attempts = shuffle_repeats(cipher, openings, seed["shuffle"])
            control = case | {"ciphertext": shuffled}
            controls["fresh-EN1-shuffle"] = repo_inputs("fresh-inputs", "fresh-EN1-shuffle",
                                                        with_site(control, site))
            metadata[label]["shuffle_attempts"] = attempts
    w4 = read(ROOT / verify(plan["archived_w4"]["input"])["path"])
    parent = read(ROOT / verify(plan["input_pins"]["EN1"]["input"])["path"])
    assert w4["separator_row"] == parent["separator_row"] and w4["crib"] == parent["crib"]
    controls["archived-EN1-W4"] = repo_inputs("fresh-inputs", "archived-EN1-W4",
                                              with_site(w4, DEV["EN1"]))
    receipt = dict(freeze_commit=commit, seed_commit=seed_commit, plants=plants,
                   controls=controls, metadata=metadata, wrong_rows=wrong_rows)
    checkpoint("FRESH_INPUTS", "SEALED", **receipt)
    return receipt


def fresh():
    end = begin("STAGE3")
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "PASS"
    assert not (OUT / "STAGE3.json").exists()
    picked = pilot_result["picked"]
    plan, commit = frozen()
    seed_commit = pushed_commit(OUT / "FRESH_SEEDS.json")
    seed_plan = read(OUT / "FRESH_SEEDS.json")
    assert seed_plan["freeze_commit"] == commit
    assert seed_plan["seeds"] == plan["stage3"]["seeds"]
    inputs = read(OUT / "FRESH_INPUTS.json") or fresh_inputs(
        plan, seed_plan["seeds"], commit, seed_commit, end)
    rows, answers = [], {}
    for label, pins in inputs["plants"].items():
        for option in (picked, "baseline"):
            tag = f"{label}-{option}"
            rows.append(task(tag, pins, option))
            answers[tag] = inputs["metadata"][label]["answer"]
    rows.extend(task(tag, pins, picked, key_limit=0) for tag, pins in inputs["controls"].items())
    sealed = batch("fresh", rows, end)
    results = grade("fresh", rows, sealed, answers)
    done = complete(results, rows)
    picked_times = [results[f"{label}-{picked}"]["first_key_cpu_seconds"]
                    for label in inputs["plants"] if results.get(f"{label}-{picked}", {}).get("read")]
    base_reads = sum(bool(results.get(f"{label}-baseline", {}).get("read")) for label in inputs["plants"])
    controls = {tag: results[tag] for tag in inputs["controls"] if tag in results}
    passed = done and len(picked_times) >= 3 and all(not r["keys"] for r in controls.values())
    wrong_cases = {}
    wrong_done = False
    if done:
        end = begin("STAGE3_WRONG_SITES")
        wrong = [task(row["tag"], row["inputs"], picked, WRONG_CAP, key_limit=0)
                 for row in inputs["wrong_rows"]]
        sealed_wrong = batch("wrong", wrong, end)
        wrong_cases = grade("wrong", wrong, sealed_wrong)
        wrong_done = complete(wrong_cases, wrong)
        checkpoint("STAGE3_WRONG_SITES", "COMPLETE" if wrong_done else "INCOMPLETE",
                   cases=wrong_cases, cpu_seconds=sum(r["cpu_seconds"] for r in wrong_cases.values()),
                   exhausted_keyless=sum(r["exhausted"] and not r["keys"] for r in wrong_cases.values()),
                   capped=sum(r["cap_reason"] == "CPU" for r in wrong_cases.values()),
                   keys=sum(r["keys"] for r in wrong_cases.values()))
    median_time = median(picked_times) if picked_times else None
    prices = {label: 2 * len(meta["candidates"]) * median_time
              for label, meta in inputs["metadata"].items()} if median_time is not None else {}
    round_pass = passed and wrong_done and all(price <= ROUND_CAP for price in prices.values())
    checkpoint("STAGE3", ("PASS" if passed else "FAIL") if done else "INCOMPLETE",
               picked=picked, picked_reads=len(picked_times), baseline_reads=base_reads, cases=results,
               controls=controls, wrong_sites_run=len(wrong_cases), wrong_sites_complete=wrong_done,
               median_read_cpu_seconds=median_time, round_projection_cpu_seconds=prices,
               round_gate=round_pass, freeze_commit=commit)
    if not round_pass:
        reason = "Fresh accuracy or controls missed the gate." if done and not passed else (
            "The awake limit interrupted Stage 3." if not wrong_done else
            "At least one site's round-robin projection exceeds 2400 CPU seconds.")
        checkpoint("STAGE4", "GATED", reason=reason, plants_run=0)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("intake", "freeze", "pilot", "draw", "fresh"))
    parser.add_argument("--started-utc")
    args = parser.parse_args()
    interruptible()
    environment(WORK / "tmp")
    if args.stage == "intake":
        if not args.started_utc:
            parser.error("intake requires --started-utc")
        intake(args.started_utc)
    else:
        {"freeze": freeze, "pilot": pilot, "draw": draw, "fresh": fresh}[args.stage]()
