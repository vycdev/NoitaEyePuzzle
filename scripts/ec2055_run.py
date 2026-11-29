"""Synthetic practice for wrong starting cards in the Separator reader."""

import argparse
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
from random import Random
import re
import shutil
from statistics import median
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/deckerr_2055_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = Path("results/deckholes_2050_20261129")
ARCHIVE = ROOT.parent / "NoitaEyePuzzle" / OLD
LM = [WORK / f"{lang}.lm" for lang in ("en", "fi")]
sys.dont_write_bytecode = True
environment(WORK / "tmp")

from cz1759_sources import normalize
from dh2050_build import FLAGS, build
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, draw, make_key, replay, support, trace
from ec2055_build import build_probe
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY, digest

TITLES = {
    "en1": (79726, "The house of the Falcon"),
    "en2": (75548, "A time of terror"),
    "fi1": (76577, "Maailman toinen puoli"),
    "fi2": (79728, "Maan suola"),
}
RUNGS = (0, 2, 4, 8)
SCOUT_CPU, RANK_CPU = 280, 300
SEED_ROOT = "step-2055/Separator-practice/2026-11-29/ec2055-probe"


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def begin(stage):
    check(120)
    checkpoint(f"STAGE{stage}_START", status="RUNNING", free_bytes=free_disk())


def check(reserve=90):
    if awake() >= deadline() - reserve:
        raise TimeoutError("Measured awake limit reached with closeout reserve")


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3),
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def archive_file(spec):
    source = ARCHIVE / Path(spec["path"]).relative_to(OLD)
    verify(spec, source)
    return source


def reader(name="dh2050-v1"):
    return [str(BUILD / name), *map(str, LM)]


