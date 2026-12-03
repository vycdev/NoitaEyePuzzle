"""Generate synthetic W030 packets, check the exact solver, seal, and evaluate."""

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
from statistics import median
import subprocess
from time import perf_counter
import unicodedata

from solve import solve


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
PRIOR = ROOT / "scripts/near_class_recovery_gate_20261025.py"
NOTE = ROOT / "notes/work/WORK_W030.md"
OUT = ROOT / "results/work/W030"
GENERATED = ROOT / "generated/work_W030"
PACKET = GENERATED / "solver" / "packet.json"
PREDICTIONS = PACKET.with_name("predictions.json")
TRUTH = GENERATED / "evaluator" / "truth.json"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
RUNGS = (64, 136, 274)
SEED = 20261203030


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2 if path.parent == OUT else None)
        handle.write("\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pin(path):
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def freeze():
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n")[1].split("## What was run\n")[0]
    GENERATED.mkdir(parents=True, exist_ok=True)
    (GENERATED / ".gitignore").write_text("*\n", encoding="utf-8")
    write(OUT / "freeze.json", {
        "utc": utc(),
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "inputs": [pin(path) for path in (SOURCE, PRIOR, Path(__file__).resolve(), Path(__file__).with_name("solve.py").resolve())],
        "lengths": LENGTHS,
        "rungs": RUNGS,
        "seed": SEED,
        "commands": [
            "python3 -B scripts/work/W030/experiment.py controls",
            "python3 -B scripts/work/W030/experiment.py generate",
            "python3 -B scripts/work/W030/solve.py generated/work_W030/solver/packet.json generated/work_W030/solver/predictions.json",
            "python3 -B scripts/work/W030/experiment.py seal",
            "python3 -B scripts/work/W030/experiment.py evaluate",
        ],
    })


def check_freeze():
    frozen = read(OUT / "freeze.json")
    assert all(pin(ROOT / item["path"]) == item for item in frozen["inputs"])


def splits(flat):
    boundaries = list(itertools.accumulate(LENGTHS, initial=0))
    return [flat[start:stop] for start, stop in zip(boundaries, boundaries[1:])]


def window_sets():
    original = SOURCE.read_text(encoding="utf-8-sig")
    poem = original.split("\nRUNE I.\n", 1)[1].split("*** END OF THE PROJECT GUTENBERG EBOOK", 1)[0]
    letters = re.sub(r"[^A-Z]+", " ", unicodedata.normalize("NFC", poem).upper()).strip()
    total = sum(LENGTHS)
    indices = random.Random(SEED).sample(range(len(letters) // total), 4)
    for index in indices:
        offset = index * total
        yield offset, splits([ALPHABET.index(letter) for letter in letters[offset:offset + total]])


def setup(rng, size, alphabet):
    deck = rng.sample(range(size), size)
    readers = rng.sample(range(size), alphabet)
    outside = [slot for slot in range(size) if slot not in readers]
    images = dict(zip(readers, rng.sample(outside, alphabet)))
    remaining = [slot for slot in range(size) if slot not in images.values()]
    rng.shuffle(remaining)
    rest = iter(remaining)
    shuffle = [images[slot] if slot in images else next(rest) for slot in range(size)]
    return deck, readers, shuffle


def active_action(rng, width, shuffle, readers, letter):
    size = len(shuffle)
    incoming = shuffle.index(readers[letter])
    while True:
        endpoints = rng.sample(range(size), 2 * width)
        pairs = tuple(sorted(tuple(sorted(endpoints[i:i + 2])) for i in range(0, 2 * width, 2)))
        swapped = {a: b for left, right in pairs for a, b in ((left, right), (right, left))}
        if swapped.get(incoming, incoming) not in readers:
            return pairs


def make_panel(rng, width, readers, shuffle, hidden, active, e5, panel_id):
    actions = [active_action(rng, width, shuffle, readers, letter) if flag and letter != hidden else ()
               for letter, flag in enumerate(active)]
    choices = set()
    while len(choices) < 8:
        choices.add(active_action(rng, width, shuffle, readers, hidden))
    return {
        "id": panel_id, "width": width, "readers": readers, "shuffle": shuffle,
        "hidden": hidden, "actions": actions, "catalogue": sorted(choices), "e5_source": e5,
    }, rng.randrange(8)


def actions_for(panel, candidate):
    actions = panel["actions"].copy()
    actions[panel["hidden"]] = panel["catalogue"][candidate]
    return actions


def encrypt(deck, source, shuffle, readers, actions):
    glyphs = []
    for letter in source:
        glyphs.append(deck[readers[letter]])
        deck = [deck[old] for old in shuffle]
        for left, right in actions[letter]:
            deck[left], deck[right] = deck[right], deck[left]
    return glyphs


def replay(deck, source, shuffle, readers, actions):
    # Track each glyph's position, using the inverse of the slot-pull update.
    inverse = [0] * len(shuffle)
    positions = [0] * len(deck)
    for index, value in enumerate(shuffle):
        inverse[value] = index
    for slot, glyph in enumerate(deck):
        positions[glyph] = slot
    swaps = [{a: b for left, right in pairs for a, b in ((left, right), (right, left))} for pairs in actions]
    glyphs = []
    for letter in source:
        glyphs.append(positions.index(readers[letter]))
        swap = swaps[letter]
        positions = [swap.get(inverse[slot], inverse[slot]) for slot in positions]
    return glyphs


def crib_lengths(rung):
    cycles, remainder = divmod(rung, 8)
    return [cycles + (body < remainder) for body in range(8)]


def wrong_prefixes(source, rng):
    prefixes = []
    while len(prefixes) < 4:
        wrong = [[] for _ in range(8)]
        starts = [0] * 8
        for rung in RUNGS:
            ends = crib_lengths(rung)
            for body, (start, end) in enumerate(zip(starts, ends)):
                increment = source[body][start:end]
                rng.shuffle(increment)
                wrong[body].extend(increment)
            starts = ends
        if any(row[:8] != original[:8] for row, original in zip(wrong, source)):
            prefixes.append(wrong)
    return prefixes


def query(source, glyphs, lengths, rung, control):
    return {"rung": rung, "control": control, "cribs": [
        {"source": symbols[:stop], "glyphs": row[:stop]}
        for symbols, row, stop in zip(source, glyphs, lengths)
    ]}


def generate():
    check_freeze()
    assert read(OUT / "toy_oracle.json")["status"] == "PASS"
    started = perf_counter()
    packet, truth = [], {}
    for pair, (offset, source) in enumerate(window_sets(), 1):
        rng = random.Random(SEED + pair)
        deck, readers, shuffle = setup(rng, 83, len(ALPHABET))
        early = {letter for row in source[:8] for letter in row[:7]}
        hidden = rng.choice(sorted(early.intersection(source[-1][:-1])))
        active = [letter == hidden or rng.random() < 0.5 for letter in range(len(ALPHABET))]
        wrong = wrong_prefixes(source, random.Random(SEED + 10 + pair))
        for width in (1, 2):
            panel_id = f"pair{pair}-k{width}"
            panel, chosen = make_panel(rng, width, readers, shuffle, hidden, active, source[-1], panel_id)
            actions = actions_for(panel, chosen)
            glyphs = [encrypt(deck, row, shuffle, readers, actions) for row in source]
            panel["queries"] = [query(guess, glyphs, crib_lengths(rung), rung, control)
                                for control, guess in enumerate([source] + wrong) for rung in RUNGS]
            packet.append(panel)
            truth[panel_id] = {"chosen": chosen, "deck": deck, "source": source, "glyphs": glyphs, "offset": offset}

    write(PACKET, packet)
    write(TRUTH, truth)
    write(OUT / "inputs.json", {
        "utc": utc(), "freeze": pin(OUT / "freeze.json"), "packet": pin(PACKET), "truth_commitment": pin(TRUTH),
        "generation_seconds": perf_counter() - started,
    })


def merge_consensus(rows, width):
    if not rows:
        return [None] * width
    return [column[0] if all(value == column[0] for value in column) else None for column in zip(*rows)]


def controls():
    check_freeze()
    rng = random.Random(SEED + 20)
    started = perf_counter()
    audits = []
    for size, width, repeat in itertools.product((6, 7), (1, 2), range(2)):
        deck, readers, shuffle = setup(rng, size, 3)
        hidden = rng.randrange(3)
        source = [[hidden] + [rng.randrange(3) for _ in range(5)] for _ in range(3)]
        panel, chosen = make_panel(rng, width, readers, shuffle, hidden, [True] * 3, source[-1], "toy")
        ciphertext = [encrypt(deck, row, shuffle, readers, actions_for(panel, chosen)) for row in source[:2]]
        queries = [query(source, ciphertext, [stop, stop], stop, 0) for stop in (0, 1, 3, 6)]
        queries.append(query([[hidden], [hidden]], [[0], [1]], [1, 1], 1, 1))
        fits = [[[] for _ in panel["catalogue"]] for _ in queries]
        for candidate in range(8):
            actions = actions_for(panel, candidate)
            for permutation in itertools.permutations(range(size)):
                outputs = [encrypt(permutation, row, shuffle, readers, actions) for row in source[:2]]
                for index, stop in enumerate((0, 1, 3, 6)):
                    if all(row[:stop] == expected[:stop] for row, expected in zip(outputs, ciphertext)):
                        fits[index][candidate].append(permutation)
                if [row[0] for row in outputs] == [0, 1]:
                    fits[-1][candidate].append(permutation)

        for item, by_action in zip(queries, fits):
            result = solve(panel, item)
            decks = list(itertools.chain.from_iterable(by_action))
            forecasts = [encrypt(permutation, panel["e5_source"], shuffle, readers, actions_for(panel, candidate))
                         for candidate, permutations in enumerate(by_action) for permutation in permutations]
            counts = list(map(len, by_action))
            assert [branch["completions"] for branch in result["branches"]] == counts
            assert result["forced_slots"] == merge_consensus(decks, size)
            assert result["e5"] == merge_consensus(forecasts, len(panel["e5_source"]))
            audits.append({"size": size, "width": width, "replicate": repeat + 1, "crib_each": item["rung"],
                           "conflicting": bool(item["control"]), "brute_force_completions": sum(counts),
                           "surviving_actions": sum(count > 0 for count in counts)})
    write(OUT / "toy_oracle.json", {"status": "PASS", "seconds": perf_counter() - started, "checks": audits})


def seal():
    check_freeze()
    assert pin(PACKET) == read(OUT / "inputs.json")["packet"]
    write(OUT / "seal.json", {"utc": utc(), "packet": pin(PACKET), "predictions": pin(PREDICTIONS)})


def historical_encoder():
    # Reuse the prior pure one-swap encoder without executing its controller.
    tree = ast.parse(PRIOR.read_text(encoding="utf-8"))
    encoder = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "physical")
    namespace = {}
    exec(compile(ast.Module(body=[encoder], type_ignores=[]), str(PRIOR), "exec"), namespace)
    return namespace["physical"]


def audit_action(action, panel, letter):
    assert len(action) in (0, panel["width"])
    assert len({slot for pair in action for slot in pair}) == 2 * len(action)
    bank = set(panel["readers"])
    updates = panel["shuffle"].copy()
    for a, b in action:
        assert 0 <= a < b < len(updates)
        updates[a], updates[b] = updates[b], updates[a]
    assert all(updates[p] != panel["readers"][letter] for p in bank)


def evaluate():
    check_freeze()
    started = perf_counter()
    sealed = read(OUT / "seal.json")
    assert sealed["packet"] == pin(PACKET) and sealed["predictions"] == pin(PREDICTIONS)
    assert pin(TRUTH) == read(OUT / "inputs.json")["truth_commitment"]
    packet, predicted, truth = read(PACKET), read(PREDICTIONS), read(TRUTH)
    previous_encrypt = historical_encoder()
    rows = []
    counts = Counter()
    for panel in packet:
        panel_id = panel["id"]
        shuffle, readers = panel["shuffle"], panel["readers"]
        answer = truth[panel_id]
        true_actions = actions_for(panel, answer["chosen"])
        assert sorted(shuffle) == list(range(83)) and len(set(readers)) == len(ALPHABET)
        assert not set(readers).intersection(shuffle[p] for p in readers)
        assert panel["catalogue"] == sorted(panel["catalogue"]) and len({tuple(map(tuple, a)) for a in panel["catalogue"]}) == 8
        for action in panel["catalogue"]:
            assert len(action) == panel["width"]
            audit_action(action, panel, panel["hidden"])
        for letter, action in enumerate(true_actions):
            audit_action(action, panel, letter)
        assert list(map(len, answer["source"])) == list(LENGTHS)
        for source, glyphs in zip(answer["source"], answer["glyphs"]):
            assert replay(answer["deck"], source, shuffle, readers, true_actions) == glyphs
            assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
            counts["full_plant_glyphs"] += len(glyphs)
        if panel["width"] == 1:
            old_key = {"S": shuffle, "read": readers, "transpositions": [a[0] if a else (-1, -1) for a in true_actions]}
            old_glyphs = previous_encrypt(old_key, answer["source"])
            assert [[answer["deck"][origin] for origin in row] for row in old_glyphs] == answer["glyphs"]
            counts["historical_encoder_glyphs"] += sum(LENGTHS)

        records = predicted["panels"][panel_id]
        assert len(records) == len(panel["queries"])
        for item, result in zip(panel["queries"], records):
            surviving = []
            for candidate, branch in enumerate(result["branches"]):
                if not branch["completions"]:
                    continue
                surviving.append(candidate)
                deck, actions = branch["witness"], actions_for(panel, candidate)
                assert sorted(deck) == list(range(83))
                for crib in item["cribs"]:
                    assert replay(deck, crib["source"], shuffle, readers, actions) == crib["glyphs"]
                    counts["witness_crib_glyphs"] += len(crib["glyphs"])
                witness_e5 = replay(deck, panel["e5_source"], shuffle, readers, actions)
                assert all(expected is None or expected == actual for expected, actual in zip(branch["e5"], witness_e5))
                assert all(expected is None or expected == actual for expected, actual in zip(result["e5"], witness_e5))
                counts["witness_branches"] += 1
                counts["witness_e5_glyphs"] += len(witness_e5)

            forecasts = {i: glyph for i, glyph in enumerate(result["e5"]) if glyph is not None}
            errors = [i for i, glyph in forecasts.items() if glyph != answer["glyphs"][-1][i]]
            forced = sum(glyph is not None for glyph in result["forced_slots"])
            if item["control"] == 0:
                assert answer["chosen"] in surviving and not errors
                assert all(a is None or a == b for a, b in zip(result["forced_slots"], answer["deck"]))
            rows.append({
                "panel": panel_id, "width": panel["width"], "rung": item["rung"], "control": item["control"],
                "survivors": surviving, "pins": forced, "e5_predictions": len(forecasts), "e5_errors": errors,
                "planted_action_pins": result["branches"][answer["chosen"]].get("forced_slots") if not item["control"] else None,
                "completions": sum(branch["completions"] for branch in result["branches"]),
            })

    primary = [row for row in rows if not row["control"] and row["rung"] == 274]
    qualifying = [row for row in primary if row["width"] == 1 and row["pins"] >= 42]
    medians = {width: median(row["pins"] for row in primary if row["width"] == width) for width in (1, 2)}
    lead = len(qualifying) >= 3 and medians[2] < medians[1] and all(row["e5_predictions"] >= 20 for row in qualifying)
    write(OUT / "summary.json", {
        "utc": utc(), "seal": pin(OUT / "seal.json"), "rows": rows, "replay": dict(counts),
        "source_offsets": {panel_id: answer["offset"] for panel_id, answer in truth.items()},
        "hidden_letters": {panel["id"]: ALPHABET[panel["hidden"]] for panel in packet},
        "planted_choices_zero_based": {panel_id: answer["chosen"] for panel_id, answer in truth.items()},
        "medians_274": medians, "lead": lead, "verdict": "SIGNAL" if lead else "NOTHING",
        "solve_seconds": predicted["solve_seconds"], "evaluation_seconds": perf_counter() - started,
    })


if __name__ == "__main__":
    stages = {"freeze": freeze, "controls": controls, "generate": generate, "seal": seal, "evaluate": evaluate}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    stages[parser.parse_args().stage]()
