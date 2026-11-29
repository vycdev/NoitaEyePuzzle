"""Run the whole-message Separator practice-sheet experiment and seal its outputs."""

import argparse
from hashlib import sha256
from itertools import count, permutations
import os
from pathlib import Path
import py_compile
from random import Random
import select
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/movelazy_2063_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
SCRIPTS = ROOT / "scripts"
NATIVE = BUILD / "mm2063-v1"
BINDER = BUILD / "dh2054-diagnostic"
MI = ROOT / "results/moveinfer_2060_20261129"
HC = ROOT / "results/holecost_2054_20261129"
SEED = "2026-11-29/noita-practice/step-2063/mm2063-v1/d7c3dabc"
BUDGET = 600
BIND_SLICE = 180
MAX_SUPPORT = 16
AWAKE_LIMIT = 12600
CLOSEOUT = 180
VERSION = "mm2063-v1"
BASELINE = {"en-size08": 8, "fi-size10": 10, "en-size12": 12, "fi-size14": 14}
DEVS = {"en-dev12", "fi-dev14"}

# Imports reuse the archived synthetic generator and binder protocol.
from dh2050_build import FLAGS, build
from dh2050_run import (
    GEOMETRY, MODEL_PATHS, OLD, OUT as DH, TAGS, Sheets, dependencies, remember_fragments,
    unpack, wire, word_legal,
)
from dh2054_build import build_successor, compile_reader, diagnostic
from dr2012_model import (
    CELLS, LENGTHS, MIN_CORRECT, N, SPACE, draw, legal, make_key, replay, shuffle_control,
    support, trace, w4_control,
)
from mm2063_toy import compare, inverse
from sz1996_practice import digest

environment(WORK / "tmp")


def start():
    path = OUT / "START.json"
    if not path.exists():
        write(path, dict(step=2063, lane=1, version=VERSION, start_utc=utc(), start_awake=awake(),
                         clock="CLOCK_UPTIME_RAW", awake_limit_s=AWAKE_LIMIT, max_workers=2))
    return read(path)


def deadline(closeout=True):
    return start()["start_awake"] + AWAKE_LIMIT - (CLOSEOUT if closeout else 0)


def check():
    if awake() >= deadline():
        raise TimeoutError("Measured awake time reached the three-minute closeout reserve")


def checkpoint(name, **data):
    result = dict(utc=utc(), awake_s=round(awake() - start()["start_awake"], 3), **data)
    write(OUT / (name + ".json"), result)
    print(name, result.get("status", ""), "awake", result["awake_s"], flush=True)
    return result


def derive(label):
    return int.from_bytes(sha256(f"{SEED}/{label}".encode()).digest()[:8], "big")


def stage_start(name, **data):
    check()
    checkpoint(name + "_START", status="RUNNING", **data)


def folder(*parts):
    path = WORK.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def prior_packets():
    cached = {p["path"]: p for p in read(MI / "RETAINED.json")["primary"]}
    packets = {}
    for name, result in read(MI / "STAGE1.json")["rows"].items():
        base = MI / "generated/pilot" / name
        paths = [base / f"{t}.json" for t in ("packet", "answer")]
        packet, answer = (read(ROOT / verify(cached[str(p.relative_to(ROOT))])["path"]) for p in paths)
        assert packet["glyphs"] == answer["glyphs"]
        assert packet["space"] == answer["key"]["sites"][SPACE]
        assert len([g for g in packet["deck"] if g < 0]) == 16
        assert all(g < 0 or g == p for g, p in zip(packet["deck"], answer["key"]["physical"], strict=True))
        assert result["answer"] == cached[str(paths[1].relative_to(ROOT))]
        packets[name] = packet, answer, [cached[str(p.relative_to(ROOT))] for p in paths]
    assert len(packets) == 10 and DEVS <= packets.keys()
    return packets