def wire(glyphs, deck, budget, seed, end, mode=1, key=None):
    rows = [[mode, 1, seed, budget, end], deck]
    rows.extend([len(row), *row] for row in glyphs)
    if key:
        rows.extend([key["sites"], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def parse(output):
    lines = iter(output.splitlines())
    exact, spaces, stats, coverage = [], [], {}, None
    for line in lines:
        kind, *values = line.split()
        if kind == "spaces":
            spaces = list(map(int, values[1:]))
            assert int(values[0]) == len(spaces)
        elif kind == "search":
            stats.update(cpu_s=float(values[0]), awake_cap=bool(int(values[-1])))
        elif kind == "holes":
            stats.update(coverage=int(values[1]), exact_depth=int(values[3]))
        elif kind in ("coverage", "exact"):
            if kind == "exact":
                marker, cells, score = next(lines).split()
                assert marker == "witness" and int(cells) == CELLS
            reset, sites, row = (list(map(int, next(lines).split())) for _ in range(3))
            key = make_key(reset, 1, sites, row)
            if kind == "exact":
                exact.append(dict(key=key, cpu_s=float(values[0]), model=int(values[1]),
                                  width=int(values[2]), score=float(score)))
            else:
                coverage = int(values[0])
        elif kind != "widths":
            raise ValueError(f"Unexpected reader output {kind}")
    assert stats
    if coverage is not None:
        stats.setdefault("coverage", coverage)
    return exact, spaces, stats


def execute(command, packet, output, log):
    check()
    with packet.open("rb") as source, output.open("wb") as out, log.open("wb") as err:
        subprocess.run(command, stdin=source, stdout=out, stderr=err, check=True,
                       timeout=max(1, deadline() - awake() - 90))
    return output.read_text()


def stage0():
    begin(0)
    here, there = read(ROOT / OLD / "FREEZE.json"), read(ARCHIVE / "FREEZE.json")
    assert here == there
    assert not (BUILD / "dh2050-v1").exists()
    build(BUILD)
    builds = []
    for spec in there["builds"]:
        archive_file(spec)
        builds.append(verify(spec, BUILD / Path(spec["path"]).name))
    models = []
    for model in LM:
        spec = next(spec for spec in there["inputs"] if spec["path"].endswith("/" + model.name))
        shutil.copyfile(archive_file(spec), model)
        models.append(verify(spec, model))
    archive = WORK / "archive"
    archive.mkdir(exist_ok=True)
    selected = "en1-h8"
    reference = read(ARCHIVE / "STAGE1_PLANTS_SEAL.json")["cases"][selected]
    answer = read(ROOT / OLD / "STAGE1.json")["rows"][selected]
    archived_packet = archive_file(reference["input"])
    archived_output = archive_file(reference["output"])
    archived_cpu = parse(archived_output.read_text())[2]["cpu_s"]
    assert archived_cpu <= 400
    rows = archived_packet.read_text().splitlines()
    assert rows[0].split()[:2] == ["1", "1"]
    assert list(map(int, rows[1].split())).count(-1) == 8
    assert len(rows) == 11
    packet = archive / "en1-h8.in"
    budget = 400
    rows[0] = " ".join(rows[0].split()[:3] + [str(budget), str(deadline() - 90)])
    packet.write_text("\n".join(rows) + "\n")
    output, log = archive / "en1-h8.out", archive / "en1-h8.log"
    text = execute(reader(), packet, output, log)
    exact, _, stats = parse(text)
    assert exact and stats["coverage"] == CELLS and not stats["awake_cap"]
    case = read(archive_file(answer["answer"]))
    expected, _, _ = parse(archived_output.read_text())
    assert exact[-1]["key"] == expected[-1]["key"]
    partial = list(map(int, rows[1].split()))
    assert case["glyphs"] == [list(map(int, row.split()[1:])) for row in rows[2:]]
    for result in exact:
        key = result["key"]
        assert all(p == -1 or p == k for p, k in zip(partial, key["physical"], strict=True))
        assert result["width"] == support(key)
        replay(key, trace(key, case["glyphs"]), case["glyphs"])
    plain = trace(exact[-1]["key"], case["glyphs"])
    assert plain == case["plain"] and plain == trace(expected[-1]["key"], case["glyphs"])
    checkpoint("STAGE0", status="PASS", builds=builds, models=models,
               prior_check=dict(status="no exact repeat", nearby_steps=[2003, 2026, 2050, 2053]),
               archive_scope="lane 1 step-2050 synthetic en1-h8 packet and replay",
               source_packet=reference["input"], source_output=reference["output"],
               source_answer=answer["answer"], packet=pin(packet), output=pin(output),
               progress=pin(log), archived_cpu_s=archived_cpu, budget_cpu_s=budget,
               exact_read_chars=CELLS, replayed_bodies=9, last_archived_key_equal=True,
               emitted_keys_checked=len(exact), **stats)


def seed(*labels):
    prefix = "/".join(map(str, (SEED_ROOT, *labels)))
    return int.from_bytes(sha256(prefix.encode()).digest()[:8], "big")


def source_books():
    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    result = {}
    for tag, (number, title) in TITLES.items():
        check()
        path = directory / f"pg{number}.txt"
        digits = "/".join(str(number)[:-1])
        suffix = f"{digits}/{number}/{number}-0.txt"
        urls = [f"https://mirrors.xmission.com/gutenberg/{suffix}",
                f"https://mirror.aarnet.edu.au/pub/gutenberg/{suffix}",
                f"https://gutenberg.pglaf.org/{suffix}",
                f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8"]
        if not path.exists():
            for url in urls:
                partial = path.with_suffix(".part")
                response = subprocess.run(["curl", "-fsSL", "--connect-timeout", "15", "--max-time",
                                           "45", "--output", str(partial), url], timeout=50)
                if response.returncode == 0:
                    partial.replace(path)
                    break
            else:
                raise RuntimeError(f"Could not obtain public Gutenberg book {number}")
        raw = path.read_text(encoding="utf-8-sig")
        _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                              raw, maxsplit=2, flags=re.M)
        result[tag] = dict(id=number, title=title, lang=tag[:2], urls=urls, raw=pin(path),
                           normalized_sha256=sha256(normalize(body).encode()).hexdigest())
    return result


def freeze1():
    check()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not (OUT / "PROTOCOL.json").exists()
    source, binary = build_probe(BUILD)
    toy = BUILD / "ec2055-toy"
    subprocess.run([*FLAGS, str(ROOT / "scripts/ec2055_toy.cpp"), "-o", str(toy)],
                   check=True, timeout=60)
    output = subprocess.check_output([str(toy)], text=True, timeout=60)
    checks = [dict(zip(("cards", "prefixes_checked", "complete_replays"),
                       map(int, line.split()), strict=True)) for line in output.splitlines()]
    assert [item["cards"] for item in checks] == [13, 17]
    books = source_books()
    paths = [ROOT / "scripts" / name for name in (
        "ec2055_run.py", "ec2055_build.py", "ec2055_probe.hpp", "ec2055_toy.cpp",
        "dh2050_build.py", "dh2050_reader.patch", "dh2050_replay.hpp", "dh2050_search.hpp",
        "dr2012_v1.cpp", "dr2012_model.py", "pl1988_model.py", "sz1996_practice.py",
        "ws1993_cases.py", "cz1759_sources.py",
    )]
    checkpoint("PROTOCOL", status="FROZEN", step=2055, observer="ec2055-probe",
               binder="dh2050-v1, untouched", synthetic_only=True, seed_root=SEED_ROOT,
               worker_limit=2, books=books, inputs=[pin(ROOT / GEOMETRY), *map(pin, LM)],
               sources=list(map(pin, paths)), builds=list(map(pin, (source, binary, toy, BUILD / "dh2050-v1"))),
               observer_oracle=checks,
               summary="Record exact prefix breaks and test which single swaps extend the same branch.",
               stage1=dict(
                   widths=[2, 11], searched_widths=[2, 35], rungs=RUNGS, known_letters=0,
                   cells=CELLS, lengths=LENGTHS, unit_advance=True, zero_doubles=True,
                   cohort="One draw per book, two English and two Finnish; physical framing and "
                   "dr2012_model.draw of dh2050, same rejection rule, first legal draw in 128 attempts.",
                   corruption="For each sheet and positive e, independently sample e distinct "
                   "positions uniformly and swap consecutive pairs. Positions are unmarked.",
                   scout_cpu_s=SCOUT_CPU, total_cpu_s=RANK_CPU, top=8,
                   branch_menu="All 83 first-space preludes and the unchanged dh2050-v1 highest "
                   "coverage / then language winner for each visited move width. Only branches with "
                   "an actual failure vote. No reader sites or move size are supplied.",
                   path="Shared exact unnamed bank constraints across all bodies in column-major "
                   "order, with a reset per body. Prelude stops that body at its first space. "
                   "Depth counts all visited cells including skipped cells after the prelude stops.",
                   selection="Separately for the prelude and move groups take the deepest 8 failed "
                   "branches, breaking ties by higher coverage and then smaller space or move width.",
                   direct="Vote once per distinct origin from the last eight successful reads, "
                   "twice for each recorded neighboring site origin and four times for the failure "
                   "origin. Weight votes by (1 + depth)^2. Weights add on overlap.",
                   rescue="For each retained branch, exhaust all 3,403 single swaps. Distribute "
                   "mass (1 + depth)^2 evenly over all endpoints of the swaps that extend the "
                   "prefix furthest, provided the increase is at least two cells. A scan clipped "
                   "by the cap contributes no partial swap votes.",
                   merge="Normalize each nonempty group and type vector to sum 1, then add the "
                   "up to four vectors. Sort by descending score, ascending origin for ties.",
                   cap="A packet gets 280 process CPU seconds for the unchanged scout, up to "
                   "300 total for its observer. A clipped observer or awake cap cannot pass Lz.",
                   random="Expected top-8 recall count 8e/83, rank median 42. Also record one "
                   "frozen random ranking per sheet and the true-deck ranking at the same positions.",
                   gate="Per e at least 3 of 4 sheets have every error in the top 8, pooled "
                   "median wrong-position rank at most 14. If e=2 fails, stages 2 and 3 stay closed.",
                   seals="Generate deterministically in memory and export solver inputs and "
                   "answer commitments. Regenerate and write evaluator answers after all "
                   "worker logs and outputs are hashed.",
               ),
               stage2_entry="Only after Lz passes at e=2. Freeze and push its code, toy and "
               "zero-error checks before drawing its new cases.",
               stage3_entry="Only after stage 2 passes at e>=4 with required controls.")


def word_legal(plain):
    return all(not any(a == b == SPACE for a, b in pairwise(body)) and
               all(is_space or sum(1 for _ in run) <= 20
                   for is_space, run in groupby(body, key=lambda a: a == SPACE))
               for body in plain)


def generate(stage, protocol, older=()):
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], older)
    attempted = set(older)
    result = {}
    for tag, spec in protocol["books"].items():
        path = ROOT / spec["raw"]["path"]
        verify(spec["raw"])
        size = Random(seed(stage, tag, "move-size")).randint(2, 11)
        for i in range(128):
            check()
            label = f"{SEED_ROOT}/{stage}/{tag}/word-legal/{i}"
            case = draw(factory, spec, path, label, size, check)
            if word_legal(case["plain"]):
                break
        else:
            raise RuntimeError(f"Word-legal source limit reached on {tag}")
        key = case["key"]
        reset = [key["physical"][i * key["advance"] % N] for i in range(N)]
        case["key"] = make_key(reset, 1, key["sites"], key["row"])
        replay(case["key"], case["plain"], case["glyphs"])
        case["source"]["word_rule_rejections"] = i
        result[tag] = case
    return result, sorted(factory.known_fragments - attempted)


