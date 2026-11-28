"""Build, audit and run move propagation on local synthetic puzzle sheets."""

from copy import deepcopy
from itertools import pairwise
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
import sys

from dr2012_model import SPACE, replay, split
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
import mf2023_run as prior
from wb2008_model import encode, replay as replay_bank

OUT = ROOT / "results/moveprop_2024_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = prior.OUT
TAGS = prior.TAGS


def seed(label):
    return int(prior.sha(f"mp2024-v1/{label}".encode())[:16], 16)


def clock():
    return read(OUT / "START.json")


def initialize():
    path = OUT / "START.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(start_utc=utc(), start_awake=awake(), awake_cap_s=12600,
                     stage0_cap_s=1500, stage1_cpu_cap_s=1800, probe_cpu_cap_s=300,
                     total_search_cpu_target_s=9000, max_workers=2))


def deadline(stage):
    row = clock()
    limit = row["stage0_cap_s"] if stage == 0 else row["awake_cap_s"] - 120
    return row["start_awake"] + limit


def checkpoint(label, **fields):
    data = dict(utc=utc(), awake_s=round(awake() - clock()["start_awake"], 3), **fields)
    write(OUT / f"{label}.json", data)
    print(label, fields.get("status", ""), data["awake_s"], flush=True)


def begin(stage):
    stop = deadline(stage)
    if awake() >= stop:
        raise TimeoutError(f"Stage {stage} awake cap")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=stop)
    return stop


def compile_native(script, name, stage=0, *flags):
    remaining = deadline(stage) - awake()
    if remaining <= 0:
        raise TimeoutError(f"Stage {stage} before building {name}")
    subprocess.run([*prior.OPTIONS, *flags, str(ROOT / "scripts" / script),
                    "-o", str(BUILD / name)], check=True, timeout=min(remaining, 90))
    return pin(BUILD / name)


def workspace(name, data):
    job = WORK / name
    job.mkdir(parents=True, exist_ok=True)
    (job / "wire.txt").write_text(data)
    return job


def start(name, program, data, *args):
    job = workspace(name, data)
    with (job / "wire.txt").open() as src, (job / "stdout.txt").open("w") as dst, (
        job / "stderr.txt"
    ).open("w") as err:
        child = subprocess.Popen([str(BUILD / program), *map(str, args)],
                                 stdin=src, stdout=dst, stderr=err)
    return child, job


def run(name, program, data, stage, *args):
    remain = deadline(stage) - awake()
    if remain <= 0:
        raise TimeoutError(f"Stage {stage} before {name}")
    child, job = start(name, program, data, *args)
    try:
        code = child.wait(timeout=remain)
        if code:
            raise RuntimeError(f"{name} exited {code}: {(job / 'stderr.txt').read_text()}")
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    return (job / "stdout.txt").read_text().splitlines(), pin(job / "stdout.txt")


def archived(tag):
    packet, answer, row = prior.archived(tag)
    return packet, answer, row


def intake():
    BUILD.mkdir(parents=True, exist_ok=True)
    pins = {Path(row["path"]).name: row for row in read(ARCHIVE / "RETAINED.json")["build"]}
    builds = {}
    for name, script in (("mf2023-move", "mf2023_move.cpp"), ("mf2023-deck", "mf2023_deck.cpp"),
                         ("co2000-v1", "co2000_v1.cpp")):
        compile_native(script, name)
        builds[name] = verify(pins[name], BUILD / name)
    enlm = prior.CO / "generated/en.lm"
    lm_spec = read(prior.OLD / "STAGE0.json")["assets"]["data"]["en-model"]
    verify(lm_spec, enlm)
    # A supplied-move deck witness from the prior archived Finnish diagnostic.
    packet, answer, row = archived("fi1")
    true_deck, move = prior.coordinates(answer)
    data = prior.wire([["suffix", seed("intake/deck"), 20, deadline(0)],
                       *prior.packet_rows(packet), *packet["flags"], move])
    deck_lines, deck_out = run("intake/fi1-deck", "mf2023-deck", data, 0)
    cpu, capped, _, _, _, _ = prior.fields(deck_lines[0], "summary")
    assert not int(capped)
    found = list(map(int, prior.fields(deck_lines[2], "deck")))
    assert found == true_deck
    shift = answer["sites"][SPACE]
    readers = [(p - shift) % 83 for p in answer["sites"]]
    key = dict(physical=found, advance=1, sites=readers, row=move)
    data = prior.wire([[-1, 1, seed("intake/reader"), 0, deadline(0)], found,
                      *([len(body), *body] for body in packet["ciphertext"]), readers, move])
    lines, reader_out = run("intake/fi1-read", "co2000-v1", data, 0, enlm)
    assert prior.fields(lines[0], "decode")[0] == "1027"
    text = split(list(map(int, lines[1].split())), packet["ciphertext"])
    assert text == answer["plaintext"]
    lengths = replay(key, text, packet["ciphertext"])
    exact = WORK / "intake/fi1-deck/exact-key.json"
    write(exact, key)
    checkpoint("STAGE0_REPLAY", status="PASS", builds=builds, deck_cpu_s=float(cpu),
               archive_packet=row["packet"], output=deck_out, reader_output=reader_out,
               replayed_bodies=lengths, exact_deck=pin(exact))


