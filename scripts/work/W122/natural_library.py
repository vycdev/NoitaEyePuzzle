#!/usr/bin/env python3
"""Exhaust context-matched natural tails using shared slot trajectories."""

import time
from collections import Counter

import model
import oracle
import slots
from run import BULK, ROOT, codes, file_pin, load, save, verified_menu
from wrong_extension import independent_frontier


CAP = 210


class Library:
    def __init__(self, tails, alphabet):
        self.children = [{}]
        self.leaves = [0]
        for tail in sorted(tails):
            node = 0
            self.leaves[node] += 1
            for letter in tail:
                letter = alphabet.index(letter)
                if letter not in self.children[node]:
                    self.children[node][letter] = len(self.leaves)
                    self.leaves.append(0)
                    self.children.append({})
                node = self.children[node][letter]
                self.leaves[node] += 1


def natural_options(verse, stub, correct):
    length = len(correct)
    for width in range(min(2, len(stub)), -1, -1):
        offsets = verse.offsets_after(stub[-width:]) if width else range(len(verse.text))
        tails = Counter(
            verse.text[i:i + length] for i in offsets
            if i + length <= len(verse.text) and not verse.text.startswith(correct, i)
        )
        if tails:
            return tails, width
    raise ValueError(f"No alternate matched natural tail after {stub!r}")


def local_census(library, stub, others, cipher, schedule, alphabet, began):
    a, b, depth = schedule
    parent_cribs, parent_wire = others
    resident = parent_cribs + [stub]
    ciphertext = parent_wire + [cipher[:len(stub)]]
    conflict, bindings = oracle.scan(resident, ciphertext, schedule, model.SIZE)
    if conflict is not None:
        return Counter(wrong_tails=library.leaves[0], parent_conflicts=1), set(), None
    slot_first = [-1] * model.SIZE
    glyph_first = [-1] * model.SIZE
    for slot, glyph, position in bindings:
        slot_first[slot] = glyph_first[glyph] = position
    _, parent_tape = oracle.trace(stub, list(range(model.SIZE)), schedule)
    fixed_count = sum(map(len, resident))
    path = []
    out, survivors, example = Counter(), set(), None

    def audit():
        return oracle.scan(
            parent_cribs + [stub + path], parent_wire + [cipher[:len(stub) + len(path)]],
            schedule, model.SIZE,
        )

    def descend(node, deck):
        nonlocal example
        if not library.children[node]:
            physical, witness = audit()
            assert physical is None
            tail = "".join(alphabet[p] for p in path)
            survivors.add(tail)
            out["surviving_tails"] += 1
            if example is None:
                example = {"tail": tail, "schedule": schedule, "binding": witness}
            return
        if time.process_time() - began >= CAP:
            raise TimeoutError("Natural library exceeded the CPU cap")
        for p, child in library.children[node].items():
            rank = (a * p + b) % model.SIZE
            glyph = cipher[len(stub) + len(path)]
            slot = deck[rank]
            i = fixed_count + len(path)
            path.append(p)
            s, g = slot_first[slot], glyph_first[glyph]
            failure = (s, i, "slot") if s >= 0 and s != g else (g, i, "glyph") if g >= 0 and g != s else None
            if failure is not None:
                assert audit() == (failure, None)
                out["wrong_tails"] += library.leaves[child]
                out["pruned_edges"] += 1
            else:
                next_deck = deck.copy()
                slots.move(next_deck, rank, depth)
                if s < 0:
                    slot_first[slot] = glyph_first[glyph] = i
                descend(child, next_deck)
                if s < 0:
                    slot_first[slot] = glyph_first[glyph] = -1
            path.pop()

    descend(0, parent_tape)
    assert out["wrong_tails"] + len(survivors) == library.leaves[0]
    return out, survivors, example


def main():
    began, wall = time.process_time(), time.monotonic()
    parents = load(BULK / "forcing/prefix.sealed.json.gz")
    frontiers = {
        row["seed"]: row["verified_frontier_sizes"]
        for row in load(ROOT / "results/work/W122/wrong_extension.json")["packets"]
    }
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    verses = {inventory: model.Verse(inventory) for inventory in model.SEEDS}
    records, examples = [], {}
    for packet in parents:
        seed, cohort, inventory = packet["seed"], packet["cohort"], packet["inventory"]
        verse, menu = verses[inventory], menus[inventory]
        cribs, wire = packet["cribs"], packet["prefix_cipher"]
        editable = [i for i, d in enumerate(model.FORKS) if d + 1 < model.CRIB]
        omitted = independent_frontier(cribs, wire, menu, editable, began)
        assert {str(i): len(found) for i, found in omitted.items()} == frontiers[seed]
        summary = []
        for body, candidates in omitted.items():
            end = model.FORKS[body] + 1
            body_text = "".join(verse.alphabet[p] for p in cribs[body])
            stub, correct = body_text[:end], body_text[end:]
            tails, width = natural_options(verse, stub, correct)
            trie = Library(tails, verse.alphabet)
            prefix = codes([stub], inventory)[0]
            others = [row for i, row in enumerate(cribs) if i != body], [row for i, row in enumerate(wire) if i != body]
            union = set()
            counts = Counter()
            for index in candidates:
                stat, accepted, example = local_census(
                    trie, prefix, others, wire[body], menu[index], verse.alphabet, began
                )
                counts.update(stat)
                union.update(accepted)
                if cohort not in examples and example is not None:
                    examples[cohort] = {
                        "seed": seed, "body": model.NAMES[body], "correct": correct,
                        "known_stub": stub, **example,
                    }
            assert counts["wrong_tails"] + counts["surviving_tails"] == len(tails) * len(candidates)
            differences = Counter(sum(a != b for a, b in zip(tail, correct)) for tail in union)
            summary.append({
                "body": model.NAMES[body], "context": width, "distinct_wrong_tails": len(tails),
                "corpus_offsets": sum(tails.values()), "accepted_tail_count": len(union),
                "compatible_schedule_count": counts["surviving_tails"],
                "accepted_distances": differences, "pruned_edges": counts["pruned_edges"],
                "omitted_schedule_count": len(candidates), "parent_conflicts": counts["parent_conflicts"],
            })
        records.append({"seed": seed, "cohort": cohort, "inventory": inventory, "bodies": summary})
        print(seed, sum(row["distinct_wrong_tails"] for row in summary),
              sum(row["accepted_tail_count"] for row in summary), flush=True)
    totals = {
        name: sum(row["cohort"] == name and any(b["accepted_tail_count"] for b in row["bodies"]) for row in records)
        for name in ("primary", "range_matched")
    }
    save(ROOT / "results/work/W122/natural_library.json", {
        "packets": records, "any_survivor": totals, "robust": {name: n <= 1 for name, n in totals.items()},
        "first_examples": examples, "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
        "code": file_pin(ROOT / "scripts/work/W122/natural_library.py"),
    })


if __name__ == "__main__":
    main()
