"""Run the move → deck → move practice loop with capped native searches."""

import ctypes as ct
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess

from dr2012_model import CELLS, LENGTHS, N, SPACE, legal, make_key, replay, trace
from ft1578_runtime import awake, free_disk, pin, write
from md2062_model import Native, cpu, left, literal, swap
from pr2058_frames import word_legal
from sd2065_descent import load_scorer
from sd2065_probe import parse_scout, wire
from sr2070_build import BUILD, MODELS, READER, REPAIR, SCOUT, SCORE
from sr2070_scout import Prelude, prelude, temporary_decks

SCOUT_CAP = 500
REPAIR_CAP = 600
RUN_CAP = 1500
RESCOUT_CAP = 300
SECOND_RESCOUT_CAP = 90
NAMING_CAP = 12
DECK_SWAPS = 4
WORKERS = 2


@dataclass(frozen=True)
class Request:
    program: Path
    stem: Path
    contents: str


def worker(request, end):
    if awake() >= end:
        raise TimeoutError("Measured awake budget reached")
    free_disk()
    paths = {k: request.stem.with_suffix(f".{k}") for k in ("in", "out", "log")}
    paths["in"].write_text(request.contents)
    with paths["in"].open() as stdin, paths["out"].open("w") as stdout, paths["log"].open("w") as stderr:
        proc = subprocess.Popen([str(request.program), *map(str, MODELS)], stdin=stdin,
                                stdout=stdout, stderr=stderr)
    return proc, paths


def schedule(jobs, end):
    """Advance each job between native runs, with up to two children and blocking wait."""
    pending = iter(jobs.items())
    running, finished = {}, {}
    own_cpu = dict.fromkeys(jobs, 0.0)

    def advance(label, item, response=None):
        job, save = item
        started = cpu()
        try:
            request = job.send(response)
        except StopIteration as result:
            own_cpu[label] += cpu() - started
            row = result.value
            row["cpu_controller_s"] = round(own_cpu[label], 6)
            row["cpu_s"] = round(row["cpu_native_s"] + own_cpu[label], 6)
            assert row["cpu_s"] <= RUN_CAP
            write(save, row)
            finished[label] = row
            print(label, f"CPU {row['cpu_s']:.3f}", f"S {row.get('final_score')}", flush=True)
        else:
            own_cpu[label] += cpu() - started
            try:
                proc, paths = worker(request, end)
            except BaseException:
                job.close()
                raise
            running[proc.pid] = (label, item, proc, paths)

    def fill():
        while len(running) < WORKERS:
            nxt = next(pending, None)
            if nxt is None:
                break
            advance(*nxt)

    try:
        fill()
        while running:
            pid, status, usage = os.wait4(-1, 0)
            label, item, proc, paths = running.pop(pid)
            proc.returncode = os.waitstatus_to_exitcode(status)
            if proc.returncode:
                item[0].close()
                raise RuntimeError(f"{label}: exit {proc.returncode}: {paths['log'].read_text()}")
            used = usage.ru_utime + usage.ru_stime
            print(label, paths["out"].stem, f"{used:.3f} CPU s", flush=True)
            advance(label, item, (paths, used))
            fill()
    finally:
        for _, (job, _), proc, _ in running.values():
            if proc.poll() is None:
                proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            job.close()
    return finished


def work_request(program, stem, packet, deck, seed, budget, end, mode, suffix):
    assert packet["advance"] == 1 and list(map(len, packet["glyphs"])) == LENGTHS
    return Request(program, stem, wire([
        [mode, 1, seed, budget, end], deck,
        *([len(row), *row] for row in packet["glyphs"]), *suffix,
    ]))


def scout_one(packet, deck, budget, seed, stem, end, short):
    paths, used = yield work_request(
        BUILD / "sr2070-scout" if short else SCOUT, stem, packet, deck, seed,
        budget, end, 0, [[packet["space"]]],
    )
    trial = dict(packet, deck=deck)
    data = parse_scout(trial, paths["out"], paths["log"], used)
    return data, used


def initial_scout(native, packet, stem, end):
    variants, diagnostic = temporary_decks(native, packet)
    attempts, candidates = [], []
    spent = 0.0
    retry = None
    while variants:
        for index, (_, edits, deck, _) in enumerate(variants):
            short = bool(edits)
            budget = (SCOUT_CAP - spent - 4) / (len(variants) - index) if short else 400
            if budget < 1:
                break
            ordinal = len(attempts)
            seed = (packet["scout_seed"] + ordinal) % (1 << 64)
            found, used = yield from scout_one(packet, deck, budget, seed, stem / f"scout-{ordinal}", end, short)
            attempts.append({k: v for k, v in found.items() if k != "candidates"} | {"deck_edits": edits})
            spent += used
            for candidate in found["candidates"]:
                score = native.score(deck, candidate["move"])
                assert score >= 0
                candidates.append(dict(candidate, deck=deck, deck_edits=edits, score=score))
        if diagnostic["initial"]["kind"] or retry is not None:
            break
        # A legal opening can still stop on the first post-space cell. If
        # all candidates do, use the two cards at those boundaries as evidence.
        retry = exposed_edge_conflict(packet, candidates)
        if retry is None:
            break
        variants, retry = temporary_decks(native, packet, initial=retry)

    if diagnostic["initial"]["kind"] or retry is not None:
        candidates.sort(key=lambda c: (-c["prefix"], c["score"], -c["covered"], c["width"]))
    seen, seeds = set(), []
    for candidate in candidates:
        row = tuple(candidate["move"])
        if row not in seen:
            seen.add(row)
            seeds.append(candidate)
        if len(seeds) == 3:
            break
    return seeds, dict(diagnostic, native=attempts, edge_retry=retry, refusal=not seeds,
                       cpu_s=round(spent, 6)), spent


