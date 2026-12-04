#!/usr/bin/env python3
"""Census natural alternatives and screen a topology-matched reset null."""

import argparse
import json
import math
import resource
import signal
import subprocess
import sys
import time
from collections import Counter
from fractions import Fraction

from source import ROOT, libraries, model, runes, stream, verse_halves
from engine import (
    BULK, MODES, RESULT, action_menu, binding_replays, census, encode, forecast_bank,
)
from study import CAP, PACKETS, STAGES, CpuCap, grade, packet_path, pin_note, stop_at_cap

import natural_library
import oracle
from run import file_pin, load, save
from wrong_extension import independent_frontier


CONTROLS = ("library", "reset")


def verify_origins(chunks, tree, lengths, origins, first, last):
    remaining = iter(origins)
    bodies = [""] * len(lengths)

    def visit(node, prefix):
        leaf = isinstance(node, int)
        stop = lengths[node] if leaf else node[0]
        text = prefix
        if stop > len(prefix):
            start, end, rune, offset, width = next(remaining)
            assert (start, end) == (len(prefix), stop) and first <= rune <= last
            row = chunks[rune - 1]
            assert 0 <= width <= min(2, len(prefix)) and offset >= width
            if width:
                assert row[offset - width:offset] == prefix[-width:]
            if not prefix:
                assert offset == 0 or row[offset - 1] == " "
                assert row[offset] != " "
            text = prefix + row[offset:offset + stop - len(prefix)]
            assert len(text) == stop
        if leaf:
            bodies[node] = text
        else:
            for child in node[1]:
                visit(child, text)

    visit(tree, "")
    assert next(remaining, None) is None
    return bodies


def verify_source(inventory, packet, answers):
    chunks = runes(inventory)
    verses = " ".join(chunks)
    historical = model.Verse(inventory).text
    assert historical.endswith(verses)
    excluded = len(historical) - len(verses)
    assert (excluded == 0) == (inventory == "FI30")
    late = verify_origins(chunks, model.TREE, model.LENGTHS, answers["source_origins"], 26, 50)
    assert late == answers["bodies"]
    truth = [row[:model.CRIB] for row in late]
    terminal = answers["terminal"]
    panel, boundary = terminal["panel"], terminal["boundary"]
    for candidate, label, origin in zip(packet["bank"], answers["labels"], answers["alternative_origins"]):
        if label == "rival":
            rival = verify_origins(chunks, model.TREE, (24,) * 9, origin, 1, 25)
            assert rival == candidate
        elif label == "terminal":
            rune, offset, width = origin
            assert 1 <= rune <= 25
            assert all(candidate[i] == truth[i] for i in range(9) if i != panel)
            text = chunks[rune - 1]
            assert offset == 0 or text[offset - 1] == " "
            assert text[offset] != " "
            assert candidate[panel] == truth[panel][:boundary] + text[offset:offset + 24 - boundary]
            if width:
                assert text[offset - width:offset] == truth[panel][boundary - width:boundary]
    return {"bank_entries": 32, "historical_nonverse_prefix_cells": excluded}