def archive_rebuild():
    previous = read(MI / "FREEZE.json")
    sources = [verify(p) for p in previous["sources"] if "scripts/mi2060_" in p["path"]]
    assert {Path(p["path"]).name for p in sources} >= {"mi2060_infer.py", "mi2060_worker.py"}
    bytecode = []
    for spec in sources:
        path = WORK / (Path(spec["path"]).stem + ".pyc")
        py_compile.compile(str(ROOT / spec["path"]), str(path), dfile=spec["path"], doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
        bytecode.append(pin(path))
    build(BUILD)
    build_successor(BUILD)
    compile_reader(BUILD, BINDER.name, diagnostic((BUILD / "dh2050_v1.cpp").read_text()))
    archived = read(MI / "STAGE0.json")
    binaries = [verify(p, BUILD / Path(p["path"]).name) for p in archived["binder"]["builds"]]
    from mi2060_toy import run
    assert run() == archived["toys"]
    return dict(inferrer_sources=sources, inferrer_bytecode=bytecode, inferrer_replayed_toys=len(archived["toys"]),
                inferrer_archived_binary=False, binder_builds=binaries)


def native_wire(deck, glyphs, space, maximum, budget, answer=None):
    lines = [[len(deck), space, maximum, budget, deadline()], deck,
             *([len(body), *body] for body in glyphs)]
    if answer:
        lines.append(inverse(answer["key"]["row"]))
        lines.extend([int(a == SPACE) for a in body] for body in answer["plain"])
    return "\n".join(" ".join(map(str, line)) for line in lines) + "\n"


def bounded_run(command, incoming, outgoing, log):
    check()
    with incoming.open() as source, outgoing.open("w") as dest, log.open("w") as err:
        subprocess.run(command, stdin=source, stdout=dest, stderr=err, cwd=incoming.parent, check=True,
                       timeout=max(0.1, deadline() - awake() + 3))
    return outgoing.read_text()


def summarize(text):
    stats, moves, decisions = {}, [], []
    for line in text.splitlines():
        kind, *fields = line.split()
        if kind == "move":
            moves.append((float(fields[0]), tuple(map(int, fields[1:]))))
        elif kind == "stats":
            reason, cpu, *counts = fields
            stats = dict(reason=reason, cpu_s=float(cpu))
            keys = ("nodes", "visited_cells", "emissions", "weak_cuts", "bank_cuts", "domain_cuts",
                    "hole_forks", "deepest_cells", "deepest_known", "assigned", "forced_support", "spaces")
            stats.update(zip(keys, map(int, counts), strict=True))
        elif kind in ("depths", "edges", "cap", "cap_edges"):
            stats[kind] = list(map(int, fields))
        elif kind == "oracle_edge":
            keys = ("depth", "source", "target", "blind_rank", "domain")
            decisions.append(dict(zip(keys, map(int, fields), strict=True)))
        else:
            raise ValueError(f"Unknown search line {kind}")
    assert stats and len(moves) == stats["emissions"]
    return stats, moves, decisions


def native_run(path, mode, text):
    incoming, dest, log = [path / (x + ".txt") for x in ("native_in", "native_out", "native_log")]
    incoming.write_text(text)
    out = bounded_run([str(NATIVE), mode], incoming, dest, log)
    return summarize(out)


def stage0():
    stage_start("STAGE0", required="Archive pins, complete toy move sets with and without holes, 9-body replay")
    try:
        archive_file = WORK / "archives.json"
        if archive_file.exists():
            archives = read(archive_file)
            for item in (archives["binder_builds"] + archives["inferrer_sources"] +
                         archives["inferrer_bytecode"]):
                verify(item)
        else:
            archives = archive_rebuild()
            write(archive_file, archives)
        subprocess.run([*FLAGS, str(SCRIPTS / "mm2063_v1.cpp"), "-o", str(NATIVE)], check=True,
                       timeout=max(1, min(60, deadline() - awake())))

        def toy(index, deck, glyphs, space, maximum):
            path = folder("toys", f"{index:02d}-h{deck.count(-1)}")
            stats, moves, _ = native_run(path, "toy", native_wire(deck, glyphs, space, maximum, 60))
            return {row for _, row in moves}, stats

        toys = compare(toy)
        packet, dev, pins = prior_packets()["en-dev12"]
        assert dev["key"]["advance"] == 1 and support(dev["key"]) == 12
        assert replay(dev["key"], dev["plain"], packet["glyphs"]) == LENGTHS
        model_pins = [verify(p) for p in read(MI / "FREEZE.json")["inputs"] if p["path"].endswith(".lm")]
        assert {ROOT / p["path"] for p in model_pins} == set(MODEL_PATHS)
        checkpoint("STAGE0", status="PASS", archives=archives, toys=toys, build=pin(NATIVE),
                   moves_checked=sum(t["moves"] for t in toys),
                   physical_checks=sum(t["physical_checks"] for t in toys),
                   models=model_pins,
                   dev=dict(pins=pins, replayed_bodies=9, replayed_characters=sum(LENGTHS)))
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", detail=str(error))
        raise


def stage_ready():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    verify(read(OUT / "STAGE0.json")["build"])
    verify(next(p for p in read(OUT / "STAGE0.json")["archives"]["binder_builds"]
                if p["path"].endswith("/dh2054-diagnostic")))


def source_exclusions():
    records = [read(OLD / "STAGE3.json")["rows"][tag]["source"] for tag in TAGS]
    for path in (DH / "STAGE1.json", HC / "ABORTED_P2.json", HC / "STAGE2.json", MI / "GATE_B.json"):
        records += read(path)["attempted_source_windows"]
    return records


def factory_for(exclusions):
    arch = read(DH / "FREEZE.json")
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], ())
    for book in arch["books"].values():
        verify(book["local"])
    remember_fragments(factory, arch, exclusions)
    return factory, arch["books"]


def fresh_sheet(factory, books, tag, label, width, attempted):
    book = books[tag[:2]]
    for i in range(128):
        check()
        case = draw(factory, book["spec"], ROOT / book["local"]["path"],
                    f"{SEED}/{label}/{tag}/word-legal/{i}", width, check)
        attempted.append(case["source"])
        if word_legal(case["plain"]):
            break
    else:
        raise RuntimeError(f"Exhausted the word-legal draws for {tag}")
    k = case["key"]
    reset = [k["physical"][i * k["advance"] % N] for i in range(N)]
    case["key"] = make_key(reset, 1, k["sites"], k["row"])
    assert replay(case["key"], case["plain"], case["glyphs"]) == LENGTHS
    return case