def wrong_deck(deck, stage, tag, errors):
    picks = Random(seed(stage, tag, errors, "wrong-positions")).sample(range(N), errors)
    swaps = list(zip(picks[::2], picks[1::2], strict=True))
    result = deck[:]
    for a, b in swaps:
        result[a], result[b] = result[b], result[a]
    assert sum(a != b for a, b in zip(deck, result, strict=True)) == errors
    return result, swaps


def paths_for(directory, name):
    return tuple(directory / f"{name}.{suffix}" for suffix in ("in", "out", "log"))


def run_batch(directory, names, solver):
    """Supervise two single-threaded native workers at most."""
    waiting = iter(names)
    active = {}
    done = {}
    end = deadline() - 110
    try:
        while True:
            for name, worker in list(active.items()):
                if worker.poll() is None:
                    continue
                done[name] = worker.returncode
                del active[name]
                print(f"{name} completed (exit {worker.returncode})", flush=True)
            if awake() >= end:
                break
            while len(active) < 2:
                name = next(waiting, None)
                if name is None:
                    break
                i, o, l = paths_for(directory, name)
                with i.open("rb") as data, o.open("wb") as output, l.open("wb") as log:
                    active[name] = subprocess.Popen(solver, stdin=data, stdout=output, stderr=log)
            if not active:
                break
            time.sleep(.5)
    finally:
        for name, worker in active.items():
            if worker.poll() is None:
                worker.kill()
            done[name] = worker.wait()
    return done