def library_packet(path, inventory, seed):
    prefix, answers, score = [
        load(path / file) for file in ("prefix.json.gz", "answers.json.gz", "score.json")
    ]
    source_checks = verify_source(inventory, prefix, answers)
    menu = action_menu(inventory)
    alphabet = model.ALPHABETS[inventory]
    n = len(alphabet)
    cribs = prefix["bank"][score["truth_index"]]
    wire = prefix["wire"]
    codes = encode(cribs, alphabet)
    early, _ = verse_halves(inventory)
    all_editable = [i for i, d in enumerate(model.FORKS) if d + 1 < model.CRIB]
    frontier = independent_frontier(codes, wire, menu, all_editable, time.process_time())
    verified = {}
    summary, exact_members = [], []
    for panel, boundary, tails, width, offsets in libraries(early, cribs):
        stub, truth_tail = codes[panel][:boundary], cribs[panel][boundary:]
        others = [i for i in range(len(cribs)) if i != panel]
        parent = [list(codes[i]) for i in others], [wire[i] for i in others]
        checked = census([parent[0]], parent[1], menu, model.SIZE, n)["shared"][0]
        assert frontier[panel] == checked
        trie = natural_library.Library(tails, alphabet)
        primary = {}
        counters = Counter()
        start = time.process_time()
        for index in checked:
            counts, accepted, _ = natural_library.local_census(
                trie, list(stub), parent, wire[panel], menu[index], alphabet, start
            )
            counters.update(counts)
            for tail in accepted:
                primary.setdefault(tail, []).append(index)
        # A separate complete scan of every tail on the exhaustively checked frontier.
        sorted_tails = sorted(tails)
        reduced = [menu[i] for i in checked]
        rival_codes = []
        for tail in sorted_tails:
            revised = codes[:panel] + (stub + encode([tail], alphabet)[0],) + codes[panel + 1:]
            rival_codes.append(revised)
        repeated = census(rival_codes, wire, reduced, model.SIZE, n)["shared"]
        replay = {
            tail: [checked[i] for i in indices]
            for tail, indices in zip(sorted_tails, repeated) if indices
        }
        assert primary == replay
        assert counters["wrong_tails"] + counters["surviving_tails"] == len(tails) * len(checked)
        distances = Counter(sum(a != b for a, b in zip(tail, truth_tail)) for tail in replay)
        probability = None
        if len(tails) >= 15:
            p_miss = Fraction(math.comb(len(tails) - len(replay), 15), math.comb(len(tails), 15))
            probability = str(1 - p_miss)
        summary.append({
            "panel": panel, "boundary": boundary, "context": width, "distinct_tails": len(tails),
            "source_offsets": offsets, "omitted_schedules": len(checked),
            "surviving_tails": len(replay), "surviving_distances": distances,
            "tail_schedule_trials": len(tails) * len(checked), "trie_counts": counters,
            "probability_one_or_more_in_15": probability,
        })
        for tail, indices in replay.items():
            challenger = cribs.copy()
            challenger[panel] = cribs[panel][:boundary] + tail
            for index in indices:
                assert oracle.scan(encode(challenger, alphabet), wire, menu[index], model.SIZE)[0] is None
            exact_members.append({
                "panel": panel, "boundary": boundary, "tail": tail, "indices": indices,
                "distance": sum(a != b for a, b in zip(tail, truth_tail)),
            })
        verified[panel] = replay
    assert len({(e["panel"], e["tail"]) for e in exact_members}) == len(exact_members)
    selected_panel = answers["terminal"]["panel"]
    selected_boundary = answers["terminal"]["boundary"]
    main_shared = score["modes"]["shared"]["legal_members"]
    original_by_index = {e["index"]: e["schedules"] for e in main_shared if e["kind"] == "terminal"}
    for i, label in enumerate(answers["labels"]):
        if label == "terminal":
            tail = prefix["bank"][i][selected_panel][selected_boundary:]
            assert original_by_index.get(i, 0) == len(verified[selected_panel].get(tail, ()))
    probabilities = [
        Fraction(row["probability_one_or_more_in_15"]) for row in summary
        if row["probability_one_or_more_in_15"] is not None
    ]
    assert len(probabilities) == len(answers["terminal"]["eligible_panels"])
    p_ambiguous = sum(probabilities, Fraction(0, 1)) / len(probabilities)
    if any(entry["kind"] == "rival" for entry in main_shared):
        p_ambiguous = Fraction(1, 1)
    bulk = path / "library.members.json.gz"
    save(bulk, exact_members)
    return {
        "seed": seed, "inventory": inventory, "panels": summary, "source_checks": source_checks,
        "full_library_surviving_tails": len(exact_members),
        "uniform_15_probability_ambiguous": str(p_ambiguous), "members": file_pin(bulk),
    }


def relabel_null(seed, wire):
    """Keep each panel's shared prefix and first private glyph fixed."""
    rng = stream(seed, "tree-anchored-reset-null")
    resets, null = [], []
    for panel, row in enumerate(wire):
        deepest = max(model.expected_prefix(panel, j) for j in range(len(wire)) if j != panel)
        remaining = sorted(set(range(model.SIZE)) - set(row[:deepest + 1]))
        permuted = remaining.copy()
        rng.shuffle(permuted)
        mapping = list(range(model.SIZE))
        for glyph, replacement in zip(remaining, permuted):
            mapping[glyph] = replacement
        resets.append(mapping)
        null.append([mapping[glyph] for glyph in row])
        assert all(x != y for x, y in zip(null[-1], null[-1][1:]))
    model.check_tree(null)
    return null, resets


