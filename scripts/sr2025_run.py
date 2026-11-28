"""Run the synthetic move-withheld schedule pilot and retain its exact inputs."""

from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, pairwise, permutations
import math
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import shutil
from statistics import mean, median
from subprocess import run
import sys

from bt2021_inputs import Sheet, tree_wire
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from dr2012_model import encrypt, legal, replay, trace
from ds2017_schedules import opening_nodes
from fs1883_geometry import scan
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ss1942_inputs import derive, frozen_key
from wb2008_model import encode, prefix_schedule
from wj1969_cases import book_tokens, physical
from wj1969_windows import project


OUT = ROOT / "results/schedrefute_2025_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
SCRIPTS = ROOT / "scripts"
OLD = ROOT / "results/spacedeck_2019_20261128"
MP = ROOT / "results/moveprop_2024_20261128"
BANK = ROOT.with_name("NoitaEyePuzzle") / "results/banktree_2021_20261128"
ARCHIVED = ("en2", "en11", "fi1", "fi2")
NEW = dict(english1="EN1", english2="EN2", finnish1="FI1", finnish2="FI2")
SHEETS = (*ARCHIVED, *NEW)
CUTS = (5, 10, 25, 50)
WRONG = ("block", "recent", "anywhere")
CLANG = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
SPACE = 26
CARDS = 83
CALL_CAP = 2


def seed(label):
    return int.from_bytes(sha256(f"sr2025-v1/{label}".encode()).digest()[:8], "big")


def rows_wire(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def start_clock():
    file = OUT / "START.json"
    if not file.exists():
        write(file, dict(start_utc=utc(), start_awake=awake(), awake_cap_s=12600,
                         start_disk_free_bytes=free_disk(), min_child_free_bytes=6 << 30,
                         worker_limit=2, step=2025, lane=3, clock="macOS CLOCK_UPTIME_RAW"))
    return read(file)


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - start_clock()["start_awake"], 3),
               free_disk_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("The measured awake deadline has expired")


def stage(number):
    initial = start_clock()
    hard = initial["start_awake"] + initial["awake_cap_s"]
    deadline = hard - 120
    check(deadline)
    free_disk()
    label = f"STAGE{number}_START"
    if not (OUT / f"{label}.json").exists():
        checkpoint(label, status="RUNNING", deadline_awake=deadline)
    return deadline


def cpu_total():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def invoke(args, deadline, stem=None, data=None, timeout=None, expected_code=0):
    check(deadline)
    available = free_disk()
    before = cpu_total()
    result = run(args, text=True, input=data, capture_output=True,
                 timeout=min(deadline - awake(), timeout or math.inf))
    elapsed = cpu_total() - before
    if stem is not None:
        stem.parent.mkdir(parents=True, exist_ok=True)
        if data is not None:
            stem.with_suffix(".in").write_text(data)
        stem.with_suffix(".out").write_text(result.stdout)
        if result.stderr:
            stem.with_suffix(".err").write_text(result.stderr)
    if result.returncode != expected_code:
        raise RuntimeError(f"{args[0]} returned {result.returncode}: {result.stderr.strip()}")
    return result.stdout, dict(child_cpu_s=round(elapsed, 6), free_bytes_before=available,
                               returncode=result.returncode), result.stderr


def build(source, name, deadline, *options):
    output = BUILD / name
    _, job, _ = invoke([*CLANG, *options, source, "-o", output], deadline, timeout=90)
    return output, job


def archive(tag):
    row = read(OLD / "STAGE2.json")["rows"][tag]
    packet_path = ROOT / verify(row["packet"])["path"]
    answer_path = ROOT / verify(row["sealed_answer"])["path"]
    return read(packet_path), read(answer_path), row


def physical_rows(glyphs, flags, n=CARDS, readers=27, low=2, high=35):
    rows = [[readers, low, high, len(glyphs)]]
    for body, mask in zip(glyphs, flags, strict=True):
        assert len(body) == len(mask)
        length = next((t for t, flag in enumerate(mask) if flag < 0), len(mask))
        assert all(bit == -1 for bit in mask[length:])
        rows.append([length, *(x for pair in zip(body[:length], mask[:length]) for x in pair)])
    return rows


def root_wire(glyphs, flags, deadline, mode="root", **framing):
    return rows_wire([[mode, CALL_CAP, deadline], *physical_rows(glyphs, flags, **framing)])