def seal(stage, directory, names, commits, workers):
    outputs = {}
    for name in names:
        i, o, l = paths_for(directory, name)
        outputs[name] = dict(input=pin(i), answer_sha256=commits[name], returncode=workers.get(name),
                             output=pin(o) if o.exists() else None, suspect_log=pin(l) if l.exists() else None)
    return checkpoint(f"STAGE{stage}_SEAL", status="SEALED_BEFORE_GRADING", jobs=outputs)["jobs"]


def rank_log(log):
    output = log.read_text().splitlines()
    lines = [row.split() for row in output if row.startswith("ec_suspects ")]
    assert len(lines) == 1
    _, capped, cpu, *ranks = lines[0]
    positions = list(map(int, ranks))
    assert sorted(positions) == list(range(N))
    branches = [list(map(int, row.split()[1:7])) for row in output if row.startswith("ec_branch ")]
    groups = {}
    for group in ("prelude", "move"):
        chosen = [row for row in branches if (row[0] == 0) == (group == "prelude")]
        groups[group] = dict(branches=len(chosen), failures=sum(row[5] >= 0 for row in chosen),
                             completed=sum(row[4] for row in chosen),
                             deepest_failure=max((row[3] for row in chosen if row[5] >= 0), default=None))
    return dict(order=positions, observer_capped=bool(int(capped)), cpu_s=float(cpu), branches=groups)


def grade_read(data, glyphs, supplied, expected=None):
    exact, spaces, stats = parse(data)
    entry = dict(stats, admitted_space_sites=len(spaces), witnesses=len(exact), legal_key=bool(exact),
                 qualifying_read=False, exact_text=False)
    for candidate in exact:
        key = candidate["key"]
        assert all(g == -1 or g == k for g, k in zip(supplied, key["physical"], strict=True))
        assert candidate["width"] == support(key)
        text = trace(key, glyphs)
        replay(key, text, glyphs)
    if exact:
        entry["replayed_bodies"] = len(glyphs)
        if expected is not None:
            differences = [[b, col, ref, got]
                           for b, (reference, proposed) in enumerate(zip(expected, text, strict=True))
                           for col, (ref, got) in enumerate(zip(reference, proposed, strict=True))
                           if ref != got]
            correct = CELLS - len(differences)
            entry.update(correct_chars=correct, qualifying_read=correct >= MIN_CORRECT,
                         exact_text=correct == CELLS, replay_equivalent_differences=differences)
    return entry