def reset_packet(path, inventory, seed):
    prefix = load(path / "prefix.json.gz")
    hold = load(path / "hold-cipher.json.gz")
    original = load(path / "fitted.sealed.json.gz")
    wire, maps = relabel_null(seed, [row + extra for row, extra in zip(prefix["wire"], hold["wire"])])
    disclosed, extra = [row[:model.CRIB] for row in wire], [row[model.CRIB:] for row in wire]
    menu, alphabet = action_menu(inventory), model.ALPHABETS[inventory]
    bank = [encode(rows, alphabet) for rows in prefix["bank"]]
    fits = census(bank, disclosed, menu, model.SIZE, len(alphabet))
    assert fits["separate"] == original["fits"]["separate"]
    replays = binding_replays(bank, disclosed, menu, fits, model.SIZE, len(alphabet))
    predicted = forecast_bank(bank, disclosed, extra, menu, fits, model.SIZE, len(alphabet))
    hold_seal = path / "reset.sealed.json.gz"
    save(hold_seal, {"wire": wire, "maps": maps, "fits": fits, "forecast": predicted})
    answers = load(path / "answers.json.gz")
    actual = [row[model.CRIB:model.CRIB + model.HOLD] for row in answers["bodies"]]
    truth = answers["labels"].index("truth")
    for plaintext, observed, perm in zip(answers["bodies"], wire, maps):
        deck = [perm[glyph] for glyph in answers["deck"]]
        assert oracle.trace(encode([plaintext[:32]], alphabet)[0], deck, answers["schedule"])[0] == observed
    modes = {}
    for mode in MODES:
        members = [i for i, schedules in enumerate(fits[mode]) if schedules]
        modes[mode] = {
            "members": len(members), "truth_survives": truth in members, "sole_true": members == [truth],
            "sole_impostor": len(members) == 1 and truth not in members,
            "forecast": grade(predicted[mode]["present"], actual, alphabet),
        }
    return {
        "seed": seed, "inventory": inventory, "modes": modes, "replays": replays,
        "synthetic_glyph_cells_changed": sum(
            x != y for p, h, new in zip(prefix["wire"], hold["wire"], wire) for x, y in zip(p + h, new)
        ),
        "seal": file_pin(hold_seal),
    }


METHODS = {"library": library_packet, "reset": reset_packet}


def budget_used(path):
    return sum(
        load(path / f"{step}.time.json")["cpu_seconds"] for step in (*STAGES, *CONTROLS, "exact")
        if (path / f"{step}.time.json").exists()
    )


def bounded(path, label, operation, limit):
    began, wall = time.process_time(), time.monotonic()
    remaining = min(limit, CAP - budget_used(path))
    if remaining <= 1:
        raise CpuCap()
    signal.signal(signal.SIGPROF, stop_at_cap)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(remaining), math.ceil(remaining) + 1))
    try:
        row = operation()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    cpu = time.process_time() - began
    if cpu > remaining:
        raise CpuCap()
    timing = {"cpu_seconds": cpu, "wall_seconds": time.monotonic() - wall}
    save(path / f"{label}.score.json", {**row, "timing": timing})
    save(path / f"{label}.time.json", timing)


def collect(directory, label, section, end, script, worker):
    rows = []
    for inventory, seed in PACKETS:
        path = packet_path(directory, inventory, seed)
        if (path / "cap.json").exists():
            rows.append({"inventory": inventory, "seed": seed, "state": "primary cap"})
            continue
        finished = path / f"{label}.score.json"
        if not finished.exists():
            completed = subprocess.run([sys.executable, "-B", script, *worker(inventory, str(seed))])
            if completed.returncode in (124, -signal.SIGXCPU):
                rows.append({"inventory": inventory, "seed": seed, "state": "CPU cap"})
                print(label, inventory, seed, "CPU cap", flush=True)
                continue
            completed.check_returncode()
        row = load(finished)
        rows.append(row)
        print(label, inventory, seed, f"{row['timing']['cpu_seconds']:.3f} CPU s", flush=True)
    save(RESULT / f"{label}.json", {
        "fixed_test_sha256": pin_note(section, end), "packets": rows, "code": file_pin(ROOT / script),
    })
    print(json.dumps({"completed": sum("state" not in row for row in rows), "test": label}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test", choices=CONTROLS)
    parser.add_argument("--packet", nargs=2)
    args = parser.parse_args()
    directory = BULK / "primary"
    if args.packet:
        inventory, seed = args.packet[0], int(args.packet[1])
        path = packet_path(directory, inventory, seed)
        try:
            bounded(path, args.test, lambda: METHODS[args.test](path, inventory, seed), 15)
        except CpuCap:
            sys.exit(124)
    else:
        title, end = {
            "library": ("### Follow-up 1 — Exhaust the first-word-boundary libraries\n", "\n### Follow-up 2"),
            "reset": ("### Follow-up 2 — Preserve the tree while separating decks\n", "\n### Follow-up 3"),
        }[args.test]
        program = str((ROOT / "scripts/work/W240/stress.py").resolve())
        collect(directory, args.test, title, end, program, lambda inv, seed: [args.test, "--packet", inv, seed])


if __name__ == "__main__":
    main()
