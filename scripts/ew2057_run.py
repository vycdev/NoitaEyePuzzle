"""Supplied-move replay conflict localization on synthetic practice sheets."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
from random import Random
import resource
from statistics import median
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/errlocal_2057_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = ROOT / "results/deckerr_2055_20261129"
ARCHIVE = ROOT.parent / "NoitaEyePuzzle" / "results/deckholes_2050_20261129"
LANGUAGE_TABLES = [OLD / "generated" / f"{language}.lm" for language in ("en", "fi")]

sys.dont_write_bytecode = True
environment(WORK / "tmp")

from dh2050_build import build
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, draw, encrypt, make_key, replay, trace
from ec2055_build import build_probe
from ew2057_build import build_supplied
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY, digest

SEED_ROOT = "step-2057/Separator-practice/2026-11-29/ew2057-v1"
PILOT = {"en1": 8, "en2": 12, "fi1": 12, "fi2": 14}
ERRORS = (2, 4, 8)
READER_CPU, RANK_CPU = 570, 30
CLOSEOUT_AWAKE = 120


def check(reserve=CLOSEOUT_AWAKE):
    start = read(OUT / "START.json")
    end = start["start_awake"] + start["hard_awake_seconds"] - reserve
    if awake() >= end:
        raise TimeoutError("Measured awake limit with publication reserve")
    return end


def checkpoint(name, **fields):
    clock = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_s=round(clock, 3), controller_cpu_s=round(time.process_time(), 6),
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage, cap=None):
    end = check()
    if cap is not None:
        end = min(end, awake() + cap)
    checkpoint(f"{stage}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    return end


def prior():
    return read(OLD / "PROTOCOL.json")


def seed(*parts):
    label = "/".join(map(str, (SEED_ROOT, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def word_legal(plain):
    return all(not any(a == b == SPACE for a, b in pairwise(body)) and
               all(is_space or sum(1 for _ in run) <= 20
                   for is_space, run in groupby(body, key=lambda a: a == SPACE))
               for body in plain)


def generate(stage, books, sizes, used_fragments=()):
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], used_fragments)
    cases = {}
    for tag, size in sizes.items():
        spec = books[tag]
        path = ROOT / verify(spec["raw"])["path"]
        for attempt in range(128):
            check()
            label = f"{SEED_ROOT}/{stage}/{tag}/word-legal/{attempt}"
            case = draw(factory, spec, path, label, size, check)
            if word_legal(case["plain"]):
                break
        else:
            raise RuntimeError(f"Word-legal source limit reached on {tag}")
        key = case["key"]
        reset = [key["physical"][p * key["advance"] % N] for p in range(N)]
        case["key"] = make_key(reset, 1, key["sites"], key["row"])
        case["source"]["word_rule_rejections"] = attempt
        assert trace(case["key"], case["glyphs"]) == case["plain"]
        replay(case["key"], case["plain"], case["glyphs"])
        cases[tag] = case
    return cases, sorted(factory.known_fragments)


def corrupt(deck, stage, tag, errors):
    picks = Random(seed(stage, tag, errors, "wrong-positions")).sample(range(N), errors)
    swaps = list(zip(picks[::2], picks[1::2], strict=True))
    result = deck[:]
    for a, b in swaps:
        result[a], result[b] = result[b], result[a]
    assert sum(a != b for a, b in zip(deck, result, strict=True)) == errors
    return result, swaps


def packet(glyphs, deck, key, random_seed, deadline, budget, rank_cpu, mode=2):
    rows = [[mode, 1, random_seed, budget, deadline], deck]
    rows.extend([len(body), *body] for body in glyphs)
    if mode == -1:
        rows.extend([key["sites"], key["row"]])
    elif mode == 2:
        rows.extend([[key["sites"][SPACE], rank_cpu], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def paths(directory, name):
    return tuple(directory / f"{name}.{suffix}" for suffix in ("in", "out", "log"))


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def run(directory, name, deadline, binary="ew2057-reader"):
    free_disk()
    source, output, log = paths(directory, name)
    before = child_cpu()
    with source.open("rb") as data, output.open("wb") as stdout, log.open("wb") as stderr:
        done = subprocess.run([str(BUILD / binary), *map(str, LANGUAGE_TABLES)], stdin=data,
                              stdout=stdout, stderr=stderr, check=False,
                              timeout=max(1, deadline - awake()))
    cpu = child_cpu() - before
    print(f"{name}: return {done.returncode}, {cpu:.4f} CPU s", flush=True)
    return dict(returncode=done.returncode, cpu_s=round(cpu, 6),
                input=pin(source), output=pin(output), log=pin(log))


def recorded_path(job, field):
    return ROOT / verify(job[field])["path"]


def grade(job, glyphs, deck, supplied, expected):
    assert job["returncode"] == 0, job
    output = iter(recorded_path(job, "output").read_text().splitlines())
    witnesses = []
    stats = dict(cpu_s=job["cpu_s"], legal_key=False, exact_text=False, qualifying_read=False,
                 coverage=0, exact_depth=None, correct_chars=None)
    coverage_key = None
    for line in output:
        kind, *values = line.split()
        if kind == "spaces":
            assert values == ["1", str(supplied["sites"][SPACE])]
        elif kind == "search":
            stats.update(reader_cpu_s=float(values[0]), awake_cap=bool(int(values[-1])))
        elif kind == "holes":
            stats.update(coverage=int(values[1]), exact_depth=int(values[3]),
                         binder_branches=int(values[8]), binder_limited=bool(int(values[7])))
        elif kind in ("exact", "coverage"):
            if kind == "exact":
                marker, cells, score = next(output).split()
                assert marker == "witness" and int(cells) == CELLS
            reset, sites, row = (list(map(int, next(output).split())) for _ in range(3))
            key = make_key(reset, 1, sites, row)
            assert (row, sites[SPACE]) == (supplied["row"], supplied["sites"][SPACE])
            assert all(p == -1 or p == k for p, k in zip(deck, reset, strict=True))
            if kind == "exact":
                text = trace(key, glyphs)
                replay(key, text, glyphs)
                witnesses.append((key, text))
            else:
                stats["coverage"] = int(values[0])
                coverage_key = key
        else:
            raise ValueError(f"Unexpected reader output: {line}")
    assert "reader_cpu_s" in stats
    if coverage_key is not None:
        text = trace(coverage_key, glyphs)
        assert sum(a != SPACE + 1 for body in text for a in body) == stats["coverage"]
    stats["witnesses"] = len(witnesses)
    if witnesses:
        key, text = witnesses[-1]
        differences = [[b, t, a, g] for b, body in enumerate(expected)
                       for t, (a, g) in enumerate(zip(body, text[b], strict=True)) if a != g]
        correct = CELLS - len(differences)
        stats.update(legal_key=True, exact_text=not differences, qualifying_read=correct >= MIN_CORRECT,
                     correct_chars=correct, replayed_bodies=len(glyphs), selected_key_sha256=digest(key),
                     equivalence_differences=differences)
    return stats


def rank_log(job):
    tagged = {}
    for line in recorded_path(job, "log").read_text().splitlines():
        kind, *fields = line.split()
        assert kind not in tagged
        tagged[kind] = fields
    depth, complete, origin, site, *context = map(int, tagged["ew_conflict"])
    best, ties, trials = map(int, tagged["ew_rescue"])
    capped, cpu, *ranks = tagged["ew_suspects"]
    order = list(map(int, ranks))
    assert sorted(order) == list(range(N)) and len(context) == 10
    assert int(capped) or origin < 0 or trials == N * (N - 1) // 2
    return dict(order=order, ranking_capped=bool(int(capped)), total_native_cpu_s=float(cpu),
                depth=depth, finished_replay=bool(complete), origin=origin, site=site,
                neighboring_origins=context[:2], recent_origins=context[2:],
                best_swap_depth=best, best_swap_ties=ties, swaps_tested=trials)


def archived_case():
    pins = read(OLD / "STAGE0.json")
    ref = pins["source_answer"]
    source = ARCHIVE / Path(ref["path"]).relative_to("results/deckholes_2050_20261129")
    verify(ref, source)
    return read(source), ref


def stage0():
    end = begin("STAGE0")
    before = child_cpu()
    build(BUILD)
    probe_source, observer = build_probe(BUILD)
    supplied = build_supplied(BUILD)
    historical = prior()
    rebuilt = []
    for path in (probe_source, observer, BUILD / "dh2050-v1"):
        spec = next(row for row in historical["builds"] if Path(row["path"]).name == path.name)
        rebuilt.append(verify(spec, path))
    for model in LANGUAGE_TABLES:
        verify(next(row for row in historical["inputs"] if row["path"] == str(model.relative_to(ROOT))))
    build_cpu = child_cpu() - before
    before = child_cpu()
    result = subprocess.check_output([str(BUILD / "ew2057-toy")], text=True, timeout=60)
    toy = [dict(zip(("cards", "zero_swaps", "one_swap", "two_swaps", "candidate_replays"),
                    map(int, line.split()), strict=True)) for line in result.splitlines()]
    assert [entry["cards"] for entry in toy] == [13, 17]
    toy_cpu = child_cpu() - before

    directory = WORK / "stage0"
    directory.mkdir(exist_ok=True)
    archive, ref = archived_case()
    fresh, fragments = generate("preflight", historical["books"], {"fi1": 12})
    write(directory / "fragments.json", fragments)
    rows = {}
    for name, case in (("archive-en1-h8", archive), ("roundtrip-fi-size12", fresh["fi1"])):
        key, glyphs, plain = (case[field] for field in ("key", "glyphs", "plain"))
        assert key["advance"] == 1
        deck = key["physical"]
        assert encrypt(key, plain) == glyphs and trace(key, glyphs) == plain
        replay(key, plain, glyphs)
        write(directory / f"{name}.json", case)
        source, _, _ = paths(directory, name)
        source.write_text(packet(glyphs, deck, key, seed("preflight", name), end - 2, 570, 30))
        job = run(directory, name, end)
        grade_row = grade(job, glyphs, deck, key, plain)
        ranking = rank_log(job)
        assert grade_row["legal_key"] and grade_row["coverage"] == ranking["depth"] == CELLS
        assert ranking["finished_replay"] and not grade_row["awake_cap"]
        rows[name] = dict(job=job, result=grade_row, ranked_depth=ranking["depth"],
                          true_key_reencrypted_bodies=len(glyphs))
    checkpoint("STAGE0", status="PASS", ledger=dict(
        files=["notes/IDEAS.md", "data/research-map.json", "notes/pending/step2055_IDEAS_ROWS.md"],
        nearest=[2007, 2008, 2026, 2031, 2050, 2055], exact_repeat=False,
        checkout=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()),
        builds=rebuilt + list(map(pin, supplied)), build_cpu_s=round(build_cpu, 6),
        toy=toy, toy_cpu_s=round(toy_cpu, 6), archive_source=ref, round_trips=rows)


def freeze():
    check()
    stage0_result = read(OUT / "STAGE0.json")
    assert stage0_result["status"] == "PASS" and not (OUT / "PROTOCOL.json").exists()
    paths = {Path(mod.__file__).resolve() for mod in list(sys.modules.values())
             if getattr(mod, "__file__", None)}
    sources = sorted(path for path in paths if path.parent == ROOT / "scripts")
    native = [ROOT / "scripts" / name for name in (
        "ew2057_probe.hpp", "ew2057_reader.hpp", "ew2057_toy.cpp",
        "ec2055_probe.hpp", "dh2050_replay.hpp", "dh2050_search.hpp", "dh2050_reader.patch",
        "dh2050_toy.cpp", "dr2012_v1.cpp",
    )]
    historical = prior()
    checkpoint("PROTOCOL", status="FROZEN", step=2057, seed_root=SEED_ROOT,
               sources=list(map(pin, sorted(set(sources + native)))), builds=stage0_result["builds"],
               inputs=[pin(ROOT / GEOMETRY), pin(OLD / "PROTOCOL.json"),
                       pin(WORK / "stage0/fragments.json"), *map(pin, LANGUAGE_TABLES)],
               books=historical["books"], workers=1, synthetic_only=True,
               baseline="Gate B requires >=3/4 exact named reads (1027/1027) with legal exact replay.",
               sheets=PILOT, lengths=LENGTHS, known_letters=0, supplied=[
                   "physical starting deck, unmarked", "unit advance", "true space move", "true space site",
               ],
               generator="Step 2055 dr2012_model.draw over one public book per sheet, shared physical "
                         "opening tree and repeat windows, unit-advance gauge, zero doubles; same "
                         "word-rule rejection, fresh step-specific seeds and disjoint preflight fragments.",
               reader="dh2050-v1 DP refit, exact binder for blanks, and unchanged bilingual naming. "
                      "Only the fixed space move and space site are considered.",
               corruption=historical["stage1"]["corruption"],
               ranking="2055 direct and single-swap rescue votes on the one supplied full-replay "
                       "branch. Equal-weight normalized vectors, ascending positions for exact ties. "
                       "Complete replays have no votes. No preludes or other move hypotheses.",
               random="One uniform shuffled position ranking per sheet, shared across error counts. "
                      "Report its sampled pooled median and the nominal median of 42.",
               gate_lz2="On each of e=4 and e=8, all errors in the top 2e on >=3/4 sheets, "
                        "and the pooled error rank median <= one third of the sampled random median "
                        "for that e. e=2 is diagnostic. Capped rankings cannot pass.",
               reader_cpu_s=READER_CPU, rank_reserve_cpu_s=RANK_CPU,
               total_cpu_s=READER_CPU + RANK_CPU, errors=ERRORS,
               seals="Seal true-deck outputs before B grading. If B passes, seal all wrong-deck "
                     "outputs before grading Lz2. Evaluator cases regenerate from committed seeds.",
               diagnostic_on_lz2_failure=dict(sheets=["en1", "fi1"], errors=2,
                                             max_awake_s=1800,
                                             clock="Zero-based column with bodies interleaved, and zero-based cell index."),
               next_on_lz2_pass="Freeze repair, controls and grading before drawing fresh cases.")


def committed_protocol():
    relative = str((OUT / "PROTOCOL.json").relative_to(ROOT))
    committed = subprocess.check_output(["git", "show", f"HEAD:{relative}"])
    assert committed == (OUT / "PROTOCOL.json").read_bytes()
    revision = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative], text=True).strip()
    protocol = read(OUT / "PROTOCOL.json")
    for spec in protocol["sources"] + protocol["builds"] + protocol["inputs"]:
        verify(spec)
    return protocol, revision


def panel(directory, cases, names, end):
    jobs = {}
    commits = {}
    for name, (tag, e) in names.items():
        case = cases[tag]
        deck, swaps = corrupt(case["key"]["physical"], "pilot", tag, e)
        source, _, _ = paths(directory, name)
        source.write_text(packet(case["glyphs"], deck, case["key"], seed("pilot", tag, "reader"),
                                 end - 5, READER_CPU, RANK_CPU))
        commits[name] = digest([case, deck, swaps])
    del case, deck, swaps
    for name in names:
        check()
        jobs[name] = run(directory, name, end)
        jobs[name]["answer_sha256"] = commits[name]
    return jobs


def rank_rows(jobs, names, cases):
    rows = {}
    for name, (tag, errors) in names.items():
        case = cases[tag]
        key = case["key"]
        deck, swaps = corrupt(key["physical"], "pilot", tag, errors)
        job = jobs[name]
        assert digest([case, deck, swaps]) == job["answer_sha256"]
        grade_row = grade(job, case["glyphs"], deck, key, case["plain"])
        rank = rank_log(job)
        actual = sorted(p for pair in swaps for p in pair)
        random_order = list(range(N))
        Random(seed("pilot", tag, "random-ranking")).shuffle(random_order)
        rows[name] = dict(grade_row, **rank, tag=tag, errors=errors, swaps=swaps,
                          wrong_positions=actual,
                          ranks=[rank["order"].index(p) + 1 for p in actual],
                          random_ranks=[random_order.index(p) + 1 for p in actual])
    return rows


def stage1():
    protocol, revision = committed_protocol()
    end = begin("STAGE1")
    directory = WORK / "stage1" / "solver"
    directory.mkdir(parents=True, exist_ok=False)
    earlier = read(WORK / "stage0/fragments.json")
    cases, fragments = generate("pilot", protocol["books"], protocol["sheets"], earlier)
    baselines = {f"{tag}-e0": (tag, 0) for tag in protocol["sheets"]}
    baseline_jobs = panel(directory, cases, baselines, end)
    del cases
    checkpoint("STAGE1_BASELINE_SEAL", status="SEALED_BEFORE_B_GRADING", jobs=baseline_jobs)
    cases, regenerated = generate("pilot", protocol["books"], protocol["sheets"], earlier)
    assert regenerated == fragments
    rows = rank_rows(baseline_jobs, baselines, cases)
    passed_b = sum(row["exact_text"] and not row["awake_cap"] for row in rows.values()) >= 3
    checkpoint("GATE_B", status="PASS" if passed_b else "FAIL", rows=rows)
    jobs, ranked, gates = {}, {}, {}
    if passed_b:
        names = {f"{tag}-e{e}": (tag, e) for e in ERRORS for tag in protocol["sheets"]}
        jobs = panel(directory, cases, names, end)
        del cases
        checkpoint("STAGE1_SEAL", status="SEALED_BEFORE_LZ2_GRADING", jobs=jobs)
        cases, regenerated = generate("pilot", protocol["books"], protocol["sheets"], earlier)
        assert regenerated == fragments
        ranked = rank_rows(jobs, names, cases)
        for e in ERRORS:
            arm = [row for row in ranked.values() if row["errors"] == e]
            top = 2 * e
            ranks = [rank for row in arm for rank in row["ranks"]]
            random = [rank for row in arm for rank in row["random_ranks"]]
            all_in = sum(max(row["ranks"]) <= top for row in arm)
            all_completed = all(not row["ranking_capped"] and not row["awake_cap"] for row in arm)
            gates[e] = dict(top=top, all_in_top=all_in, individual_top_hits=sum(r <= top for r in ranks),
                            random_all_in_top=sum(max(row["random_ranks"]) <= top for row in arm),
                            random_top_hits=sum(r <= top for r in random),
                            median_rank=median(ranks), random_median_rank=median(random),
                            legal_keys=sum(row["legal_key"] for row in arm),
                            exact_reads=sum(row["exact_text"] for row in arm),
                            qualifying_reads=sum(row["qualifying_read"] for row in arm),
                            cpu_s=round(sum(row["cpu_s"] for row in arm), 6),
                            passes=all_completed and all_in >= 3 and 3 * median(ranks) <= median(random))
    evaluator = WORK / "stage1" / "evaluator"
    evaluator.mkdir()
    for tag, case in cases.items():
        write(evaluator / f"{tag}.json", case)
    write(WORK / "stage1" / "fragments.json", fragments)
    passed_lz2 = passed_b and gates[4]["passes"] and gates[8]["passes"]
    checkpoint("STAGE1", status="PASS" if passed_lz2 else "LZ2_FAIL" if passed_b else "B_FAIL",
               freeze_commit=revision, gate_b=passed_b, gate_lz2=passed_lz2,
               baselines=rows, rungs=gates, altered=ranked,
               cpu_s=round(sum(job["cpu_s"] for job in (baseline_jobs | jobs).values()), 6))


def origin_events(case):
    key, glyphs, plain = (case[field] for field in ("key", "glyphs", "plain"))
    inverse = {g: p for p, g in enumerate(key["physical"])}
    decks = [list(range(N)) for _ in plain]
    for col in range(max(map(len, plain))):
        for b, deck in enumerate(decks):
            if col >= len(plain[b]):
                continue
            a = plain[b][col]
            origin = deck[key["sites"][a]]
            assert origin == inverse[glyphs[b][col]]
            yield dict(body=b, column=col, origin=origin)
            after = deck[1:] + deck[:1]
            decks[b] = [after[p] for p in key["row"]] if a == SPACE else after


def stage2b():
    result = read(OUT / "STAGE1.json")
    assert result["gate_b"] and not result["gate_lz2"]
    protocol, _ = committed_protocol()
    plan = protocol["diagnostic_on_lz2_failure"]
    end = begin("STAGE2B", plan["max_awake_s"])
    before = time.process_time()
    rows = {}
    for tag in plan["sheets"]:
        assert awake() < end
        case = read(WORK / "stage1" / "evaluator" / f"{tag}.json")
        errors = plan["errors"]
        row = result["altered"][f"{tag}-e{errors}"]
        wrong = set(row["wrong_positions"])
        events = list(origin_events(case))
        events = [dict(event, cell=idx) for idx, event in enumerate(events)]
        hits = [event for event in events if event["origin"] in wrong]
        first = hits[0] if hits else None
        conflict = None if row["finished_replay"] else events[row["depth"]]
        nearest = None if conflict is None or first is None else min(
            hits, key=lambda event: abs(conflict["cell"] - event["cell"]))
        rows[tag] = dict(first_wrong_read=first, first_conflict=conflict, nearest_wrong_read=nearest,
                         wrong_positions=sorted(wrong), conflict_origin_under_wrong_deck=row["origin"],
                         conflict_origin_wrong=row["origin"] in wrong,
                         cell_gap_from_first=(conflict["cell"] - first["cell"]) if nearest else None,
                         column_gap_from_first=(conflict["column"] - first["column"]) if nearest else None,
                         cell_gap_from_nearest=(conflict["cell"] - nearest["cell"]) if nearest else None,
                         column_gap_from_nearest=(conflict["column"] - nearest["column"]) if nearest else None)
    checkpoint("STAGE2B", status="COMPLETE", rows=rows,
               cpu_s=round(time.process_time() - before, 6))


def main():
    interruptible()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "freeze", "stage1", "stage2b"))
    task = parser.parse_args().stage
    globals()[task]()


if __name__ == "__main__":
    main()