def stage1():
    begin(1)
    stage = 1
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["status"] == "FROZEN"
    for spec in protocol["sources"] + protocol["builds"] + protocol["inputs"]:
        verify(spec)
    directory = WORK / "stage1" / "solver"
    directory.mkdir(parents=True, exist_ok=False)
    cases, fragments = generate(stage, protocol)
    names = {}
    commits = {}
    for e in RUNGS:
        for tag, case in cases.items():
            name = f"{tag}-e{e}"
            names[name] = (tag, e)
            deck, swaps = wrong_deck(case["key"]["physical"], stage, tag, e)
            packet, _, _ = paths_for(directory, name)
            packet.write_text(wire(case["glyphs"], deck, SCOUT_CPU, seed(stage, tag, "scout"),
                                   deadline() - 150))
            commits[name] = digest([case, deck, swaps])
    del cases, case, deck, swaps
    workers = run_batch(directory, names, reader("ec2055-probe"))
    sealed = seal(stage, directory, names, commits, workers)
    cases, regenerated = generate(stage, protocol)
    assert regenerated == fragments
    evaluator = WORK / "stage1" / "evaluator"
    evaluator.mkdir()
    for tag, case in cases.items():
        write(evaluator / f"{tag}.json", case)
    rows = {}
    for name, (tag, e) in names.items():
        case = cases[tag]
        deck, swaps = wrong_deck(case["key"]["physical"], stage, tag, e)
        assert digest([case, deck, swaps]) == sealed[name]["answer_sha256"]
        if sealed[name]["returncode"] != 0:
            rows[name] = dict(status="INCOMPLETE", errors=e, tag=tag, returncode=sealed[name]["returncode"])
            continue
        output = verify(sealed[name]["output"])
        log = verify(sealed[name]["suspect_log"])
        entry = grade_read((ROOT / output["path"]).read_text(), case["glyphs"], deck, case["plain"])
        entry["scout_cpu_s"] = entry.pop("cpu_s")
        ranks = rank_log(ROOT / log["path"])
        rows[name] = dict(entry, **ranks, tag=tag, errors=e, swaps=swaps, true_size=support(case["key"]),
                          corrupt_glyphs_seen=[sum(row.count(deck[p]) for row in case["glyphs"])
                                              for p in sorted(p for pair in swaps for p in pair)],
                          status="CAPPED" if ranks["observer_capped"] or entry["awake_cap"] else "RANKED")

    gates = {}
    for e in RUNGS[1:]:
        all_in_top = 0
        ranks, clean_ranks, random_ranks = [], [], []
        for tag in cases:
            row = rows[f"{tag}-e{e}"]
            clean = rows[f"{tag}-e0"]
            if row["status"] != "RANKED" or clean["status"] != "RANKED":
                continue
            wrong = sorted(p for pair in row["swaps"] for p in pair)
            random = Random(seed(stage, tag, "random-baseline")).sample(range(N), N)
            values = [[order.index(p) + 1 for p in wrong] for order in (row["order"], clean["order"], random)]
            row["wrong_position_ranks"] = [dict(position=p, suspect=a, true_deck=b, random=c)
                                           for p, a, b, c in zip(wrong, *values, strict=True)]
            all_in_top += max(values[0]) <= 8
            for target, source in zip((ranks, clean_ranks, random_ranks), values, strict=True):
                target.extend(source)
        complete = len(ranks) == 4 * e
        gates[e] = dict(
            status="PASS" if complete and all_in_top >= 3 and median(ranks) <= 14
            else "FAIL" if complete else "INCOMPLETE",
            sheets_all_top8=all_in_top, sheets_ranked=len(ranks) // e,
            wrong_median_rank=median(ranks) if ranks else None,
            random_median_rank=median(random_ranks) if random_ranks else None,
            true_deck_median_rank=median(clean_ranks) if clean_ranks else None,
            expected_random_median_rank=42, expected_random_top8_count=8 * e / N,
            top8_hits=sum(r <= 8 for r in ranks), random_top8_hits=sum(r <= 8 for r in random_ranks),
            true_deck_top8_hits=sum(r <= 8 for r in clean_ranks),
            qualifying_reads=sum(r.get("qualifying_read", False) for r in rows.values() if r["errors"] == e),
            legal_keys=sum(r.get("legal_key", False) for r in rows.values() if r["errors"] == e),
            cpu_s=round(sum(r.get("cpu_s", 0) for r in rows.values() if r["errors"] == e), 6),
        )
    passed = [e for e, row in gates.items() if row["status"] == "PASS"]
    checkpoint("STAGE1", status=gates[2]["status"], gates=gates, passed_errors=passed,
               cases=rows, source_fragment_commitments=fragments,
               answer_pins={tag: pin(evaluator / f"{tag}.json") for tag in cases},
               stage2="OPEN" if 2 in passed else "GATED_OFF",
               total_scored_cpu_s=round(sum(r.get("cpu_s", 0) for r in rows.values()), 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["stage0", "freeze1", "stage1"])
    try:
        globals()[parser.parse_args().stage]()
    except Exception as exc:
        checkpoint("FAILED", status="STOP", error=f"{type(exc).__name__}: {exc}")
        raise
