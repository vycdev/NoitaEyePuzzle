"""A08/A18 Tier1: direct current translation order and key/name initials.

Static CSV parsing only. The finite menu is raw declaration order for the full
table and five source-key namespaces, with leading offsets0/1. No sorting,
arbitrary windows, whole-name language scoring, or game code execution.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
MAIN_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
DEFAULT_TRANSLATIONS = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita\data\translations\common.csv")
PREFIXES = ("action_", "mat_", "animal_", "perk_", "item_", "biome_")


def digest(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def letters(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if "a" <= c <= "z")


def initial(text: str) -> int:
    text = letters(text)
    if not text:
        raise ValueError("selected entry has no Latin-normalizable initial")
    return ord(text[0]) - 97


def corpus_weights(text: str) -> tuple[list[float], dict]:
    normalized = letters(text)
    a = [ord(c) - 97 for c in normalized]
    unigram = Counter(a)
    bigram = Counter(zip(a, a[1:]))
    outgoing = Counter(x for x, y in zip(a, a[1:]))
    p = [(unigram[i] + .5) / (len(a) + 13) for i in range(26)]
    weights = [math.log((bigram[i, j] + .5) / (outgoing[i] + 13) / p[j])
               for i in range(26) for j in range(26)]
    return weights, {"normalized_letters": len(a), "normalized_sha256": hashlib.sha256(normalized.encode()).hexdigest(),
                     "normalization": "NFKD lowercase, retain ASCII a..z only", "smoothing": ".5 per symbol/bigram"}


def declarations(path: Path) -> tuple[dict[str, list[dict]], dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header = rows[0]
    en = header.index("en")
    fi = header.index("fi") if "fi" in header else None
    records = []
    for csv_row, row in enumerate(rows[1:], 2):
        if not row or not row[0].strip():
            continue
        records.append({"csv_row": csv_row, "key": row[0].strip(),
                        "English": row[en].strip() if len(row) > en else "",
                        "Finnish": row[fi].strip() if fi is not None and len(row) > fi else None})
    lists = {"all declarations": records}
    lists.update({prefix: [r for r in records if r["key"].startswith(prefix)] for prefix in PREFIXES})
    keys = Counter(r["key"] for r in records)
    return lists, {"header_languages": [x for x in header[1:12] if x],
                   "csv_data_rows": len(rows) - 1, "named_declarations": len(records),
                   "distinct_keys": len(keys), "duplicate_key_extra_rows": sum(v - 1 for v in keys.values()),
                   "duplicate_policy": "retain every literal declaration row in its file order; runtime duplicate resolution not assumed",
                   "Finnish_column_present": fi is not None, "list_counts": {k: len(v) for k, v in lists.items()}}


def recipes(lists: dict[str, list[dict]]) -> tuple[list[dict], list[dict], list[dict]]:
    maps, pairs, skipped = [], [], []
    for name, records in lists.items():
        for offset in (0, 1):
            if len(records) < 83 + offset:
                skipped.append({"list": name, "offset": offset, "reason": "fewer than83+offset declarations; no invented wrap"})
                continue
            chosen = records[offset:offset + 83]
            suffix = [r["key"].partition("_")[2] or r["key"] for r in chosen]
            layer_strings = {"full key": [r["key"] for r in chosen], "suffix key": suffix,
                             "English name": [r["English"] for r in chosen]}
            if all(r["Finnish"] is not None for r in chosen):
                layer_strings["Finnish name"] = [r["Finnish"] for r in chosen]
            layers = {}
            for layer, strings in layer_strings.items():
                try:
                    chars = tuple(initial(s) for s in strings)
                except ValueError:
                    skipped.append({"list": name, "offset": offset, "layer": layer, "reason": "missing usable initial; no fallback letter"})
                    continue
                entry = {"list": name, "offset": offset, "layer": layer, "list_count": len(records),
                         "csv_rows": [r["csv_row"] for r in chosen], "chars": chars,
                         "distinct_initials": len(set(chars)), "natural_language_eligible": len(set(chars)) > 1}
                layers[layer] = len(maps)
                maps.append(entry)
            for display in ("English name", "Finnish name"):
                if display in layers:
                    for key in ("full key", "suffix key"):
                        if key in layers:
                            pairs.append({"list": name, "offset": offset, "key_layer": key, "display_layer": display,
                                          "key_map": layers[key], "display_map": layers[display]})
    return maps, pairs, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--translations", type=Path, default=DEFAULT_TRANSLATIONS)
    parser.add_argument("--trials", type=int, default=199)
    parser.add_argument("--seed", type=int, default=202610100818)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_translation_codebook_20261010")
    args = parser.parse_args()
    start = time.monotonic()
    args.output.mkdir(parents=True, exist_ok=True)
    gen = args.output / "generated"
    gen.mkdir(exist_ok=True)
    # Read only exact named files. Ledger/map reads check earlier scope, not truth.
    paths = [args.translations, ROOT / "data/derived/messages.json", ROOT / "data/research-map.json",
             MAIN_ROOT / "notes/IDEAS.md", MAIN_ROOT / "scripts/tier1_game_codebooks.py",
             ROOT / "data/reference_texts/kalevala_english_pg5186.txt", ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"]
    inputs = [digest(p) for p in paths]
    ledger = (MAIN_ROOT / "notes/IDEAS.md").read_text("utf-8")
    assert "A08" in ledger and "A18" in ledger
    research_map = json.loads((ROOT / "data/research-map.json").read_text("utf-8"))
    lists, metadata = declarations(args.translations)
    maps, pairs, skipped = recipes(lists)
    messages_doc = json.loads((ROOT / "data/derived/messages.json").read_text("utf-8"))["messages"]
    messages = [m["values"] for m in messages_doc.values()]
    edges = Counter()
    for m in messages:
        assert all(0 <= v < 83 for v in m)
        edges.update(zip(m, m[1:]))
    weighted_edges = [(x, y, n) for (x, y), n in edges.items()]
    total_edges = sum(edges.values())
    corpus_meta, weights = {}, {}
    for language, filename in (("English", "kalevala_english_pg5186.txt"), ("Finnish", "kalevala_finnish_pg7000.txt")):
        weights[language], corpus_meta[language] = corpus_weights((ROOT / "data/reference_texts" / filename).read_text("utf-8-sig"))
    langs = list(weights)
    eligible = [i for i, m in enumerate(maps) if m["natural_language_eligible"]]
    assert eligible and all(len(m["chars"]) == 83 for m in maps)

    def score(chars: list[int], w: list[float]) -> float:
        return sum(n * w[chars[x] * 26 + chars[y]] for x, y, n in weighted_edges) / total_edges

    def evaluate(perm: list[int]):
        scores = [[score([m["chars"][i] for i in perm], weights[l]) for l in langs] for m in maps]
        best_language = max((scores[i][j], i, j) for i in eligible for j in range(len(langs)))
        contrasts = [(abs(scores[p["display_map"]][j] - scores[p["key_map"]][j]), k, j,
                      scores[p["display_map"]][j] - scores[p["key_map"]][j])
                     for k, p in enumerate(pairs) for j in range(len(langs))]
        best_contrast = max(contrasts)
        return best_language, best_contrast, scores

    identity = list(range(83))
    actual_language, actual_contrast, actual_scores = evaluate(identity)
    # Implementation check: aggregate edge score equals literal message score.
    sample = maps[eligible[0]]["chars"]
    literal = sum(weights[langs[0]][sample[a] * 26 + sample[b]] for m in messages for a, b in zip(m, m[1:])) / total_edges
    assert abs(literal - actual_scores[eligible[0]][0]) < 1e-10
    rng = random.Random(args.seed)
    language_null, contrast_null = [], []
    for k in range(args.trials):
        perm = identity.copy()
        rng.shuffle(perm)
        language, contrast, _ = evaluate(perm)
        language_null.append(language[0])
        contrast_null.append(contrast[0])
        if (k + 1) % 50 == 0:
            print(f"Translation codebook controls {k + 1}/{args.trials}", flush=True)
    p_language = (1 + sum(x >= actual_language[0] - 1e-12 for x in language_null)) / (args.trials + 1)
    p_contrast = (1 + sum(x >= actual_contrast[0] - 1e-12 for x in contrast_null)) / (args.trials + 1)
    combined_p = min(1.0, 2 * min(p_language, p_contrast))
    statistical_status = "SIGNAL" if combined_p <= .01 else "NOTHING"
    top = []
    ranked = sorted(((actual_scores[i][j], i, j) for i in eligible for j in range(len(langs))), reverse=True)
    for value, i, j in ranked[:8]:
        m = maps[i]
        top.append({k: m[k] for k in ("list", "offset", "layer", "list_count", "distinct_initials")} |
                   {"corpus": langs[j], "score": value,
                    "initials_preview_first_two_messages": ["".join(chr(m["chars"][v] + 97) for v in a[:48]) for a in messages[:2]]})
    p = pairs[actual_contrast[1]]
    contrast_top = ({k: p[k] for k in ("list", "offset", "key_layer", "display_layer")} |
                   {"corpus": langs[actual_contrast[2]], "absolute_log_lift_difference": actual_contrast[0],
                    "display_minus_key": actual_contrast[3]})
    generated_maps = [{k: v for k, v in m.items() if k != "chars"} |
                      {"initial_vector": "".join(chr(v + 97) for v in m["chars"])} for m in maps]
    write(gen / "CODEBOOKS.json", {"maps": generated_maps, "paired_contrasts": pairs, "skipped": skipped})
    write(gen / "NULL.json", {"language_maxima": language_null, "contrast_maxima": contrast_null})
    result = {"ideas": ["A08", "A18"], "tier": 1, "date": "2026-10-10", "statistical_status": statistical_status,
              "current_source": inputs[0] | {"mtime_utc": datetime.fromtimestamp(args.translations.stat().st_mtime, timezone.utc).isoformat(),
                                             "provenance": "Current local-install CSV only; no authenticated build version or October localization provenance."},
              "source_order": metadata,
              "duplicate_check": "Root IDEAS marks A08/A18 planned. S04 used historical WAK declarations without localization values. This screen uses current common.csv order/initials only; no CRC rerun or sorting/offset family extension.",
              "A08": {"tested_mapping_status": "SIGNAL" if min(1.0, 2 * p_language) <= .01 else "NOTHING", "actual_max_bigram_log_lift": actual_language[0],
                      "whole_menu_tail": p_language, "top": top,
                      "intended_source_mapping_status": "UNCLEAR: no source instruction selects exactly83slots or establishes this translation table's relevance."},
              "A18": {"English_contrast_status": "SIGNAL" if min(1.0, 2 * p_contrast) <= .01 else "NOTHING",
                      "whole_menu_absolute_contrast_tail": p_contrast, "top_contrast": contrast_top,
                      "Finnish_display_layer_status": "TESTED" if metadata["Finnish_column_present"] else "UNCLEAR: no Finnish column in this source."},
              "menu": {"declaration_lists": list(lists), "source_leading_offsets": [0, 1], "scored_layers": sorted({m["layer"] for m in maps}),
                       "mapping_recipes": len(maps), "nonconstant_language_mapping_recipes": len(eligible),
                       "distinct_initial_vectors": len({m["chars"] for m in maps}), "corpus_models": langs,
                       "language_score_cases": len(eligible) * len(langs), "paired_contrast_cases": len(pairs) * len(langs),
                       "constant_vectors": "Retained as diagnostics/paired baselines, excluded from natural-language max because one repeatedletter cannot be ordinary text.",
                       "whole_names_scored": False, "skipped": skipped},
              "message_scope": {"all_nine_already_exposed": True, "message_count": len(messages), "labels_including_prefixes": sum(map(len, messages)),
                                "pair_occurrences": total_edges, "distinct_pairs": len(edges), "fresh_holdout": False},
              "corpora": corpus_meta,
              "null": {"trials": args.trials, "seed": args.seed, "rule": "One common uniform permutation of0..82 labels across all nine complete canonical messages; same full recipe/score menu for each control.",
                       "language_exceedances": sum(x >= actual_language[0] - 1e-12 for x in language_null),
                       "contrast_exceedances": sum(x >= actual_contrast[0] - 1e-12 for x in contrast_null),
                       "language_null_mean": sum(language_null) / args.trials, "contrast_null_mean": sum(contrast_null) / args.trials,
                       "combined_two_metric_bonferroni_tail": combined_p, "promotion_rule": "Combined two-metric tail<=.01; finite exploratory lead only."},
              "limitations": ["Tier1 bounded direct-order screen; no cipher-family exclusion or recovered plaintext.",
                              "Two leading declaration offsets0/1 only; no source supplies a uniquely intended83entry selection. Larger windows, nonlinear maps and runtime registration orders remain untested.",
                              "No Finnish translation column; Finnish corpus scoring is not Finnish displayed-name scoring.",
                              "Duplicate declaration rows preserved. Runtime override order and first/last-key deduplication not asserted.",
                              "Bigram log-lift is an exploratory language heuristic. Full displayed names being words is not counted as evidence.",
                              "Current translation data may postdate the Eyes; a current-order result cannot authenticate historical chronology."],
              "numerical_line": f"A08/A18 {statistical_status}: {len(maps)}recipes; language max={actual_language[0]:.6f}, p={p_language:.3f}; contrast max={actual_contrast[0]:.6f}, p={p_contrast:.3f}; combined={combined_p:.3f} ({args.trials}controls); Finnish layer UNCLEAR.",
              "elapsed_seconds": time.monotonic() - start}
    write(args.output / "RESULT.json", result)
    write(args.output / "INPUTS.json", {"owned_paths": ["scripts/tier1_translation_codebook.py", "results/tier1_translation_codebook_20261010/**"],
                                       "exact_input_allowlist": inputs, "script": digest(Path(__file__).resolve()),
                                       "generated": [digest(gen / "CODEBOOKS.json"), digest(gen / "NULL.json")],
                                       "regeneration": f'python scripts/tier1_translation_codebook.py --translations "{args.translations}" --trials {args.trials} --seed {args.seed}',
                                       "dependencies": "Python3.12 stdlib only; separately entitled local current translationCSV", "implementation_checks": "All selected83entry initial vectors valid; aggregate weighted-edge score agrees with literal message sum.",
                                       "game_or_third_party_code_executed": False, "private_or_reserved_inputs_accessed": False,
                                       "freeze_review_or_research_map_edits": False})
    print(result["numerical_line"], flush=True)


if __name__ == "__main__":
    main()
