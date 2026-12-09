"""Frozen W447 plants, finite candidate screen and compact receipts."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random
from statistics import median
from time import perf_counter

from model import (ROOT, emit_physical, emit_trace, inverse, pair_depths,
                   prefixes_from_edges, probe, utc, verify)

RESULTS = ROOT / "results/work/W447"
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
REGISTRATION = ROOT / "results/work/W424/registration.json"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
SIZE = 83
PANELS = (4, 6)
FIRST_WIDTH = 9
PACKETS = 24
FALSE_DRAWS = 999
ARMS = ("raw_true", "raw_wrong", "headless_true", "headless_wrong", "deleted_true", "deleted_wrong")
COUNTS = ("first", "second", "joint", "bank", "first_and_bank", "joint_and_bank")


@dataclass
class Plant:
    base: tuple
    reset: tuple
    bank: tuple
    arms: dict
    source: dict
    full_emissions: int
    raw_true: list


def dump(name, data):
    (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_inputs():
    registration = json.loads(REGISTRATION.read_text(encoding="utf-8"))
    lengths = registration["body_lengths"]
    aligned = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    trie = prefixes_from_edges(aligned, lengths)
    depths = pair_depths(trie, len(lengths))
    assert len(aligned) == 109 and len(depths) == 36
    assert depths == {(a, b): d for a, b, d in registration["pair_depths"]}
    assert next(pair for pair, d in depths.items() if d == FIRST_WIDTH) == PANELS
    runes = book_runes("XXIV")
    assert len(runes) == PACKETS and runes[0][0] == "I" and runes[-1][0] == "XXIV"
    return lengths, trie, depths, runes


def book_runes(last_rune):
    chapters = re.split(r"(?m)^RUNE ([IVXLCDM]+)\.[ \t]*$", BOOK.read_text(encoding="utf-8-sig"))
    runes = []
    for label, content in zip(chapters[1::2], chapters[2::2]):
        heading, prose = content.strip().split("\n", 1)
        assert heading.isupper()
        prose = re.sub(r"(?m)^BOOK II[ \t]*$", "", prose)
        letters = re.sub(r"[^A-Z]+", " ", prose.upper().replace("’", "").replace("'", "")).strip()
        runes.append((label, letters))
        if label == last_rune:
            return runes
    raise ValueError(f"missing rune {last_rune}")


def seed(packet_index, role):
    return 447000 + 10 * packet_index + role


def natural_pairs(text, left_length, right_length):
    prefix_starts = defaultdict(list)
    for a in range(len(text) - left_length + 1):
        prefix_starts[text[a:a + FIRST_WIDTH]].append(a)
    pairs = []
    for b in range(len(text) - right_length + 1):
        for a in prefix_starts[text[b:b + FIRST_WIDTH]]:
            if b - a < 118:
                break
            x, y = a + FIRST_WIDTH, b + FIRST_WIDTH
            if text[x] != text[y] and " " not in (text[x], text[y]):
                if text[x + 1:x + 9] != text[y + 1:y + 9]:
                    pairs.append((a, b))
    return pairs


def common_prefix(left, right):
    return next((t for t, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))


def enforce_trie(background, fixed, trie, depths, preferences):
    words = [list(word) for word in background]
    for panel, word in fixed.items():
        words[panel] = list(word)
    for t in range(max(depths.values()) + 1):
        families = defaultdict(set)
        for panel, node in trie[t].items():
            parent = trie[t - 1][panel] if t else None
            families[parent].add(node)
        prescribed = {}
        for panel, word in fixed.items():
            node = trie[t][panel]
            assert prescribed.setdefault(node, word[t]) == word[t]
        chosen = prescribed.copy()
        for siblings in families.values():
            used = {prescribed[node] for node in siblings if node in prescribed}
            assert len(used) == len(siblings & prescribed.keys())
            for node in sorted(siblings - prescribed.keys()):
                letter = background[node][t]
                if letter in used:
                    letter = next(c for c in preferences[t, node] if c not in used)
                used.add(letter)
                chosen[node] = letter
        for panel, node in trie[t].items():
            words[panel][t] = chosen[node]
    words = ["".join(word) for word in words]
    assert all(words[panel] == word for panel, word in fixed.items())
    assert all(common_prefix(words[a], words[b]) == depth for (a, b), depth in depths.items())
    return words


def legal_base(rng, bank):
    while True:
        base = tuple(rng.sample(range(SIZE), SIZE))
        if base.index(0) not in bank:
            return base


def key_for(packet_index):
    key_rng = Random(seed(packet_index, 1))
    heads = Random(seed(packet_index, 2)).sample(range(SIZE), 9)
    bank = tuple(sorted(key_rng.sample(range(1, SIZE), len(LETTERS))))
    base = legal_base(key_rng, bank)
    head_readers = key_rng.sample(bank, len(heads))
    named_sites = {base[reader]: glyph for reader, glyph in zip(head_readers, heads)}
    spare_names = iter(key_rng.sample(sorted(set(range(SIZE)) - set(heads)), SIZE - len(heads)))
    reset = tuple(named_sites[site] if site in named_sites else next(spare_names) for site in range(SIZE))
    return base, reset, bank, heads, head_readers


def encrypt(base, reset, words, bank, heads, head_readers):
    letter_site = dict(zip(LETTERS, bank))
    raw, headless = [], []
    for word, head_glyph, head_reader in zip(words, heads, head_readers):
        readers = [letter_site[letter] for letter in word]
        raw.append(emit_physical(base, reset, [head_reader] + readers))
        headless.append(emit_physical(base, reset, readers))
        assert raw[-1][0] == head_glyph
        assert raw[-1] == emit_trace(base, reset, [head_reader] + readers)
        assert headless[-1] == emit_trace(base, reset, readers)
        assert all(a != b for wire in (raw[-1], headless[-1]) for a, b in zip(wire, wire[1:]))
    return raw, headless


def make_plant(packet_index, lengths, trie, depths, rune, text, width_index=None):
    source_rng = Random(seed(packet_index, 0))
    a, b = PANELS
    pairs = natural_pairs(text, lengths[a], lengths[b])
    start_a, start_b = source_rng.choice(pairs)
    left = text[start_a:start_a + lengths[a]]
    right = text[start_b:start_b + lengths[b]]
    start = FIRST_WIDTH + 1
    width = 8 + (packet_index if width_index is None else width_index) % 9
    end = start + width
    right_positive = right[:start] + left[start:end] + right[end:]
    backgrounds = []
    for panel, length in enumerate(lengths):
        if panel in PANELS:
            backgrounds.append(left if panel == a else right)
        else:
            offset = source_rng.randrange(len(text) - length + 1)
            backgrounds.append(text[offset:offset + length])
    preferences = {(t, panel): source_rng.sample(LETTERS, len(LETTERS))
                   for t in range(max(depths.values()) + 1) for panel in trie[t]}
    true = enforce_trie(backgrounds, {a: left, b: right_positive}, trie, depths, preferences)
    wrong = enforce_trie(backgrounds, {a: left, b: right}, trie, depths, preferences)
    assert true[a] == wrong[a] and true[b][:start] == wrong[b][:start]
    assert true[a][start:end] == true[b][start:end] != wrong[b][start:end]
    base, reset, bank, heads, head_readers = key_for(packet_index)
    raw_true, headless_true = encrypt(base, reset, true, bank, heads, head_readers)
    raw_wrong, headless_wrong = encrypt(base, reset, wrong, bank, heads, head_readers)
    arms = {
        "raw_true": (raw_true[a][:end + 1], raw_true[b][:end + 1]),
        "raw_wrong": (raw_wrong[a][:end + 1], raw_wrong[b][:end + 1]),
        "headless_true": (headless_true[a][:end], headless_true[b][:end]),
        "headless_wrong": (headless_wrong[a][:end], headless_wrong[b][:end]),
        "deleted_true": (raw_true[a][1:end + 1], raw_true[b][1:end + 1]),
        "deleted_wrong": (raw_wrong[a][1:end + 1], raw_wrong[b][1:end + 1]),
    }
    receipt = {"packet": packet_index + 1, "rune": rune, "source_offsets": [start_a, start_b],
               "eligible_offset_pairs": len(pairs), "first_width": FIRST_WIDTH, "second_width": width,
               "heads": heads, "common_crib_1": left[:FIRST_WIDTH],
               "branch_letters": [left[FIRST_WIDTH], right[FIRST_WIDTH]],
               "common_crib_2": left[start:end], "wrong_crib_2": right[start:end],
               "wrong_crib_differences": sum(x != y for x, y in zip(left[start:end], right[start:end]))}
    return Plant(base, reset, bank, arms, receipt, 4 * sum(lengths) + 2 * len(lengths), raw_true)


def candidates(plant, packet_index):
    rng = Random(seed(packet_index, 3))
    yield plant.base
    count = 0
    while count < FALSE_DRAWS:
        base = legal_base(rng, plant.bank)
        if base != plant.base:
            yield base
            count += 1


def evidence(base, plant, arm, left, right, scored, candidate):
    left_reads, right_reads, guards, second_names, misses, score = scored
    return {"packet": plant.source["packet"], "arm": arm, "candidate": candidate,
            "base": base, "reset": plant.reset, "bank": plant.bank, "glyph_pairs": list(zip(left, right)),
            "reader_pairs": list(zip(left_reads, right_reads)), "left_guards": guards,
            "right_glyphs_in_left_naming": second_names, "unequal_reader_clocks": misses,
            "first_second_joint": score}


def summarize(rows):
    summary = {}
    for arm in ARMS:
        records = [row["arms"][arm] for row in rows]
        summary[arm] = {
            "true_bases": {key: sum(record["generator"][key] for record in records) for key in COUNTS},
            "false_totals": {key: sum(record["false"][key] for record in records) for key in COUNTS},
            "false_medians": {key: median(record["false"][key] for record in records) for key in COUNTS},
            "zero_false_joint_packets": sum(record["false"]["joint"] == 0 for record in records),
            "true_bases_no_adjacent_repeats": all(record["wire_no_adjacent_repeats"] for record in records),
        }
        med = summary[arm]["false_medians"]
        summary[arm]["twofold"] = med["first"] > 0 and med["first"] >= 2 * med["joint"]
        summary[arm]["ratio"] = med["first"] / med["joint"] if med["joint"] else None
    return summary


def run():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, runes = load_inputs()
    rows = []
    witnesses = {}
    audit = Counter()
    for i, (rune, text) in enumerate(runes):
        plant = make_plant(i, lengths, trie, depths, rune, text)
        audit["full_packet_emissions"] += plant.full_emissions
        back_reset = inverse(plant.reset)
        records = {arm: {"false": dict.fromkeys(COUNTS, 0), "wire_no_adjacent_repeats": True}
                   for arm in ARMS}
        for j, candidate in enumerate(candidates(plant, i)):
            back_base = inverse(candidate)
            for arm, (left, right) in plant.arms.items():
                head_count = int(arm.startswith("raw"))
                scored = probe(candidate, plant.reset, left, right, head_count, FIRST_WIDTH)
                verify(candidate, back_base, plant.reset, back_reset, left, right, head_count, FIRST_WIDTH, scored)
                audit["pair_traces"] += 1
                audit["candidate_cells_reencoded"] += len(left) + len(right)
                first, second, joint = scored[5]
                audit["joint_failures_replayed"] += not joint
                bank_ok = all(r in plant.bank for r in scored[0] + scored[1])
                flags = dict(zip(COUNTS, (first, second, joint, bank_ok, first and bank_ok, joint and bank_ok)))
                if j == 0:
                    records[arm]["generator"] = flags
                    assert all(x != y for word in (left, right) for x, y in zip(word, word[1:]))
                else:
                    for key, passed in flags.items():
                        records[arm]["false"][key] += passed
                witness = None
                if arm == "raw_true" and j == 0:
                    branch = FIRST_WIDTH + 1
                    head_support = {scored[2][0], left[0], scored[3][0]}
                    branch_support = {scored[2][branch], left[branch], scored[3][branch]}
                    overlap = len(head_support & branch_support)
                    audit[f"generating_fork_support_overlap_{overlap}"] += 1
                    if overlap:
                        witness = "intersecting_generating_forks"
                if arm == "raw_true" and j > 0 and first and not joint:
                    witness = "raw_first_only_false_base"
                if arm == "headless_true" and j > 0 and first and not joint:
                    witness = "headless_first_only_false_base"
                if arm == "raw_wrong" and j == 0:
                    witness = "wrong_crib_rejected_at_truth"
                if arm == "raw_wrong" and j > 0 and joint:
                    witness = "wrong_crib_false_base_escape"
                if witness and witness not in witnesses:
                    witnesses[witness] = evidence(candidate, plant, arm, left, right, scored, j)
        rows.append({**plant.source, "arms": records})
        print(f"Packet {i + 1:02d}/{PACKETS} · raw false {records['raw_true']['false']['first']} → "
              f"{records['raw_true']['false']['joint']} · headless "
              f"{records['headless_true']['false']['first']} → {records['headless_true']['false']['joint']}", flush=True)
    summary = summarize(rows)
    qualification = (summary["raw_true"]["true_bases"]["joint"] == PACKETS
                     and summary["raw_true"]["twofold"] and not summary["headless_true"]["twofold"]
                     and all(summary[arm]["true_bases"]["first"] == PACKETS
                             and summary[arm]["true_bases"]["joint"] == 0
                             for arm in ("raw_wrong", "headless_wrong")))
    dump("main.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                       "book_sha256": hashlib.sha256(BOOK.read_bytes()).hexdigest(),
                       "registration_sha256": hashlib.sha256(REGISTRATION.read_bytes()).hexdigest(),
                       "panel_indices": PANELS, "candidate_bases_per_packet": FALSE_DRAWS + 1,
                       "audit": audit, "qualification": qualification, "summary": summary, "rows": rows})
    dump("witnesses.json", witnesses)
    print(json.dumps({"qualification": qualification, "audit": audit, "summary": summary}, indent=2))


if __name__ == "__main__":
    run()
