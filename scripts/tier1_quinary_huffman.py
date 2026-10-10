"""A31 Tier1: fixed source-frequency quinary Huffman character trees.

No Eye-fitted weights/tree/letter keys. Padding and incomplete tails retained.
Python stdlib only; reads the seven exact inputs named in INPUTS.json.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import heapq
import itertools
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6"
N_REAL = len(ALPHABET)
PAD_TOKEN = N_REAL
UNKNOWN_TOKEN = N_REAL + 1
N_TOKENS = N_REAL + 2
HEADER = 16
TRIALS = 199
SEED = 202610100031
SOURCE = {
    "title": "Lecture8: Source Coding Theorem, Huffman coding",
    "lecturer": "Aarti Singh", "scribe": "Dena Asta", "date": "Spring2012",
    "url": "https://www.cs.cmu.edu/~aarti/Class/10704/lec8-srccodingHuffman.pdf",
    "definition_location": "Remark3, page5",
    "definition": "Merge the five least-weight nodes repeatedly. Add the minimum zero-weight dummy leaves required for total leaf count1 modulo4.",
    "accessed": "2026-10-10", "scope": "Mathematical construction only; no external source code or media execution/download.",
}


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def model(path: Path) -> dict:
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).upper()
    text = "".join(c if c in ALPHABET else " " for c in text)
    text = " ".join(text.split())
    unigrams, bigrams = Counter(text), Counter(zip(text, text[1:]))
    total = sum(bigrams.values()) + N_REAL ** 2
    floor = math.log(1 / total)
    matrix = [[math.log((bigrams[a, b] + 1) / total) for b in ALPHABET] + [floor, floor]
              for a in ALPHABET] + [[floor] * N_TOKENS for _ in range(2)]
    return {"normalized": text, "unigrams": unigrams, "bigrams": bigrams,
            "floor": floor, "matrix": matrix}


def huffman_tree(weights: list[int]) -> dict:
    assert len(weights) == N_REAL == 30 and all(w >= 0 for w in weights)
    padding = (1 - len(weights)) % 4
    assert padding == 3
    heap = []
    for serial, weight in enumerate(weights + [0] * padding):
        heapq.heappush(heap, (weight, serial, {"symbol": serial, "weight": weight}))
    serial, merges = len(heap), []
    while len(heap) > 1:
        assert len(heap) >= 5 and (len(heap) - 1) % 4 == 0
        popped = [heapq.heappop(heap) for _ in range(5)]
        weight = sum(item[0] for item in popped)
        node = {"children": [item[2] for item in popped], "weight": weight}
        merges.append({"serial": serial, "weight": weight,
                       "children_weight_serial": [[item[0], item[1]] for item in popped]})
        heapq.heappush(heap, (weight, serial, node))
        serial += 1
    root = heap[0][2]
    transitions, codes = [], {}
    def walk(node, prefix):
        if "symbol" in node:
            codes[node["symbol"]] = tuple(prefix)
            return -node["symbol"] - 1
        state = len(transitions)
        transitions.append(None)
        transitions[state] = [walk(child, prefix + [digit]) for digit, child in enumerate(node["children"])]
        return state
    assert walk(root, []) == 0
    assert len(codes) == 33 and len(transitions) == 8
    assert all(len(row) == 5 for row in transitions)
    assert sum(Fraction(1, 5 ** len(code)) for code in codes.values()) == 1
    assert all(not (len(a) <= len(b) and b[:len(a)] == a)
               for i, a in codes.items() for j, b in codes.items() if i != j)
    return {"transitions": transitions, "codes": codes, "weights": weights, "padding": padding,
            "merges": merges, "max_code_length": max(map(len, codes.values()))}


def branch_transitions(tree: dict, permutation: tuple[int, ...]) -> list:
    assert sorted(permutation) == list(range(5))
    return [[row[permutation[d]] for d in range(5)] for row in tree["transitions"]]


def decode_frame(sequence: list[int], transitions: list) -> tuple[list[int], int]:
    state, tokens = 0, []
    for digit in sequence:
        target = transitions[state][digit]
        if target < 0:
            symbol = -target - 1
            tokens.append(symbol if symbol < N_REAL else PAD_TOKEN)
            state = 0
        else:
            state = target
    if state:
        tokens.append(UNKNOWN_TOKEN)
    return tokens, state


def encode(text: str, codes: dict, permutation=tuple(range(5))) -> list[int]:
    inverse = [0] * 5
    for digit, branch in enumerate(permutation):
        inverse[branch] = digit
    index = {c: i for i, c in enumerate(ALPHABET)}
    return [inverse[d] for c in text for d in codes[index[c]]]


def score_sequences(frames: list[dict], transitions: list, matrix: list) -> tuple[float, int]:
    # Virtual spaces at each declared frame boundary ensure that an invalid
    # singleton/unfinished frame cannot disappear from bigram denominators.
    total, pairs = 0.0, 0
    for frame in frames:
        previous, state = 0, 0
        for digit in frame["sequence"]:
            target = transitions[state][digit]
            if target < 0:
                symbol = -target - 1
                token = symbol if symbol < N_REAL else PAD_TOKEN
                total += matrix[previous][token]
                pairs += 1
                previous, state = token, 0
            else:
                state = target
        if state:
            total += matrix[previous][UNKNOWN_TOKEN]
            pairs += 1
            previous = UNKNOWN_TOKEN
        total += matrix[previous][0]
        pairs += 1
    assert pairs > 0
    return total / pairs, pairs


def local_checks(name: str, source_model: dict, tree: dict) -> dict:
    identity = tuple(range(5))
    transitions = branch_transitions(tree, identity)
    text = source_model["normalized"]
    source_encoded = encode(text, tree["codes"])
    tokens, state = decode_frame(source_encoded, transitions)
    assert state == 0 and "".join(ALPHABET[t] for t in tokens) == text
    sample = text[:512] + ALPHABET
    for permutation in itertools.permutations(range(5)):
        decoded, final = decode_frame(encode(sample, tree["codes"], permutation), branch_transitions(tree, permutation))
        assert final == 0 and "".join(ALPHABET[t] for t in decoded) == sample
    padding_tokens, padding_state = decode_frame(list(tree["codes"][N_REAL]), transitions)
    assert padding_tokens == [PAD_TOKEN] and padding_state == 0
    code = max(tree["codes"].values(), key=len)
    partial_tokens, partial_state = decode_frame(list(code[:-1]), transitions)
    assert partial_tokens == [UNKNOWN_TOKEN] and partial_state != 0
    assert abs(score_sequences([{"sequence": list(code[:-1])}], transitions, source_model["matrix"])[0] - source_model["floor"]) < 1e-12
    # Literal token bigrams and streaming scorer must agree on a bounded source roundtrip.
    sample_encoded = encode(sample, tree["codes"])
    emitted, _ = decode_frame(sample_encoded, transitions)
    bounded = [0] + emitted + [0]
    literal = math.fsum(source_model["matrix"][a][b] for a, b in zip(bounded, bounded[1:])) / (len(bounded) - 1)
    streamed, _ = score_sequences([{"sequence": sample_encoded}], transitions, source_model["matrix"])
    assert abs(literal - streamed) < 1e-10
    return {"corpus": name, "full_source_characters_roundtripped": len(text), "full_source_quinary_digits": len(source_encoded),
            "source_roundtrip": "exact", "common_branch_permutation_roundtrips": "120/120 on source prefix+all30 symbols",
            "prefix_and_Kraft": "33 distinct prefix-free leaves; exact quinary Kraft sum1;8 full5-child internal states",
            "padding_leaf": "retained invalid token", "incomplete_tail": "retained UNKNOWN; singleton score is corpus floor",
            "literal_vs_stream_score": "absolute difference<1e-10", "scope": "Implementation checks using known source text, not Eye recovery or held-out validation."}


def input_plans(data: dict) -> tuple[dict, dict]:
    assert data["orientation_labels"] == ["center", "up", "right", "down", "left"]
    plans, metadata = {}, {}
    for name, message in data["messages"].items():
        assert all(0 <= v < 83 for v in message["values"])
        rows = [[None] * len(row) for row in message["rows"]]
        canonical = []
        for j, tri in enumerate(message["trigrams"]):
            assert tri["digits"] == [tri["value"] // 25, tri["value"] // 5 % 5, tri["value"] % 5]
            if j >= HEADER:
                for pos, (r, c) in enumerate(tri["coordinates"]):
                    slot = (tri["value"], pos)
                    canonical.append(slot)
                    assert rows[r][c] is None
                    rows[r][c] = slot
        physical = []
        for r, row in enumerate(rows):
            current = []
            for slot in row + [None]:
                if slot is None:
                    if current:
                        physical.append({"row": r, "slots": current})
                        current = []
                else:
                    current.append(slot)
        assert sum(len(p["slots"]) for p in physical) == len(canonical)
        plans[name] = {"canonical": canonical, "physical_rows": physical}
        metadata[name] = {"labels_after_header16": len(message["values"]) - HEADER,
                          "glyph_digits": len(canonical), "physical_row_fragments": len(physical),
                          "physical_fragment_lengths": [len(p["slots"]) for p in physical]}
    assert len(plans) == 9
    return plans, metadata


def input_frames(plans: dict, permutation: list[int]) -> dict:
    mapped = [(v // 25, v // 5 % 5, v % 5) for v in permutation]
    groups = {"canonical_digits": [], "physical_rows": []}
    for name, plan in plans.items():
        groups["canonical_digits"].append({"message": name, "part": 0,
            "sequence": [mapped[v][pos] for v, pos in plan["canonical"]]})
        for part, fragment in enumerate(plan["physical_rows"]):
            groups["physical_rows"].append({"message": name, "part": part, "row": fragment["row"],
                "sequence": [mapped[v][pos] for v, pos in fragment["slots"]]})
    return {(framing, reverse): [{**frame, "sequence": frame["sequence"][::-1] if reverse else frame["sequence"]}
                                for frame in frames]
            for framing, frames in groups.items() for reverse in (False, True)}


def detail(frames: list[dict], prepared: dict) -> dict:
    by_message = {}
    for frame in frames:
        name = frame["message"]
        tokens, state = decode_frame(frame["sequence"], prepared["transitions"])
        body = by_message.setdefault(name, {"valid_letters_space": 0, "invalid_padding_tokens": 0,
            "UNKNOWN_tail_tokens": 0, "frames": [], "first120_tokens": []})
        valid, invalid, unknown = sum(t < N_REAL for t in tokens), tokens.count(PAD_TOKEN), tokens.count(UNKNOWN_TOKEN)
        body["valid_letters_space"] += valid
        body["invalid_padding_tokens"] += invalid
        body["UNKNOWN_tail_tokens"] += unknown
        body["frames"].append({"part": frame["part"], "row": frame.get("row"), "digits": len(frame["sequence"]),
            "valid_tokens": valid, "padding_invalid": invalid, "UNKNOWN_tail": unknown, "end_state": state})
        if len(body["first120_tokens"]) < 120:
            body["first120_tokens"].extend((ALPHABET[t] if t < N_REAL else "<INVALID_PADDING>" if t == PAD_TOKEN else "<UNKNOWN_TAIL>")
                                           for t in tokens[:120 - len(body["first120_tokens"])] )
    return {"corpus_tree_and_scorer": prepared["corpus"], "orientation0_1_2_3_4_to_branch": list(prepared["permutation"]),
            "per_message": by_message, "valid_letters_space": sum(d["valid_letters_space"] for d in by_message.values()),
            "invalid_padding_tokens": sum(d["invalid_padding_tokens"] for d in by_message.values()),
            "UNKNOWN_tail_tokens": sum(d["UNKNOWN_tail_tokens"] for d in by_message.values()),
            "complete_all_nine_literal_decode": all(d["invalid_padding_tokens"] == d["UNKNOWN_tail_tokens"] == 0 for d in by_message.values())}


def evaluate(groups: dict, prepared: list[dict], retain=False) -> dict:
    best = None
    for decoder in prepared:
        for (framing, reverse), frames in groups.items():
            score, pairs = score_sequences(frames, decoder["transitions"], decoder["matrix"])
            if best is None or score > best[0]:
                best = (score, pairs, decoder, framing, reverse, frames)
    answer = {"menu_max_language_score": best[0], "scored_bigram_pairs_with_boundaries": best[1],
              "corpus_tree_and_scorer": best[2]["corpus"], "framing": best[3], "reverse_each_frame": best[4],
              "orientation_to_branch": list(best[2]["permutation"]), "menu_cases": len(prepared) * len(groups)}
    if retain:
        answer["selected_decode"] = detail(best[5], best[2])
    return answer


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_quinary_huffman_20261010")
    args = parser.parse_args()
    out = args.output.resolve()
    assert out == (ROOT / "results/tier1_quinary_huffman_20261010").resolve()
    started = time.monotonic()
    paths = {"messages": ROOT / "data/derived/messages.json", "finnish": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
             "english": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md", "research_map": args.root_inputs / "data/research-map.json",
             "framing_definition_read_only": args.root_inputs / "scripts/tier1_music.py",
             "scorer_definition_read_only": args.root_inputs / "scripts/tier1_themes.py"}
    input_receipts = {n: receipt(p) for n, p in paths.items()}
    pattern = re.compile(r"A31|Huffman|prefix.code", re.I)
    duplicate_check = {n: [line.strip() for line in paths[n].read_text(encoding="utf-8").splitlines() if pattern.search(line)]
                       for n in ("idea_ledger", "research_map")}
    models = {n: model(paths[n]) for n in ("finnish", "english")}
    trees = {n: huffman_tree([m["unigrams"][c] for c in ALPHABET]) for n, m in models.items()}
    checks = {n: local_checks(n, models[n], tree) for n, tree in trees.items()}
    print("source roundtrips and padding/tail checks passed", flush=True)
    codebook = {n: {"alphabet": ALPHABET, "dummy_leaves": tree["padding"], "merges": tree["merges"],
                   "codewords": [{"symbol": ALPHABET[i] if i < N_REAL else "<PAD" + str(i - N_REAL) + ">",
                                  "weight": tree["weights"][i] if i < N_REAL else 0,
                                  "code": "".join(map(str, tree["codes"][i]))} for i in range(N_REAL + tree["padding"])],
                   "transitions": tree["transitions"]} for n, tree in trees.items()}
    prepared = [{"corpus": n, "permutation": p, "transitions": branch_transitions(tree, p), "matrix": models[n]["matrix"]}
                for n, tree in trees.items() for p in itertools.permutations(range(5))]
    assert len(prepared) == 240
    data = json.loads(paths["messages"].read_text(encoding="utf-8"))
    plans, metadata = input_plans(data)
    identity = list(range(83))
    observed = evaluate(input_frames(plans, identity), prepared, True)
    rng = random.Random(SEED)
    null = []
    for i in range(TRIALS):
        permutation = identity.copy()
        rng.shuffle(permutation)
        null.append(evaluate(input_frames(plans, permutation), prepared))
        if (i + 1) % 25 == 0:
            print(f"null {i+1}/{TRIALS}", flush=True)
    exceed = sum(r["menu_max_language_score"] >= observed["menu_max_language_score"] for r in null)
    p = (exceed + 1) / (TRIALS + 1)
    status = "SIGNAL" if p <= .01 else "NOTHING"
    selected = observed["selected_decode"]
    numerical_line = (f"A31 {status}:960 source-fixed cases, best{observed['menu_max_language_score']:.9f}; "
                      f"{exceed}/199 menu-max null exceedances,p={p:.3f}; "
                      f"selected valid={selected['valid_letters_space']},padding={selected['invalid_padding_tokens']},"
                      f"UNKNOWNtails={selected['UNKNOWN_tail_tokens']};header16.")
    generated = out / "generated"
    dump(generated / "NULL.json", {"seed": SEED, "trials": null})
    dump(generated / "CODEBOOKS.json", codebook)
    result = {"idea": "A31", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "The five glyph orientations form a quinary Huffman stream using fixed source-language unigram trees.",
        "duplicate_check": duplicate_check, "construction_source": SOURCE,
        "tree_definition": {"branching": 5, "alphabet": ALPHABET, "real_symbols": N_REAL,
            "frequencies": "Exact unigrams of each entire named corpus after NFC, uppercase, other characters->space and collapsed whitespace. Zero-count real letters retained with weight0; no Eye-derived weights/smoothing.",
            "padding": "Three weight0 invalid dummy leaves appended after the30 real letters;33≡1(mod4).",
            "deterministic_ties": "Priority(weight,creation_serial); real leaves use alphabet order0..29, pads30..32, then sequential internal-node creation. Each merge's five popped nodes get branches0..4 in popped order.",
            "common_branch_maps": "All120 permutations mapping orientation digit0..4 to branch0..4, shared at every tree node and across all nine messages.",
            "leaf_reset": "Reset to root only after a literal leaf. Dummy leaves emit INVALID_PADDING and reset; they are not omitted or reassigned to letters.",
            "tail": "A frame ending at any nonroot internal state emits UNKNOWN_TAIL; no padding guessed or truncated digits discarded."},
        "framing": {"header_labels_trimmed": HEADER, "input_metadata": metadata,
            "canonical_digits": "One frame per message from retained canonical trigram digits in listed order, including zeros.",
            "physical_rows": "Same root tier1_music.py row-fragment definition: suppress header glyphs, then split each row at suppressed cells. Reset decoder at each row/fragment; no across-gap adjacency.",
            "directions": "Forward versus reversed digits within each declared frame. No arbitrary phase, digit-position permutation, stream shift or resynchronization.",
            "case_count": 2 * 120 * 2 * 2},
        "score": {"definition": "Same source-matched root S07 add-one joint-bigram log probability, averaged over all emitted within-frame token pairs plus a virtual space at each frame start/end. Both padding and UNKNOWN have floor-valued rows/columns; even singleton invalid frames remain penalized.",
            "corpus_tree_matching": "Finnish tree scored by Finnish bigrams; English tree by English bigrams. Both choices inside the single whole-menu maximum.",
            "success_rule": "SIGNAL if single whole-menu add-one empirical upper tail<=.01 over199 common-label controls; no extra statistic or scorer tuning.",
            "inherent_validity": "Prefix-tree parseability/letter output by construction is not a SIGNAL; invalid counts are descriptive only."},
        "corpus_summaries": {n: {"characters": len(m["normalized"]), "bigram_count": sum(m["bigrams"].values()),
            "floor": m["floor"], "maximum_code_length": trees[n]["max_code_length"],
            "source_weighted_mean_code_length": sum(m["unigrams"][c] * len(trees[n]["codes"][i]) for i, c in enumerate(ALPHABET)) / len(m["normalized"])} for n, m in models.items()},
        "observed": observed, "null": {"type": "One common random83-label bijection per trial; apply it before canonical digit expansion and physical glyph reconstruction, using the identical960-case menu and fixed trees/scorers.",
            "preserves": "Equality patterns, adjacent inequality, symbol-frequency multiset, original0..82 support, header16 trimming and all physical row/header-gap geometry.",
            "seed": SEED, "trials": TRIALS, "exceedances": exceed, "add_one_menu_p": p,
            "range": [min(r["menu_max_language_score"] for r in null), max(r["menu_max_language_score"] for r in null)],
            "mean": math.fsum(r["menu_max_language_score"] for r in null) / TRIALS,
            "ties": "Ties count as exceedances; no independent-settings assumption."},
        "implementation_checks": checks, "numerical_line": numerical_line,
        "limitations": ["Tier1 finite-menu result, not a Huffman-family exclusion or all-nine plaintext recovery. All nine inputs and the corpora are reused, not held out.",
            "Two deterministic source-unigram trees only. Other alphabets, weights, tie rules, per-node branch keys, languages, adaptive/block Huffman or framing mechanisms remain untested.",
            "Incomplete tails and dummy leaves are retained and penalized. Any selected decode containing them is not a complete literal nine-message decoder.",
            "The same corpora train the trees and score language; source roundtrips check implementation, not generalization or independent recovery.",
            "One local menu-max score has empirical tail resolution1/200; no correction for the wider accumulated search program."],
        "elapsed_seconds": time.monotonic() - started}
    dump(out / "RESULT.json", result)
    dump(out / "INPUTS.json", {"idea": "A31", "inputs": input_receipts, "owned_paths": [str(Path(__file__).resolve()), str(out)],
        "script": receipt(Path(__file__).resolve()), "generated": {p.name: receipt(p) for p in (generated / "NULL.json", generated / "CODEBOOKS.json")},
        "dependencies": "Python3 standard library only; mathematical primary-source reference in RESULT.json, no external source execution/download",
        "seed": SEED, "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(numerical_line)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
