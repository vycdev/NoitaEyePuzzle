#!/usr/bin/env python3
"""A56 Tier1: fixed move-to-front rank decode before exact cyclic-BWT validity.

Exact packet/ledger/map/A54 helpers+receipts only. AST guard executes named
helper definitions, not A54 imports/main or any downloaded source. Stdlib.
"""

from __future__ import annotations

import argparse
import ast
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import time


ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
TRIALS = 999
SEED = 202610100056
HEADER = 16
HELPERS = ("canonical_rotation", "cyclic_bwt", "stable_lf", "lf_cycles", "check_column", "fixtures")


def receipt(path: Path) -> dict:
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def guarded_A54(path: Path, expected_sha: str) -> dict:
    assert receipt(path)["sha256"] == expected_sha, "A54 helper differs from its integrated receipt"
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in HELPERS]
    assert tuple(node.name for node in definitions) == HELPERS
    allowed = set(HELPERS) | {"min", "range", "len", "sorted", "bytes", "tuple", "Counter", "set", "sum", "list", "any", "all", "zip", "enumerate", "str", "product", "lru_cache"}
    for node in definitions:
        for part in ast.walk(node):
            assert not isinstance(part, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
            if isinstance(part, ast.Call) and isinstance(part.func, ast.Name):
                assert part.func.id in allowed, part.func.id
            if isinstance(part, ast.Attribute):
                assert not part.attr.startswith("__")
        if node.decorator_list:
            assert node.name == "cyclic_bwt" and len(node.decorator_list) == 1
            decorator = node.decorator_list[0]
            assert isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name) and decorator.func.id == "lru_cache"
    namespace = {"Counter": Counter, "lru_cache": lru_cache, "hashlib": hashlib, "product": product}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), namespace)
    return {name: namespace[name] for name in HELPERS}


def mtf_decode(ranks, initial) -> bytes:
    context = list(initial)
    assert len(context) == len(set(context))
    result = []
    for rank in ranks:
        assert isinstance(rank, int) and 0 <= rank < len(context)
        symbol = context.pop(rank)
        context.insert(0, symbol)
        result.append(symbol)
    return bytes(result)


def mtf_encode(symbols, initial) -> tuple[int, ...]:
    context = list(initial)
    result = []
    for symbol in symbols:
        rank = context.index(symbol)
        result.append(rank)
        context.insert(0, context.pop(rank))
    return tuple(result)


def fixtures(helpers: dict) -> dict:
    old_checks = helpers["fixtures"]()
    # Published SRC124 AlgorithmM example: ordered(a,b,c,r), L=caraab.
    initial = (0, 1, 2, 3)
    column = bytes((2, 0, 3, 0, 0, 1))
    expected_ranks = (2, 1, 3, 1, 0, 3)
    assert mtf_encode(column, initial) == expected_ranks
    assert mtf_decode(expected_ranks, initial) == column
    reset_frame = (2, 1)
    fresh = mtf_decode(reset_frame, initial)
    assert fresh == bytes((2, 0))
    assert mtf_decode(reset_frame, initial) + mtf_decode(reset_frame, initial) == bytes((2, 0, 2, 0))
    assert mtf_decode(reset_frame * 2, initial) == bytes((2, 0, 1, 0))
    roundtrips = 0
    pipeline = 0
    for n in range(1, 7):
        for word in product(range(3), repeat=n):
            for starting in ((0, 1, 2), (2, 1, 0)):
                ranks = mtf_encode(word, starting)
                assert mtf_decode(ranks, starting) == bytes(word)
                roundtrips += 1
                bwt = helpers["cyclic_bwt"](bytes(word))
                decoded = mtf_decode(mtf_encode(bwt, starting), starting)
                assert decoded == bwt and helpers["check_column"](decoded)["exact_valid"]
                pipeline += 1
    assert mtf_decode((0, 0, 0), initial) == bytes((0, 0, 0))
    assert mtf_decode((), initial) == b""
    return {"guarded_A54_checks": old_checks,
            "published_MTF_example": {"initial_a_b_c_r": list(initial), "caraab_numeric": list(column),
                                      "ranks": list(expected_ranks), "roundtrip": "exact"},
            "context_reset": "Each fresh[2,1] frame emits[2,0]; concatenation with reset differs from one continued context, checked explicitly",
            "MTF_roundtrips": f"{roundtrips}/2184 three-symbol words length1..6, ascending and descending contexts",
            "BWT_MTF_pipeline": f"{pipeline}/2184 exact BWT->MTF->inverseMTF->A54 validity checks, periodic sources retained",
            "rank_zero_and_empty": "Repeated rank0 retains front symbol; empty input emits nothing",
            "scope": "Implementation/source fixtures before Eye evaluation; no heldout prediction, plaintext or unknown initial-order recovery"}


def menu() -> list[dict]:
    result = []
    for order in ("ascending", "descending"):
        for frame, trim in (("full_canonical_message", 0), ("header16_body", HEADER)):
            for reverse in (False, True):
                result.append({"id": len(result), "initial_alphabet": order,
                               "frame": frame, "trim": trim, "reverse_rank_indices": reverse})
    assert len(result) == 8
    return result


