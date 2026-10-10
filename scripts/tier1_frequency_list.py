#!/usr/bin/env python3
"""A80 Tier1: direct ASCII ranks of a zero-initialized frequency-count list.

Fixed stable ties are experimental. Stdlib; named S07 model AST extraction
only. No warm-up, fitted prior, arbitrary initial alphabet, or helper main.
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
OUT = Path(__file__).resolve().parents[1] / "results/tier1_frequency_list_20261010"
TRIALS, SEED, UNKNOWN = 199, 202610100080, "?"
INPUT_PATHS = (
    "notes/IDEAS.md", "data/research-map.json", "REPORT.md", "notes/SOURCES.md",
    "notes/ADJACENT_CODEBOOKS.md", "scripts/tier1_themes.py",
    "data/derived/messages.json", "data/reference_texts/kalevala_english_pg5186.txt",
    "data/reference_texts/kalevala_finnish_pg7000.txt",
)
SOURCE = {
    "authors": "Daniel D. Sleator and Robert E. Tarjan",
    "title": "Amortized Efficiency of List Update and Paging Rules",
    "publication": "Communications of the ACM 28(2), 202-208", "date": "1985-02",
    "doi": "10.1145/2786.2793",
    "author_page": "https://www.cs.cmu.edu/~sleator/papers/Amortized-Efficiency.htm",
    "author_pdf": "https://www.cs.cmu.edu/~sleator/papers/amortized-efficiency.pdf",
    "verified_full_text": "https://www.researchgate.net/publication/234784007_Amortized_efficiency_of_list_update_paging_rules",
    "full_text_provenance": "Original paper, author content uploaded by Daniel Sleator on 2015-03-17",
    "accessed": "2026-10-10", "printed_page": 203,
    "verified_definition_paraphrase": "Each item starts with zero frequency, access increments its count, and the list is maintained in nonincreasing frequency order.",
    "tie_rule": "Strictly-lower-count swaps preserve existing relative order among equal counts; this stable tie choice is experimental, not specified as a Noita hint or attributed to the paper.",
    "retrieval": "Primary author-uploaded full text read before Eye evaluation; author PDF had timed out during A78. No source software/downloaded code executed.",
    "scope": "Mathematical frequency-count list update only, not Noita author attribution or a direct-text encoding constraint.",
}


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def guarded_model(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "model"]
    assert len(selected) == 1 and not selected[0].decorator_list
    for part in ast.walk(selected[0]):
        assert not isinstance(part, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
        if isinstance(part, ast.Call) and isinstance(part.func, ast.Name):
            assert part.func.id in {"Counter", "sum", "len", "zip"}, part.func.id
        if isinstance(part, ast.Attribute):
            assert part.attr in {"normalize", "read_text", "upper", "join", "split", "values", "log"}, part.attr
    namespace = {"unicodedata": unicodedata, "Counter": Counter, "math": math}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)
    return namespace["model"]


def frequency_decode(ranks, initial):
    context = list(initial)
    assert len(context) == len(set(context))
    counts = {char: 0 for char in context}
    output = []
    for rank in ranks:
        assert isinstance(rank, int) and 0 <= rank < len(context)
        selected = context[rank]
        output.append(selected)
        counts[selected] += 1
        while rank > 0 and counts[context[rank - 1]] < counts[selected]:
            context[rank - 1], context[rank] = context[rank], context[rank - 1]
            rank -= 1
    return bytes(output)


def frequency_encode(symbols, initial):
    context = list(initial)
    assert len(context) == len(set(context))
    counts = {char: 0 for char in context}
    ranks = []
    for selected in symbols:
        rank = context.index(selected)
        ranks.append(rank)
        counts[selected] += 1
        while rank > 0 and counts[context[rank - 1]] < counts[selected]:
            context[rank - 1], context[rank] = context[rank], context[rank - 1]
            rank -= 1
    return tuple(ranks)


def stable_sort_oracle(ranks, initial):
    # Independently update identity counts then stable-sort the entire prior list.
    context = tuple(initial)
    counts = {char: 0 for char in initial}
    output, states, history = [], [context], [dict(counts)]
    for rank in ranks:
        selected = context[rank]
        output.append(selected)
        counts[selected] += 1
        prior = context
        context = tuple(sorted(context, key=lambda char: -counts[char]))
        assert sorted(context) == sorted(initial)
        assert all(counts[a] >= counts[b] for a, b in zip(context, context[1:]))
        for a, b in itertools.combinations(prior, 2):
            if counts[a] == counts[b]:
                assert context.index(a) < context.index(b)
        states.append(context)
        history.append(dict(counts))
    return bytes(output), states, history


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
    transitions = tuple(zip(bounded, bounded[1:]))
    values = tuple(scores.get(pair, floor) for pair in transitions)
    return {"pair_score_sum": sum(values), "pairs": len(values),
            "floor_pairs": sum(value == floor for value in values),
            "unknown_touch_pairs": sum(UNKNOWN in pair for pair in transitions),
            "modeled_letters": sum("A" <= char <= "Z" for char in tokens),
            "literal_spaces": tokens.count(" "), "unknown_slots": tokens.count(UNKNOWN),
            "slots": len(tokens), "decoded_bytes": len(decoded), "empty_frame_placeholder": not decoded,
            "distinct_letters": sorted({char for char in tokens if "A" <= char <= "Z"})}


def combined(frames):
    totals = {key: sum(frame[key] for frame in frames) for key in (
        "pair_score_sum", "pairs", "floor_pairs", "unknown_touch_pairs", "modeled_letters",
        "literal_spaces", "unknown_slots", "slots", "decoded_bytes")}
    letters = sorted({letter for frame in frames for letter in frame["distinct_letters"]})
    eligible = all(frame["modeled_letters"] >= 2 for frame in frames) and len(letters) >= 2
    raw = totals["pair_score_sum"] / totals["pairs"]
    totals.update({"eligible": eligible, "distinct_letters": letters, "raw_mean_pair_score": raw,
                   "score": raw if eligible else None, "frames": frames,
                   "floor_pair_fraction": totals["floor_pairs"] / totals["pairs"],
                   "unknown_touch_pair_fraction": totals["unknown_touch_pairs"] / totals["pairs"]})
    return totals


def fixtures(models):
    initial, ranks = tuple(b"ABC"), (2, 1, 2, 0, 1, 2, 2)
    output, states, counts = stable_sort_oracle(ranks, initial)
    assert output == b"CABCABB"
    assert states == [tuple(b"ABC")] + [tuple(b"CAB")] * 6 + [tuple(b"BCA")]
    assert counts[-1] == {ord("A"): 2, ord("B"): 3, ord("C"): 2}
    assert frequency_decode(ranks, initial) == output and frequency_encode(output, initial) == ranks
    exhaustive = 0
    for order in ((0, 1, 2), (2, 1, 0)):
        for length in range(7):
            for sequence in itertools.product(range(3), repeat=length):
                oracle, _, _ = stable_sort_oracle(sequence, order)
                assert frequency_decode(sequence, order) == oracle
                assert frequency_encode(oracle, order) == sequence
                assert frequency_decode(frequency_encode(bytes(sequence), order), order) == bytes(sequence)
                exhaustive += 1
    for origin, descending in itertools.product((0, 32), (False, True)):
        order = tuple(range(origin, origin + 83))[::(-1 if descending else 1)]
        ranks = tuple(range(83)) + tuple(range(82, -1, -1))
        oracle, _, _ = stable_sort_oracle(ranks, order)
        assert frequency_decode(ranks, order) == oracle
        assert frequency_encode(oracle, order) == ranks
    fresh = frequency_decode((2, 1), initial) * 2
    continued = frequency_decode((2, 1, 2, 1), initial)
    assert fresh == b"CACA" and continued == b"CABA"
    # Unscored punctuation still increments and changes all later contexts.
    unknown_trace, _, unknown_counts = stable_sort_oracle((1, 1, 0, 2), (32, 33, 65))
    assert unknown_trace == b"! !A" and unknown_counts[-1] == {32: 1, 33: 2, 65: 1}
    assert frequency_decode((1, 1, 0, 2), (32, 33, 65)) == unknown_trace
    text = b"Ab cD!\x00"
    assert tuple(map(token, text)) == tuple("AB CD??")
    assert token(9) == token(10) == token(127) == UNKNOWN
    order = tuple(range(32, 115))
    assert frequency_decode(frequency_encode(text[:-1], order), order) == text[:-1]
    for scores, floor in models:
        frame = frame_summary(text, scores, floor)
        bounded = tuple(" AB CD?? ")
        values = [scores.get(pair, floor) for pair in zip(bounded, bounded[1:])]
        assert frame["pair_score_sum"] == sum(values)
        assert frame["pairs"] == len(text) + 1 and frame["unknown_slots"] == 2
        assert frame["floor_pairs"] == sum(value == floor for value in values)
        empty, invalid = frame_summary(b"", scores, floor), frame_summary(b"!", scores, floor)
        assert empty["pairs"] == invalid["pairs"] == 2
        assert empty["pair_score_sum"] == invalid["pair_score_sum"] == floor * 2
        assert empty["unknown_slots"] == 1 and empty["empty_frame_placeholder"]
        assert not combined([frame_summary(b"AAAA", scores, floor)] * 9)["eligible"]
        assert not combined([frame_summary(b"AB", scores, floor)] * 8 + [frame_summary(b"A", scores, floor)])["eligible"]
        assert combined([frame_summary(b"AB", scores, floor)] * 9)["eligible"]
        split = combined([frame_summary(b"AB", scores, floor), frame_summary(b"CD", scores, floor)])
        assert split["pairs"] == 6
        literal = sum(scores[pair] for pair in ((" ", "A"), ("A", "B"), ("B", " "), (" ", "C"), ("C", "D"), ("D", " ")))
        assert math.isclose(split["pair_score_sum"], literal, abs_tol=1e-12)
    return {"stage": "before reading Eye packet", "known_hand_trace": "ABC + ranks2,1,2,0,1,2,2 -> CABCABB; final BCA with counts A2/B3/C2",
            "three_symbol_roundtrip_and_independent_stable_sort_oracle_cases": exhaustive,
            "maximum_fixture_length": 6, "83_entry_inventory_oracles": 4,
            "identity_counts_and_existing_order_stable_ties": "passed", "bijection_and_descending_count_invariant": "passed",
            "per_frame_reset_vs_continuation": "CACA versus CABA, passed",
            "UNKNOWN_character_counts_still_update": "punctuation trace ! !A with ! count2, passed",
            "ASCII_casefold_literal_space_UNKNOWN": "passed", "unchanged_S07_literal_score_oracle": "passed",
            "empty_singleton_floor_and_virtual_frame_boundaries": "passed", "modeled_letter_eligibility": "passed"}


def menu():
    return [{"case": i, "ascii_origin": origin, "initial_order": "descending" if descending else "ascending",
             "header_labels_trimmed": trim, "rank_direction": "reverse" if reverse else "forward"}
            for i, (origin, descending, trim, reverse) in enumerate(itertools.product((0, 32), (False, True), (0, 16), (False, True)))]


def evaluate(messages, permutation, choices, models, retain=False):
    winner, winning_frames, profile = None, None, []
    for choice in choices:
        origin = choice["ascii_origin"]
        initial = tuple(range(origin, origin + 83))
        if choice["initial_order"] == "descending":
            initial = initial[::-1]
        decoded = []
        for values in messages:
            ranks = tuple(permutation[value] for value in values[choice["header_labels_trimmed"]:])
            if choice["rank_direction"] == "reverse":
                ranks = ranks[::-1]
            frame = frequency_decode(ranks, initial)
            decoded.append(frame)
            if retain:
                assert frequency_encode(frame, initial) == ranks
        for language, (scores, floor) in enumerate(models):
            case = {**choice, "language": ("English", "Finnish")[language],
                    **combined([frame_summary(frame, scores, floor) for frame in decoded])}
            if retain:
                profile.append(case)
            if case["eligible"] and (winner is None or case["score"] > winner["score"]):
                winner, winning_frames = case, decoded
    return winner, winning_frames, profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT_DEFAULT)
    parser.add_argument("--nulls", type=int, default=TRIALS)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    assert args.nulls == TRIALS and args.seed == SEED
    start, root = time.monotonic(), args.root.resolve()
    duplicates = []
    for relative in INPUT_PATHS[:5]:
        for number, line in enumerate((root / relative).read_text(encoding="utf-8").splitlines(), 1):
            if any(needle in line.lower() for needle in ("a80", "a78", "a75", "frequency-count", "frequency count", "frequency-list", "rotate-to-selected", "swap-top-with-successor")):
                duplicates.append({"path": relative, "line": number, "text": line})
    source_model = guarded_model(root / "scripts/tier1_themes.py")
    models = [source_model(root / relative) for relative in INPUT_PATHS[-2:]]
    fixture_record = fixtures(models)
    print("Identity-count/stable-sort/bijection/reset/scorer fixtures passed; opening exact Eye packet now.", flush=True)
    packet = json.loads((root / "data/derived/messages.json").read_text(encoding="utf-8"))
    named = list(packet["messages"].items())
    names, messages = [name for name, _ in named], [tuple(message["values"]) for _, message in named]
    assert len(messages) == 9 and all(len(values) >= 18 for values in messages)
    assert all(0 <= value < 83 for values in messages for value in values)
    assert all(a != b for values in messages for a, b in zip(values, values[1:]))
    choices = menu()
    actual, winning_frames, actual_profile = evaluate(messages, tuple(range(83)), choices, models, True)
    rng, nulls = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        best, _, _ = evaluate(messages, permutation, choices, models)
        nulls.append({"trial": trial + 1, "permutation": permutation, "best_score": best["score"] if best else None,
                      "best_case": {key: best[key] for key in ("case", "language")} if best else None})
        if (trial + 1) % 40 == 0:
            print(f"null {trial + 1}/{args.nulls}", flush=True)
    score = actual["score"] if actual else None
    exceed = sum(row["best_score"] is not None and (score is None or row["best_score"] >= score) for row in nulls) if actual else len(nulls)
    p = (exceed + 1) / (len(nulls) + 1)
    status = "SIGNAL" if actual is not None and p <= 0.01 else "NOTHING"
    generated = OUT / "generated"
    save(generated / "NULL_MAXIMA.json", nulls)
    save(generated / "ACTUAL_MENU.json", actual_profile)
    save(generated / "WINNER.json", {"message_order": names, "case": actual,
                                    "decoded_hex": [frame.hex() for frame in winning_frames] if winning_frames else [],
                                    "scoring_tokens": ["".join(map(token, frame)) if frame else UNKNOWN for frame in winning_frames] if winning_frames else []})
    manifest = [receipt(generated / name) for name in ("NULL_MAXIMA.json", "ACTUAL_MENU.json", "WINNER.json")]
    command = f'python scripts/tier1_frequency_list.py --root "{root}" --nulls {args.nulls} --seed {args.seed}'
    inputs = {"screen": "A80", "owned_paths": ["scripts/tier1_frequency_list.py", "results/tier1_frequency_list_20261010/"],
              "read_allowlist": [receipt(root / relative) for relative in INPUT_PATHS], "source": SOURCE,
              "script": receipt(Path(__file__)), "dependencies": ["Python standard library", "unchanged S07 model definition, guarded AST extraction only"],
              "generated_manifest": manifest, "regenerate": command, "seed": args.seed}
    save(OUT / "INPUTS.json", inputs)
    line = f"A80 {status}: 16 frequency-list readings x 2 models; best={score}; {exceed}/{args.nulls} null maxima >= actual, p={p:.3f}."
    result = {"screen": "A80", "result": status, "numerical_line": line,
              "hypothesis": "Eye labels are direct ASCII ranks in a zero-initialized cumulative-frequency list",
              "source": SOURCE,
              "duplicate_preflight": {"records": list(INPUT_PATHS[:5]), "matches": duplicates,
                                     "conclusion": "A75 moves selected character to front; A78 swaps with predecessor only; old adjacent-codebook rule rotates selected card then swaps top/successor. No identical cumulative identity-count list update found.",
                                     "selection_context": "A75/A78 results are already known; this screen retains their entire fixed inventories/frame/scorer menu without adapting to either winning output."},
              "method": {"readings": choices, "reading_count": 16, "language_models": 2, "complete_primary_menu_count": 32,
                         "update": "Emit context[r]; increment counts[selected character identity]; bubble selected left while predecessor has STRICTLY lower count. Equal counts retain existing relative order.",
                         "initial_counts": "All 83 counts zero and list reset per message/frame. No warm-up, priors, thresholds, fitted ranks or free initial order.",
                         "unknown_update": "Every selected character, even controls/punctuation subsequently scored UNKNOWN, receives its identity count update and context rearrangement.",
                         "inventory": "83 consecutive ASCII codes, origin0 or32, ascending or descending initial list",
                         "frames": "Original full canonical labels or first16 labels removed; forward/reverse original ranks before decoding. One rank produces one slot; no prefixes/tails.",
                         "scoring": "Literal byte32 space only; ASCII A-Z/a-z folded to A-Z; all other bytes UNKNOWN at unchanged corpus floor. Unchanged S07 joint-bigram log sum divided by every bounded transition occurrence.",
                         "boundaries": "Virtual literal-space start/end for every frame; no cross-message joins. Empty frame -> one UNKNOWN slot and two floor pairs.",
                         "eligibility": "At least two modeled letters in EVERY original message and at least two distinct letters globally, identically in actual/null.",
                         "primary": "Maximum eligible mean pair score across all16 readings x two models",
                         "null": "199 common uniform permutations of original ranks0..82 across all nine messages before framing/decode; retain lengths/shared headers/equality/no adjacent repeats",
                         "p": "Add-one (1 + null maxima >= observed maximum)/(1 +199), conservative ties",
                         "floor_coverage": "All exact corpus-floor pairs counted; UNKNOWN-touch pairs separately reported"},
              "fixtures": fixture_record, "message_order": names, "full_lengths": list(map(len, messages)),
              "body16_lengths": [len(values) - 16 for values in messages], "actual_best": actual,
              "actual_eligible_model_cases": sum(case["eligible"] for case in actual_profile),
              "nulls": args.nulls, "seed": args.seed, "exceedances": exceed, "p_add_one": p,
              "null_ineligible_trials": sum(row["best_score"] is None for row in nulls),
              "model_floors": {name: floor for name, (_, floor) in zip(("English", "Finnish"), models)},
              "seconds": time.monotonic() - start, "script": receipt(Path(__file__)), "inputs_receipt": receipt(OUT / "INPUTS.json"),
              "generated_manifest": manifest, "regenerate": command,
              "limitations": ["All nine public messages reused; no fresh blinded test, held-out validation, or unknown-key recovery.",
                              "Source defines mathematical frequency counting only; stable tie rule, ASCII inventories and reset assumptions are experimental.",
                              "Finite literal direct-text menu only, not family exclusion of frequency-list encoders or arbitrary alphabets/initial orders.",
                              "Origin0 omits uppercase S-Z and all lowercase; origin32 omits lowercase s-z and non-ASCII Finnish letters.",
                              "All punctuation/control/other bytes remain UNKNOWN floor penalties and still affect counts; printable output alone is not evidence.",
                              "Unchanged Kalevala joint-bigram models are crude heuristics, not proposed plaintext.",
                              "No frequency threshold/prior/key/offset/model fitting, independent review, freeze or Tier2 claim."]}
    save(OUT / "RESULT.json", result)
    print(line, flush=True)
    print(json.dumps({"seconds": result["seconds"], "winner": {key: actual[key] for key in ("case", "ascii_origin", "initial_order", "header_labels_trimmed", "rank_direction", "language", "score", "modeled_letters", "unknown_slots", "floor_pairs", "pairs")} if actual else None}), flush=True)


if __name__ == "__main__":
    main()
