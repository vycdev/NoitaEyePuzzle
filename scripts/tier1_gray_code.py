"""A19 Tier 1: fixed reflected-quinary Gray character readings.

Stdlib only; this is an exploratory menu screen, not cipher-family exclusion.
Reads only the six exact input files named in INPUTS.json. No game execution.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
SEED = 202610100019
TRIALS = 199
HEADER = 16
SOURCE = {
    "title": "Generating m-Ary Gray Codes and Related Algorithms",
    "authors": "Bouyuklieva, Bouyukliev, Bakoev and Pashinska-Gadzheva",
    "published": "2024-07-13",
    "doi": "https://doi.org/10.3390/a17070311",
    "read_url": "https://pdfs.semanticscholar.org/d95b/f6eebf0031358eeb85d74f40cc14f23a0bb7.pdf",
    "accessed": "2026-10-10",
    "definition": "Definition 1: prefix digits 0 through q-1; traverse the shorter Gray list forward for even prefix digits and backward for odd prefix digits.",
    "scope": "Mathematical definition only; no source code was downloaded or executed.",
}


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def digits(value: int) -> tuple[int, int, int]:
    assert 0 <= value < 125
    return value // 25, value // 5 % 5, value % 5


def packed(word) -> int:
    assert len(word) == 3 and all(0 <= d < 5 for d in word)
    return 25 * word[0] + 5 * word[1] + word[2]


def gray_unrank(value: int) -> tuple[int, int, int]:
    """Ordinary rank -> reflected-Gray word, most significant digit first.

    For odd radix, complementing d to 4-d preserves its parity. Hence previous
    ordinary-digit parity equals previous Gray-digit parity.
    """
    parity = 0
    result = []
    for d in digits(value):
        result.append(4 - d if parity else d)
        parity ^= d & 1
    return tuple(result)


def gray_rank(word) -> int:
    """Reflected-Gray word -> ordinary rank, using previous Gray parity."""
    parity = 0
    result = []
    for d in word:
        result.append(4 - d if parity else d)
        parity ^= d & 1
    return packed(result)


def recursive_gray(length: int):
    if length == 0:
        return [()]
    previous = recursive_gray(length - 1)
    return [(d,) + w for d in range(5)
            for w in (previous if d % 2 == 0 else previous[::-1])]


def symmetry(rotation: int, reflection: bool) -> tuple[int, ...]:
    """Center 0 fixed; headings up/right/down/left are 1/2/3/4.

    Reflection negates heading index (up/down axis); then rotate clockwise.
    """
    sign = -1 if reflection else 1
    return (0,) + tuple((sign * (d - 1) + rotation) % 4 + 1 for d in range(1, 5))


def implementation_checks() -> tuple[dict, list]:
    canonical = recursive_gray(3)
    assert len(canonical) == len(set(canonical)) == 125
    assert [gray_unrank(i) for i in range(125)] == canonical
    assert [gray_rank(w) for w in canonical] == list(range(125))
    assert all(gray_unrank(gray_rank(digits(i))) == digits(i) for i in range(125))
    assert all(gray_rank(gray_unrank(i)) == i for i in range(125))
    assert all(sum(a != b for a, b in zip(u, v)) == 1 and
               sum(abs(a - b) for a, b in zip(u, v)) == 1
               for u, v in zip(canonical, canonical[1:]))
    assert all(gray_rank(digits(i)) == packed(gray_unrank(i)) for i in range(125))
    symmetries = [symmetry(r, f) for f in (False, True) for r in range(4)]
    assert len(set(symmetries)) == 8 and all(sorted(s) == list(range(5)) for s in symmetries)
    table = [{"rank": i, "gray_word": list(w), "gray_packed": packed(w)}
             for i, w in enumerate(canonical)]
    return {
        "recursive_definition_vs_unrank": "125/125",
        "rank_vs_recursive_definition": "125/125",
        "both_roundtrips": "125/125 each",
        "adjacent_gray_words_change_one_digit_by_one": "124/124",
        "odd_radix_rank_unrank_involution": "125/125; directions deduplicated",
        "D4_distinct_bijections": "8/8",
        "scope": "Implementation checks only; no planted recovery or Tier 2 validation.",
    }, table


def language_model(path: Path) -> dict:
    """Same joint-bigram score definition as the allowed root S07 scorer.

    Punctuation/control characters in a candidate receive the smoothing floor;
    candidate bytes are never deleted to improve language score.
    """
    allowed = " ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6"
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).upper()
    text = "".join(c if c in allowed else " " for c in text)
    text = " ".join(text.split())
    counts = Counter(zip(text, text[1:]))
    total = sum(counts.values()) + len(allowed) ** 2
    floor = math.log(1 / total)
    scores = {(a, b): math.log((counts[a, b] + 1) / total)
              for a in allowed for b in allowed}
    return {"scores": scores, "floor": floor, "characters": len(text),
            "bigrams": sum(counts.values()), "alphabet": allowed}


def build_books(gray: bool) -> list[dict]:
    unique = {}
    for reflection in (False, True):
        for rotation in range(4):
            sym = symmetry(rotation, reflection)
            transformed = [tuple(sym[d] for d in digits(v)) for v in range(83)]
            if gray:
                numbers_rank = [gray_rank(w) for w in transformed]
                numbers_unrank = [packed(gray_unrank(packed(w))) for w in transformed]
                assert numbers_rank == numbers_unrank
                directions = ("gray_rank", "gray_unrank_packed")
            else:
                numbers_rank = [packed(w) for w in transformed]
                directions = ("ordinary_base5",)
            for offset in (0, 32):
                byte_book = tuple(n + offset for n in numbers_rank)
                assert len(set(byte_book)) == 83 and all(0 <= c <= 156 for c in byte_book)
                alias = {"rotation_clockwise": rotation, "reflect_up_down_axis": reflection,
                         "offset": offset, "directions": directions}
                if byte_book in unique:
                    unique[byte_book]["aliases"].append(alias)
                else:
                    unique[byte_book] = {"bytes": byte_book, "aliases": [alias]}
    books = list(unique.values())
    for i, book in enumerate(books):
        book["id"] = ("gray" if gray else "base5") + str(i)
        book["characters"] = tuple(chr(n).upper() for n in book["bytes"])
    return books


def score_cases(books: list[dict], models: dict[str, dict]) -> list[dict]:
    cases = []
    for book in books:
        chars = book["characters"]
        for corpus, model in models.items():
            scores, floor = model["scores"], model["floor"]
            matrix = [scores.get((chars[a], chars[b]), floor) for a in range(83) for b in range(83)]
            cases.append({"id": book["id"] + "/" + corpus, "book": book,
                          "corpus": corpus, "matrix": matrix})
    return cases


def evaluate(cases: list[dict], edges: list, permutation: list[int], denominator: int):
    mapped = [(83 * permutation[a] + permutation[b], count) for (a, b), count in edges]
    scored = [(math.fsum(case["matrix"][i] * count for i, count in mapped) / denominator, case)
              for case in cases]
    return max(scored, key=lambda x: x[0]), scored


def case_summary(pair) -> dict:
    score, case = pair
    book = case["book"]
    return {"score": score, "id": case["id"], "corpus": case["corpus"],
            "aliases": book["aliases"], "byte_map_0_through_82": list(book["bytes"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_gray_code_20261010")
    args = parser.parse_args()
    started = time.monotonic()
    out = args.output.resolve()
    # Mutations are restricted to this screen's exact owned results directory.
    assert out == (ROOT / "results/tier1_gray_code_20261010").resolve()
    inputs = {
        "messages": ROOT / "data/derived/messages.json",
        "finnish": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
        "english": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
        "idea_ledger": args.root_inputs / "notes/IDEAS.md",
        "research_map": args.root_inputs / "data/research-map.json",
        "scorer_definition_read_only": args.root_inputs / "scripts/tier1_themes.py",
    }
    input_receipts = {name: receipt(path) for name, path in inputs.items()}
    ledger = inputs["idea_ledger"].read_text(encoding="utf-8")
    research_map = inputs["research_map"].read_text(encoding="utf-8")
    ledger_gray_lines = [line for line in ledger.splitlines() if "gray" in line.lower()]
    map_gray_lines = [line.strip() for line in research_map.splitlines() if "gray" in line.lower()]
    checks, table = implementation_checks()
    data = json.loads(inputs["messages"].read_text(encoding="utf-8"))
    assert data["orientation_labels"] == ["center", "up", "right", "down", "left"]
    raw = {key: message["values"] for key, message in data["messages"].items()}
    assert len(raw) == 9 and all(all(0 <= v < 83 for v in m) for m in raw.values())
    bodies = {key: values[HEADER:] for key, values in raw.items()}
    edges = list(Counter((a, b) for body in bodies.values() for a, b in zip(body, body[1:])).items())
    denominator = sum(n for _, n in edges)
    models = {name: language_model(inputs[name]) for name in ("finnish", "english")}
    gray_books, base_books = build_books(True), build_books(False)
    gray_cases, base_cases = score_cases(gray_books, models), score_cases(base_books, models)
    identity = list(range(83))
    gray_best, gray_scored = evaluate(gray_cases, edges, identity, denominator)
    base_best, _ = evaluate(base_cases, edges, identity, denominator)
    # Cross-check edge aggregation against literal body pairs for the selected case.
    matrix = gray_best[1]["matrix"]
    literal = math.fsum(matrix[83 * a + b] for body in bodies.values()
                        for a, b in zip(body, body[1:])) / denominator
    assert abs(literal - gray_best[0]) < 1e-12
    checks["weighted_edge_vs_literal_score"] = "absolute difference <1e-12"
    rng = random.Random(SEED)
    null = []
    for _ in range(TRIALS):
        permutation = identity.copy()
        rng.shuffle(permutation)
        gray_null, _ = evaluate(gray_cases, edges, permutation, denominator)
        base_null, _ = evaluate(base_cases, edges, permutation, denominator)
        null.append({"gray_menu_max": gray_null[0], "base5_menu_max": base_null[0],
                     "gray_minus_base5": gray_null[0] - base_null[0]})
    exceed = sum(row["gray_menu_max"] >= gray_best[0] for row in null)
    p = (exceed + 1) / (TRIALS + 1)
    gain = gray_best[0] - base_best[0]
    # The baseline advantage is a predeclared conjunctive gate, not another
    # alternative route to SIGNAL. Its null values are retained descriptively.
    status = "SIGNAL" if p <= 0.01 and gain > 0 else "NOTHING"
    best_book = gray_best[1]["book"]
    previews = {key: "".join(chr(best_book["bytes"][v]) for v in body[:96])
                for key, body in bodies.items()}
    printable = sum(32 <= best_book["bytes"][v] <= 126 for b in bodies.values() for v in b)
    output_chars = sum(map(len, bodies.values()))
    generated = out / "generated"
    dump(generated / "NULL.json", {"seed": SEED, "trials": null})
    dump(generated / "gray_table.json", table)
    dump(generated / "books.json", {"gray": [{"id": b["id"], "bytes": list(b["bytes"]),
          "aliases": b["aliases"]} for b in gray_books], "base5": [{"id": b["id"],
          "bytes": list(b["bytes"]), "aliases": b["aliases"]} for b in base_books]})
    result = {
        "idea": "A19", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Fixed reflected-quinary Gray conversion exposes character language beyond ordinary base-five readings.",
        "source_definition": SOURCE,
        "duplicate_check": {"ledger_lines_at_start": ledger_gray_lines,
                            "map_gray_lines_at_start": map_gray_lines,
                            "new_twist": "Direct ASCII character language readings. Prior canonical Gray traversal/chord tests do not test this character menu; no novelty claim for the Gray construction."},
        "input_setting": {"messages": list(raw), "original_lengths": {k: len(v) for k, v in raw.items()},
                          "trim_first_labels_per_message": HEADER,
                          "body_lengths": {k: len(v) for k, v in bodies.items()},
                          "body_labels": output_chars, "scored_adjacent_pairs": denominator,
                          "value_domain": "0..82, expanded as (v//25,v//5%5,v%5), leading zero retained"},
        "definition": {"radix": 5, "length": 3, "rank_origin": 0,
                       "reflection_rule": "At digit i reflect d to 4-d when the sum of previous Gray digits is odd. Unranking uses previous ordinary digits; for radix 5 their parity is identical.",
                       "direction_choices": "Gray rank versus Gray unrank packed as ordinary base 5; identical for radix 5 and deduplicated.",
                       "glyph_menu": "All eight D4 symmetries: center fixed, up/right/down/left headings; clockwise rotations 0/1/2/3 and reflection across up/down axis.",
                       "character_menu": "chr(converted_number+offset), offsets exactly 0 and 32; uppercase only for the corpus scorer.",
                       "numeric_serial_structure": "Not tested; this screen chooses character readings."},
        "score": {"definition": "Mean add-one joint-bigram log probability over every within-body adjacent pair; whole candidate uppercased. Out-of-alphabet pairs get smoothing floor and are retained.",
                  "scorer_provenance": "Definition copied from the named root tier1_themes.py; no helper source execution.",
                  "corpora": {k: {n: m[n] for n in ("characters", "bigrams", "alphabet", "floor")} for k, m in models.items()},
                  "effective_gray_books": len(gray_books), "effective_base5_books": len(base_books),
                  "gray_score_cases": len(gray_cases), "base5_diagnostic_cases": len(base_cases),
                  "success_rule": "SIGNAL only if add-one whole Gray-menu tail <=.01 and actual Gray menu max exceeds ordinary-base5 menu max. Base5 improvement is a conjunctive gate; it is not a separate significance route."},
        "observed": {"gray_best": case_summary(gray_best), "ordinary_base5_best": case_summary(base_best),
                     "gray_minus_base5": gain, "gray_top5": [case_summary(x) for x in sorted(gray_scored, key=lambda x: x[0], reverse=True)[:5]],
                     "best_previews_first96_bytes": previews,
                     "best_printable_fraction_descriptive_only": printable / output_chars},
        "null": {"type": "One common random permutation of all 83 labels per trial, applied to all nine trimmed bodies and every candidate in both menus.",
                 "preserves": "Equality patterns, adjacent inequality, body lengths, label-frequency multiset and cross-message equality; no independent candidate assumptions.",
                 "seed": SEED, "trials": TRIALS, "gray_menu_exceedances": exceed,
                 "add_one_menu_p": p, "gray_menu_max_min": min(x["gray_menu_max"] for x in null),
                 "gray_menu_max_max": max(x["gray_menu_max"] for x in null),
                 "gray_menu_max_mean": math.fsum(x["gray_menu_max"] for x in null) / TRIALS,
                 "gain_diagnostic_exceedances": sum(x["gray_minus_base5"] >= gain for x in null),
                 "gain_diagnostic_not_an_additional_p_claim": True},
        "numerical_line": f"A19 {status}: {len(gray_books)} Gray books x2 corpora; max {gray_best[0]:.9f}, base5 {base_best[0]:.9f}, gain {gain:.9f}; {exceed}/{TRIALS} null exceedances, p={p:.3f}; header16, {output_chars} body labels.",
        "implementation_checks": checks,
        "limitations": ["All nine messages and these corpora were used previously; this is exploratory, not held out or a solution.",
                        "Only length-3 standard reflected quinary order, D4 glyph maps and offsets 0/32 are screened. No exclusion of other Gray conventions, symbol keys, digit-position orders, stream direction, numeric mechanisms or languages.",
                        "The empirical tail has resolution 1/200. This local menu correction does not correct the accumulated research program.",
                        "ASCII compactness and printable fraction are inherent mapping properties and are not evidence of language or author intent.",
                        "The two Kalevala bigram models are limited corpus proxies; no dictionary strings, arbitrary offset search or optimized substitution were used."],
        "elapsed_seconds": time.monotonic() - started,
    }
    dump(out / "RESULT.json", result)
    generated_receipts = {p.name: receipt(p) for p in (generated / "NULL.json", generated / "gray_table.json", generated / "books.json")}
    dump(out / "INPUTS.json", {"idea": "A19", "inputs": input_receipts,
        "owned_paths": [str(Path(__file__).resolve()), str(out)],
        "generated": generated_receipts, "script": receipt(Path(__file__).resolve()),
        "dependencies": "Python 3 standard library only; primary mathematical definition recorded in RESULT.json. No downloaded executable source.",
        "seed": SEED, "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(result["numerical_line"])
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
