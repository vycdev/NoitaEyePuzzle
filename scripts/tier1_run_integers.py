"""A20 Tier1: centre-delimited run CONTENTS as literal base-four integers.

Stdlib only. Fixed ASCII byte readings; no game opcode/protein meanings.
Local inputs are the six exact paths written in INPUTS.json.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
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
HEADER = 16
TRIALS = 199
SEED = 202610100020


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def digits(v: int) -> tuple[int, int, int]:
    return v // 25, v // 5 % 5, v % 5


def plans_for_inputs(data: dict) -> tuple[dict, dict]:
    assert data["orientation_labels"] == ["center", "up", "right", "down", "left"]
    plans, meta = {}, {}
    for name, message in data["messages"].items():
        assert len(message["values"]) == len(message["trigrams"])
        assert all(0 <= v < 83 for v in message["values"])
        canonical, physical = [], []
        for trigram in message["trigrams"][HEADER:]:
            value = trigram["value"]
            assert list(digits(value)) == trigram["digits"]
            for pos, coordinate in enumerate(trigram["coordinates"]):
                canonical.append((value, pos))
                physical.append((tuple(coordinate), (value, pos)))
        assert len(set(c for c, _ in physical)) == len(physical)
        physical.sort(key=lambda item: item[0])
        glyphs = {(g["row"], g["col"]): g["orientation"] for g in message["glyphs"]}
        assert all(glyphs[c] == digits(v)[pos] for c, (v, pos) in physical)
        plans[name] = {"canonical": canonical, "physical_raster": [slot for _, slot in physical]}
        meta[name] = {"original_labels": len(message["values"]), "trimmed_labels": len(message["values"]) - HEADER,
                      "retained_glyphs": len(canonical), "centre_glyphs": sum(digits(v)[pos] == 0 for v, pos in canonical)}
    assert len(plans) == 9
    return plans, meta


def tokenize(stream: list[int]) -> tuple[list, tuple[int, ...]]:
    """Centres terminate nonempty integer tokens; repeated separators allowed.

    No implicit terminator at a body end. Its unfinished run becomes a None
    (UNKNOWN) token, not a completed integer, and remains in both denominators.
    """
    tokens, current = [], []
    for d in stream:
        if d == 0:
            if current:
                tokens.append(tuple(current))
            current = []
        else:
            current.append(d)
    if current:
        tokens.append(None)
    return tokens, tuple(current)


def number(word: tuple[int, ...], digit_map: tuple[int, ...], endian: str) -> int:
    ordered = word if endian == "big" else word[::-1]
    value = 0
    for d in ordered:
        value = 4 * value + digit_map[d - 1]
    return value


def language_model(path: Path) -> dict:
    # Named root tier1_themes.py definition, copied without executing helper.
    allowed = " ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6"
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).upper()
    text = "".join(c if c in allowed else " " for c in text)
    text = " ".join(text.split())
    counts = Counter(zip(text, text[1:]))
    total = sum(counts.values()) + len(allowed) ** 2
    return {"scores": {(a, b): math.log((counts[a, b] + 1) / total)
                       for a in allowed for b in allowed},
            "floor": math.log(1 / total), "characters": len(text), "bigrams": sum(counts.values())}


def frame_cases(plans: dict, permutation: list[int]) -> list[dict]:
    mapped = [digits(permutation[v]) for v in range(83)]
    cases = []
    for traversal in ("canonical", "physical_raster"):
        streams = {name: [mapped[v][pos] for v, pos in p[traversal]] for name, p in plans.items()}
        for direction in ("forward", "reverse"):
            directed = streams if direction == "forward" else {n: s[::-1] for n, s in streams.items()}
            bodies, tails = {}, {}
            for name, stream in directed.items():
                bodies[name], tails[name] = tokenize(stream)
            frequencies = Counter(token for body in bodies.values() for token in body)
            edges = Counter((a, b) for body in bodies.values() for a, b in zip(body, body[1:]))
            cases.append({"traversal": traversal, "direction": direction, "bodies": bodies, "tails": tails,
                          "frequencies": frequencies, "edges": list(edges.items()),
                          "tokens": sum(frequencies.values()), "pairs": sum(edges.values()),
                          "eligible": min(map(len, bodies.values())) >= 2})
    assert len(cases) == 4
    return cases


def settings(frame: dict, digit_map: tuple[int, ...], endian: str, origin: int, offset: int, corpus=None) -> dict:
    return {"traversal": frame["traversal"], "direction": frame["direction"],
            "up_right_down_left_to_base4_digits": list(digit_map), "endian": endian,
            "origin_shift": origin, "ASCII_offset": offset, "corpus": corpus}


def selected_details(frame: dict, raw: dict, origin: int, offset: int) -> dict:
    bodies = {}
    for name, tokens in frame["bodies"].items():
        valid, invalid, unknown, printable = 0, 0, 0, 0
        preview = []
        for token in tokens:
            if token is None:
                unknown += 1
                preview.append("<UNKNOWN unfinished run>")
                continue
            value = raw[token] + origin + offset
            if not 0 <= value <= 255:
                invalid += 1
                preview.append("<INVALID integer " + str(value) + ">")
            else:
                valid += 1
                printable += 32 <= value <= 126
                preview.append(chr(value))
        bodies[name] = {"tokens_including_unknown": len(tokens), "byte_valid": valid, "byte_invalid": invalid,
                        "UNKNOWN_unterminated": unknown, "unterminated_run_directions": list(frame["tails"][name]),
                        "ASCII_printable_descriptive_only": printable, "first32_token_preview": preview[:32]}
    return {"per_body": bodies, "unknown_tokens": sum(d["UNKNOWN_unterminated"] for d in bodies.values()),
            "byte_invalid_tokens": sum(d["byte_invalid"] for d in bodies.values()),
            "byte_valid_tokens": sum(d["byte_valid"] for d in bodies.values()),
            "all_nine_complete_and_byte_valid": all(d["UNKNOWN_unterminated"] == d["byte_invalid"] == 0 for d in bodies.values())}


def evaluate(frames: list[dict], models: dict, retain_details=False) -> dict:
    best_byte, best_language = None, None
    candidate_count = 0
    for frame in frames:
        if not frame["eligible"]:
            continue
        frequencies, edges = frame["frequencies"], frame["edges"]
        words = [word for word in frequencies if word is not None]
        for digit_map in itertools.permutations(range(4)):
            for endian in ("big", "little"):
                raw = {word: number(word, digit_map, endian) for word in words}
                for origin in (0, -1):
                    for offset in (0, 32):
                        candidate_count += 1
                        byte_values = {word: raw[word] + origin + offset for word in words}
                        byte_valid = sum(frequencies[word] for word in words if 0 <= byte_values[word] <= 255)
                        chars = {word: chr(value).upper() if 0 <= value <= 255 else None
                                 for word, value in byte_values.items()}
                        chars[None] = None
                        if best_byte is None or byte_valid * best_byte[1] > best_byte[0] * frame["tokens"]:
                            best_byte = (byte_valid, frame["tokens"], settings(frame, digit_map, endian, origin, offset),
                                         selected_details(frame, raw, origin, offset) if retain_details else None)
                        for corpus, model in models.items():
                            scores, floor = model["scores"], model["floor"]
                            score = math.fsum(count * scores.get((chars[a], chars[b]), floor)
                                              for (a, b), count in edges) / frame["pairs"]
                            if best_language is None or score > best_language[0]:
                                best_language = (score, settings(frame, digit_map, endian, origin, offset, corpus),
                                                 selected_details(frame, raw, origin, offset) if retain_details else None)
    assert best_byte is not None and best_language is not None
    result = {"max_byte_valid_count": best_byte[0], "max_byte_valid_denominator": best_byte[1],
              "max_byte_valid_fraction": best_byte[0] / best_byte[1], "max_language_score": best_language[0],
              "eligible_byte_cases": candidate_count, "eligible_language_cases": candidate_count * len(models)}
    if retain_details:
        result["best_byte_setting"], result["best_byte_details"] = best_byte[2], best_byte[3]
        result["best_language_setting"], result["best_language_details"] = best_language[1], best_language[2]
        assert result["best_byte_details"]["byte_valid_tokens"] == best_byte[0]
    return result


def implementation_checks() -> dict:
    words = [(1,), (1, 1, 2), (2, 1, 1), (1, 2, 3, 4), (4,) * 16, (1,) * 16]
    for digit_map in itertools.permutations(range(4)):
        for word in words:
            literal = "".join(str(digit_map[d - 1]) for d in word)
            assert number(word, digit_map, "big") == int(literal, 4)
            assert number(word, digit_map, "little") == int(literal[::-1], 4)
    assert number((1, 1, 2), (0, 1, 2, 3), "big") == 1
    assert number((2, 1, 1), (0, 1, 2, 3), "little") == 1
    assert tokenize([1, 2, 0, 3]) == ([(1, 2), None], (3,))
    assert tokenize([0, 0, 1, 0, 0]) == ([(1,)], ())
    assert number((4,) * 16, (0, 1, 2, 3), "big") > 255
    return {"numeric_literal_check": "24 maps x6 words x2 endians agree with int(string,4)",
            "leading_zero_redundancy": "Both significance directions preserve literal integer1",
            "unterminated_run": "UNKNOWN token retained, with its raw directions recorded",
            "repeated_centres": "Fixed repeated-separator syntax produces one completed nonempty token",
            "oversized_integer": "Remains a large literal value; no modulo/reduction",
            "scope": "Implementation checks only; no recovery or held-out validation."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_run_integers_20261010")
    args = parser.parse_args()
    out = args.output.resolve()
    assert out == (ROOT / "results/tier1_run_integers_20261010").resolve()
    started = time.monotonic()
    paths = {"messages": ROOT / "data/derived/messages.json",
             "finnish": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
             "english": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md", "research_map": args.root_inputs / "data/research-map.json",
             "scorer_definition_read_only": args.root_inputs / "scripts/tier1_themes.py"}
    input_receipts = {name: receipt(path) for name, path in paths.items()}
    pattern = re.compile(r"A20|A04|base.?4|delimit|run.?length|\b(?:unary|Golomb)\b", re.I)
    duplicate_check = {name: [line.strip() for line in paths[name].read_text(encoding="utf-8").splitlines()
                              if pattern.search(line)] for name in ("idea_ledger", "research_map")}
    checks = implementation_checks()
    data = json.loads(paths["messages"].read_text(encoding="utf-8"))
    plans, metadata = plans_for_inputs(data)
    models = {name: language_model(paths[name]) for name in ("finnish", "english")}
    identity = list(range(83))
    frames = frame_cases(plans, identity)
    observed = evaluate(frames, models, True)
    actual_frames = [{"traversal": f["traversal"], "direction": f["direction"], "eligible": f["eligible"],
                      "tokens_per_body": {n: len(b) for n, b in f["bodies"].items()},
                      "terminal_status_per_body": {n: "UNKNOWN" if tail else "TERMINATED" for n, tail in f["tails"].items()},
                      "pair_count": f["pairs"]} for f in frames]
    rng = random.Random(SEED)
    null = []
    for _ in range(TRIALS):
        permutation = identity.copy()
        rng.shuffle(permutation)
        assert sorted(permutation) == identity
        null.append(evaluate(frame_cases(plans, permutation), models))
    byte_exceed = sum(row["max_byte_valid_count"] * observed["max_byte_valid_denominator"] >=
                      observed["max_byte_valid_count"] * row["max_byte_valid_denominator"] for row in null)
    lang_exceed = sum(row["max_language_score"] >= observed["max_language_score"] for row in null)
    byte_p, lang_p = (byte_exceed + 1) / (TRIALS + 1), (lang_exceed + 1) / (TRIALS + 1)
    byte_corrected, lang_corrected = min(1.0, 2 * byte_p), min(1.0, 2 * lang_p)
    qualifying = [name for name, p in (("byte_validity", byte_corrected), ("language", lang_corrected)) if p <= 0.01]
    status = "SIGNAL" if qualifying else "NOTHING"
    numerical_line = (f"A20 {status}: byte {observed['max_byte_valid_count']}/{observed['max_byte_valid_denominator']}="
        f"{observed['max_byte_valid_fraction']:.6f}, language {observed['max_language_score']:.9f}; null exceed "
        f"byte {byte_exceed}/199, language {lang_exceed}/199; corrected p=({byte_corrected:.3f},{lang_corrected:.3f});"
        f"768 byte/1536 language settings, header16.")
    generated = out / "generated"
    dump(generated / "NULL.json", {"seed": SEED, "trials": null})
    result = {
        "idea": "A20", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Centre-delimited noncentre run contents encode literal small base4 integers and byte text.",
        "duplicate_check": duplicate_check,
        "new_twist": "A04 tested run-length distributions. This menu evaluates run contents as literal integers; no unary/Golomb family or invented game opcodes are claimed.",
        "input_metadata": metadata,
        "settings": {"trim_first_labels_per_message": HEADER, "all_nine_messages_reused": True,
                     "traversals": {"canonical": "Canonical retained trigrams with their listed digit order and leading zeros.",
                                    "physical_raster": "Retained trigram glyph slots sorted by row,column after removing all header16 glyphs."},
                     "directions": ["forward", "reverse"], "digit_maps": "All24 bijections of up/right/down/left (1..4) to base4 digits0..3",
                     "integer_endian": ["big", "little"], "origin_shifts": [0, -1], "ASCII_offsets": [0, 32],
                     "byte_arithmetic": "literal_integer + origin_shift + ASCII_offset; valid only0..255, no reduction/modulo",
                     "centre_syntax": "Centre0 terminates each nonempty integer. Leading, repeated and trailing centre separators are allowed; empty runs do not emit an integer.",
                     "redundancy": "Base4 leading zeros are permitted uniformly: leading in big endian, trailing in little endian. No minimality or tailored padding/resynchronization rule.",
                     "unterminated_runs": "A nonempty body-end run is an UNKNOWN token, retained in byte-validity denominator and all neighboring language pairs, with no decoded value.",
                     "large_integers": "Invalid if shifted value lies outside0..255; never clipped, reduced or silently deleted.",
                     "eligibility": "At least two tokens per body, including UNKNOWN, so every body supplies bigram support.",
                     "nominal_byte_cases": 768, "nominal_language_cases": 1536,
                     "language_corpora": ["Kalevala Finnish PG7000", "Kalevala English PG5186"],
                     "actual_frames": actual_frames,
                     "metric_1": "Maximum fraction of byte-valid tokens across all nine bodies, over the full768-setting menu. UNKNOWN is not valid.",
                     "metric_2": "Maximum mean add-one joint-bigram log probability over every within-body adjacent token pair and both corpora, over the full1536-setting menu. Byte-invalid/UNKNOWN/out-of-model pairs receive corpus floor and remain in denominator.",
                     "success_rule": "A lead if either whole-menu add-one tail, after Bonferroni x2 over byte and language metrics, is <=.01. Does not resolve UNKNOWN tails or establish an all-nine literal decoder."},
        "observed": observed, "qualifying_metrics": qualifying,
        "null": {"type": "199 common uniform83-label permutations; one bijection applies to all nine bodies and every candidate per trial.",
                 "preserves": "Label equality patterns, adjacent inequality, frequency multiset, original0..82 domain, header trimming and retained physical glyph slots.",
                 "varies": "Centre positions, token count and contents vary under label permutation; frames and full menus are recomputed.",
                 "seed": SEED, "trials": TRIALS, "byte_menu_exceedances": byte_exceed, "language_menu_exceedances": lang_exceed,
                 "byte_menu_add_one_p": byte_p, "language_menu_add_one_p": lang_p,
                 "two_metric_corrected_byte_p": byte_corrected, "two_metric_corrected_language_p": lang_corrected,
                 "byte_valid_fraction_range": [min(r["max_byte_valid_fraction"] for r in null), max(r["max_byte_valid_fraction"] for r in null)],
                 "language_score_range": [min(r["max_language_score"] for r in null), max(r["max_language_score"] for r in null)],
                 "eligible_byte_cases_range": [min(r["eligible_byte_cases"] for r in null), max(r["eligible_byte_cases"] for r in null)],
                 "ties": "Exceedances include ties. Byte-fraction tails use exact integer cross-products; no candidate independence assumed."},
        "implementation_checks": checks,
        "scorer_definition": "Same root tier1_themes.py mean add-one joint-bigram model, NFC/uppercase corpus and collapsed spaces, alphabet space+A-Z+ÅÄÖ. Candidate bytes uppercase only; invalid/UNKNOWN remain floor tokens.",
        "corpus_summary": {name: {key: model[key] for key in ("characters", "bigrams", "floor")} for name, model in models.items()},
        "numerical_line": numerical_line,
        "limitations": ["Tier1 exploratory finite byte/text menu; no exclusion of integer encodings, other traversal conventions, framed padding, unary/Golomb codes or instruction languages.",
                        "UNKNOWN unterminated tails are preserved and explicitly prevent claiming a complete nine-message literal decoder.",
                        "Byte validity alone does not identify text or an authored mechanism; no invented game opcode labels are used.",
                        "Only origin0/-1 and offsets0/32 are tested, with literal arbitrary-precision integers; no offset window, modulo, resynchronization or optimized substitution.",
                        "Language models are reused Kalevala corpus proxies. All nine known inputs are reused, not held out. Two local metrics are corrected; the wider research program is not.",
                        "The common-label null also changes centre geometry. No separate centre-conditioned null was requested or tested in this screen."],
        "elapsed_seconds": time.monotonic() - started,
    }
    dump(out / "RESULT.json", result)
    dump(out / "INPUTS.json", {"idea": "A20", "inputs": input_receipts,
        "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__).resolve()),
        "generated": {"NULL.json": receipt(generated / "NULL.json")}, "dependencies": "Python3 standard library only",
        "seed": SEED, "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(numerical_line)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