def evaluate(messages: dict, relabel: list[int], cases: list[dict], helpers: dict, retain: bool = False) -> dict:
    winner = None
    summaries = []
    bulk = []
    for candidate in cases:
        initial = tuple(range(83)) if candidate["initial_alphabet"] == "ascending" else tuple(range(82, -1, -1))
        details = {}
        for name, message in messages.items():
            ranks = tuple(relabel[v] for v in message["values"][candidate["trim"]:])
            if candidate["reverse_rank_indices"]:
                ranks = ranks[::-1]
            last = mtf_decode(ranks, initial)
            assert len(last) == len(ranks) and mtf_encode(last, initial) == ranks
            checked = helpers["check_column"](last, retain=retain)
            if retain:
                bulk.append({"candidate_id": candidate["id"], "message": name,
                             "original_rank_labels": list(ranks), "MTF_decoded_last_column": list(last), **checked})
                checked = {k: value for k, value in checked.items() if k not in ("stable_LF_permutation", "components")}
            details[name] = checked
        count = sum(row["exact_valid"] for row in details.values())
        summary = {"candidate": candidate, "valid_messages": count,
                   "valid_message_names": [name for name, row in details.items() if row["exact_valid"]],
                   "single_cycle_valid_messages": sum(row["valid_type"] == "single_cycle" for row in details.values()),
                   "periodic_multicycle_valid_messages": sum(row["valid_type"] == "periodic_multicycle" for row in details.values())}
        if retain:
            summary["per_message"] = details
        summaries.append(summary)
        if winner is None or count > winner["valid_messages"]:
            winner = summary
    result = {"menu_max_valid_messages": winner["valid_messages"], "winning_candidate": winner["candidate"],
              "winning_valid_message_names": winner["valid_message_names"]}
    if retain:
        result["cases"] = summaries
        result["bulk"] = bulk
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    root = args.root_inputs
    out = work / "results/tier1_mtf_bwt_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "idea_ledger": root / "notes/IDEAS.md", "research_map": root / "data/research-map.json",
             "A54_script_guarded": root / "scripts/tier1_bwt.py",
             "A54_result": root / "results/tier1_bwt_20261010/RESULT.json",
             "A54_inputs": root / "results/tier1_bwt_20261010/INPUTS.json"}
    ledger = paths["idea_ledger"].read_text(encoding="utf-8")
    research = json.loads(paths["research_map"].read_text(encoding="utf-8"))
    rows = [line for line in ledger.splitlines() if "A56" in line]
    assert rows, "A56 must be recorded before evaluation"
    old_result = json.loads(paths["A54_result"].read_text(encoding="utf-8"))
    old_inputs = json.loads(paths["A54_inputs"].read_text(encoding="utf-8"))
    duplicate = {"ledger_rows": rows,
                 "exact_MTF_BWT_map_matches": [{k: n[k] for k in ("id", "title", "rule", "limits") if k in n}
                                              for n in research.get("nodes", [])
                                              if "move-to-front" in json.dumps(n).lower() or "mtf+bwt" in json.dumps(n).lower()],
                 "different_LZ_models": [{k: n[k] for k in ("id", "title", "rule") if k in n}
                                          for n in research.get("nodes", [])
                                          if n.get("id") in ("canonical-lzw-pair-exclusion", "canonical-lzw-extension-novelty-calibration")],
                 "raw_A54": {"status": old_result["status"], "numerical_line": old_result["numerical_line"]},
                 "new_twist": "A54 used raw labels asL; this screen first decodes literal move-to-front ranks toL. Greedy LZ extension/reset proofs constrain different dictionary models"}
    helpers = guarded_A54(paths["A54_script_guarded"], old_inputs["script"]["sha256"])
    local_checks = fixtures(helpers)
    print("guarded A54 exhaustive periodic oracle +MTF source/reset/pipeline fixtures passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    assert len(messages) == 9 and all(all(isinstance(v, int) and 0 <= v < 83 for v in m["values"]) for m in messages.values())
    cases = menu()
    actual = evaluate(messages, list(range(83)), cases, helpers, retain=True)
    rng = random.Random(SEED)
    null = []
    for trial in range(TRIALS):
        relabel = list(range(83))
        rng.shuffle(relabel)
        null.append({"trial": trial, **evaluate(messages, relabel, cases, helpers)})
        if (trial + 1) % 100 == 0:
            print(f"null {trial + 1}/{TRIALS}", flush=True)
    exceed = sum(row["menu_max_valid_messages"] >= actual["menu_max_valid_messages"] for row in null)
    p = (exceed + 1) / (TRIALS + 1)
    status = "SIGNAL" if p <= .01 else "NOTHING"
    numeric = (f"A56 {status}:8 fixed MTF+cyclic-BWT settings, max valid{actual['menu_max_valid_messages']}/9; "
               f"{exceed}/{TRIALS} common-rank menu null exceedances,p={p:.3f}; no initial-order/index/sentinel/language fit.")
    print(numeric, flush=True)
    bulk = actual.pop("bulk")
    result = {
        "idea": "A56", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Eye labels0..82 are literal move-to-front ranks of a cyclic-BWT last column",
        "duplicate_check": duplicate,
        "primary_source": {"authors": "M. Burrows and D.J. Wheeler", "title": "A Block-sorting Lossless Data Compression Algorithm",
                           "report": "Digital SRC Research Report124", "date": "1994-05-10",
                           "url": "https://www.cl.cam.ac.uk/teaching/0102/DSAlgs/SRC-124.pdf", "accessed": "2026-10-10",
                           "page_claims": ["Printed p7 (PDF page13): AlgorithmM outputs zero-based current-list positions and moves each symbol to front",
                                           "Printed p8 (PDF page14): AlgorithmW selects the current-list symbol at each position and moves it to front, using the same initial list",
                                           "Printed pp2–5 (PDF pages8–11): sorted-rotation last column, stable inverse and periodic traversal, reused exactly from A54"],
                           "scope": "Original mathematics text only; no paper software downloaded/executed"},
        "MTF": {"definition": "At each rankr, remove the symbol at zero-based positionr in the current83-symbol list, emit it, and insert it at the front",
                "initial_contexts": "Numeric ascending0..82 or descending82..0 only; each message frame starts from that complete list",
                "rank_validity": "All0..82 ranks are available by construction; this inherent decodability is not the metric or evidence",
                "direction": "Forward/reverse original rank indices before MTF decoding, not a free reversal of reconstructed plaintext",
                "frames": "Full canonical message, or first16 labels removed with a fresh initial list; no carries between messages or guessed hidden context",
                "BWT_order": "Decoded symbols retain literal numeric ascending0..82 order for the guarded A54 stableLF/re-encode check, including when initialMTF list descends"},
        "BWT": {"helper_script_sha256": old_inputs["script"]["sha256"], "guarded_definitions": HELPERS,
                "exact_validity": "A54 stableLF, every LF component supplies a canonical fullN-symbol inverse candidate; exact sorted cyclic-rotation last-column and complete histogram agreement required",
                "periodic": "Valid periodic multi-cycle sources retained and checked from all components; partial inverse output never accepted",
                "primary_index": "No plaintext/language/index fit. Candidates canonicalized by cyclic rotation only; no original row index recovered",
                "source_execution": "AST-guarded named integrated repository definitions only, no helper imports/main/other source paths"},
        "menu": {"count": 8, "settings": cases,
                 "primary_statistic": "Maximum number of exact-valid messages among nine under one shared setting, across the complete8-setting menu",
                 "not_tested": "No keyed/arbitrary initial alphabet, update fitting, sentinels, language criterion, index search, Huffman/arithmetic coding or other stages"},
        "observed": actual,
        "null": {"trials": TRIALS, "seed": SEED,
                 "policy": "One common uniform0..82 bijection of ORIGINAL ranks shared by all nine messages per trial, before trimming/reversal/MTF decoding; no independent glyph randomization",
                 "preserves": "All original rank equality/shared-header/adjacent-inequality structure, support/frequency multiset, message lengths and framing geometry. Decoded L properties may change, as the hypothesis requires",
                 "menu": "Same complete8-setting maximum for observed and every control; no independent-setting assumption or choice between metrics",
                 "exceedances": exceed, "p_add_one_menu": p, "ties": "Conservative ties count as exceedances",
                 "menu_max_distribution": dict(sorted(Counter(row["menu_max_valid_messages"] for row in null).items())),
                 "minimum": min(row["menu_max_valid_messages"] for row in null), "maximum": max(row["menu_max_valid_messages"] for row in null),
                 "signal_rule": "Single primary whole-menu upper-tailp<=.01"},
        "implementation_checks": local_checks, "numerical_line": numeric,
        "limitations": [
            "Tier1 fixed MTF+literal-order cyclic-BWT menu only; failed candidates do not exclude arbitrary MTF/BWT/compression families or establish any key/plaintext",
            "A54 motivated the added stage and all-nine data are reused/exposed; no heldout/independent prediction claim. Local source fixtures verify implementation only",
            "Unknown initial list, context carried into body16, nonnumeric BWT alphabet orders, sentinels, row-index framing and further coded stages remain untested; no fitted rescue",
            "The inherent availability of all83 ranks and lossless MTF roundtrip is imposed by construction, not a statistical clue or degree claim",
            "999-control primary menu null has resolution1/1000; wider accumulated idea-search selection is not corrected",
        ], "elapsed_seconds": time.perf_counter() - started,
    }
    save(out / "generated/ACTUAL_COMPONENTS.json", bulk)
    save(out / "generated/NULL.json", {"seed": SEED, "rows": null})
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", {"idea": "A56", "inputs": {name: receipt(path) for name, path in paths.items()},
                              "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__)),
                              "generated": {name: receipt(out / "generated" / name) for name in ("ACTUAL_COMPONENTS.json", "NULL.json")},
                              "dependencies": "Python3 standard library; exact integratedA54 helper functions AST guarded against its recorded scriptSHA, no module/source-code downloads",
                              "seed": SEED,
                              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{root.resolve()}'"})
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