def exposed_edge_conflict(packet, candidates):
    inverse = {card: site for site, card in enumerate(packet["deck"])}
    pairs = []
    for row in packet["glyphs"]:
        index = next((i for i, card in enumerate(row) if (inverse[card] - i) % N == packet["space"]), None)
        if index is None or index + 1 >= len(row):
            return None
        pairs.append((index + 2, inverse[row[index]], inverse[row[index + 1]]))
    if any(prefix >= next_cell for candidate in candidates
           for prefix, (next_cell, _, _) in zip(candidate["prefix_lengths"], pairs, strict=True)):
        return None
    slots = {slot for _, a, b in pairs for slot in (a, b)}
    return Prelude(tuple(sorted(slots)), "first-post-space-cell", min(p[0] for p in pairs), 0)


def repair(native, packet, trial, budget, end, stem):
    deck, move = trial["deck"], trial["move"]
    paths, used = yield work_request(REPAIR, stem, packet, deck, packet["naming_seed"],
                                     budget, end, 2, [[packet["space"], 0], move, ["K", 24]])
    first, second, third, *_ = paths["out"].read_text().splitlines()
    kind, initial, stop, edits, *counts = first.split()
    assert kind == "basin"
    kind, score, depth, capped = second.split()
    assert kind == "final"
    kind, *cards = third.split()
    final = list(map(int, cards))
    assert kind == "deck" and sorted(final) == list(range(N))
    exact_initial, exact = native.score(deck, move), native.score(final, move)
    assert 0 <= int(score) <= int(initial) and exact_initial >= 0 and exact >= 0
    assert (exact == 0) == (int(score) == 0)
    return dict(initial_score=exact_initial, score=exact, br_initial=int(initial), br_score=int(score),
                depth=int(depth), capped=bool(int(capped)),
                stop=stop, edits=int(edits), deck=final, move=move, cpu_s=used,
                output=pin(paths["out"])), used


def bounded_descent(native, deck, move, deadline, end):
    """Run exact-S move/deck sweeps with a four-swap bound from the repaired deck."""
    value = initial = native.score(deck, move)
    accepted = []
    deck_edits = 0
    stalled = set()
    flags = (1, 2)
    turn = 0
    while value and cpu() < deadline and awake() < end:
        flag = flags[turn]
        turn ^= 1
        if flag == 2 and deck_edits == DECK_SWAPS:
            stalled.add(flag)
            if len(stalled) == 2:
                break
            continue
        scores = (ct.c_int * len(native.pairs))()
        count = native.dll.em_sweep(native.handle, native.deck_array(*deck), native.move_array(*move),
                                    flag, deadline, end, scores)
        if count != len(scores):
            break
        best = min(s for s in scores if s >= 0)
        if best >= value:
            stalled.add(flag)
            if len(stalled) == 2:
                break
            continue
        a, b = native.pairs[list(scores).index(best)]
        if flag == 1:
            move = left(move, a, b)
        else:
            deck = swap(deck, a, b)
            deck_edits += 1
        value = best
        assert value == native.score(deck, move)
        accepted.append(dict(kind="move" if flag == 1 else "deck", edit=[a, b], score=value))
        stalled.clear()
    return dict(initial_score=initial, score=value, deck=deck, move=move, path=accepted)


def name(packet, result, budget, end, stem):
    deck, move = result["deck"], result["move"]
    paths, used = yield work_request(READER, stem, packet, deck, packet["naming_seed"],
                                     budget, end, 2, [[packet["space"], 0], move, ["N", 0]])
    lines = paths["out"].read_text().splitlines()
    candidate, best = None, -float("inf")
    for i, line in enumerate(lines):
        if not line.startswith("exact "):
            continue
        witness, cells, rank = lines[i + 1].split()
        assert witness == "witness" and int(cells) == CELLS and float(rank) > best
        reset, sites, pull = [list(map(int, line.split())) for line in lines[i + 2:i + 5]]
        assert reset == deck and pull == move and sites[SPACE] == packet["space"]
        key = make_key(deck, 1, sites, move)
        plain = trace(key, packet["glyphs"])
        assert legal(key) and word_legal(plain) and replay(key, plain, packet["glyphs"]) == LENGTHS
        candidate, best = dict(key=key, plain=plain), float(rank)
    return candidate, used


