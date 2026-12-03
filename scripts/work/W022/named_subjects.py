"""Check the three W022 name pairs at fixed body offsets 0 and 15."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
from unicodedata import normalize

from scripts.corpus import load as load_derived_json
from scripts.tier1_numeric_isomorphs import pattern_and_order
from scripts.work.W003.frame_screen import MESSAGES, load_bodies


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W022/named_subjects.json"
INITIAL, TRANSFER = MESSAGES[:3], MESSAGES[4:]
PANELS = INITIAL + TRANSFER
OFFSETS = (0, 15)
BRANCH_WIDTH = 25
MIN_PREDICTED_GLYPHS = 4
SEED = 20261203022
DRAWS = 999
NAMES = ("Kolmisilmä", "Sampo", "Paha Silmä")
KOLMI, SAMPO, PAHA = (normalize("NFC", name.upper()).replace(" ", "") for name in NAMES)
PAIRS = ((KOLMI, SAMPO), (KOLMI, PAHA), (PAHA, KOLMI))


def pattern(sequence):
    return pattern_and_order(sequence)[0]


def fields(body, pair):
    return tuple(tuple(body[start : start + len(word)]) for start, word in zip(OFFSETS, pair))


def scan_pair(bodies, pair):
    text = "".join(pair)
    branches = {name: tuple(body[:BRANCH_WIDTH]) for name, body in bodies.items()}
    rows = {}
    glyphs = {}
    for name, body in bodies.items():
        subject, confirmer = fields(body, pair)
        glyphs[name] = subject + confirmer
        rows[name] = {
            "subject": pattern(pair[0]) == pattern(subject),
            "confirmer": pattern(pair[1]) == pattern(confirmer),
            "joint": pattern(text) == pattern(glyphs[name]),
        }

    links = []
    for anchor, target in product(INITIAL, TRANSFER):
        if not (rows[anchor]["joint"] and rows[target]["joint"]):
            continue
        relation = dict(zip(text, glyphs[anchor]))
        predicted = tuple(relation[letter] for letter in text)
        if (branches[anchor] != branches[target] and predicted == glyphs[target]
                and len(set(predicted)) >= MIN_PREDICTED_GLYPHS):
            links.append({"initial": anchor, "transfer": target,
                          "predicted_glyphs": len(set(predicted)), "predicted_positions": len(predicted)})

    linked_branches = {branches[link[end]] for link in links for end in ("initial", "transfer")}
    return {"panels": rows, "qualifying_links": links, "linked_branches": len(linked_branches)}


def mismatches(letters, glyphs, offsets):
    """Independent, direct test of every equality and inequality."""
    return [
        {"offsets": [offsets[a], offsets[b]], "letters": letters[a] + letters[b],
         "glyphs": [glyphs[a], glyphs[b]]}
        for a, b in combinations(range(len(letters)), 2)
        if (letters[a] == letters[b]) != (glyphs[a] == glyphs[b])
    ]


def audit(bodies, pair, scan):
    text = "".join(pair)
    offsets = tuple(pos for start, word in zip(OFFSETS, pair) for pos in range(start, start + len(word)))
    split = len(pair[0])
    observed = {}
    evidence = {}
    for name, body in bodies.items():
        seen = tuple(body[pos] for pos in offsets)
        observed[name] = seen
        conflicts = {
            "subject": mismatches(pair[0], seen[:split], offsets[:split]),
            "confirmer": mismatches(pair[1], seen[split:], offsets[split:]),
            "joint": mismatches(text, seen, offsets),
        }
        assert scan["panels"][name] == {key: not failures for key, failures in conflicts.items()}
        evidence[name] = {key: {"count": len(items), "first": next(iter(items), None)}
                          for key, items in conflicts.items()}

    links = []
    for anchor, target in product(INITIAL, TRANSFER):
        combined = observed[anchor] + observed[target]
        conflicts = mismatches(text * 2, combined, offsets * 2)
        if (not conflicts and bodies[anchor][:BRANCH_WIDTH] != bodies[target][:BRANCH_WIDTH]
                and len(set(observed[target])) >= MIN_PREDICTED_GLYPHS):
            links.append({"initial": anchor, "transfer": target,
                          "predicted_glyphs": len(set(observed[target])), "predicted_positions": len(text)})
    assert scan["qualifying_links"] == links
    return evidence


def controls():
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    encode = {letter: (11 + 7 * rank) % 83 for rank, letter in enumerate(alphabet)}
    decode = {glyph: letter for letter, glyph in encode.items()}
    assert len(encode) == len(decode) == len(alphabet)
    records = []
    for pair in PAIRS:
        bodies = {}
        for name in PANELS:
            plain = list("QW" * 15)
            plain[10] = "Q" if name in INITIAL else "X"
            for start, word in zip(OFFSETS, pair):
                plain[start : start + len(word)] = word
            bodies[name] = tuple(encode[letter] for letter in plain)

        clean = scan_pair(bodies, pair)
        audit(bodies, pair, clean)
        assert clean["linked_branches"] == 2
        assert len(clean["qualifying_links"]) == len(INITIAL) * len(TRANSFER)
        assert all(first_difference(bodies[a], bodies[b]) == 10 for a, b in product(INITIAL, TRANSFER))
        for body in bodies.values():
            for word, span in zip(pair, fields(body, pair)):
                assert "".join(decode[glyph] for glyph in span) == word
                assert tuple(encode[letter] for letter in word) == span

        shared = min(set(pair[0]) & set(pair[1]))
        broken_word = pair[1].replace(shared, "Z")
        cross = dict(bodies)
        for name in TRANSFER:
            changed = list(bodies[name])
            changed[15 : 15 + len(broken_word)] = [encode[letter] for letter in broken_word]
            cross[name] = tuple(changed)
        cross_result = scan_pair(cross, pair)
        audit(cross, pair, cross_result)
        assert not cross_result["qualifying_links"]
        assert all(cross_result["panels"][name] == {"subject": True, "confirmer": True, "joint": False}
                   for name in TRANSFER)

        renamed = dict(bodies)
        for name in TRANSFER:
            renamed[name] = tuple((glyph + 1) % 83 for glyph in bodies[name])
        renamed_result = scan_pair(renamed, pair)
        audit(renamed, pair, renamed_result)
        assert all(row["joint"] for row in renamed_result["panels"].values())
        assert not renamed_result["qualifying_links"]
        records.append({"pair": pair, "planted_links": len(clean["qualifying_links"]),
                        "planted_spans_roundtripped": len(PANELS) * len(pair),
                        "cross_field_faults_detected": len(TRANSFER), "renamed_map_links": 0})
    return records


def shuffled_partner(word, rng):
    groups = defaultdict(list)
    for letter, multiplicity in sorted(Counter(word).items()):
        groups[multiplicity].append(letter)
    relabel = {}
    for _, letters in sorted(groups.items()):
        permuted = letters.copy()
        rng.shuffle(permuted)
        relabel.update(zip(letters, permuted))
    candidate = "".join(relabel[letter] for letter in word)
    assert Counter(candidate) == Counter(word) and pattern(candidate) == pattern(word)
    return candidate


def null_menus(bodies, observed):
    rng = random.Random(SEED)
    maximums, local_hits = Counter(), Counter()
    partner_counts = [Counter() for _ in PAIRS]
    for _ in range(DRAWS):
        scores, counts = [], []
        for (subject, word), variants in zip(PAIRS, partner_counts):
            shuffled = shuffled_partner(word, rng)
            variants[shuffled] += 1
            scan = scan_pair(bodies, (subject, shuffled))
            scores.append(scan["linked_branches"])
            counts.append(sum(row["joint"] for row in scan["panels"].values()))
        maximums[max(scores)] += 1
        local_hits[sum(counts)] += 1
    hits = sum(count for score, count in maximums.items() if score >= observed)
    return {"replicates": DRAWS, "seed": SEED, "max_branch_score_histogram": maximums,
            "menu_local_hits_histogram": local_hits, "upper_tail_count": hits,
            "menu_upper_tail": (1 + hits) / (DRAWS + 1),
            "distinct_partners": [len(variants) for variants in partner_counts],
            "identity_draws": [variants[word] for (_, word), variants in zip(PAIRS, partner_counts)]}


def first_difference(left, right):
    return next((pos for pos, (a, b) in enumerate(zip(left, right)) if a != b), None)


def main():
    start = perf_counter()
    plants = controls()
    all_bodies = load_bodies()
    source = load_derived_json()
    all_independent = {name: source[name]["values"][1:] for name in MESSAGES}
    assert all_independent == all_bodies
    bodies = {name: all_bodies[name] for name in PANELS}
    independent = {name: all_independent[name] for name in PANELS}
    cross_forks = Counter(first_difference(bodies[a], bodies[b]) for a, b in product(INITIAL, TRANSFER))
    assert cross_forks == {2: len(INITIAL) * len(TRANSFER)}

    results = []
    for pair in PAIRS:
        scan = scan_pair(bodies, pair)
        conflicts = audit(independent, pair, scan)
        forced = set(pair[0]) & set(pair[1])
        unforced = set(pair[1]) - set(pair[0])
        scan["pair"] = pair
        scan["confirmer_if_subject_matches"] = {
            "forced_positions": sum(letter in forced for letter in pair[1]),
            "forced_letters": sorted(forced),
            "unforced_positions": sum(letter in unforced for letter in pair[1]),
            "unforced_letters": sorted(unforced),
        }
        scan["conflicts"] = conflicts
        results.append(scan)

    score = max(row["linked_branches"] for row in results)
    null = null_menus(bodies, score)
    local_hits = sum(row["joint"] for scan in results for row in scan["panels"].values())
    verdict = "NOTHING"
    if local_hits:
        verdict = "SIGNAL" if score >= 2 and null["menu_upper_tail"] <= 0.05 else "UNCLEAR"
    receipt = {"verdict": verdict, "offsets": OFFSETS, "branch_prefix_length": BRANCH_WIDTH,
               "minimum_predicted_glyphs": MIN_PREDICTED_GLYPHS, "initial": INITIAL, "transfer": TRANSFER,
               "body_lengths": {name: len(body) for name, body in bodies.items()},
               "initial_to_transfer_first_differences": cross_forks, "controls": plants,
               "local_checks": len(PAIRS) * len(PANELS),
               "possible_transfer_links": len(PAIRS) * len(INITIAL) * len(TRANSFER),
               "local_joint_hits": local_hits, "max_branch_score": score, "eye_pairs": results, "null": null}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{verdict}: {local_hits}/{receipt['local_checks']} local pairs, branch score {score}, "
          f"menu p={null['menu_upper_tail']:.3f}, runtime {perf_counter() - start:.3f} s")


if __name__ == "__main__":
    main()