def mask(reset, seed, holes):
    hidden = set(Random(seed).sample(range(N), N)[:holes])
    return [g if p not in hidden else -1 for p, g in enumerate(reset)]


def public_case(path, glyphs, deck, site, seed):
    packet = dict(glyphs=glyphs, deck=deck, space=site, seed=seed, max_support=MAX_SUPPORT)
    write(path / "packet.json", packet)
    return packet


def bind(path, packet, row, site, budget):
    in_file, out_file, log_file = [path.with_suffix(ext) for ext in (".in", ".out", ".log")]
    text = wire(packet["glyphs"], packet["deck"], 1, budget, packet["seed"], deadline(), mode=2)
    in_file.write_text(text + " ".join(map(str, [site, *row])) + "\n")
    raw = bounded_run([str(BINDER), *map(str, MODEL_PATHS)], in_file, out_file, log_file)
    stats, entries = unpack(raw, 1)
    assert stats["cpu_s"] <= budget + 0.1, stats
    assert not stats["awake_cap"], stats
    for entry in entries:
        key = entry["key"]
        assert legal(key) and key["sites"][SPACE] == site and tuple(key["row"]) == row
        assert all(g < 0 or g == p for g, p in zip(packet["deck"], key["physical"], strict=True))
        assert replay(key, trace(key, packet["glyphs"]), packet["glyphs"]) == LENGTHS
    return dict(cpu_s=stats["cpu_s"], strict_depth=stats["exact_replay_depth"], legal_keys=len(entries),
                width=sum(i != q for i, q in enumerate(row)), files=[pin(p) for p in (in_file, out_file, log_file)]), entries


def filesystem_pins(path):
    return [pin(p) for p in sorted(path.iterdir()) if p.is_file()]


def open_edges(row):
    inverse_known = {p: s for s, p in enumerate(row) if p >= 0}
    return dict(
        sources=[p for p, q in enumerate(row) if q < 0 and inverse_known.get(p, p) != p],
        targets=[p for p, q in enumerate(row) if q >= 0 and q != p and p not in inverse_known],
        unqueried=sum(q < 0 for q in row),
    )


def grade(case, key):
    if key is None:
        return dict(legal=False, replayed_bodies=0, correct=0, exact=False, threshold=False)
    plaintext = trace(key, case["glyphs"])
    assert replay(key, plaintext, case["glyphs"]) == LENGTHS
    result = dict(legal=True, replayed_bodies=9)
    if "plain" in case:
        planted = case["plain"]
        correct = sum(a == b for x, y in zip(planted, plaintext, strict=True)
                      for a, b in zip(x, y, strict=True))
        assert replay(case["key"], planted, case["glyphs"]) == LENGTHS
        result.update(correct=correct, exact=correct == CELLS, threshold=correct >= MIN_CORRECT,
                      equivalent_differences=CELLS - correct)
    return result


def anonymous_witness(packet, row, space):
    """Certify a first survivor on the fully supplied deck before naming."""
    reset = packet["deck"]
    assert all(g >= 0 for g in reset)
    sites = {space}
    for body in packet["glyphs"]:
        deck = reset
        for g in body:
            site = deck.index(g)
            sites.add(site)
            deck = deck[1:] + deck[:1]
            if site == space:
                deck = [deck[p] for p in row]
    forbidden = inverse(row)[(space - 1) % N]
    for i in range(1, N):
        p = (space + i) % N
        if len(sites) == 27:
            break
        if p != forbidden and all((p + delta) % N not in sites for delta in (-1, 0, 1)):
            sites.add(p)
    key = make_key(reset, 1, [*sorted(sites - {space}), space], row)
    assert replay(key, trace(key, packet["glyphs"]), packet["glyphs"]) == LENGTHS


def record_result(path, packet, stats, moves, binding, key, answer, budget):
    chosen = None
    if key:
        chosen = path / "selected.json"
        write(chosen, dict(key=key, plaintext=trace(key, packet["glyphs"])))
    search_cpu = stats["cpu_s"]
    binder_cpu = sum(attempt["cpu_s"] for attempt in binding)
    assert search_cpu + binder_cpu < budget + 0.15
    assert sum(stats["depths"]) == stats["deepest_cells"]
    return dict(n=CELLS, move_size=support(answer["key"]) if "plain" in answer else None,
                holes=[p for p, g in enumerate(packet["deck"]) if g < 0], search=stats, binder=binding,
                planted_move_emitted=("plain" in answer and
                                      tuple(answer["key"]["row"]) in {row for _, row in moves}),
                distinct_survivors=len({row for _, row in moves}), search_cpu_s=search_cpu,
                binder_cpu_s=binder_cpu, cpu_s=search_cpu + binder_cpu, budget_cpu_s=budget,
                selected=pin(chosen) if key else None, **grade(answer, key))


