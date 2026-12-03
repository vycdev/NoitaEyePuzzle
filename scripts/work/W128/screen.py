"""W128's fixed corpus census and two-family chart experiment."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import subprocess
import time
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
BULK = ROOT / "generated/work_W128"
RESULTS = ROOT / "results/work/W128"
BOOK_SHA = "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
VOWELS = "AEIOUYÄÖ"
ENDINGS = {"back": ("N", "A", "SSA", "STA"), "front": ("N", "Ä", "SSÄ", "STÄ")}
SUFFIXES = tuple(sorted(set(sum(ENDINGS.values(), ())), key=lambda item: (-len(item), item)))
GRADES = (("KK", "K"), ("PP", "P"), ("TT", "T"), ("NT", "NN"),
          ("MP", "MM"), ("LT", "LL"), ("RT", "RR"))
PAIRS = tuple(combinations(range(4), 2))
VOICE_MARK = 82
ARMS = ("two-role", "unsplit", "suffix-shuffled", "earlier-split")


@dataclass(frozen=True)
class Token:
    rune: int
    line: int
    start: int
    stop: int
    word: str

    @property
    def half(self):
        return (self.rune - 1) // 25


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def source():
    if digest(BOOK) != BOOK_SHA:
        raise ValueError("unexpected PG7000 bytes")
    lines = unicodedata.normalize("NFC", BOOK.read_text(encoding="utf-8-sig")).splitlines()
    heading = re.compile(rf" {{2,4}}[{LETTERS}]+ RUNO")
    word = re.compile(r"[^\W\d_]+(?:[-'’‐‑][^\W\d_]+)*")
    rune = 0
    tokens = []
    verse = {}
    for number, line in enumerate(lines, 1):
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA"):
            break
        upper = line.upper()
        if heading.fullmatch(upper):
            rune += 1
            continue
        if not rune or not line.strip():
            continue
        verse[number] = upper
        tokens.extend(Token(rune, number, item.start(), item.end(), item.group())
                      for item in word.finditer(upper)
                      if all(letter in LETTERS for letter in item.group()))
    if rune != 50:
        raise ValueError(f"expected 50 rune headings, found {rune}")
    return verse, tokens


def harmony(stem):
    letters = set(stem)
    if letters.intersection("AOU"):
        return None if letters.intersection("ÄÖY") else "back"
    return "front"


def parse_word(word):
    ending = next((suffix for suffix in SUFFIXES if word.endswith(suffix)), "")
    if not ending or len(word) <= len(ending):
        return None
    stem = word[:-len(ending)]
    side = harmony(stem)
    if stem[-1] in VOWELS and side and ending in ENDINGS[side]:
        return stem, side, ENDINGS[side].index(ending)
    return None


def grade_changes(strong):
    for heavy, light in GRADES:
        for offset in range(1, len(strong) - len(heavy)):
            end = offset + len(heavy)
            if strong[offset:end] == heavy and strong[offset - 1] in VOWELS and strong[end] in VOWELS:
                yield strong[:offset], heavy, light, strong[end:]


def corpus_slots(tokens):
    slots = []
    for token in tokens:
        parsed = parse_word(token.word)
        if parsed:
            stem, side, role = parsed
            slots.append((token, stem, side, role))
    return slots


def mask_table(slots, roles=None):
    masks = defaultdict(int)
    for index, (_, stem, _, role) in enumerate(slots):
        masks[stem] |= 1 << (role if roles is None else roles[index])
    return masks


def possible_rows(stems):
    rows = []
    for strong in sorted(stems):
        for left, heavy, light, right in grade_changes(strong):
            weak = left + light + right
            if weak in stems:
                rows.append((strong, weak, harmony(strong), left, heavy, light, right))
    return rows


def occupied_rows(masks, rows):
    for row in rows:
        strong, weak = row[:2]
        if masks.get(strong, 0) & 2:
            occupied = 2 | (masks.get(weak, 0) & 13)
            if occupied != 2:
                yield row, occupied


def count_grids(masks, rows):
    counts = Counter()
    for row, occupied in occupied_rows(masks, rows):
        for first, second in PAIRS:
            required = (1 << first) | (1 << second)
            if occupied & required == required:
                counts[row[2], first, second] += 1
    return sum(count * (count - 1) // 2 for count in counts.values()), counts


def form(row, role):
    return (row[0] if role == 1 else row[1]) + ENDINGS[row[2]][role]


def witness(token, verse):
    return {
        "rune": token.rune, "line": token.line, "start": token.start, "stop": token.stop,
        "word": token.word, "verse": verse[token.line],
    }


def census_graph(slots, rows, verse):
    masks = mask_table(slots)
    row_witnesses = {}
    for token, stem, _, role in slots:
        row_witnesses.setdefault((stem, role), token)
    grouped = defaultdict(list)
    proposed = {}
    for row, occupied in occupied_rows(masks, rows):
        for first, second in PAIRS:
            required = (1 << first) | (1 << second)
            if occupied & required == required:
                grouped[row[2], first, second].append(row)
    grids = []
    for (_, first, second), members in grouped.items():
        if len(members) < 2:
            continue
        for one, two in combinations(members, 2):
            grids.append((one, two, first, second))
        for row in members:
            occupied = 2 | (masks[row[1]] & 13)
            proposed[row] = {
                str(role): witness(row_witnesses[row[0] if role == 1 else row[1], role], verse)
                for role in range(4) if occupied & (1 << role)
            }
    disjoint = []
    used_stems = set()
    used_words = set()
    for first_row, second_row, first, second in sorted(grids):
        stems = set(first_row[:2] + second_row[:2])
        words = {form(row, role) for row in (first_row, second_row) for role in (first, second)}
        if len(stems) == len(words) == 4 and stems.isdisjoint(used_stems) and words.isdisjoint(used_words):
            disjoint.append([list(first_row), list(second_row), first, second])
            used_stems.update(stems)
            used_words.update(words)
    return len(grids), disjoint, [{"row": row, "witnesses": forms}
                                   for row, forms in sorted(proposed.items())]


def shuffle_groups(slots):
    groups = defaultdict(list)
    for index, (token, _, side, role) in enumerate(slots):
        groups[token.half, len(token.word), len(ENDINGS[side][role]), side].append(index)
    return list(groups.values())


def run_corpus():
    start = time.monotonic()
    started = utc()
    verse, tokens = source()
    slots = corpus_slots(tokens)
    rows = possible_rows({stem for _, stem, _, _ in slots})
    scopes = [("pooled", slots)] + [(f"half{half + 1}", [slot for slot in slots if slot[0].half == half])
                                    for half in range(2)]
    observed = {}
    for name, scope in scopes:
        count, strata = count_grids(mask_table(scope), rows)
        enumerated, disjoint, witnesses = census_graph(scope, rows, verse)
        if count != enumerated:
            raise RuntimeError("grid enumerations disagree")
        observed[name] = {
            "slots": len(scope), "grids": count,
            "row_counts": {f"{side}:{a},{b}": n for (side, a, b), n in sorted(strata.items())},
            "disjoint_grids": disjoint, "rows": witnesses,
        }

    groups = shuffle_groups(slots)
    original = [slot[3] for slot in slots]
    null = []
    rng = random.Random(1280101)
    for _ in range(399):
        roles = original.copy()
        for group in groups:
            shuffled = [original[index] for index in group]
            rng.shuffle(shuffled)
            for index, role in zip(group, shuffled):
                roles[index] = role
        null.append(count_grids(mask_table(slots, roles), rows)[0])
    count = observed["pooled"]["grids"]
    tails = sum(score >= count for score in null)
    result = {
        "started_utc": started, "finished_utc": utc(), "seconds": time.monotonic() - start,
        "book_sha256": BOOK_SHA, "verse_lines": len(verse), "tokens": len(tokens),
        "possible_rows": len(rows), "observed": observed,
        "null_strata": len(groups), "null_counts": null, "null_at_least_observed": tails,
        "inclusive_p": (1 + tails) / (len(null) + 1),
    }
    write(RESULTS / "corpus.json", result)
    print({name: (value["grids"], len(value["disjoint_grids"])) for name, value in observed.items()},
          "null", min(null), max(null), "tail", tails, "seconds", round(result["seconds"], 3))


def anchor_pools(slots):
    pools = defaultdict(dict)
    for token, strong, side, role in slots:
        if role != 1:
            continue
        for left, heavy, light, right in grade_changes(strong):
            row = (strong, left + light + right, side, left, heavy, light, right)
            pools[token.half, side].setdefault(row, token)
    return {key: sorted(items.items()) for key, items in pools.items()}


def draw_recipes(tokens, slots, rng):
    pools = anchor_pools(slots)
    chosen = [[], []]
    reserved_surfaces = set()
    reserved_forms = set()
    for grid in range(16):
        side = "front" if grid % 4 == 3 else "back"
        for half in range(2):
            pair = []
            for _ in range(2):
                available = [(row, token) for row, token in pools[half, side]
                             if reserved_surfaces.isdisjoint(row[:2])
                             and reserved_forms.isdisjoint(form(row, role) for role in range(4))]
                if not available:
                    raise ValueError(f"no unused anchor for grid {grid}, half {half}, {side}")
                row, token = rng.choice(available)
                pair.append((row, token))
                reserved_surfaces.update(row[:2])
                reserved_forms.update(form(row, role) for role in range(4))
            chosen[half].append(pair)

    anchored_lines = {token.line for family in chosen for pair in family for _, token in pair}
    by_line = defaultdict(list)
    for token in tokens:
        if token.line not in anchored_lines:
            by_line[token.line].append(token)
    recipes = []
    for half, family in enumerate(chosen):
        eligible = [line for _, line in sorted(by_line.items())
                    if len(line) >= 3 and line[0].half == half]
        carriers = rng.sample(eligible, 64)
        for grid, pair in enumerate(family):
            roles = PAIRS[grid % len(PAIRS)]
            for row_slot, (row, anchor) in enumerate(pair):
                for col_slot, role in enumerate(roles):
                    options = carriers[4 * grid + 2 * row_slot + col_slot]
                    carrier = options[len(options) // 2]
                    recipes.append((half, grid, row_slot, col_slot, role, row, anchor, carrier))
    return recipes


def glyphs(text, chart):
    return [chart[letter] for letter in text]


def only_letters(line):
    return "".join(character for character in line if character in LETTERS)


def generate():
    verse, tokens = source()
    rng = random.Random(1280201)
    recipes = draw_recipes(tokens, corpus_slots(tokens), rng)
    ordinary, suffix = (dict(zip(LETTERS, rng.sample(range(82), len(LETTERS)))) for _ in range(2))
    inputs = []
    answers = []
    for half, grid, row_slot, col_slot, role, row, anchor, carrier in recipes:
        label = f"{half + 1}:{grid + 1:02d}:{row_slot}{col_slot}"
        stem = row[0] if role == 1 else row[1]
        ending = ENDINGS[row[2]][role]
        encoded = glyphs(stem, ordinary) + glyphs(ending, suffix)
        raw_line = verse[carrier.line]
        prefix = only_letters(raw_line[:carrier.start])
        postfix = only_letters(raw_line[carrier.stop:])
        printed = glyphs(prefix, ordinary) + [VOICE_MARK] + encoded + [VOICE_MARK] + glyphs(postfix, ordinary)
        request = {"id": label, "recipe": row[3:], "side": row[2], "ending_role": role}
        if half == 0 and (row_slot, col_slot) != (1, 1):
            request["shown"] = {"stem": stem, "ending": ending, "glyphs": encoded}
        inputs.append(request)
        answers.append({
            "id": label, "row": row, "role": role, "anchor": witness(anchor, verse),
            "carrier": witness(carrier, verse), "printed": printed, "glyphs": encoded,
            "spelling": stem + ending,
        })
    write(BULK / "inputs.json", inputs)
    write(BULK / "answers.json", {"charts": [ordinary, suffix], "cells": answers})


def split_text(stem, ending, arm):
    return (stem[:-1], stem[-1] + ending) if arm == "earlier-split" else (stem, ending)


def partial_maps(inputs, arm):
    forward = [{}, {}]
    inverse = [{}, {}]
    conflicts = 0
    for item in inputs:
        if "shown" not in item:
            continue
        record = item["shown"]
        stem, ending = split_text(record["stem"], record["ending"], arm)
        if arm == "unsplit":
            mappings = [[(stem + ending, tuple(record["glyphs"]))], []]
        else:
            enc = record["glyphs"]
            mappings = [zip(stem, enc[:len(stem)]), zip(ending, enc[len(stem):])]
        for side, pairs in enumerate(mappings):
            for letter, glyph in pairs:
                if forward[side].get(letter, glyph) != glyph or inverse[side].get(glyph, letter) != letter:
                    conflicts += 1
                forward[side][letter] = glyph
                inverse[side][glyph] = letter
    return forward, conflicts


def predict():
    inputs = read(BULK / "inputs.json")
    rng = random.Random(1280202)
    result = {}
    for arm in ARMS:
        charts, conflicts = partial_maps(inputs, arm)
        records = {}
        for item in inputs:
            if "shown" in item:
                continue
            left, heavy, light, right = item["recipe"]
            role = item["ending_role"]
            stem = left + (heavy if role == 1 else light) + right
            ending = ENDINGS[item["side"]][role]
            text = stem + ending
            stem, ending = split_text(stem, ending, arm)
            if conflicts:
                proposal = None
            elif arm == "unsplit":
                proposal = charts[0].get(text)
            else:
                stem_part, ending_part = ([chart.get(char) for char in part]
                                          for part, chart in zip((stem, ending), charts))
                if arm == "suffix-shuffled":
                    names = rng.sample(range(82), 82)
                    ending_part = [None if name is None else names[name] for name in ending_part]
                proposal = stem_part + ending_part
            records[item["id"]] = {"spelling": text, "glyphs": proposal}
        result[arm] = {"coverage": list(map(len, charts)), "conflicts": conflicts, "predictions": records}
    path = BULK / "predictions.json"
    write(path, result)
    seal = {"utc": utc(), "predictions_sha256": digest(path), "inputs_sha256": digest(BULK / "inputs.json")}
    write(BULK / "seal.json", seal)
    print(seal, flush=True)


def grade():
    seal = read(BULK / "seal.json")
    if seal["predictions_sha256"] != digest(BULK / "predictions.json"):
        raise RuntimeError("prediction seal changed")
    prediction = read(BULK / "predictions.json")
    answer = read(BULK / "answers.json")
    by_id = {cell["id"]: cell for cell in answer["cells"]}
    results = {}
    for arm, outputs in prediction.items():
        scopes = defaultdict(Counter)
        cells = {}
        for label, proposed in outputs["predictions"].items():
            actual = by_id[label]
            glyphs_out = proposed["glyphs"]
            if glyphs_out is None:
                status = "conflict" if outputs["conflicts"] else "unseen-token"
            elif None in glyphs_out:
                status = "uncovered"
            elif glyphs_out == actual["glyphs"] and proposed["spelling"] == actual["spelling"]:
                status = "exact"
            else:
                status = "wrong"
            cells[label] = status
            half, _, coords = label.split(":")
            scopes[f"half{half}-all-withheld"][status] += 1
            if coords == "11":
                scopes[f"half{half}-fourth"][status] += 1
        results[arm] = {"counts": scopes, "cells": cells, "conflicts": outputs["conflicts"],
                        "chart_coverage": outputs["coverage"]}
    passed = all(
        results["two-role"]["counts"][f"half{half}-fourth"]["exact"] >= 12
        and all(results[arm]["counts"][f"half{half}-fourth"]["exact"] <= 2 for arm in ARMS[1:])
        for half in (1, 2)
    )
    report = {
        "seal": seal, "graded_utc": utc(), "synthetic_threshold_passed": passed,
        "results": results, "answers_sha256": digest(BULK / "answers.json"),
        "book_sha256": BOOK_SHA,
    }
    write(RESULTS / "synthetic.json", report)
    for arm, result in results.items():
        print(arm, dict(result["counts"]), "conflicts", result["conflicts"], "coverage", result["chart_coverage"])
    print("synthetic screen passed:", passed)


if __name__ == "__main__":
    operations = {"corpus": run_corpus, "generate": generate, "predict": predict, "grade": grade}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=operations)
    operations[parser.parse_args().operation]()