def move_data(packet, stage, cap, low=2, high=35, readers=27, probes=None, max_rows=0):
    mode = "search" if probes is None else "witness"
    rows = [[mode, cap, deadline(stage), max_rows],
            *prior.prefix_rows(packet, readers=readers, low=low, high=high)]
    if probes is not None:
        rows.extend([[len(probes)], *probes])
    return prior.wire(rows)


def move_records(lines, low):
    known, spaces, leading, intervals, variables, links = map(int, prior.fields(lines[0], "input"))
    names = ("cpu_s", "capped", "row_limit", "nodes", "survivors", "branch_rejections",
             "exact_rejections", "max_branch_depth", "move_cuts", "transition_cuts",
             "bank_cuts", "slot_cuts")
    cpu, capped, limit, *values = prior.fields(lines[-3], "summary")
    results = dict(zip(names, [float(cpu), bool(int(capped)), bool(int(limit)), *map(int, values)],
                       strict=True))
    widths = [int(x) for x in prior.fields(lines[-2], "widths")]
    moves = []
    profiles = {}
    groups = {}
    probes = []
    root = None
    domain_fields = ("variables", "initial_domain_sum", "final_domain_sum", "singletons", "empty",
                     "observed_variables", "observed_domain_sum", "relay_variables", "relay_domain_sum")
    for line in lines[1:-3]:
        keyword, label, *values = line.split()
        if keyword == "move":
            move = tuple(map(int, values))
            assert sum(i != p for i, p in enumerate(move)) == int(label)
            moves.append(move)
        elif keyword == "profile":
            root = dict(zip(("required_bank_sites", "excluded_bank_sites", "fixed_arrows",
                             "forced_moved_sites", "arrow_values"), map(int, values), strict=True))
        elif keyword == "interval":
            depth, *stats = map(int, values)
            profiles[depth] = dict(zip(domain_fields, stats, strict=True))
        elif keyword == "group":
            index, parent, gap, depth, *stats = map(int, values)
            groups[index] = dict(parent=parent, gap=gap, depth=depth,
                                 **dict(zip(domain_fields, stats, strict=True)))
        elif keyword == "probe":
            probes.append(int(label))
        else:
            raise ValueError(f"Unexpected worker row {line}")
    assert len(moves) == len(set(moves)) == results["survivors"] == sum(widths)
    results.update(supplied_cells=known, supplied_spaces=spaces, leading_space_bodies=leading,
                   intervals=intervals, site_variables=variables, transitions=links,
                   survivors_by_size=dict(enumerate(widths, low)), probes=probes, root=root,
                   intervals_by_space_depth=profiles,
                   interval_group_profiles=groups,
                   rejected_subtrees_by_depth={i: int(p) for i, p in
                                              enumerate(prior.fields(lines[-1], "depths")) if int(p)})
    return results, moves


