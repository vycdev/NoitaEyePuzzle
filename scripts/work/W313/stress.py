"""Exercise the full veto on fresh legal wrong-opening twins."""

import argparse
import hashlib
import itertools
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fixtures313 import (ATTEMPTS, BULK, POSITIONS, READERS, RESULT, ROOT, SIZE, WIDTH,
                         complete, encode, menu, model, pools, stream, topology)
from grade import audit_cohort
from proofs import cpu, dense, oracle, replay, sparse, try_key
from run import file_pin, load, save

SEEDS = tuple(range(313110, 313126))
DIRECTORY = BULK / "conditional"
NOTE = ROOT / "notes/work/WORK_W313.md"
PRIMARY = BULK / "primary"


def swapped(key, slot):
    result = list(key)
    result[slot], result[slot + 1] = result[slot + 1], result[slot]
    return result


class FirstTouches:
    """The first read of either adjacent unread glyph merges the two decks."""

    def __init__(self, rows, wire, key, setting, readers=READERS):
        self.rows, self.wire, self.key, self.setting = rows, wire, key, setting
        self.readers, self.size = readers, len(key)
        self.first = []
        for body in wire:
            lookup = {}
            for j, glyph in enumerate(body):
                lookup.setdefault(glyph, j)
            self.first.append(lookup)

    def slots(self):
        depth = self.setting[2]
        return [s for s in range(self.size - 1) if s + 1 < depth or s > depth]

    def predict(self, slot):
        a, b, d = self.setting
        assert slot + 1 < d or slot > d
        inverse = pow(a, -1, self.size)
        g, h = self.key[slot:slot + 2]
        changes = {}
        for i, first in enumerate(self.first):
            j = min(first.get(g, len(self.wire[i])), first.get(h, len(self.wire[i])))
            if j == len(self.wire[i]):
                continue
            old_rank = (a * self.rows[i][j] + b) % self.size
            adjusted = old_rank + (1 if self.wire[i][j] == g else -1)
            assert 0 <= adjusted < self.size
            p = (inverse * (adjusted - b)) % self.size
            if p >= self.readers:
                return None
            changes[i, j] = p
        return changes


def changed(before, after):
    return {(i, j): q for i, (head, other) in enumerate(zip(before, after))
            for j, (p, q) in enumerate(zip(head, other)) if p != q}


def alternate_head(rows, changes, width=WIDTH):
    return tuple(tuple(changes.get((i, j), p) for j, p in enumerate(row[:width])) for i, row in enumerate(rows))


def check_swap(touches, slot, prediction):
    rows, wire, key, setting = touches.rows, touches.wire, touches.key, touches.setting
    empty = ((),) * len(wire)
    other = swapped(key, slot)
    decoded = try_key(empty, wire, other, setting, touches.readers)
    if prediction is None:
        assert decoded is None
    else:
        assert decoded is not None and changed(rows, decoded) == prediction
        assert replay(empty, wire, other, setting, touches.readers) == decoded
    return decoded


def toy_audit():
    began = cpu()
    size, readers = 5, 3
    cases = 24
    counts = Counter()
    for seed in range(313800, 313800 + cases):
        rng = stream(seed, "first-touch-toy")
        bodies = [[rng.randrange(readers) for _ in range(rng.randrange(3, 10))] for _ in range(3)]
        for setting in oracle.menu(size, readers):
            for deck in itertools.permutations(range(size)):
                wire = [oracle.trace(body, deck, setting)[0] for body in bodies]
                check = FirstTouches(bodies, wire, deck, setting, readers)
                for slot in check.slots():
                    predicted = check.predict(slot)
                    check_swap(check, slot, predicted)
                    counts["adjacent_swaps"] += 1
                    counts["legal"] += predicted is not None
                    counts["illegal"] += predicted is None
                    counts["legal_changes"] += bool(predicted)
    save(RESULT / "stress_toys.json", {"cases": cases, "cpu_seconds": cpu() - began, "counts": counts})


