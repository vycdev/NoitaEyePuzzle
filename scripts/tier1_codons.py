"""A21 Tier 1: fixed direction/base codon stop screens, Python stdlib only.

Exact local inputs: own derived/messages.json, root notes/IDEAS.md and map.
NCBI standard code 1 is static source data, not executable source.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
HEADER = 16
MIN_CODONS_PER_BODY = 20
TRIALS = 199
SEEDS = {"mask_conditioned": 202610100021, "ordinary_common_label": 202610110021}
NCBI_AAS = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
NCBI_BASE_ORDER = "TCAG"
SOURCE = {
    "title": "NCBI The Genetic Codes: 1. The Standard Code (transl_table=1)",
    "url": "https://www.ncbi.nlm.nih.gov/Taxonomy/Utils/wprintgc.cgi#SG1",
    "page_last_update": "2024-09-23", "accessed": "2026-10-10",
    "scope": "Source-fixed stop assignments only; T and RNA U are equivalent renamings here. No protein spelling, corpus, dictionary or biological inference.",
}


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def digits(value: int) -> tuple[int, int, int]:
    return value // 25, value // 5 % 5, value % 5


def zero_mask(value: int) -> tuple[bool, bool, bool]:
    return tuple(d == 0 for d in digits(value))


def packed(word) -> int:
    return 25 * word[0] + 5 * word[1] + word[2]


def genetic_assignments() -> tuple[list[dict], dict]:
    codons = ["".join(c) for c in itertools.product(NCBI_BASE_ORDER, repeat=3)]
    assert len(NCBI_AAS) == len(codons) == 64
    table = dict(zip(codons, NCBI_AAS))
    stop_codons = {c for c, aa in table.items() if aa == "*"}
    assert stop_codons == {"TAA", "TAG", "TGA"}
    assignments = []
    for i, bases in enumerate(itertools.permutations("ACGT")):
        base_to_digit = {base: d for d, base in enumerate(bases, 1)}
        stop_set = frozenset(packed([base_to_digit[b] for b in c]) for c in stop_codons)
        assignments.append({"id": i, "directions_1_2_3_4": "".join(bases), "stops": stop_set})
    assert len(assignments) == len({a["directions_1_2_3_4"] for a in assignments}) == 24
    assert len({a["stops"] for a in assignments}) == 24
    # Literal biological strings versus integer stop masks over all 64 nonzero triples.
    for assignment in assignments:
        bases = assignment["directions_1_2_3_4"]
        for word in itertools.product(range(1, 5), repeat=3):
            literal = "".join(bases[d - 1] for d in word)
            assert (packed(word) in assignment["stops"]) == (table[literal] == "*")
    return assignments, table


def input_plans(data: dict) -> tuple[dict, dict]:
    assert data["orientation_labels"] == ["center", "up", "right", "down", "left"]
    plans, metadata = {}, {}
    for name, message in data["messages"].items():
        values, trigrams = message["values"], message["trigrams"]
        assert len(values) == len(trigrams)
        assert all(0 <= v < 83 for v in values)
        retained = trigrams[HEADER:]
        canonical, physical = [], []
        for trigram in retained:
            value = trigram["value"]
            assert trigram["digits"] == list(digits(value))
            for digit_pos, coordinate in enumerate(trigram["coordinates"]):
                slot = (value, digit_pos)
                canonical.append(slot)
                physical.append((tuple(coordinate), slot))
        assert len(set(c for c, _ in physical)) == len(physical) == 3 * (len(values) - HEADER)
        physical.sort(key=lambda x: x[0])
        glyphs = {(g["row"], g["col"]): g["orientation"] for g in message["glyphs"]}
        assert all(glyphs[c] == digits(v)[d] for c, (v, d) in physical)
        plans[name] = {"canonical": canonical, "physical_raster": [slot for _, slot in physical]}
        metadata[name] = {"original_labels": len(values), "trimmed_labels": len(values) - HEADER,
                          "retained_glyphs": len(canonical),
                          "centre_glyphs": sum(digits(v)[d] == 0 for v, d in canonical)}
    assert len(plans) == 9
    return plans, metadata


def segments(stream: list[int], rule: str) -> list[list[int]]:
    if rule == "ignore":
        return [[d for d in stream if d]]
    assert rule == "separator"
    result, current = [], []
    for d in stream:
        if d:
            current.append(d)
        else:
            if current:
                result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def codon_segments(parts: list[list[int]], phase: int) -> tuple[list[list[int]], int]:
    complete, discarded = [], 0
    for part in parts:
        shifted = part[phase:]
        discarded += min(phase, len(part)) + len(shifted) % 3
        words = [packed(shifted[i:i + 3]) for i in range(0, len(shifted) - 2, 3)]
        if words:
            complete.append(words)
    return complete, discarded


def framing_cases(plans: dict, permutation: list[int]) -> list[dict]:
    mapped = [digits(permutation[v]) for v in range(83)]
    cases = []
    for traversal in ("canonical", "physical_raster"):
        streams = {name: [mapped[v][d] for v, d in body[traversal]] for name, body in plans.items()}
        for direction in ("forward", "reverse"):
            directed = streams if direction == "forward" else {n: s[::-1] for n, s in streams.items()}
            for rule in ("ignore", "separator"):
                parts = {name: segments(stream, rule) for name, stream in directed.items()}
                for phase in (0, 1, 2):
                    bodies, discarded, counts = {}, {}, {}
                    for name, body_parts in parts.items():
                        bodies[name], discarded[name] = codon_segments(body_parts, phase)
                        counts[name] = sum(map(len, bodies[name]))
                    cases.append({"traversal": traversal, "direction": direction, "centre_rule": rule,
                                  "phase": phase, "bodies": bodies, "discarded_bases": discarded,
                                  "counts": counts, "eligible": min(counts.values()) >= MIN_CODONS_PER_BODY})
    assert len(cases) == 24
    return cases


def longest_run(parts: list[list[int]], stops: frozenset) -> int:
    longest = 0
    for part in parts:
        run = 0
        for codon in part:
            if codon in stops:
                run = 0
            else:
                run += 1
                if run > longest:
                    longest = run
    return longest


def details(frame: dict, assignment: dict) -> dict:
    stops = assignment["stops"]
    per_body = {}
    for name, parts in frame["bodies"].items():
        n = frame["counts"][name]
        stop_count = sum(c in stops for part in parts for c in part)
        per_body[name] = {"codons": n, "stops": stop_count, "stop_fraction": stop_count / n,
                          "longest_stop_free_codons": longest_run(parts, stops),
                          "nonempty_codon_segments": len(parts),
                          "discarded_phase_or_partial_bases": frame["discarded_bases"][name]}
    total_codons = sum(d["codons"] for d in per_body.values())
    total_stops = sum(d["stops"] for d in per_body.values())
    return {"traversal": frame["traversal"], "direction": frame["direction"],
            "centre_rule": frame["centre_rule"], "phase": frame["phase"],
            "assignment": assignment["directions_1_2_3_4"], "stop_direction_words": sorted(stops),
            "codons": total_codons, "stops": total_stops, "stop_fraction": total_stops / total_codons,
            "longest_stop_free_codons": max(d["longest_stop_free_codons"] for d in per_body.values()),
            "per_body": per_body}


def evaluate(frames: list[dict], assignments: list[dict], keep_details=False) -> dict:
    best_stops = None
    best_orf = None
    eligible = 0
    for frame in frames:
        if not frame["eligible"]:
            continue
        eligible += len(assignments)
        counts = Counter(c for parts in frame["bodies"].values() for part in parts for c in part)
        total = sum(counts.values())
        for assignment in assignments:
            stop_count = sum(counts[s] for s in assignment["stops"])
            run = max(longest_run(parts, assignment["stops"]) for parts in frame["bodies"].values())
            if best_stops is None or stop_count * best_stops[1] < best_stops[0] * total:
                best_stops = (stop_count, total, frame, assignment)
            if best_orf is None or run > best_orf[0]:
                best_orf = (run, frame, assignment)
    assert eligible > 0
    answer = {"min_stop_count": best_stops[0], "min_stop_denominator": best_stops[1],
              "min_stop_fraction": best_stops[0] / best_stops[1],
              "max_stop_free_run": best_orf[0], "eligible_menu_cases": eligible}
    if keep_details:
        answer["minimum_stop_details"] = details(best_stops[2], best_stops[3])
        answer["longest_run_details"] = details(best_orf[1], best_orf[2])
        assert answer["minimum_stop_details"]["stops"] == best_stops[0]
        assert answer["longest_run_details"]["longest_stop_free_codons"] == best_orf[0]
    return answer


def permutation_draw(rng: random.Random, kind: str, strata: dict) -> list[int]:
    permutation = list(range(83))
    if kind == "ordinary_common_label":
        rng.shuffle(permutation)
    else:
        for members in strata.values():
            shuffled = members.copy()
            rng.shuffle(shuffled)
            for source, target in zip(members, shuffled):
                permutation[source] = target
        assert all(zero_mask(v) == zero_mask(permutation[v]) for v in range(83))
    assert sorted(permutation) == list(range(83))
    return permutation


def null_summary(rows: list[dict], observed: dict) -> dict:
    stop_exceed = sum(r["min_stop_count"] * observed["min_stop_denominator"] <=
                      observed["min_stop_count"] * r["min_stop_denominator"] for r in rows)
    run_exceed = sum(r["max_stop_free_run"] >= observed["max_stop_free_run"] for r in rows)
    stop_p, run_p = (stop_exceed + 1) / (TRIALS + 1), (run_exceed + 1) / (TRIALS + 1)
    return {"trials": len(rows), "min_stop_exceedances": stop_exceed, "max_run_exceedances": run_exceed,
            "min_stop_menu_p": stop_p, "max_run_menu_p": run_p,
            "two_metric_corrected_min_stop_p": min(1.0, 2 * stop_p),
            "two_metric_corrected_max_run_p": min(1.0, 2 * run_p),
            "min_stop_fraction_range": [min(r["min_stop_fraction"] for r in rows), max(r["min_stop_fraction"] for r in rows)],
            "max_run_range": [min(r["max_stop_free_run"] for r in rows), max(r["max_stop_free_run"] for r in rows)],
            "eligible_menu_cases_range": [min(r["eligible_menu_cases"] for r in rows), max(r["eligible_menu_cases"] for r in rows)]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_codons_20261010")
    args = parser.parse_args()
    out = args.output.resolve()
    assert out == (ROOT / "results/tier1_codons_20261010").resolve()
    started = time.monotonic()
    paths = {"messages": ROOT / "data/derived/messages.json",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md",
             "research_map": args.root_inputs / "data/research-map.json"}
    input_receipts = {n: receipt(p) for n, p in paths.items()}
    import re
    duplicate_pattern = re.compile(r"\b(?:codons?|DNA|RNA|genetic)\b", re.I)
    duplicate_check = {n: [line.strip() for line in paths[n].read_text(encoding="utf-8").splitlines()
                            if duplicate_pattern.search(line)] for n in ("idea_ledger", "research_map")}
    data = json.loads(paths["messages"].read_text(encoding="utf-8"))
    plans, input_meta = input_plans(data)
    assignments, table = genetic_assignments()
    strata = defaultdict(list)
    for v in range(83):
        strata[zero_mask(v)].append(v)
    identity = list(range(83))
    actual_frames = framing_cases(plans, identity)
    observed = evaluate(actual_frames, assignments, True)
    actual_eligibility = [{"traversal": f["traversal"], "direction": f["direction"],
                         "centre_rule": f["centre_rule"], "phase": f["phase"],
                         "codons_per_body": f["counts"], "eligible": f["eligible"]} for f in actual_frames]
    nulls = {}
    for kind, seed in SEEDS.items():
        rng = random.Random(seed)
        rows = []
        for _ in range(TRIALS):
            permutation = permutation_draw(rng, kind, strata)
            frames = framing_cases(plans, permutation)
            if kind == "mask_conditioned":
                assert all(f["counts"] == a["counts"] and f["discarded_bases"] == a["discarded_bases"]
                           for f, a in zip(frames, actual_frames))
            rows.append(evaluate(frames, assignments))
        nulls[kind] = rows
        print(kind, "done", flush=True)
    summaries = {kind: null_summary(rows, observed) for kind, rows in nulls.items()}
    qualifying = []
    for metric in ("min_stop", "max_run"):
        key = "two_metric_corrected_" + metric + "_p"
        if all(summary[key] <= 0.01 for summary in summaries.values()):
            qualifying.append(metric)
    status = "SIGNAL" if qualifying else "NOTHING"
    mask, ordinary = summaries["mask_conditioned"], summaries["ordinary_common_label"]
    numerical_line = (f"A21 {status}: {observed['eligible_menu_cases']}/576 eligible cases; min stops "
        f"{observed['min_stop_count']}/{observed['min_stop_denominator']}={observed['min_stop_fraction']:.6f}, "
        f"longest {observed['max_stop_free_run']} codons; corrected p(mask,ordinary) stops="
        f"({mask['two_metric_corrected_min_stop_p']:.3f},{ordinary['two_metric_corrected_min_stop_p']:.3f}), "
        f"run=({mask['two_metric_corrected_max_run_p']:.3f},{ordinary['two_metric_corrected_max_run_p']:.3f});199 each.")
    generated = out / "generated"
    dump(generated / "NULL.json", {"seeds": SEEDS, "nulls": nulls})
    dump(generated / "standard_code1.json", {"source": SOURCE, "table": table})
    result = {
        "idea": "A21", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "A common fixed direction-to-base assignment and codon frame has unusually few stops or long stop-free stretches.",
        "source": SOURCE, "standard_code_stop_codons": ["TAA", "TAG", "TGA"],
        "duplicate_check": duplicate_check, "input_metadata": input_meta,
        "settings": {"trim_first_labels_per_message": HEADER, "all_nine_messages_reused": True,
                     "base_assignments": "24 permutations of A,C,G,T over up/right/down/left (digits1/2/3/4)",
                     "RNA_variant": "U instead of T is identical for these metrics; not a second independent candidate.",
                     "traversals": {"canonical": "Retained canonical trigrams, their listed digit order and leading zero preserved.",
                                    "physical_raster": "Retained glyph coordinates sorted by row, then column. Header glyphs removed by trigram membership before raster traversal."},
                     "directions": ["forward", "reverse"], "common_codon_phases": [0, 1, 2],
                     "centre_rules": {"ignore": "Delete centre digits then read continuous codons in each body.",
                                      "separator": "Centres split each body into nonzero segments; common phase resets at every segment."},
                     "partial_frame_handling": "Discard fewer than three remaining bases; no partial segment earns a stop-free codon.",
                     "minimum_complete_codons_every_body": MIN_CODONS_PER_BODY,
                     "nominal_menu_cases": 576, "effective_distinct_stop_masks": len({a["stops"] for a in assignments}),
                     "actual_eligibility": actual_eligibility,
                     "metric_1": "Minimum total stop fraction over complete codons of all nine bodies, over the entire eligible menu.",
                     "metric_2": "Maximum contiguous stop-free codon run in any body/segment, over the same entire eligible menu. Centres interrupt runs in separator mode; no initiating ATG is required, so this is not a biological ORF.",
                     "success_rule": "The same metric must have two-metric-corrected empirical p<=.01 under BOTH nulls. Mask-conditioned failure defeats a lead regardless of the ordinary baseline."},
        "observed": observed, "nulls": summaries, "qualifying_metrics": qualifying,
        "null_definition": {"common": "One label bijection used consistently in all nine bodies and every candidate per trial. All relabeled values remain in0..82; each trial recomputes the complete menu and eligibility.",
                            "mask_conditioned_primary": "Permute labels only within identical three-slot zero masks. Preserves every centre position, separator length, partial-frame loss, eligible count, equality pattern, frequency multiset and the original83-label constraint.",
                            "ordinary_baseline": "Uniform common permutation of all83 labels. Preserves equality patterns and original83-label constraint; allows centre-slot locations and candidate eligibility to vary.",
                            "zero_mask_strata_sizes": {"".join("0" if b else "x" for b in k): len(v) for k, v in strata.items()},
                            "seeds": SEEDS, "tail": "Add-one (exceedances+1)/200, min-stop tails compared with exact integer cross-products; ties count as exceedances.",
                            "multiplicity": "Each tail uses its whole-menu optimum; multiply each of the two metric tails by2 (Bonferroni). Both nulls are conjunctive requirements, never chosen by smaller p."},
        "implementation_checks": {"NCBI_table64_and_stop_set": "64/64; exactly TAA/TAG/TGA",
                                  "literal_vs_integer_stop_masks": "24 assignments x64 direction triples agree",
                                  "trigram_digits_and_glyph_coordinates": "All retained slots agree with derived physical glyph orientations; no duplicate retained coordinates.",
                                  "mask_null_invariants": "Every draw preserves all83 zero masks and every framing's codon counts/discarded bases.",
                                  "selected_metric_vs_per_body_detail": "Stop totals and longest runs agree.",
                                  "scope": "Implementation checks only; Tier1, no independent review or genetic claim."},
        "numerical_line": numerical_line,
        "limitations": ["All nine inputs and their known structure are reused. This is exploratory and does not identify plaintext, a biological sequence or author intent.",
                        "Fixed standard table1, two traversals, two centre rules, common phases0/1/2 and two directions only; no genetic-code variants, protein dictionary or fitted amino-acid alphabet.",
                        "A long stop-free segment is only a run statistic; biological start/end/translation requirements were not tested.",
                        "A raw label-domain bias or short/partial centre-separated frame cannot be promoted without the conditioned control and20 complete codons in every body.",
                        "Two local metrics and the current menu are corrected; the accumulated research program is not. Each null tail has1/200 resolution."],
        "elapsed_seconds": time.monotonic() - started,
    }
    dump(out / "RESULT.json", result)
    dump(out / "INPUTS.json", {"idea": "A21", "inputs": input_receipts,
        "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__).resolve()),
        "generated": {p.name: receipt(p) for p in (generated / "NULL.json", generated / "standard_code1.json")},
        "dependencies": "Python3 standard library only; NCBI fixed table data included in script.", "seeds": SEEDS,
        "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(numerical_line)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