def parse_root(line):
    name, reason, cpu, cells, spaces, groups, rounds = line.split()
    assert name == "root"
    return dict(reason=reason, cpu_s=float(cpu), cells=int(cells), spaces=int(spaces),
                groups=int(groups), rounds=int(rounds))


def make_sheet(packet, flags):
    ends = [sum(flag >= 0 for flag in mask) for mask in flags]
    nodes = tuple(opening_nodes(packet["ciphertext"], ends))
    reference = "".join(str(flags[bodies[0]][clock]) for clock, bodies in nodes)
    sheet = Sheet(packet, nodes, reference, "", ends)
    assert sheet.flags(reference) == flags
    return sheet


def root_replays(mp_binary, binary, deadline):
    historic = read(MP / "STAGE1_PROBES.json")["rows"]
    results = {}
    for label in ("en2-10", "fi1-50"):
        old = historic[f"probes/{label}"]
        assert old["total_rejection_proved"] and old["stats"]["nodes"] == old["stats"]["slot_cuts"] == 1
        packet = read(ROOT / verify(old["packet"])["path"])
        tag = label.split("-")[0]
        clean, _, _ = archive(tag)
        flip = old["flip"]
        body = flip["body_1_based"] - 1
        clock = flip["position_0_based"]
        flags = packet["flags"]
        glyphs = packet["ciphertext"]
        assert clean["ciphertext"] == glyphs and flags[body][clock] == flip["flipped"]
        restored = deepcopy(flags)
        restored[body][clock] = flip["original"]
        assert restored == clean["flags"]
        assert sum(f >= 0 for f in flags[body]) == flip["supplied_prefix_length"]
        data = rows_wire([["search", CALL_CAP, deadline, 4096], *physical_rows(glyphs, flags)])
        raw, mp_job, _ = invoke([mp_binary], deadline, WORK / "replay" / f"{label}-mp", data)
        summary = next(line.split() for line in raw.splitlines() if line.startswith("summary "))
        assert list(map(int, summary[2:])) == [0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1]
        sheet = make_sheet(clean, clean["flags"])
        target = sheet.nodes.index((clock, (body,)))
        assert sheet.reference[target] == str(flip["original"])
        wrong_ref = sheet.reference[:target] + str(flip["flipped"]) + sheet.reference[target + 1:]
        body_only = [row if b == body else [-1] * len(row) for b, row in enumerate(flags)]
        cases = dict(reproduced=flags, restored=restored, altered_body_only=body_only,
                     chronological_prefix=sheet.flags(wrong_ref[:flip["supplied_prefix_length"]]))
        output = {}
        for mode, masks in cases.items():
            data = root_wire(glyphs, masks, deadline, "explain")
            stem = WORK / "replay" / f"{label}-{mode}"
            raw, job, _ = invoke([binary], deadline, stem, data)
            result, *details = raw.splitlines()
            output[mode] = parse_root(result) | job
            if not details:
                continue
            slot = next((value.split()[1:] for value in details if value.startswith("slot ")), None)
            if slot is None:
                output[mode]["detail"] = details
                continue
            kind, group, one, two, site, union, active = slot
            group, one, two, site = map(int, (group, one, two, site))
            path = next(line.split()[1:] for line in details if line.startswith("path"))
            cells = [list(map(int, line.split()[1:])) for line in details if line.startswith("cell ")]
            endpoints = sorted(row for row in cells if row[3] in (one, two))
            interval_bodies = sorted({row[0] for row in cells if row[2] == group})
            domains = [list(map(int, line.split()[1:])) for line in details if line.startswith("domain ")]
            if kind == "duplicate_singleton":
                assert {row[0]: row[1:] for row in domains if row[0] in (one, two)} == {
                    one: [site], two: [site]}
                assert one != two
            output[mode]["certificate"] = dict(
                constraint="shared reset-slot permutation", kind=kind, group=group,
                glyphs=[one, two], pinned_site=site, union_size=int(union),
                active_in_group=int(active), gap_path=list(map(int, path)),
                interval_bodies_0_based=interval_bodies, endpoints=endpoints,
                endpoint_columns=["body0", "clock0", "interval", "glyph", "offset", "space_flag"],
                trace=pin(stem.with_suffix(".out")))
        assert output["reproduced"]["reason"] == "slot"
        assert output["restored"]["reason"] == "survives"
        results[label] = dict(flip=flip, flip_shared_decision_1_based=target + 1,
                              historic=old["packet"], mp2024_root_cpu_s=float(summary[1]),
                              mp2024_process=mp_job, results=output)
    return results