def draw_toy(n, readers, width, variant):
    rng = Random(seed(f"oracle/{n}/{variant}"))
    bank = rng.sample(list(range(2, n - 1, 2)), readers - 1) + [0]
    while True:
        move = prior.draw_row(n, width, rng)
        if move.index(n - 1) not in bank:
            break
    space = readers - 1
    lengths = (2, 3, 4) if variant == 0 else (6, 8, 10) if variant == 1 else (10, 12, 14)
    plain = [[space, *(rng.randrange(readers) for _ in range(length - 1))] for length in lengths]
    if variant == 3:
        plain[0][0] = 0
    deck = rng.sample(range(n), n)
    glyphs = encode(plain, deck, move, bank)
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    flags = [[int(letter == space) for letter in row] for row in plain]
    for b, row in enumerate(flags):
        row[-1-b//2:] = [-1] * (1+b//2)
    return dict(ciphertext=glyphs, flags=flags), tuple(move)


def toys():
    before = getrusage(RUSAGE_CHILDREN)
    results = []
    oracle = compile_native("mp2024_toy.cpp", "mp2024-toy")
    builds = []
    for n, readers in ((11, 3), (13, 4), (15, 4), (17, 5)):
        name = f"mp2024-v1-{n}"
        builds.append(compile_native("mp2024_v1.cpp", name, 0, f"-DMP_CARDS={n}"))
        for variant in range(4):
            packet, truth = draw_toy(n, readers, variant + 2, variant)
            variants = [(False, packet)]
            if variant == 1:
                wrong = deepcopy(packet)
                wrong["flags"][0][0] = 0
                variants.append((True, wrong))
            for changed, test in variants:
                label = f"toys/{n}-{variant}-{int(changed)}"
                stop = deadline(0)
                lines, native_out = run(f"{label}/move", name,
                      move_data(test, 0, min(120, stop-awake()), 2, 5, readers), 0)
                stats, rows = move_records(lines, 2)
                brute, brute_out = run(f"{label}/brute", "mp2024-toy",
                    prior.wire([[n], *prior.prefix_rows(test, readers, 2, 5)]), 0)
                expected = {tuple(map(int, prior.fields(line, "move")[1:])) for line in brute[:-1]}
                tested, = map(int, prior.fields(brute[-1], "tested"))
                assert not stats["capped"] and set(rows) == expected, (label, len(rows), len(expected))
                assert changed or truth in expected, label
                results.append(dict(cards=n, planted_size=variant+2, changed=changed,
                                    tried=tested, survivors=len(rows), native_out=native_out,
                                    oracle_out=brute_out, search_cpu_s=stats["cpu_s"],
                                    leading_space_bodies=stats["leading_space_bodies"]))
    builds.append(compile_native("mp2024_v1.cpp", "mp2024-v1"))
    after = getrusage(RUSAGE_CHILDREN)
    checkpoint("STAGE0_TOYS", status="PASS", cases=results, oracle=oracle, builds=builds,
               compared=sum(x["tried"] for x in results),
               cpu_s_including_builds=round(after.ru_utime-before.ru_utime +
                                            after.ru_stime-before.ru_stime, 6),
               all_leading_space_sheets=sum(x["leading_space_bodies"] == 3 for x in results))


def stage0():
    begin(0)
    intake()
    toys()
    stage0_ready()


def stage0_ready():
    assert awake() < deadline(0)
    replayed = read(OUT / "STAGE0_REPLAY.json")
    toy = read(OUT / "STAGE0_TOYS.json")
    assert replayed["status"] == toy["status"] == "PASS"
    for spec in (*replayed["builds"].values(), *toy["builds"], toy["oracle"]):
        verify(spec)
    checkpoint("STAGE0", status="PASS", move_build=toy["builds"][-1],
               move_source=pin(ROOT / "scripts/mp2024_v1.cpp"),
               oracle_source=pin(ROOT / "scripts/mp2024_toy.cpp"),
               oracle_rows=toy["compared"])



def pooled_jobs(jobs, stage):
    """Only the two owned native puzzle workers are active at one time."""
    pending = iter(jobs)
    active = {}
    results = {}
    try:
        for _ in range(2):
            job = next(pending, None)
            if job is not None:
                child, folder = start(*job)
                active[child.pid] = (job[0], child, folder)
        while active:
            pid, status, usage = os.wait4(-1, 0)
            name, child, folder = active.pop(pid)
            child.returncode = os.waitstatus_to_exitcode(status)
            if child.returncode:
                raise RuntimeError(f"{name} exited {child.returncode}: "
                                   f"{(folder / 'stderr.txt').read_text()}")
            results[name] = ((folder / "stdout.txt").read_text().splitlines(),
                             pin(folder / "stdout.txt"),
                             usage.ru_utime + usage.ru_stime)
            if "/" in name and (name.endswith("/pooled") or name.startswith("probes/")):
                print(f"{name} complete, {results[name][2]:.3f} CPU s", flush=True)
            job = next(pending, None)
            if job is not None:
                if awake() >= deadline(stage):
                    raise TimeoutError(f"Stage {stage} reached the measured awake cap")
                child, folder = start(*job)
                active[child.pid] = (job[0], child, folder)
    finally:
        for _, child, _ in active.values():
            if child.poll() is None:
                child.kill()
            child.wait()
    return results


def keep_packet(route, packet):
    path = WORK / route / "packet.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, packet)
    return pin(path)


def keep_moves(route, moves):
    path = WORK / route / "surviving-moves.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(prior.wire(moves))
    return pin(path)


def diagnostic_specs(tag):
    yield (f"pilot/{tag}/pooled", 105.0, 2, 35)
    for width in range(2, 36):
        yield (f"pilot/{tag}/size-{width}", 7.8, width, width)


def pilot():
    stage0_record = read(OUT / "STAGE0.json")
    assert stage0_record["status"] == "PASS"
    verify(stage0_record["move_build"])
    verify(stage0_record["move_source"])
    begin(1)
    packets = {}
    specs = []
    for tag in TAGS:
        packet, _, _ = archived(tag)
        packets[tag] = packet
        keep_packet(f"pilot/{tag}", packet)
        specs.extend(diagnostic_specs(tag))
    packets_hash = {tag: pin(WORK / f"pilot/{tag}/packet.json") for tag in TAGS}
    # All-width passes run first. Short independent width passes establish individual caps.
    specs.sort(key=lambda spec: (spec[2] == spec[3], spec[2], spec[0]))
    jobs = [(route, "mp2024-v1", move_data(packets[route.split("/")[1]], 1, cap, lo, hi,
                                          max_rows=4096))
            for route, cap, lo, hi in specs]
    results = pooled_jobs(jobs, 1)
    search_cpu = sum(row[2] for row in results.values())
    cases = {}
    for tag in TAGS:
        packet, answer, archive = archived(tag)
        deck, truth = prior.coordinates(answer)
        assert replay_bank(packet["ciphertext"], deck, truth, 0, packet["flags"])
        truth = tuple(truth)
        width = sum(i != p for i, p in enumerate(truth))
        pooled_lines, pooled_pin, _ = results[f"pilot/{tag}/pooled"]
        pooled, pool_moves = move_records(pooled_lines, 2)
        merged = dict.fromkeys(pool_moves)
        widths = {}
        for size in range(2, 36):
            lines, output, cpu = results[f"pilot/{tag}/size-{size}"]
            stats, moves = move_records(lines, size)
            assert len(moves) == stats["survivors_by_size"][size]
            merged.update(dict.fromkeys(moves))
            widths[size] = dict(cpu_s=stats["cpu_s"], process_cpu_s=round(cpu, 6),
                       exhausted=not (stats["capped"] or stats["row_limit"]),
                       node_count=stats["nodes"], max_branch_depth=stats["max_branch_depth"],
                       survivors=len(moves), true_rank=(moves.index(truth)+1 if truth in moves else None),
                       output=output)
        moves = list(merged)
        cpu_pool = results[f"pilot/{tag}/pooled"][2]
        cpu_width = sum(row["process_cpu_s"] for row in widths.values())
        for size, row in widths.items():
            sized = [move for move in moves if sum(i != p for i, p in enumerate(move)) == size]
            row["combined_survivor_count"] = len(sized)
            row["combined_true_rank_within_size"] = sized.index(truth)+1 if truth in sized else None
            row["exhausted"] |= not (pooled["capped"] or pooled["row_limit"])
            if row["exhausted"]:
                assert len(sized) == max(row["survivors"], pooled["survivors_by_size"][size])
        witness_lines, witness_pin = run(f"pilot/{tag}/planted-witness", "mp2024-v1",
                                        move_data(packet, 1, 1, probes=[truth]), 1)
        witness, _ = move_records(witness_lines, 2)
        assert witness["probes"] == [-1]
        search_cpu += witness["cpu_s"]
        cases[tag] = dict(true_size=width, true_rank=moves.index(truth)+1 if truth in moves else None,
                          surviving_moves=keep_moves(f"pilot/{tag}", moves), survivors=len(moves),
                          process_cpu_s=round(cpu_pool + cpu_width + witness["cpu_s"], 6),
                          input=packets_hash[tag], archived_answer_commitment=archive["sealed_answer"],
                          pooled=pooled, pooled_output=pooled_pin, by_size=widths,
                          planted_candidate_check=witness_pin)
    checkpoint("STAGE1_PILOT", status="COMPLETE", cases=cases, search_cpu_s=round(search_cpu, 6),
               exhausted_sizes=sum(row["exhausted"] for c in cases.values()
                                   for row in c["by_size"].values()),
               archived_sheets_with_survivors=sum(c["survivors"] > 0 for c in cases.values()),
               archived_sheets_with_truth=sum(c["true_rank"] is not None for c in cases.values()),
               combined_rank_order="Pooled encounter order, then ascending size and encounter order, deduplicated")


def flip_at(packet, target):
    altered = deepcopy(packet)
    choices = []
    for b, body in enumerate(packet["ciphertext"]):
        # Stay after the opening shared with any other body.
        common = 0
        for other, row in enumerate(packet["ciphertext"]):
            if other == b:
                continue
            length = next((t for t, (g, h) in enumerate(zip(body, row)) if g != h),
                          min(len(body), len(row)))
            common = max(common, length)
        width = sum(f >= 0 for f in packet["flags"][b])
        for t in range(common+1, width):
            choices.append((abs(t / width-target), b, t, width))
    _, b, t, width = min(choices)
    old = altered["flags"][b][t]
    altered["flags"][b][t] ^= 1
    return altered, dict(body_1_based=b+1, position_0_based=t, supplied_prefix_length=width,
                         relative_depth=t/width, original=old, flipped=1-old)


def probes():
    assert read(OUT / "STAGE1_PILOT.json")["status"] == "COMPLETE"
    checkpoint("STAGE1_PROBES_START", status="RUNNING", deadline_awake=deadline(1))
    jobs, cases = [], {}
    for tag in ("en2", "fi1"):
        packet, _, _ = archived(tag)
        for target in (.1, .5):
            changed, detail = flip_at(packet, target)
            route = f"probes/{tag}-{round(target*100)}"
            cases[route] = (changed, detail)
            jobs.append((route, "mp2024-v1", move_data(changed, 1, 72, max_rows=4096)))
    outputs = pooled_jobs(jobs, 1)
    rows = {}
    cpu = sum(row[2] for row in outputs.values())
    for route, (packet, flip) in cases.items():
        lines, output, case_cpu = outputs[route]
        summary, moves = move_records(lines, 2)
        _, answer, _ = archived(route.split("/")[1].split("-")[0])
        _, truth = prior.coordinates(answer)
        held, held_out = run(f"{route}/planted-witness", "mp2024-v1",
                            move_data(packet, 1, 1, probes=[truth]), 1)
        checked, _ = move_records(held, 2)
        result, = checked["probes"]
        cpu += checked["cpu_s"]
        rows[route] = dict(flip=flip, stats=summary, output=output,
                           packet=keep_packet(route, packet), moves=keep_moves(route, moves),
                           process_cpu_s=round(case_cpu+checked["cpu_s"], 6),
                           total_rejection_proved=not (summary["capped"] or summary["row_limit"]
                                                       or moves),
                           planted_row_rejection_branch_depth=result if result >= 0 else None,
                           planted_row_survived=result == -1, planted_probe=held_out)
    checkpoint("STAGE1_PROBES", status="COMPLETE", rows=rows, search_cpu_s=round(cpu, 6))
    main = read(OUT / "STAGE1_PILOT.json")
    assert cpu <= clock()["probe_cpu_cap_s"]
    combined = round(cpu + main["search_cpu_s"], 6)
    assert combined <= clock()["stage1_cpu_cap_s"]
    checkpoint("STAGE1", status="PASS_TO_FREEZE" if main["archived_sheets_with_survivors"] else
               "STOP_NO_COMPLETE_MOVE", search_cpu_s=combined,
               archived_sheets_with_survivors=main["archived_sheets_with_survivors"],
               archived_sheets_with_truth=main["archived_sheets_with_truth"],
               exhausted_independent_sizes=main["exhausted_sizes"])


def stage1():
    pilot()
    probes()


def retain():
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    checkpoint("RETAINED", status="PASS", bytes=sum(path.stat().st_size for path in files),
               files=len(files), builds=[pin(path) for path in sorted(BUILD.iterdir())],
               inputs_and_candidates=[pin(path) for path in files if path.name in
                                      {"packet.json", "surviving-moves.txt", "exact-key.json"}],
               toy_transcripts="Each solver and independent oracle transcript is pinned in STAGE0_TOYS.json",
               search_transcripts="Each archived and flip transcript is pinned in the Stage 1 receipts")


def audit():
    initial = read(OUT / "STAGE0.json")
    replayed = read(OUT / "STAGE0_REPLAY.json")
    toys_record = read(OUT / "STAGE0_TOYS.json")
    pilot_record = read(OUT / "STAGE1_PILOT.json")
    probe_record = read(OUT / "STAGE1_PROBES.json")
    stage = read(OUT / "STAGE1.json")
    for entry in (initial["move_build"], initial["move_source"], initial["oracle_source"],
                  replayed["output"], replayed["reader_output"], replayed["exact_deck"]):
        verify(entry)
    for case in toys_record["cases"]:
        verify(case["native_out"])
        verify(case["oracle_out"])
    for row in pilot_record["cases"].values():
        for entry in (row["input"], row["pooled_output"], row["surviving_moves"],
                      row["planted_candidate_check"]):
            verify(entry)
        assert set(row["by_size"]) == {str(k) for k in range(2, 36)}
        for size in row["by_size"].values():
            verify(size["output"])
        assert row["survivors"] == sum(s["combined_survivor_count"] for s in row["by_size"].values())
        check_domains(row["pooled"])
    for row in probe_record["rows"].values():
        for entry in (row["packet"], row["output"], row["moves"], row["planted_probe"]):
            verify(entry)
        check_domains(row["stats"])
    assert stage["search_cpu_s"] <= clock()["stage1_cpu_cap_s"]
    assert probe_record["search_cpu_s"] <= clock()["probe_cpu_cap_s"]
    checkpoint("AUDIT", status="PASS", archived_width_runs=34*len(TAGS), probe_cases=4,
               final_source=pin(ROOT / "scripts/mp2024_run.py"),
               own_paths=["scripts/mp2024_*", "notes/MOVEPROP_20261128.md",
                          "notes/pending/step2024_IDEAS_ROWS.md", str(OUT.relative_to(ROOT))],
               scope="Only synthetic packets, true archive rows used only for diagnostic witnesses",
               cpu_and_awake_caps_met=awake() < deadline(1))


def check_domains(stats):
    groups = stats["interval_group_profiles"]
    by_depth = stats["intervals_by_space_depth"]
    assert len(groups) == stats["intervals"]
    assert sum(group["variables"] for group in groups.values()) == stats["site_variables"]
    for depth, totals in by_depth.items():
        matching = [group for group in groups.values() if group["depth"] == int(depth)]
        for key, total in totals.items():
            assert total == sum(group[key] for group in matching)


def main():
    environment(WORK / "tmp")
    funcs = {"init": initialize, "intake": intake, "toys": toys, "stage0": stage0,
             "stage0-ready": stage0_ready, "pilot": pilot, "probes": probes,
             "stage1": stage1, "retain": retain, "audit": audit}
    funcs[sys.argv[1]]()


if __name__ == "__main__":
    main()