def run(packet, stem, end):
    spent = own = 0.0
    glyphs, start_deck, space = (packet[k] for k in ("glyphs", "deck", "space"))
    with Native(load_scorer(SCORE), glyphs, N, space) as native:
        scout = None
        if "positive" in packet:
            selected = dict(deck=start_deck, move=packet["positive"], score=0, path=[], source="supplied")
            assert native.score(start_deck, selected["move"]) == 0
            seeds, rounds = [], []
        else:
            if "retained_move" in packet:
                move = packet["retained_move"]
                seeds = [dict(deck=start_deck, move=move, deck_edits=[], score=native.score(start_deck, move))]
            else:
                seeds, scout, used = yield from initial_scout(native, packet, stem, end)
                spent += used
            # Parent CPU between yields also includes other jobs. Account it
            # below only for the exact refinement, which never yields.
            rounds = []
            repair_used = 0.0
            for index, candidate in enumerate(seeds):
                available = min(REPAIR_CAP - repair_used,
                                RUN_CAP - spent - RESCOUT_CAP - NAMING_CAP - 15)
                cap = (available - 0.5) / (len(seeds) - index)
                if cap < 1:
                    break
                fixed, used = yield from repair(native, packet, candidate, cap, end, stem / f"repair-{index}")
                spent += used
                repair_used += used
                rounds.append(dict(seed=index, repair=fixed))
                if fixed["score"] == 0:
                    break

            order = sorted(range(len(rounds)), key=lambda i: (rounds[i]["repair"]["score"], i))
            selected = None
            for pos, index in enumerate(order):
                fixed = rounds[index]["repair"]
                separate = prelude(glyphs, fixed["deck"], space)
                entry = rounds[index]
                entry["rescout_prelude"] = separate.__dict__
                starts = [dict(fixed, source="fixed-move", path=[])]
                if not separate.conflict:
                    available = RUN_CAP - spent - own - NAMING_CAP - 20
                    cap = min(RESCOUT_CAP if pos == 0 else SECOND_RESCOUT_CAP, available)
                    if cap >= 1 and awake() < end:
                        response, used = yield from scout_one(
                            packet, fixed["deck"], cap, packet["scout_seed"],
                            stem / f"rescout-{index}", end, short=cap < 325,
                        )
                        spent += used
                        entry["rescout"] = {k: v for k, v in response.items() if k != "candidates"}
                        for candidate in response["candidates"][:3]:
                            score = native.score(fixed["deck"], candidate["move"])
                            assert score >= 0
                            starts.append(dict(deck=fixed["deck"], move=candidate["move"], score=score,
                                               source="rescout", path=[]))
                else:
                    # Let the same co2012 entry confirm a strict opening-bank
                    # refusal. The cap preserves time for an admissible deck.
                    cap = min(20, RUN_CAP - spent - own - NAMING_CAP - 20)
                    if cap >= 1:
                        response, used = yield from scout_one(
                            packet, fixed["deck"], cap, packet["scout_seed"],
                            stem / f"rescout-{index}", end, short=True,
                        )
                        spent += used
                        if separate.kind != "overlong":
                            assert not response["candidates"]
                        entry["rescout"] = {k: v for k, v in response.items() if k != "candidates"}

                starts.sort(key=lambda row: row["score"])
                if starts[0]["score"]:
                    check = cpu()
                    refinements = []
                    seen = set()
                    for move_trial in starts:
                        move = tuple(move_trial["move"])
                        if move not in seen:
                            seen.add(move)
                            available = min(10, RUN_CAP - spent - own - NAMING_CAP - 4)
                            if available <= 0:
                                break
                            trial = bounded_descent(native, move_trial["deck"], move_trial["move"],
                                                    cpu() + available, end)
                            refinements.append(dict(trial, source=move_trial["source"] + "+joint"))
                            if trial["score"] == 0:
                                break
                    starts.extend(refinements)
                    own += cpu() - check
                best = min(starts, key=lambda row: row["score"])
                entry["candidates"] = starts
                entry["best"] = best
                if selected is None or best["score"] < selected["score"]:
                    selected = best
                if selected["score"] == 0:
                    break
                if RUN_CAP - spent - own < NAMING_CAP + 5:
                    break

        candidate = None
        if selected is not None and selected["score"] == 0:
            value, bank, paths = literal(glyphs, selected["deck"], selected["move"], space)
            assert value == 0
            unnamed = [[bank.index(site) for site in row] for row in paths]
            key = make_key(selected["deck"], 1, bank, selected["move"])
            assert legal(key) and word_legal(unnamed) and replay(key, unnamed, glyphs) == LENGTHS
            cap = min(NAMING_CAP, RUN_CAP - spent - own - 3)
            if cap > 0:
                candidate, used = yield from name(packet, selected, cap, end, stem / "naming")
                spent += used
    assert spent + own <= RUN_CAP
    return dict(seeds=seeds, scout=scout, rounds=rounds, selected=selected, named=candidate,
                cpu_native_s=round(spent, 6), cpu_joint_s=round(own, 6),
                final_score=selected["score"] if selected else None)
