"""Fresh legal pairs for first-disagreement prediction in two disjoint rune blocks."""

import argparse
from collections import Counter
from functools import lru_cache
import itertools
import json
import math
from pathlib import Path
import random
import subprocess
import time

from verify import LiteralModel, decode_physical, localized, replay_source
from experiment import (
    ALPHABETS, BULK, EPSILON, Model, PairPopulation, RESULTS, WindowDraws, apply_key, bodies, dump,
    encode_source, first_difference, historical, load, native, native_packet, pin, plaintext,
    proposal_domains, read_runes, reorder_menu, sample_packet, seed, stamp,
)
from models import record_scores
from profiles import DRAWS, groups, permutations
from verify_main import parse

FRESH = BULK / "fresh"
PER_BLOCK = 48
MODE_NAMES = ("whole", "sharp")
FAMILY_NAMES = ("visible_visible", "visible_silent", "silent_silent")
RULE = (48, 48, 32)
STARTS = (25, 37)


def pin_fresh():
    note = BULK.parent.parent / "notes/work/WORK_W188.md"
    with (FRESH / "protocol.md").open("xb") as handle:
        handle.write(note.read_bytes())
    paths = [FRESH / "protocol.md", *[Path(__file__).with_name(name) for name in (
        "fresh.py", "profiles.py", "experiment.py", "models.py", "verify.py", "native_tail.cpp")],
        BULK / "ring", BULK / "seal.json", RESULTS / "primary.json"]
    dump(FRESH / "freeze.json", dict(utc=stamp(), inputs=[pin(path) for path in paths]))


def prefer(labels):
    if len(labels) != 2 or abs(labels[0] - labels[1]) <= EPSILON:
        return None
    return int(labels[1] > labels[0])


def proposals(domains, rng):
    silent, visible = domains

    def cross(a, b, same):
        bounds = [range(i + 1, 83) if same else [j for j in range(83) if j != i] for i in range(83)]
        return PairPopulation((a[i], b[j]) for i in range(83) for j in bounds[i])

    catalogs = [cross(visible, visible, True), cross(visible, silent, False), cross(silent, silent, True)]
    lengths = [min(n, catalog.size) for n, catalog in zip(RULE, catalogs)]
    for i, catalog in enumerate(catalogs):
        lengths[i] += min(catalog.size - lengths[i], sum(RULE) - sum(lengths))
    sampled = [(i, bank.at(index)) for i, bank in enumerate(catalogs)
               for index in rng.sample(range(bank.size), lengths[i])]
    return sampled, [catalog.size for catalog in catalogs]