def baseline():
    stage_ready()
    stage_start("STAGE1", sizes=BASELINE, holes=0, budget_cpu_s=BUDGET, known_letters=0,
                scheduling="Two first-witness searches at a time, then bind each full survivor")
    factory, books = factory_for(source_exclusions())
    paths, attempts, cases, packets, sealed = {}, [], {}, {}, {}
    for tag, width in BASELINE.items():
        paths[tag] = path = folder("baseline", tag)
        cases[tag] = case = fresh_sheet(factory, books, tag, "baseline", width, attempts)
        write(folder("evaluator", "baseline", tag) / "answer.json", case)
        packets[tag] = packet = public_case(path, case["glyphs"], case["key"]["physical"],
                                             case["key"]["sites"][SPACE], derive("baseline/" + tag))
        (path / "native_in.txt").write_text(native_wire(packet["deck"], packet["glyphs"],
                                                       packet["space"], MAX_SUPPORT, BUDGET))
    tags = list(BASELINE)
    rows = {}
    for i in range(0, len(tags), 2):
        check()
        procs = {}
        try:
            for tag in tags[i:i+2]:
                path = paths[tag]
                with (path / "native_in.txt").open() as source, (path / "native_out.txt").open("w") as dest, \
                        (path / "native_log.txt").open("w") as log:
                    procs[tag] = subprocess.Popen([str(NATIVE), "first"], cwd=path,
                                                  stdin=source, stdout=dest, stderr=log)
            for tag, proc in procs.items():
                assert proc.wait(timeout=max(.1, deadline() - awake() + 3)) == 0, tag
        finally:
            for proc in procs.values():
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        for tag in tags[i:i+2]:
            path, packet = paths[tag], packets[tag]
            stats, moves, _ = summarize((path / "native_out.txt").read_text())
            binding, key = [], None
            if moves:
                anonymous_witness(packet, moves[0][1], packet["space"])
                budget = BUDGET - stats["cpu_s"] - .05
                if budget > 0:
                    info, entries = bind(path / "binder-001", packet, moves[0][1], packet["space"], budget)
                    binding.append(info)
                    if entries:
                        key = entries[-1]["key"]
            # Seal all solver output before computing grades.
            sealed[tag] = dict(files=filesystem_pins(path), answer_sha256=digest(cases[tag]))
            write(OUT / "STAGE1_SEAL.json", sealed)
            result = record_result(path, packet, stats, moves, binding, key, cases[tag], BUDGET)
            rows[tag] = result
            write(path / "grade.json", result)
            print(tag, stats["reason"], stats["nodes"], stats["deepest_cells"],
                  round(result["cpu_s"], 3), "CPU s", flush=True)
    # With the entire deck fixed, a native full survivor is already a
    # replay-equivalent move. Binder output measures the separate naming step.
    found = sum(r["distinct_survivors"] > 0 for r in rows.values())
    checkpoint("STAGE1", status="COMPLETE", found=found, reads=sum(r["legal"] for r in rows.values()),
               cpu_s=sum(r["cpu_s"] for r in rows.values()), rows=rows, attempted_source_windows=attempts,
               next_stage="pilot" if found else "stage2b")


def lines_from(proc):
    """Read one waiting child without polling or waiting past the run deadline."""
    fd = proc.stdout.fileno()
    data = b""
    while True:
        remaining = deadline() - awake() + 3
        if remaining <= 0 or not select.select([fd], [], [], remaining)[0]:
            raise TimeoutError("Native move search reached the awake deadline")
        chunk = os.read(fd, 65536)
        if not chunk:
            assert not data
            return
        data += chunk
        while b"\n" in data:
            line, data = data.split(b"\n", 1)
            yield line.decode()