def make_conditional(seed, entries, index):
    bank = [encode(entry["opening"]) for entry in entries]
    members = set(bank)
    original = tuple(entries[index]["opening"])
    source_rng = stream(seed, "source")
    for n in range(1, ATTEMPTS + 1):
        try:
            text, origins = complete(original, pools()[1], source_rng)
            break
        except ValueError:
            continue
    else:
        return None, {"reason": "source exhausted", "source_attempts": ATTEMPTS}
    rows = encode(text)
    deck_rng = stream(seed, "stress-deck")
    schedule_rng = stream(seed, "stress-schedule")
    for trial in range(1, ATTEMPTS + 1):
        deck = list(range(SIZE))
        deck_rng.shuffle(deck)
        number = schedule_rng.randrange(len(menu()))
        setting = menu()[number]
        wire = [oracle.trace(row, deck, setting)[0] for row in rows]
        check = FirstTouches(rows, wire, deck, setting)
        choices = []
        for slot in check.slots():
            edit = check.predict(slot)
            if not edit:
                continue
            opening_diffs = [(i, j, p) for (i, j), p in edit.items() if j < WIDTH]
            if len(opening_diffs) != 1 or not any(j >= 40 for i, j in edit):
                continue
            panel, j, p = opening_diffs[0]
            if j + 1 not in POSITIONS:
                continue
            opener = alternate_head(rows, edit)
            if topology(opener) and opener not in members:
                choices.append((slot, edit, (j + 1, p, panel), opener))
        if choices:
            break
    else:
        return None, {"reason": "key proposals exhausted", "key_attempts": ATTEMPTS, "source_attempts": n}
    slot, differences, edit, mutant = stream(seed, "stress-edit").choice(choices)
    wrong = check_swap(check, slot, differences)
    assert tuple(tuple(row[:WIDTH]) for row in wrong) == mutant
    model.check_tree(mutant, clipped=True)
    assert replay(bank[index], wire, deck, setting) == list(map(list, rows))
    changed_bank = bank[:index] + [mutant] + bank[index + 1:]
    assert bank[index] not in changed_bank and sum(a != b for a, b in zip(bank, changed_bank)) == 1
    roles = ["correct", "wrong"]
    stream(seed, "packet-order").shuffle(roles)
    packets = {arm: {"bank": bank if label == "correct" else changed_bank, "wire": wire}
               for arm, label in zip("ab", roles)}
    answer = {"index": index, "bodies": text, "deck": deck, "schedule": number, "edit": edit,
              "source_windows": origins, "arms": dict(zip("ab", roles)), "attempts": n, "key_attempts": trial,
              "slot": slot, "alternative_deck": swapped(deck, slot), "alternative_differences": sparse(differences),
              "editable_choices": len(choices)}
    return packets, answer


def prepare():
    DIRECTORY.mkdir()
    evaluator = DIRECTORY / "evaluator"
    evaluator.mkdir()
    bank = load(PRIMARY / "bank.json.gz")["entries"]
    selected = stream(313100, "truth-index").sample(range(len(bank)), len(SEEDS))
    for seed, index in zip(SEEDS, selected):
        packets, answer = make_conditional(seed, bank, index)
        if packets is None:
            save(DIRECTORY / f"{seed}.unavailable.json", answer)
            continue
        save(evaluator / f"{seed}.json.gz", answer)
        for arm, packet in packets.items():
            save(DIRECTORY / f"{seed}-{arm}.input.json.gz", packet)


def solve():
    stems = [f"{seed}-{arm}" for seed in SEEDS for arm in "ab"
             if not (DIRECTORY / f"{seed}.unavailable.json").exists()]

    def call(stem):
        if (DIRECTORY / f"{stem}.veto.sealed.json.gz").exists():
            return
        worker = Path(__file__).with_name("study.py")
        command = [sys.executable, "-B", str(worker), "worker", "--directory", str(DIRECTORY), "--stem", stem]
        subprocess.run(command, check=True)
        done = load(DIRECTORY / f"{stem}.veto.sealed.json.gz")
        print(f"{stem} sealed at {done['total_cpu_before_seal']:.3f} CPU s", flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(call, stems))


def probe(crib, wire, schedule, key, targets, deadline):
    rows = replay(crib, wire, key, schedule)
    touches = FirstTouches(rows, wire, key, schedule)
    counts, records = Counter(), []
    for slot in touches.slots():
        if cpu() >= deadline:
            counts["caps"] += 1
            break
        changes = touches.predict(slot)
        checked = check_swap(touches, slot, changes)
        counts["slots_checked"] += 1
        if checked is None:
            counts["illegal"] += 1
            continue
        in_opener = [(i, j) for i, j in changes if j < WIDTH]
        if len(in_opener) != 1 or in_opener[0][1] + 1 not in POSITIONS:
            counts["legal_outside_neighborhood"] += 1
            continue
        new_crib = alternate_head(rows, changes)
        if not topology(new_crib):
            counts["legal_outside_frame"] += 1
            continue
        dropped = {cell: p for cell, p in targets.items() if checked[cell[0]][cell[1]] != p}
        records.append({"slot": slot, "conflicts": sparse(dropped), "differences": sparse(changes)})
        counts["legal_neighbors"] += 1
        counts["differing_neighbors"] += bool(dropped)
    return counts, records