def read_jsonl(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def write_row(handle, row):
    handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")


def lookup(outcomes, original, original_hex, ring, alpha, log_short, short_score):
    samples = {}
    sites = {site: alpha[i] for site, i in enumerate(ring["lambda_"]) if i >= 0}
    origin = bytes.fromhex(original_hex)
    original_score = short_score(original)
    for i, (_, _, outcome) in enumerate(outcomes):
        if outcome == "-" or outcome == original_hex or outcome in samples:
            continue
        candidate = bytes.fromhex(outcome)
        named = plaintext(candidate, sites)
        b, start, end = first_difference(original, named)
        values = [log_short(c[b][start - 2:start], c[b][start]) for c in (original, named)] if start >= 2 else [0.0, 0.0]
        short_first = values[0] - values[1]
        short_global = short_score(named) - original_score
        distance = sum(u != v for u, v in zip(origin, candidate))
        samples[outcome] = (i, named, short_global, short_first, distance, b, start, end)
    whole = [row for row in samples.values() if abs(row[2]) <= 2.0 + EPSILON]
    sharp = [row for row in whole if abs(row[3]) <= 0.5 + EPSILON and row[6] >= 5]
    chosen = {
        "whole": min(whole, key=lambda x: (abs(x[2]), x[4], x[0]), default=None),
        "sharp": min(sharp, key=lambda x: (abs(x[3]), abs(x[2]), x[0]), default=None),
    }
    return chosen, [len(samples), len(whole), len(sharp)]


def generate(binary, ring, ciphertext, rng):
    wire = native_packet(ring, ciphertext)
    rows, tested, cpu_a = native(binary, "domains", wire)
    domains = proposal_domains(rows)
    moves, counts = proposals(domains, rng)
    request = "\n".join(" ".join(map(str, itertools.chain.from_iterable(pair))) for _, pair in moves)
    decoded, attempted, cpu_b = native(binary, "pairs", wire + f"{len(moves)}\n" + request + "\n")
    assert len(decoded) == attempted == len(moves)
    return [[kind, pair, output] for (kind, pair), output in zip(moves, decoded)], tested, cpu_a + cpu_b, counts


def prepare():
    started = time.monotonic()
    plan = load(RESULTS / "primary.json")["rows"]
    helpers = historical()
    total = 0
    capped = False
    with (FRESH / "packets.jsonl").open("x", encoding="utf-8") as scenes, \
         (FRESH / "labels.jsonl").open("x", encoding="utf-8") as answers:
        for language, alpha in ALPHABETS.items():
            runes, _ = read_runes(language)
            model = Model(runes[:20], alpha)
            for block, first in enumerate(STARTS):
                source_rng, key_rng, proposal_rng, order_rng = [random.Random(seed(language, 100 + 5 * block + j)) for j in range(4)]
                reserved = [(rune - first - 1, start, width) for row in plan[language]
                            for rune, start, width in row["offsets"] if first + 1 <= rune <= first + 12]
                draws = WindowDraws(runes[first:first + 12], reserved)
                for i in range(PER_BLOCK):
                    if time.monotonic() - started >= 900:
                        capped = True
                        break
                    case = f"{language}.{block + 1}.{i + 1:02}"
                    original, offsets = sample_packet(draws, source_rng, first + 1)
                    physical = helpers["single83"](key_rng, len(alpha))
                    ring = helpers["ring_key"](physical)
                    inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
                    vector = encode_source(original, alpha, inverse).hex()
                    ciphertext = helpers["physical"](physical, [[alpha.index(c) for c in body] for body in original])
                    error = None
                    try:
                        outcomes, tested, cpu, populations = generate(BULK / "ring", ring, ciphertext, proposal_rng)
                    except (TimeoutError, subprocess.TimeoutExpired) as exc:
                        outcomes, tested, cpu, populations, error = [], 0, 0, [0, 0, 0], type(exc).__name__
                    choice, sizes = lookup(outcomes, original, vector, ring, alpha,
                                           lambda pre, sym: model.logits(pre, sym)[0], model.short_score)
                    menus, orders = {}, {}
                    for mode in MODE_NAMES:
                        candidates = [original, choice[mode][1]] if choice[mode] else []
                        menus[mode], orders[mode] = reorder_menu(candidates, order_rng)
                    write_row(scenes, dict(case=case, language=language, block=block, menus=menus))
                    write_row(answers, dict(case=case, language=language, block=block, offsets=offsets, original=original,
                                           vector=vector, ring=ring, ciphertext=ciphertext, outcomes=outcomes, sizes=sizes,
                                           orders=orders, error=error, evaluated=tested, cpu=cpu, populations=populations,
                                           choice={mode: row[0] if row else None for mode, row in choice.items()}))
                    total += 1
                print(language, "block", block + 1, "through packet", total, "after", round(time.monotonic() - started), "s", flush=True)
                if capped:
                    break
            if capped:
                break
    dump(FRESH / "preparation.json", dict(utc=stamp(), seconds=time.monotonic() - started, prepared=total, capped=capped,
         files=[pin(FRESH / name) for name in ("packets.jsonl", "labels.jsonl")]))


class LongModel:
    def __init__(self, blocks, alphabet, independent=False):
        self.size = len(alphabet)
        self.joint = Counter()
        for block in blocks:
            self.joint.update(block[i:i + 9] for i in range(len(block) - 8))
        self.prefix = Counter()
        if independent:
            for block in blocks:
                self.prefix.update(block[t - 8:t] for t in range(8, len(block)))
        else:
            for gram, multiplicity in self.joint.items():
                self.prefix[gram[:8]] += multiplicity

    @lru_cache(maxsize=16384)
    def probability(self, prefix, symbol, p3):
        if len(prefix) < 8:
            return p3
        context = prefix[-8:]
        return (self.joint[context + symbol] + 1) / (self.prefix[context] + self.size)


def predictions(model, long_model, packet):
    a, start, end = first_difference(*packet)
    first_logits = [model.logits(text[a][max(0, start - 5):start], text[a][start]) if start >= 2 else (0, 0) for text in packet]
    first_probabilities = [math.exp(row[0]) for row in first_logits]
    long = [long_model.probability(text[a][:start], text[a][start], p3) for text, p3 in zip(packet, first_probabilities)]
    choices = [prefer(col) for col in zip(*first_logits)]
    choices.append(prefer([math.log((a + b) / 2) for a, b in zip(first_probabilities, long)]))
    positions = [record_scores(model, text) for text in packet]
    total = [prefer(column) for column in zip(*(row["scores"] for row in positions))]
    run = []
    for text in packet:
        vals = model.positions(text[a])[max(0, start - 2):max(0, end - 2)]
        run.append([math.fsum(pos[i] for pos in vals) for i in range(2)])
    return dict(coords=[a, start, end], first=choices, whole=total, run=run, positions=positions)


def first_shuffles(model, language, cases):
    observed = {}
    for case, menu in cases.items():
        b, start, _ = first_difference(*menu)
        assert start >= 5
        context = menu[0][b][start - 5:start]
        letters = [text[b][start] for text in menu]
        short = [model.probability(context[-2:] + letter) for letter in letters]
        observed[case] = (context, letters, short)
    output = []
    for index, mapping in permutations(groups(model.prefix[6]), random.Random(seed(language, 110))):
        if index < 0:
            continue
        choices = {}
        for case, (context, letters, short) in observed.items():
            renamed = mapping.get(context)
            lng = [model.probability(renamed + c) if renamed is not None else 1 / model.size for c in letters]
            choices[case] = prefer([math.log((p + q) / 2) for p, q in zip(short, lng)])
        output.append(choices)
    return output


def score_stage():
    start = time.monotonic()
    cfg = load(FRESH / "preparation.json")
    assert cfg["files"][0] == pin(FRESH / "packets.jsonl")
    cohorts = {l: [] for l in ALPHABETS}
    for row in read_jsonl(FRESH / "packets.jsonl"):
        cohorts[row["language"]].append(row)
    frames, shuffles = [], {}
    for language, alpha in ALPHABETS.items():
        runes, _ = read_runes(language)
        model = Model(runes[:20], alpha)
        longer = LongModel(runes[:20], alpha)
        for row in cohorts[language]:
            scores = {mode: predictions(model, longer, menu) if menu else None
                      for mode, menu in row["menus"].items()}
            frames.append(dict(case=row["case"], scores=scores))
        shuffles[language] = first_shuffles(model, language, {row["case"]: row["menus"]["sharp"]
                                                              for row in cohorts[language] if row["menus"]["sharp"]})
    output = FRESH / "seal.json"
    dump(output, dict(utc=stamp(), seconds=time.monotonic() - start, frames=frames, shuffles=shuffles))
    print(pin(output)["sha256"])


def verify_packet(row, helpers):
    ring = row["ring"]
    ciphertext = row["ciphertext"]
    original = row["vector"]
    assert helpers["ring_legal"](ring)
    assert helpers["encrypt_ring"](ring, list(bodies(bytes.fromhex(original)))) == ciphertext
    assert decode_physical(ring, ciphertext) == original
    assert all(a != b for body in ciphertext for a, b in zip(body, body[1:]))
    stats = {family: Counter() for family in FAMILY_NAMES}
    alone_replays = {}
    for kind, moves, result in row["outcomes"]:
        assert moves[0][0] != moves[1][0]
        for i, move in enumerate(moves):
            site, x, y = move
            assert ring["bank"][site] and (x, y) != (ring["x"][site], ring["y"][site])
            frozen = tuple(move)
            if frozen not in alone_replays:
                modified = apply_key(ring, [move])
                assert helpers["ring_legal"](modified)
                alone_replays[frozen] = decode_physical(modified, ciphertext)
            output = alone_replays[frozen]
            assert output is not None
            assert (output != original) == (kind == 0 or kind == 1 and i == 0)
        candidate = apply_key(ring, moves)
        assert helpers["ring_legal"](candidate)
        decoded = decode_physical(candidate, ciphertext)
        assert (decoded or "-") == result
        stats[FAMILY_NAMES[kind]]["proposals"] += 1
        if decoded is not None:
            assert helpers["encrypt_ring"](candidate, list(bodies(bytes.fromhex(decoded)))) == ciphertext
            stats[FAMILY_NAMES[kind]]["complete"] += 1
            stats[FAMILY_NAMES[kind]]["changes"] += decoded != original
    return stats


def audit_score(model, ninth, candidates, rec):
    for pair, reference in zip(candidates, rec["positions"]):
        assert model.record(pair) == reference
    paired = localized(model, candidates)
    body, pos, end = rec["coords"]
    assert [paired[k] for k in ("body", "first", "end")] == rec["coords"]
    observed = [a - b for a, b in zip(*rec["run"])]
    assert all(abs(a - b) <= EPSILON for a, b in zip(observed, paired["first_margins"]))
    assert rec["whole"] == [prefer([d, 0]) for d in paired["total"]]
    if pos < 2:
        expected = [None, None, None]
    else:
        prefixes = [text[body][:pos] for text in candidates]
        chars = [text[body][pos] for text in candidates]
        values = [model.logits(before, c) for before, c in zip(prefixes, chars)]
        p3 = [math.exp(x[0]) for x in values]
        p9 = [ninth.probability(before, c, base) for before, c, base in zip(prefixes, chars, p3)]
        expected = [prefer(list(column)) for column in zip(*values)]
        expected += [prefer([math.log((a + b) / 2) for a, b in zip(p3, p9)])]
    assert rec["first"] == expected


def audit_shuffles(language, literal, menus, shuffled):
    generator = permutations(groups(literal.counts[5]), random.Random(seed(language, 110)))
    for i, mapping in generator:
        if i not in (0, DRAWS - 1):
            continue
        for case, menu in menus.items():
            b, t, _ = first_difference(*menu)
            preceding = menu[0][b][t - 5:t]
            long_prefix = mapping.get(preceding, "")
            probabilities = []
            for packet in menu:
                c = packet[b][t]
                short = (1 + literal.counts[3][preceding[-2:] + c]) / (len(literal.alphabet) + literal.counts[2][preceding[-2:]])
                long = (1 + literal.counts[6][long_prefix + c]) / (len(literal.alphabet) + literal.counts[5][long_prefix])
                probabilities.append(math.log(short * 0.5 + long * 0.5))
            assert shuffled[i][case] == prefer(probabilities)


def reveal(expected):
    begin = time.monotonic()
    seal = FRESH / "seal.json"
    assert pin(seal)["sha256"] == expected
    receipt = load(seal)
    frames = {row["case"]: row["scores"] for row in receipt["frames"]}
    plan = load(RESULTS / "primary.json")["rows"]
    helpers = historical()
    results = {}
    for language, alpha in ALPHABETS.items():
        runes, digest = parse(language)
        runes = [" ".join("".join(c if c in alpha else " " for c in rune).split()) for rune in runes]
        literal = LiteralModel(runes[:20], alpha)
        ninth = LongModel(runes[:20], alpha, independent=True)
        blocks = []
        for block, first in enumerate(STARTS):
            source_rng, key_rng, _, order_rng = [random.Random(seed(language, 100 + 5 * block + j)) for j in range(4)]
            occupied = [set() for _ in range(12)]
            for old in plan[language]:
                for rune, offset, width in old["offsets"]:
                    if first + 1 <= rune <= first + 12:
                        occupied[rune - first - 1].update(range(offset, offset + width))
            blocks.append(dict(source=source_rng, key=key_rng, order=order_rng, occupied=occupied,
                               counts=Counter(), families={family: Counter() for family in FAMILY_NAMES}, rows=[]))
        matched_answers, matched_menus = {}, {}
        for row, anonymous in zip(read_jsonl(FRESH / "labels.jsonl"), read_jsonl(FRESH / "packets.jsonl")):
            if row["language"] != language:
                continue
            assert row["case"] == anonymous["case"]
            block = row["block"]
            state = blocks[block]
            source = replay_source(runes[STARTS[block]:STARTS[block] + 12], state["occupied"], row["offsets"],
                                   state["source"], STARTS[block] + 1)
            assert source == row["original"]
            ordinary = helpers["single83"](state["key"], len(alpha))
            assert helpers["ring_key"](ordinary) == row["ring"]
            assert helpers["physical"](ordinary, [[alpha.index(c) for c in body] for body in source]) == row["ciphertext"]
            for family, stats in verify_packet(row, helpers).items():
                state["families"][family].update(stats)
            choice, sizes = lookup(row["outcomes"], source, row["vector"], row["ring"], alpha,
                                   lambda pre, sym: literal.logits(pre, sym)[0], lambda text: literal.record(text)["scores"][0])
            assert sizes == row["sizes"]
            assert len(row["outcomes"]) <= 128
            state["counts"].update(cases=1, key_evaluations=row["evaluated"], cpu_seconds=row["cpu"], caps=bool(row["error"]),
                                    distinct=sizes[0], whole_eligible=sizes[1], sharp_eligible=sizes[2],
                                    no_distinct=sizes[0] == 0)
            result = dict(case=row["case"], sizes=sizes, chosen={})
            for mode in MODE_NAMES:
                selected = choice[mode]
                order = row["orders"][mode]
                menu = anonymous["menus"][mode]
                rec = frames[row["case"]][mode]
                independent_order = list(range(len(order)))
                state["order"].shuffle(independent_order)
                assert independent_order == order
                if selected is None:
                    assert not menu and rec is None and row["choice"][mode] is None
                    continue
                assert row["choice"][mode] == selected[0]
                origin = order.index(0)
                assert menu[origin] == source and menu[1 - origin] == selected[1]
                audit_score(literal, ninth, menu, rec)
                chosen_family = FAMILY_NAMES[row["outcomes"][selected[0]][0]]
                state["families"][chosen_family][f"chosen_{mode}"] += 1
                if mode == "sharp":
                    matched_answers[row["case"]] = origin
                    matched_menus[row["case"]] = menu
                state["counts"][f"{mode}_available"] += 1
                result["chosen"][mode] = dict(origin=origin, family=chosen_family, distance=selected[4], first=rec["first"],
                                              whole=rec["whole"], short_gaps=[selected[2], selected[3]], coords=rec["coords"])
                for name in ("first", "whole"):
                    for i, choice_arm in enumerate(rec[name]):
                        state["counts"][f"{mode}_{name}_{i}"] += choice_arm == origin
                        state["counts"][f"{mode}_{name}_{i}_ties"] += choice_arm is None
            state["rows"].append(result)
            if len(state["rows"]) % 24 == 0:
                print(language, "block", block + 1, "replayed", len(state["rows"]), "packets", flush=True)
        audit_shuffles(language, literal, matched_menus, receipt["shuffles"][language])
        shuffled = [sum(winner == matched_answers[case] for case, winner in draw.items())
                    for draw in receipt["shuffles"][language]]
        assert len(shuffled) == DRAWS
        local_total = sum(state["counts"]["sharp_first_1"] for state in blocks)
        gains = [state["counts"]["sharp_first_1"] - state["counts"]["sharp_first_0"] for state in blocks]
        rank = sum(local_total > n for n in shuffled)
        eligible = all(state["counts"]["sharp_available"] >= 10 and state["counts"]["cases"] == PER_BLOCK and
                       state["counts"]["caps"] == 0 for state in blocks)
        passed = eligible and min(gains) > 0 and sum(gains) >= 4 and rank >= 190
        results[language] = dict(blocks=[{key: state[key] for key in ("counts", "families", "rows")} for state in blocks],
                                 gains=gains, beats=rank, shuffled=sorted(Counter(shuffled).items()), eligible=eligible,
                                 passes=passed, book_hash=digest)
    dump(RESULTS / "fresh.json", dict(utc=stamp(), seconds=time.monotonic() - begin, seal=pin(seal),
         phases=dict(preparation=load(FRESH / "preparation.json")["seconds"], score=receipt["seconds"]), editions=results))
    for language, result in results.items():
        print(language, [{"counts": block["counts"], "families": block["families"]} for block in result["blocks"]],
              "gains", result["gains"], "beats", result["beats"], "passes", result["passes"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("pin_fresh", "prepare", "score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "reveal":
        reveal(args.digest)
    else:
        globals()[args.stage]()