def known_round_trip():
    packet, answer, row = archive("fi1")
    key = dict(physical=answer["q"], advance=1, sites=answer["sites"], row=answer["separator_row"])
    glyphs = packet["ciphertext"]
    plain = trace(key, glyphs)
    assert plain == answer["plaintext"]
    sizes = replay(key, plain, glyphs)
    assert prefix_schedule(packet, plain) == packet["flags"]
    return dict(packet=row["packet"], decoded_equals_archive=True, body_lengths=sizes,
                glyphs=sum(sizes), encryptors_agree=True)


def make_toy(index, start_seed):
    rng = Random(seed(f"toy/{start_seed}/{index}"))
    n = (5, 6)[index % 2]
    readers = 2 + int(n == 6 and index % 4 == 3)
    low, high = (2, n) if index % 3 else (3, n - 1)
    moves = [list(row) for row in permutations(range(n))
             if low <= sum(p != q for p, q in enumerate(row)) <= high]
    banks = [list(row) for row in combinations(range(1, n), readers - 1)
             if all((p + 1) % n not in (*row, 0) for p in (*row, 0))]
    for _ in range(2000):
        deck = rng.sample(range(n), n)
        move = rng.choice(moves)
        sites = [*rng.choice(banks), 0]
        if move.index(n - 1) in sites:
            continue
        plain = [[rng.randrange(readers) for _ in range(length)] for length in (4, 5, 4)]
        if index % 2:
            for body in plain:
                body[0] = readers - 1
        glyphs = encode(plain, deck, move, sites)
        if all(a != b for row in glyphs for a, b in pairwise(row)):
            flags = [[int(value == readers - 1) for value in line] for line in plain]
            return n, readers, low, high, glyphs, flags
    raise RuntimeError("Toy generator exhausted")


def toy_oracle(binary_by_n, oracle, deadline, toy_seed):
    toy_count = 24
    cases = [make_toy(index, toy_seed) for index in range(toy_count)]
    oracle_data, requests = [], defaultdict(list)
    for index, (n, readers, low, high, glyphs, flags) in enumerate(cases):
        oracle_data.extend([[n, readers, low, high, len(glyphs)], *([len(row), *row] for row in glyphs)])
        sheet = make_sheet({"ciphertext": glyphs}, flags)
        for depth in range(len(sheet.nodes) + 1):
            truth = sheet.reference[:depth]
            variants = [truth]
            if depth and depth < len(sheet.nodes):
                # Every one-flip case, plus all last-three combinations.
                variants.extend(truth[:i] + str(1 - int(truth[i])) + truth[i + 1:] for i in range(depth))
                k = min(depth, 3)
                variants.extend(truth[:-k] + format(value, f"0{k}b") for value in range(1 << k))
            for bits in dict.fromkeys(variants):
                masks = sheet.flags(bits)
                params = dict(n=n, readers=readers, low=low, high=high)
                requests[n].append((index, truth == bits, masks,
                                    root_wire(glyphs, masks, deadline, **params)))
    prefix = WORK / "replay" / f"oracle-{toy_seed}"
    raw, oracle_job, _ = invoke([oracle], deadline, prefix, rows_wire(oracle_data))
    lines = iter(raw.splitlines())
    completions, sheets = [], []
    for index in range(toy_count):
        name, keys, accepted, unique = next(lines).split()
        assert name == "oracle"
        texts = [next(lines) for _ in range(int(unique))]
        completions.append(texts)
        true = "".join(str(f) for row in cases[index][-1] for f in row)
        assert true in texts
        sheets.append(dict(index=index, n=cases[index][0], all_keys=int(keys),
                           compatible_keys=int(accepted), completions=int(unique),
                           leading_space_every_body=all(row[0] for row in cases[index][-1])))
    assert next(lines, None) is None
    counts = Counter()
    disagreements = []
    root_cpu_s = 0.0
    for n, jobs in requests.items():
        raw, native, _ = invoke([binary_by_n[n]], deadline, prefix.with_name(f"{prefix.name}-{n}"),
                                "".join(row[3] for row in jobs))
        root_cpu_s += native["child_cpu_s"]
        for line, (index, truth, masks, _) in zip(raw.splitlines(), jobs, strict=True):
            result = parse_root(line)
            mask = [flag for row in masks for flag in row]
            legal_completion = any(all(flag < 0 or int(bit) == flag
                                       for flag, bit in zip(mask, text, strict=True))
                                   for text in completions[index])
            rejected = result["reason"] not in ("cap", "survives")
            counts["true_prefixes" if truth else "wrong_prefixes"] += 1
            counts["rejected"] += rejected
            counts["rejected_proper_partials"] += rejected and -1 in mask
            counts["survived_without_completion"] += not rejected and not legal_completion
            counts["caps"] += result["reason"] == "cap"
            if (rejected and legal_completion) or (truth and result["reason"] != "survives"):
                disagreements.append(dict(index=index, mask=masks, result=result,
                                          truth=truth, has_completion=legal_completion))
    return dict(seed=toy_seed, sheets=sheets, counts=dict(counts), disagreements=disagreements,
                oracle_cpu_s=oracle_job["child_cpu_s"], root_cpu_s=round(root_cpu_s, 6))