def probes():
    all_results, all_counts, began = [], Counter(), cpu()
    for directory, seeds in ((PRIMARY, range(313010, 313026)), (DIRECTORY, SEEDS)):
        for seed in seeds:
            for arm in "ab":
                stem = f"{seed}-{arm}"
                bank_path = directory / f"{stem}.bank.sealed.json.gz"
                if not bank_path.exists():
                    continue
                packet = load(directory / f"{stem}.input.json.gz")
                base = load(bank_path)["outcome"]
                result = load(directory / f"{stem}.veto.sealed.json.gz")["outcome"]
                counts, conflicts, matches = Counter(), set(), []
                if base["state"] == "legal":
                    crib = tuple(tuple(row) for row in packet["bank"][base["selected"]])
                    targets = dense(base["forecast"])
                    for record in base["records"]:
                        deck = record["proof"].get("key")
                        if deck is None:
                            continue
                        setting = menu()[record["schedule"]]
                        end = cpu() + 2
                        work, details = probe(crib, packet["wire"], setting, deck, targets, end)
                        counts.update(work)
                        counts["decks"] += 1
                        conflicts.update((i, j) for row in details for i, j, _ in row["conflicts"])
                        matches.extend({**row, "schedule": record["schedule"]} for row in details)
                    assert not (set(dense(result["forecast"])) & conflicts)
                witnessed = set(dense(result["witness"])) if result else set()
                all_counts.update(counts)
                all_results.append({"stem": stem, "counts": counts, "probe_conflicts": sorted(conflicts),
                                    "also_veto_witnessed": len(conflicts & witnessed),
                                    "additional_witnesses": len(conflicts - witnessed), "details": matches})
    save(RESULT / "stress_probes.json", {"rows": all_results, "counts": all_counts, "cpu_seconds": cpu() - began})


def verify_constructed_cases():
    rows = []
    for seed in SEEDS:
        unavailable = DIRECTORY / f"{seed}.unavailable.json"
        if unavailable.exists():
            rows.append({"seed": seed, **load(unavailable)})
            continue
        answer = load(DIRECTORY / "evaluator" / f"{seed}.json.gz")
        stem = f"{seed}-" + next(arm for arm, label in answer["arms"].items() if label == "wrong")
        packet = load(DIRECTORY / f"{stem}.input.json.gz")
        crib = packet["bank"][answer["index"]]
        decoded = replay(crib, packet["wire"], answer["alternative_deck"], menu()[answer["schedule"]])
        differences = changed(encode(answer["bodies"]), decoded)
        assert sparse(differences) == answer["alternative_differences"]
        bank = load(DIRECTORY / f"{stem}.bank.sealed.json.gz")["outcome"]
        assert bank["state"] not in {"empty-prefix", "empty-full"}
        assert answer["schedule"] in bank["fits"][answer["index"]]
        rows.append({"seed": seed, "key_attempts": answer["key_attempts"], "edit": answer["edit"],
                     "schedule": answer["schedule"], "slot": answer["slot"], "different_cells": sparse(differences)})
    save(RESULT / "stress_construction.json", {"rows": rows})


def freeze():
    note = NOTE.read_text().split("### Follow-up — Force the wrong bank to have a legal full extension\n", 1)[1]
    section = note.split("\n## Results\n", 1)[0]
    paths = [Path(__file__), Path(__file__).with_name("grade.py"), RESULT / "protocol.json", PRIMARY / "bank.json.gz"]
    save(RESULT / "stress_protocol.json", {"fixed_sha256": hashlib.sha256(section.encode()).hexdigest(),
         "pins": {str(path.relative_to(ROOT)): file_pin(path) for path in paths}, "seeds": SEEDS})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "toys", "prepare", "solve", "grade", "probe"))
    stage = parser.parse_args().stage
    if stage == "grade":
        audit_cohort(DIRECTORY, SEEDS, RESULT / "stress.json")
        verify_constructed_cases()
    else:
        {"freeze": freeze, "toys": toy_audit, "prepare": prepare, "solve": solve, "probe": probes}[stage]()


if __name__ == "__main__":
    main()
