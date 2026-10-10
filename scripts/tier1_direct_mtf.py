#!/usr/bin/env python3
"""A75 Tier1: literal ASCII MTF ranks without a BWT stage; stdlib only.

Fixed 16 readings x two unchanged S07 language models, 199 common-label
controls. Named helper definitions are AST extracted; no helper main executes.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time
import unicodedata


ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT = Path(__file__).resolve().parents[1] / "results/tier1_direct_mtf_20261010"
SEED = 202610100075
TRIALS = 199
UNKNOWN = "?"
MTF_SHA = "70c43b38e0f90a12294f0ce856cfe5985340786a60d2bd3b0fc93bf2322a76e4"
INPUT_PATHS = (
    "notes/IDEAS.md", "data/research-map.json", "REPORT.md", "notes/SOURCES.md",
    "scripts/tier1_mtf_bwt.py", "scripts/tier1_themes.py",
    "data/derived/messages.json",
    "data/reference_texts/kalevala_english_pg5186.txt",
    "data/reference_texts/kalevala_finnish_pg7000.txt",
)


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def definitions(path, names, allowed_names, allowed_attrs, namespace):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in selected} == set(names)
    for node in selected:
        assert not node.decorator_list
        for part in ast.walk(node):
            assert not isinstance(part, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
            if isinstance(part, ast.Call) and isinstance(part.func, ast.Name):
                assert part.func.id in allowed_names, part.func.id
            if isinstance(part, ast.Attribute):
                assert part.attr in allowed_attrs, part.attr
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)
    return {name: namespace[name] for name in names}


def load_helpers(root):
    mtf_path = root / "scripts/tier1_mtf_bwt.py"
    assert receipt(mtf_path)["sha256"] == MTF_SHA, "Integrated A56 helper changed"
    mtf = definitions(mtf_path, ("mtf_encode", "mtf_decode"),
                      {"list", "len", "set", "isinstance", "int", "bytes", "tuple"},
                      {"pop", "insert", "append", "index"}, {})
    models = definitions(root / "scripts/tier1_themes.py", ("model",),
                         {"Counter", "sum", "len", "zip"},
                         {"normalize", "read_text", "upper", "join", "split", "values", "log"},
                         {"unicodedata": unicodedata, "Counter": Counter, "math": math})
    return mtf, models["model"]


def token(byte):
    if byte == 32:
        return " "
    if 65 <= byte <= 90:
        return chr(byte)
    if 97 <= byte <= 122:
        return chr(byte - 32)
    return UNKNOWN


def frame_summary(decoded, scores, floor):
    tokens = tuple(map(token, decoded)) or (UNKNOWN,)
    bounded = (" ",) + tokens + (" ",)
    values = [scores.get((a, b), floor) for a, b in zip(bounded, bounded[1:])]
    return {
        "pair_score_sum": sum(values), "pairs": len(values),
        "floor_pairs": sum(value == floor for value in values),
        "unknown_touch_pairs": sum(UNKNOWN in (a, b) for a, b in zip(bounded, bounded[1:])),
        "modeled_letters": sum("A" <= char <= "Z" for char in tokens),
        "literal_spaces": tokens.count(" "), "unknown_slots": tokens.count(UNKNOWN),
        "slots": len(tokens), "decoded_bytes": len(decoded),
        "empty_frame_placeholder": not decoded,
        "distinct_letters": sorted({char for char in tokens if "A" <= char <= "Z"}),
    }


def combine_frames(frames):
    totals = {key: sum(frame[key] for frame in frames) for key in (
        "pair_score_sum", "pairs", "floor_pairs", "unknown_touch_pairs", "modeled_letters",
        "literal_spaces", "unknown_slots", "slots", "decoded_bytes")}
    letters = sorted({letter for frame in frames for letter in frame["distinct_letters"]})
    eligible = all(frame["modeled_letters"] >= 2 for frame in frames) and len(letters) >= 2
    totals.update({"eligible": eligible, "distinct_letters": letters,
                   "raw_mean_pair_score": totals["pair_score_sum"] / totals["pairs"],
                   "score": totals["pair_score_sum"] / totals["pairs"] if eligible else None,
                   "floor_pair_fraction": totals["floor_pairs"] / totals["pairs"],
                   "unknown_touch_pair_fraction": totals["unknown_touch_pairs"] / totals["pairs"],
                   "frames": frames})
    return totals


def fixtures(mtf, models):
    encode, decode = mtf["mtf_encode"], mtf["mtf_decode"]
    initial = (0, 1, 2, 3)
    assert encode(bytes((2, 0, 3, 0, 0, 1)), initial) == (2, 1, 3, 1, 0, 3)
    assert decode((2, 1, 3, 1, 0, 3), initial) == bytes((2, 0, 3, 0, 0, 1))
    exhaustive = 0
    for order in ((0, 1, 2), (2, 1, 0)):
        for length in range(7):
            for symbols in itertools.product(range(3), repeat=length):
                raw = bytes(symbols)
                assert decode(encode(raw, order), order) == raw
                assert encode(decode(symbols, order), order) == symbols
                exhaustive += 1
    for origin, descending in itertools.product((0, 32), (False, True)):
        order = tuple(range(origin, origin + 83))[::(-1 if descending else 1)]
        # This tests all slots, bijection and both exact inventory orders.
        ranks = tuple(range(83)) + tuple(range(82, -1, -1))
        assert encode(decode(ranks, order), order) == ranks
        assert sorted(order) == list(range(origin, origin + 83))
    reset_ranks = (2, 1)
    fresh = decode(reset_ranks, initial) + decode(reset_ranks, initial)
    continued = decode(reset_ranks * 2, initial)
    assert fresh == bytes((2, 0, 2, 0)) and continued == bytes((2, 0, 1, 0))
    text = b"Ab cD!\x00"
    ascii_order = tuple(range(32, 115))
    assert decode(encode(text[:-1], ascii_order), ascii_order) == text[:-1]
    assert tuple(map(token, text)) == tuple("AB CD??")
    assert token(9) == token(10) == token(127) == UNKNOWN
    for scores, floor in models:
        summary = frame_summary(text, scores, floor)
        expected = tuple(" AB CD?? ")
        literal = [scores.get(pair, floor) for pair in zip(expected, expected[1:])]
        assert summary["pair_score_sum"] == sum(literal)
        assert summary["pairs"] == len(text) + 1
        assert summary["modeled_letters"] == 4 and summary["unknown_slots"] == 2
        assert summary["floor_pairs"] == sum(value == floor for value in literal)
        empty = frame_summary(b"", scores, floor)
        singleton = frame_summary(b"!", scores, floor)
        assert empty["pairs"] == singleton["pairs"] == 2
        assert empty["pair_score_sum"] == singleton["pair_score_sum"] == 2 * floor
        assert empty["unknown_slots"] == 1 and empty["empty_frame_placeholder"]
        assert not combine_frames([frame_summary(b"AAAA", scores, floor)] * 9)["eligible"]
        assert not combine_frames([frame_summary(b"AB", scores, floor)] * 8 + [frame_summary(b"A", scores, floor)])["eligible"]
        assert combine_frames([frame_summary(b"AB", scores, floor)] * 9)["eligible"]
        # Spaces are virtual only at frame boundaries: no cross-message bigram.
        two = combine_frames([frame_summary(b"AB", scores, floor), frame_summary(b"CD", scores, floor)])
        assert two["pairs"] == 6
        assert math.isclose(two["pair_score_sum"], sum(scores[pair] for pair in ((" ", "A"), ("A", "B"), ("B", " "), (" ", "C"), ("C", "D"), ("D", " "))), abs_tol=1e-12)
    return {"stage": "before reading Eye packet", "exhaustive_three_symbol_roundtrips": exhaustive,
            "maximum_fixture_length": 6, "initial_inventory_bijections": 4,
            "paper_AlgorithmM_example": "passed", "fresh_context_vs_continuation": "passed",
            "ASCII_casefold_literal_space_unknowns": "passed", "scorer_literal_oracle": "passed",
            "empty_singleton_boundary_floors": "passed", "letter_gate": "passed"}


def menu():
    return [{"case": i, "ascii_origin": origin, "initial_order": "descending" if descending else "ascending",
             "header_labels_trimmed": trim, "rank_direction": "reverse" if reverse else "forward"}
            for i, (origin, descending, trim, reverse) in enumerate(itertools.product((0, 32), (False, True), (0, 16), (False, True)))]


def evaluate(messages, permutation, choices, mtf, models, retain=False):
    all_cases = []
    winner = None
    winner_frames = None
    for choice in choices:
        origin = choice["ascii_origin"]
        order = tuple(range(origin, origin + 83))
        if choice["initial_order"] == "descending":
            order = order[::-1]
        decoded = []
        for values in messages:
            ranks = [permutation[value] for value in values[choice["header_labels_trimmed"]:]]
            if choice["rank_direction"] == "reverse":
                ranks.reverse()
            decoded.append(mtf["mtf_decode"](ranks, order))
            if retain:
                assert mtf["mtf_encode"](decoded[-1], order) == tuple(ranks)
        for language, (scores, floor) in enumerate(models):
            frames = [frame_summary(frame, scores, floor) for frame in decoded]
            summary = combine_frames(frames)
            case = {**choice, "language": ("English", "Finnish")[language], **summary}
            if retain:
                all_cases.append(case)
            if case["eligible"] and (winner is None or case["score"] > winner["score"]):
                winner = case
                winner_frames = decoded
    return winner, all_cases, winner_frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT_DEFAULT)
    parser.add_argument("--nulls", type=int, default=TRIALS)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    assert args.nulls == TRIALS and args.seed == SEED, "This receipt fixes the declared control count and seed"
    start = time.monotonic()
    root = args.root.resolve()
    # Duplicate/source preflight reads only the four exact named records.
    duplicate_matches = []
    for relative in INPUT_PATHS[:4]:
        for line_number, line in enumerate((root / relative).read_text(encoding="utf-8").splitlines(), 1):
            if any(needle in line.lower() for needle in ("a75", "a56", "move-to-front", "move to front", "mtf")):
                duplicate_matches.append({"path": relative, "line": line_number, "text": line})
    mtf, source_model = load_helpers(root)
    corpus_paths = INPUT_PATHS[-2:]
    models = [source_model(root / path) for path in corpus_paths]
    fixture_record = fixtures(mtf, models)
    print("Synthetic MTF, reset and unchanged-model scorer checks passed; opening exact Eye packet now.", flush=True)
    packet = json.loads((root / "data/derived/messages.json").read_text(encoding="utf-8"))
    named = list(packet["messages"].items())
    names = [name for name, _ in named]
    messages = [tuple(message["values"]) for _, message in named]
    assert len(messages) == 9 and all(len(values) >= 18 for values in messages)
    assert all(0 <= value < 83 for values in messages for value in values)
    assert all(a != b for values in messages for a, b in zip(values, values[1:]))
    choices = menu()
    actual, actual_cases, winning_frames = evaluate(messages, tuple(range(83)), choices, mtf, models, True)
    rng = random.Random(args.seed)
    nulls = []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        best, _, _ = evaluate(messages, permutation, choices, mtf, models)
        nulls.append({"trial": trial + 1, "permutation": permutation,
                      "best_score": best["score"] if best else None,
                      "best_case": {key: best[key] for key in ("case", "language")} if best else None})
        if (trial + 1) % 40 == 0:
            print(f"null {trial + 1}/{args.nulls}", flush=True)
    actual_score = actual["score"] if actual else None
    exceed = sum(row["best_score"] is not None and (actual_score is None or row["best_score"] >= actual_score) for row in nulls)
    if actual is None:
        exceed = len(nulls)
    p = (1 + exceed) / (1 + len(nulls))
    status = "SIGNAL" if actual is not None and p <= 0.01 else "NOTHING"
    generated = OUT / "generated"
    save(generated / "NULL_MAXIMA.json", nulls)
    save(generated / "ACTUAL_MENU.json", actual_cases)
    winner_output = {"message_order": names, "case": actual,
                     "decoded_hex": [frame.hex() for frame in winning_frames] if winning_frames else [],
                     "scoring_tokens": ["".join(map(token, frame)) if frame else UNKNOWN for frame in winning_frames] if winning_frames else []}
    save(generated / "WINNER.json", winner_output)
    command = f"python scripts/tier1_direct_mtf.py --root \"{root}\" --nulls {args.nulls} --seed {args.seed}"
    generated_manifest = [receipt(generated / filename) for filename in ("NULL_MAXIMA.json", "ACTUAL_MENU.json", "WINNER.json")]
    inputs = {"screen": "A75", "owned_paths": ["scripts/tier1_direct_mtf.py", "results/tier1_direct_mtf_20261010/"],
              "read_allowlist": [receipt(root / relative) for relative in INPUT_PATHS],
              "script": receipt(Path(__file__)), "dependencies": ["Python standard library", "AST-extracted A56 mtf_encode/mtf_decode", "unchanged AST-extracted S07 model"],
              "regenerate": command, "seed": args.seed, "generated_manifest": generated_manifest,
              "source": {"authors": "Michael Burrows and David J. Wheeler", "title": "A Block-sorting Lossless Data Compression Algorithm",
                         "report": "Digital SRC Research Report 124", "date": "1994-05-10",
                         "url": "https://www.cl.cam.ac.uk/teaching/0102/DSAlgs/SRC-124.pdf",
                         "provenance": "Exact AlgorithmM/W attribution already recorded in guarded integrated A56 source; no new source download",
                         "page_claims": ["Printed p7 / PDF p13: AlgorithmM emits zero-based current-list positions, then moves the symbol to front", "Printed p8 / PDF p14: AlgorithmW selects that current-list position and moves the symbol to front, with the same initial list"],
                         "scope": "MTF primitive convention only; ASCII inventory and direct-text hypothesis are experimental"}}
    save(OUT / "INPUTS.json", inputs)
    numeric_line = f"A75 {status}: 16 direct MTF readings x 2 models; best={actual_score}; {exceed}/{args.nulls} null maxima >= actual, p={p:.3f}."
    result = {"screen": "A75", "result": status, "numerical_line": numeric_line,
              "hypothesis": "Canonical Eye labels are move-to-front ranks of literal ASCII text without BWT",
              "duplicate_preflight": {"records": list(INPUT_PATHS[:4]), "matches": duplicate_matches,
                                     "conclusion": "A56 reused the MTF primitive but tested cyclic-BWT validity only; direct-character language target is new within this exact ledger/map/source check"},
              "method": {"readings": choices, "reading_count": 16, "language_model_count": 2, "complete_primary_menu_count": 32,
                         "initial_context": "83 consecutive ASCII codes with origin 0 or 32, ordered ascending or descending, reset per canonical message frame",
                         "direction": "Trim original 0/16 labels, then reverse original ranks if declared, then decode; no post-decoding reversal",
                         "decode": "Select context.pop(rank), append symbol, context.insert(0,symbol)",
                         "tokenization": "Only byte32 is space; ASCII A-Z retained and a-z folded to A-Z; all other bytes UNKNOWN. One slot per rank, no prefixes/tails",
                         "boundaries": "Each frame receives virtual opening/closing literal space; no cross-message transitions. Empty frame represented by one floor-penalized UNKNOWN slot",
                         "score": "Sum unchanged S07 joint-bigram log probabilities over every bounded transition, divided by all transition occurrences. Any UNKNOWN-touching pair receives that corpus floor",
                         "gate": "At least two modeled ASCII letters per original message and at least two distinct modeled letters globally, identically in actual and every null",
                         "primary": "Maximum eligible score across all 32 cases",
                         "ties": "Conservative >= null comparisons and add-one p",
                         "null": "One common uniform permutation of labels0..82 applied to original ranks across all nine messages before trimming/direction/decode; preserves equality/shared headers/lengths/no-adjacent-repeat structure",
                         "floor_coverage": "All exact corpus-floor transitions counted, with UNKNOWN-touching transitions reported separately"},
              "fixtures": fixture_record, "message_order": names, "full_lengths": list(map(len, messages)),
              "body16_lengths": [len(values) - 16 for values in messages],
              "actual_best": actual, "actual_eligible_model_cases": sum(case["eligible"] for case in actual_cases),
              "nulls": args.nulls, "seed": args.seed, "exceedances": exceed, "p_add_one": p,
              "null_ineligible_trials": sum(row["best_score"] is None for row in nulls),
              "model_floors": {name: floor for name, (_, floor) in zip(("English", "Finnish"), models)},
              "seconds": time.monotonic() - start, "script": receipt(Path(__file__)),
              "inputs_receipt": receipt(OUT / "INPUTS.json"), "generated_manifest": generated_manifest, "regenerate": command,
              "limitations": ["All nine public messages are reused; no fresh blinding or held-out validation.",
                              "This is a finite direct-ASCII MTF screen, not exclusion of MTF, BWT, compression or arbitrary text alphabets.",
                              "The 83-character inventories/origins are experimental: origin0 omits S-Z and lowercase; origin32 omits lowercase s-z and non-ASCII Finnish letters.",
                              "Punctuation/control bytes are retained as UNKNOWN with full floor penalties; syntactic printable coverage alone is not evidence.",
                              "Unchanged Kalevala joint-bigram scores are crude language heuristics; neither corpus is proposed plaintext.",
                              "No fitted alphabet, offset, key, BWT stage, recovery run, independent review or Tier2 claim."]}
    save(OUT / "RESULT.json", result)
    print(numeric_line, flush=True)
    print(json.dumps({"seconds": result["seconds"], "winner": {key: actual[key] for key in ("case", "ascii_origin", "initial_order", "header_labels_trimmed", "rank_direction", "language", "score", "modeled_letters", "unknown_slots", "floor_pairs", "pairs")} if actual else None}), flush=True)


if __name__ == "__main__":
    main()