def bank_build(deadline):
    keep = read(BANK / "RETAINED.json")
    frozen_binary = verify(keep["frozen_stage1_build"][0], BANK / "generated/bt2021")
    assert Path(frozen_binary["path"]).name == "bt2021"
    sources = {Path(spec["path"]).name: spec for spec in keep["build_and_input_sources"]}
    frozen_source = verify(sources["bt2021_tree.cpp"], SCRIPTS / "bt2021_tree.cpp")
    verify(sources["wb2008_v1.cpp"], SCRIPTS / "wb2008_v1.cpp")
    retained = {Path(spec["path"]).name: spec for spec in keep["files"]}
    derived = []
    for name in ("ds2017_probe.inc", "ds2017_md2014.inc"):
        source = BANK / "generated" / name
        verify(retained[name], source)
        local = BUILD / name
        shutil.copyfile(source, local)
        derived.append(pin(local))
    # The frozen wrapper rejects non-16 widths before running the bank.
    # Only the wrapper's range check differs for the archived size-11 sheet.
    local_tree = BUILD / "sr2025_bt_width.cpp"
    text = (SCRIPTS / "bt2021_tree.cpp").read_text()
    old = "move->arcs.size() != 16"
    assert text.count(old) == 1
    local_tree.write_text(text.replace(old, "(move->arcs.size() < 2 || move->arcs.size() > 35)"))
    bank_width, job = build(local_tree, "sr2025-bt-width", deadline, "-I", SCRIPTS, "-I", BUILD)
    return dict(frozen_binary=frozen_binary, frozen_source=frozen_source, derived=derived,
                width_adapter_source=pin(local_tree), width_adapter_binary=pin(bank_width),
                width_adapter_build=job, width_adapter_change="Accept move supports from 2 to 35")


def intake():
    deadline = stage(0)
    mp_binary, mp_job = build(SCRIPTS / "mp2024_v1.cpp", "mp2024-v1", deadline)
    ancient = {Path(spec["path"]).name: spec for spec in read(MP / "RETAINED.json")["builds"]}
    mp_pin = verify(ancient["mp2024-v1"], mp_binary)
    root, root_job = build(SCRIPTS / "sr2025_v1.cpp", "sr2025-v1", deadline)
    tiny = {n: build(SCRIPTS / "sr2025_v1.cpp", f"sr2025-v1-{n}", deadline, f"-DMP_CARDS={n}")
            for n in (5, 6)}
    oracle, oracle_job = build(SCRIPTS / "sr2025_oracle.cpp", "sr2025-oracle", deadline)
    replays = root_replays(mp_binary, root, deadline)
    toys = toy_oracle({n: pair[0] for n, pair in tiny.items()}, oracle, deadline, "primary")
    checkpoint("STAGE0_ORACLE", **toys, status="PASS" if not toys["disagreements"] else "UNSOUND")
    assert not toys["disagreements"] and not toys["counts"]["caps"]
    assert toys["counts"]["rejected_proper_partials"]
    known = known_round_trip()
    bank = bank_build(deadline)
    checkpoint("STAGE0", status="PASS", mp2024_build=mp_pin, mp2024_build_process=mp_job,
               sr2025_build=pin(root), sr2025_build_process=root_job,
               toy_builds=[pin(pair[0]) | pair[1] for pair in tiny.values()],
               oracle=pin(oracle) | oracle_job, known_round_trip=known,
               archived_replays=replays, bank=bank,
               partial_input="Per-body length omits unknown suffix; no zero padding or trailing move.",
               sources=[pin(SCRIPTS / script) for script in
                        ("sr2025_v1.cpp", "sr2025_oracle.cpp", "sr2025_run.py", "mp2024_v1.cpp")])