def solve_at_site(path, packet, site, budget):
    """Send every distinct full survivor to the unmodified supplied-move binder."""
    text = native_wire(packet["deck"], packet["glyphs"], site, MAX_SUPPORT, budget)
    (path / "native_in.txt").write_text(text)
    tried, binding, key, binder_cpu = set(), [], None, 0.0
    with (path / "native_log.txt").open("w") as err, (path / "native_out.txt").open("w") as out, \
            (path / "continuations.txt").open("w") as replies:
        with subprocess.Popen([str(NATIVE), "search"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=err, cwd=path) as proc:
            try:
                proc.stdin.write(text.encode())
                proc.stdin.flush()
                for line in lines_from(proc):
                    out.write(line + "\n")
                    if not line.startswith("move "):
                        continue
                    _, native_cpu, *pull = line.split()
                    row = tuple(map(int, pull))
                    remaining = budget - binder_cpu - float(native_cpu) - .05
                    if row not in tried and remaining > 0:
                        tried.add(row)
                        number = len(binding) + 1
                        result, entries = bind(path / f"binder-{number:04d}", packet, row, site,
                                               min(BIND_SLICE, remaining))
                        binding.append(result)
                        binder_cpu += result["cpu_s"]
                        if entries:
                            key = entries[-1]["key"]
                    limit = 0 if key else budget - binder_cpu
                    if limit <= float(native_cpu) + .05:
                        limit = 0
                    reply = f"{limit:.9f}\n"
                    replies.write(reply)
                    proc.stdin.write(reply.encode())
                    proc.stdin.flush()
                assert proc.wait(timeout=max(.1, deadline() - awake() + 3)) == 0
            finally:
                if proc.poll() is None:
                    proc.kill()
    stats, moves, _ = summarize((path / "native_out.txt").read_text())
    return stats, moves, binding, key


def seal_job(seal_name, tag, path, answer):
    path_seal = OUT / (seal_name + "_SEAL.json")
    seals = read(path_seal) or {}
    seals[tag] = dict(files=filesystem_pins(path), answer_sha256=digest(answer))
    write(path_seal, seals)
    return seals[tag]


def evaluate_job(phase, tag, path, packet, answer, budget):
    check()
    stats, moves, binding, key = solve_at_site(path, packet, packet["space"], budget)
    seal = seal_job(phase, tag, path, answer)
    for record in seal["files"]:
        verify(record)
    row = record_result(path, packet, stats, moves, binding, key, answer, budget)
    write(path / "grade.json", row)
    print(tag, stats["reason"], stats["nodes"], stats["deepest_cells"],
          round(row["cpu_s"], 3), "CPU s", flush=True)
    return row


def pilot():
    stage_ready()
    assert read(OUT / "STAGE1.json")["found"] > 0
    stage_start("STAGE2", budget_cpu_s=BUDGET, holes=16, required=6, required_dev=1)
    rows = {}
    for tag, (archive, answer, pins) in prior_packets().items():
        path = folder("pilot", tag)
        packet = public_case(path, archive["glyphs"], archive["deck"], archive["space"], derive("pilot/" + tag))
        rows[tag] = evaluate_job("STAGE2", tag, path, packet, answer, BUDGET)
        rows[tag]["archive_inputs"] = pins
        checkpoint("STAGE2_PROGRESS", status="RUNNING", rows=rows)
    legal_count = sum(row["legal"] for row in rows.values())
    dev_count = sum(rows[tag]["legal"] for tag in DEVS)
    checkpoint("STAGE2", status="PASS" if legal_count >= 6 and dev_count >= 1 else "FAIL",
               legal=legal_count, dev=dev_count, exact=sum(row["exact"] for row in rows.values()),
               cpu_s=sum(row["cpu_s"] for row in rows.values()), rows=rows)


def prefix_oracle(answer, depths, candidates):
    """Enumerate a small target frontier with all other planted edges fixed."""
    true = answer["key"]
    space, reset = true["sites"][SPACE], true["physical"]
    glyphs = [body[:n] for body, n in zip(answer["glyphs"], depths, strict=True)]
    if not any(glyphs):
        glyphs = [body[:8] for body in answer["glyphs"]]
    push = inverse(true["row"])
    chosen = list(dict.fromkeys(candidates))[-4:]
    trials, hits, true_hit = 0, 0, False
    for targets in permutations([push[p] for p in chosen]):
        alternative = push[:]
        for source, target in zip(chosen, targets, strict=True):
            alternative[source] = target
        trial = make_key(reset, 1, true["sites"], inverse(alternative))
        trials += 1
        if not legal(trial) or support(trial) > MAX_SUPPORT:
            continue
        plaintext = trace(trial, glyphs)
        if any(a > SPACE for body in plaintext for a in body):
            continue
        replay(trial, plaintext, glyphs)
        hits += 1
        true_hit |= alternative == push
    return dict(varied_sources=chosen, complete_candidates=trials, legal_prefixes=hits, planted_prefix=true_hit,
                cells=sum(map(len, glyphs)))


def stage2b():
    stage_ready()
    pilot_data = read(OUT / "STAGE2.json")
    baseline_data = read(OUT / "STAGE1.json")
    stage = "pilot" if pilot_data else "baseline"
    scored = pilot_data or baseline_data
    assert (pilot_data and scored["status"] == "FAIL") or (not pilot_data and not scored["found"])
    stage_start("STAGE2B", failed_stage=stage, candidates=list(scored["rows"]))
    old = prior_packets() if pilot_data else {}
    results = {}
    for tag, row in scored["rows"].items():
        check()
        path = folder("stage2b", tag)
        packet = read(WORK / stage / tag / "packet.json")
        if pilot_data:
            answer = old[tag][1]
        else:
            answer = (read(WORK / "evaluator" / stage / tag / "answer.json") or
                      read(WORK / stage / tag / "answer.json"))
        seals = read(OUT / ("STAGE2_SEAL.json" if pilot_data else "STAGE1_SEAL.json"))
        assert digest(answer) == seals[tag]["answer_sha256"]
        assert replay(answer["key"], answer["plain"], packet["glyphs"]) == LENGTHS
        text = native_wire(packet["deck"], packet["glyphs"], packet["space"], MAX_SUPPORT, 30, answer)
        stats, moves, decisions = native_run(path, "oracle", text)
        witnessed = len(moves) == 1 and moves[0][1] == tuple(answer["key"]["row"])
        search = row["search"]
        if not witnessed or (search["reason"] == "exhausted" and not row["planted_move_emitted"]):
            prefix = prefix_oracle(answer, stats["depths"], [d["source"] for d in decisions])
            assert prefix["planted_prefix"], prefix
            diagnosis = ("planted move pruned by the implementation" if stats["reason"] == "exhausted" or witnessed
                         else "planted-path check timed out")
        else:
            prefix = None
            if row["legal"]:
                diagnosis = "legal move bound and replayed"
            elif not row["planted_move_emitted"]:
                diagnosis = "planted move never reached before the search cap"
            elif search["reason"] == "exhausted" and row["distinct_survivors"] > 1:
                diagnosis = "planted move reached among multiple weak survivors; binder unresolved"
            else:
                diagnosis = "planted move reached; binder unresolved within budget"
        results[tag] = dict(diagnosis=diagnosis, oracle_witness=witnessed, oracle_cpu_s=stats["cpu_s"],
                            oracle_depth=stats["deepest_cells"], oracle_branches=decisions,
                            prefix_brute=prefix, blind_reason=search["reason"],
                            blind_depth=search["deepest_cells"], blind_depths=search["depths"],
                            blind_open_at_deepest=open_edges(search["edges"]),
                            cap_depth=search["cap"][0], cap_open=open_edges(search["cap_edges"]),
                            cap_depths=search["cap"][4:], capped=search["reason"] in ("cpu_cap", "awake_cap"),
                            emitted=row["distinct_survivors"], exhaustive=search["reason"] == "exhausted",
                            binder_legal=row["legal"], nodes=search["nodes"], files=filesystem_pins(path))
    checkpoint("STAGE2B", status="COMPLETE", failed_stage=stage, rows=results,
               oracle_witnesses=sum(r["oracle_witness"] for r in results.values()),
               oracle_cpu_s=sum(r["oracle_cpu_s"] for r in results.values()))


def freeze():
    stage_ready()
    check()
    pilot_data = read(OUT / "STAGE2.json")
    sources = [*dependencies(), *(SCRIPTS / x for x in (
        "mm2063_run.py", "mm2063_toy.py", "mm2063_v1.cpp", "dh2050_replay.hpp",
        "dh2050_search.hpp", "dh2050_reader.patch", "dh2054_build.py", "dr2012_v1.cpp",
    ))]
    correctness = read(OUT / "STAGE0.json")
    arch = read(DH / "FREEZE.json")
    inputs = [ROOT / GEOMETRY, DH / "FREEZE.json", DH / "STAGE1.json", HC / "ABORTED_P2.json",
              HC / "STAGE2.json", OLD / "STAGE3.json", MI / "GATE_B.json",
              OUT / "STAGE1.json", *MODEL_PATHS]
    if pilot_data:
        inputs.append(OUT / "STAGE2.json")
    checkpoint("FREEZE", status="FROZEN_P8_READY" if pilot_data and pilot_data["status"] == "PASS"
               else "FROZEN_P8_GATED", version=VERSION, seed_root=SEED, sources=[pin(p) for p in sorted(set(sources))],
               builds=[correctness["build"], *correctness["archives"]["binder_builds"]],
               books=arch["books"], inputs=[pin(p) for p in inputs], framing=arch["framing"],
               max_support=MAX_SUPPORT, known_letters=0, awake_limit_s=AWAKE_LIMIT, max_workers=2,
               ordering=("Earliest forced body frontier; minimum legal outgoing domain across blocked known "
                         "frontiers; clock and body index ties; fixed first, then reader reuse and smaller support; "
                         "deferred hole forks consider nonspace first"),
               binder_slice_cpu_s=BIND_SLICE, selection="First candidate with a legal binder replay; last binder improvement",
               baseline="2 concurrent first-witness native searches followed by binder; 600 CPU s combined per sheet",
               pilot="Four diagnostic, four P2 and two large-move development packets from step 2060. Six legal "
                     "nine-body binder replays required, with at least one of the two development packets.",
               gate=dict(name="P8", tags=TAGS, supplied="16 randomly marked holes, supplied space site",
                         move_size="uniform 8 through 14 per candidate, independently of source and masks",
                         accepted="3/4 legal independent nine-body replays, 1007/1027 or more correct characters "
                                  "and residual edits certified by replay; all four controls keyless",
                         budget_cpu_s=BUDGET, replacement="Draw deterministic replacements until each tag "
                         "has a supplied-move read with at least 1007 correct cells or the awake limit expires.",
                         controls="First feasible W4 parent in tag order with new seeds per round; FI1 matched glyph shuffle; EN2 two "
                                  "disjoint swaps among four unmasked cards; FI2 random reset with the same mask",
                         sealing="Solver receives glyphs, deck, supplied site, seed and support cap only. "
                                 "Answers are stored separately from solver working directories. Seal all eight input "
                                 "packets before running the solver and all eight outputs before scoring."),
               report_only=dict(holes=[24, 32], tags=["en1", "fi1"],
                                unknown_site_tag="en1", unknown_site_total_cpu_s=1200,
                                hidden_site_rank="Legal binder result, deepest known reads, deepest reads, then site index"))


def verified_freeze():
    path = OUT / "FREEZE.json"
    assert path.read_bytes() == subprocess.check_output(
        ["git", "show", f"origin/main:{path.relative_to(ROOT)}"], cwd=ROOT)
    data = read(path)
    assert data["status"] == "FROZEN_P8_READY"
    for item in data["sources"] + data["builds"] + data["inputs"]:
        verify(item)
    return data


def p8():
    frozen = verified_freeze()
    stage_start("P8", freeze=pin(OUT / "FREEZE.json"), budget_cpu_s=BUDGET, controls=4)
    excluded = source_exclusions() + read(OUT / "STAGE1.json")["attempted_source_windows"]
    factory, books = factory_for(excluded)
    plants, packets, attempts, calibration = {}, {}, [], {}
    for tag in frozen["gate"]["tags"]:
        calibration[tag] = []
        for draw_number in count():
            check()
            label = f"p8/{tag}/{draw_number}"
            width = Random(derive(label + "/size")).randint(8, 14)
            case = fresh_sheet(factory, books, tag, label, width, attempts)
            deck = mask(case["key"]["physical"], derive(label + "/holes"), 16)
            space = case["key"]["sites"][SPACE]
            path = folder("p8_baseline", tag, str(draw_number))
            answer_path = folder("evaluator", "p8_baseline", tag, str(draw_number)) / "answer.json"
            write(answer_path, case)
            packet = public_case(path, case["glyphs"], deck, space, derive(label + "/binder"))
            result, entries = bind(path / "supplied", packet, tuple(case["key"]["row"]), space, BUDGET)
            seal = seal_job("P8_BASELINE", f"{tag}/{draw_number}", path, case)
            score = grade(case, entries[-1]["key"] if entries else None)
            calibration[tag].append(dict(label=label, width=width, answer=pin(answer_path),
                                         binder=result, seal=seal["answer_sha256"], **score))
            checkpoint("P8_BASELINE_PROGRESS", status="RUNNING", rows=calibration,
                       attempted_source_windows=attempts)
            if score["threshold"]:
                plants[tag], packets[tag] = case, packet
                break
    checkpoint("P8_BASELINE", status="COMPLETE", rows=calibration, attempted_source_windows=attempts)

    controls = {}
    for retry in count():
        for tag, case in plants.items():
            try:
                w4 = w4_control(case, derive(f"p8/W4/{tag}/{retry}"), check)
            except RuntimeError as exc:
                if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
            else:
                controls["W4"] = w4, tag, packets[tag]["deck"]
                break
        if controls:
            break
    controls["shuffle"] = shuffle_control(plants["fi1"], derive("p8/shuffle")), "fi1", packets["fi1"]["deck"]
    wrong_deck = packets["en2"]["deck"][:]
    wrong = Random(derive("p8/wrong")).sample([p for p, g in enumerate(wrong_deck) if g >= 0], 4)
    for a, b in zip(wrong[::2], wrong[1::2], strict=True):
        wrong_deck[a], wrong_deck[b] = wrong_deck[b], wrong_deck[a]
    controls["wrong"] = dict(role="wrong", glyphs=plants["en2"]["glyphs"], swaps=wrong), "en2", wrong_deck
    random_deck = Random(derive("p8/random")).sample(range(N), N)
    random_deck = [g if known >= 0 else -1 for known, g in zip(packets["fi2"]["deck"], random_deck, strict=True)]
    controls["random"] = dict(role="random", glyphs=plants["fi2"]["glyphs"]), "fi2", random_deck

    jobs, rows = {}, {}
    kits = {tag: (case, tag, packets[tag]["deck"]) for tag, case in plants.items()} | controls
    for tag, (case, parent, deck) in kits.items():
        path = folder("p8", tag)
        evaluator = folder("evaluator", "p8", tag) / "answer.json"
        write(evaluator, case)
        packet = public_case(path, case["glyphs"], deck, packets[parent]["space"], derive("p8/blind/" + tag))
        jobs[tag] = path, evaluator, packet
    checkpoint("P8_INPUT_SEAL", status="SEALED", cases={
        tag: dict(packet=pin(path / "packet.json"), answer=pin(evaluator))
        for tag, (path, evaluator, _) in jobs.items()})
    solver_results = {}
    for tag, (path, _, packet) in jobs.items():
        check()
        solver_results[tag] = solve_at_site(path, packet, packet["space"], BUDGET)
        seal_job("P8", tag, path, kits[tag][0])
    seals = read(OUT / "P8_SEAL.json")
    for tag, (path, evaluator, packet) in jobs.items():
        case, parent, _ = kits[tag]
        assert seals[tag]["answer_sha256"] == digest(case)
        for item in seals[tag]["files"]:
            verify(item)
        stats, moves, binding, key = solver_results[tag]
        rows[tag] = record_result(path, packet, stats, moves, binding, key, case, BUDGET)
        rows[tag].update(parent=parent, answer=pin(evaluator))
        checkpoint("P8_PROGRESS", status="RUNNING", rows=rows)
    passed = sum(rows[tag]["threshold"] for tag in plants)
    control_keys = sum(rows[tag]["legal"] for tag in controls)
    checkpoint("P8", status="PASS" if passed >= 3 and not control_keys else "FAIL", passed=passed,
               control_keys=control_keys, rows=rows, cpu_s=sum(row["cpu_s"] for row in rows.values()))


def report_rungs():
    verified_freeze()
    assert read(OUT / "P8.json")["status"] == "PASS"
    stage_start("STAGE4", report_only=True, hole_rungs=[24, 32], unknown_site_total_cpu_s=1200)
    baseline = read(OUT / "P8_BASELINE.json")["rows"]
    panel = read(OUT / "P8.json")["rows"]
    plants = {tag: read(ROOT / verify(panel[tag]["answer"])["path"]) for tag in ("en1", "fi1")}
    for h in (24, 32):
        rows = {}
        for tag, case in plants.items():
            label = baseline[tag][-1]["label"]
            deck = mask(case["key"]["physical"], derive(label + "/holes"), h)
            path = folder("stage4", f"h{h}-{tag}")
            packet = public_case(path, case["glyphs"], deck, case["key"]["sites"][SPACE],
                                 derive(f"stage4/h{h}/{tag}"))
            rows[tag] = evaluate_job(f"STAGE4_H{h}", tag, path, packet, case, BUDGET)
        checkpoint(f"STAGE4_H{h}", status="COMPLETE", rows=rows, reads=sum(r["legal"] for r in rows.values()))
    case = plants["en1"]
    old = read(WORK / "p8" / "en1" / "packet.json")
    path = folder("stage4", "hidden-site-en1")
    packet = public_case(path, old["glyphs"], old["deck"], None, derive("stage4/hidden-site"))
    rows = {}
    for site in range(N):
        site_path = folder("stage4", "hidden-site-en1", str(site))
        stats, moves, binding, key = solve_at_site(site_path, packet, site, 1200 / N - .01)
        rows[site] = dict(search=stats, distinct_survivors=len({row for _, row in moves}), binder=binding,
                          files=filesystem_pins(site_path), found=bool(key))
        if key:
            write(site_path / "selected.json", dict(key=key, plaintext=trace(key, packet["glyphs"])))
    ranking = sorted(rows, key=lambda s: (-rows[s]["found"], -rows[s]["search"]["deepest_known"],
                                         -rows[s]["search"]["deepest_cells"], s))
    true_site = case["key"]["sites"][SPACE]
    checkpoint("STAGE4", status="COMPLETE", scoped="report only", true_rank=ranking.index(true_site) + 1,
               sites=len(ranking), true_site=true_site, ranking=ranking, rows=rows,
               cpu_s=sum(row["search"]["cpu_s"] + sum(b["cpu_s"] for b in row["binder"])
                         for row in rows.values()))


def retain():
    stage_ready()
    counts = {}
    for name in ("STAGE1", "STAGE2", "P8_BASELINE", "P8", "STAGE4_H24", "STAGE4_H32"):
        seals = read(OUT / f"{name}_SEAL.json")
        if seals is None:
            continue
        for seal in seals.values():
            for item in seal["files"]:
                verify(item)
        counts[name] = len(seals)
    freeze_data = read(OUT / "FREEZE.json")
    for item in freeze_data["sources"] + freeze_data["builds"] + freeze_data["inputs"]:
        verify(item)

    # Inventory only this run's own generated output tree. Its build and
    # practice packets are deliberately kept for later end-to-end work.
    files = []
    for directory, subdirs, names in os.walk(WORK):
        subdirs[:] = sorted(d for d in subdirs if d != "tmp")
        for name in sorted(names):
            path = Path(directory) / name
            if path != WORK / "manifest.json":
                files.append(pin(path))
    manifest = WORK / "manifest.json"
    write(manifest, files)
    size = sum(p["bytes"] for p in files)
    checkpoint("RETAINED", status="KEPT", file_count=len(files), bytes=size, full_manifest=pin(manifest),
               primary=[p for p in files if Path(p["path"]).name in ("mm2063-v1", "dh2054-diagnostic",
                                                                     "packet.json", "answer.json",
                                                                     "native_out.txt", "selected.json")],
               regeneration="See REPRODUCE.md")
    checkpoint("CHECKS", status="PASS", sealed_cases=counts, stage0=pin(OUT / "STAGE0.json"), freeze=pin(OUT / "FREEZE.json"),
               assessed_stages=[name for name in ("STAGE1", "STAGE2", "STAGE2B", "P8", "STAGE4")
                                if (OUT / (name + ".json")).is_file()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "baseline", "pilot", "stage2b", "freeze",
                                          "p8", "report_rungs", "retain"))
    args = parser.parse_args()
    globals()[args.stage]()


if __name__ == "__main__":
    main()
