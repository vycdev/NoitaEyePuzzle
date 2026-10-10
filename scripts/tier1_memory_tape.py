#!/usr/bin/env python3
"""A50 Tier1: five-command mutable memory tape driven by eye directions.

Named root helper functions are extracted with AST guards, without importing
their modules or running other source paths. No downloaded source execution,
loops/input, external payload, game access or language/command fitting.
"""

from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata


ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
TRIALS = 199
SEED = 202610100050
HEADER = 16
ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
VECTORS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
BASE_COMMANDS = {(0, 0): ".", (0, 1): "+", (1, 0): ">", (0, -1): "-", (-1, 0): "<"}


def receipt(path: Path) -> dict:
    b = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest()}


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def guarded_definition(path: Path, name: str, context: dict, allowed_bare_calls: set[str]):
    """Compile one exact named repo definition; reject imports/dynamic calls.

    Crucially, tier1_music module imports a WAK reader; that top-level module is
    not imported/executed here. Only streams is compiled. The named model reads
    only the explicitly passed allowlisted corpus paths.
    """
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(definitions) == 1
    node = definitions[0]
    assert not node.decorator_list
    for part in ast.walk(node):
        if isinstance(part, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)):
            raise ValueError("Unsupported operation in guarded helper")
        if isinstance(part, ast.Call) and isinstance(part.func, ast.Name):
            assert part.func.id in allowed_bare_calls, part.func.id
        if isinstance(part, ast.Attribute):
            assert not part.attr.startswith("__")
    module = ast.Module(body=[node], type_ignores=[])
    namespace = dict(context)
    exec(compile(module, str(path), "exec"), namespace)
    return namespace[name]


def assignments() -> list[dict]:
    output = []
    for reflection in (False, True):
        for turns in range(4):
            commands = []
            for x, y in VECTORS:
                if reflection:
                    y = -y
                for _ in range(turns):
                    x, y = -y, x
                commands.append(BASE_COMMANDS[x, y])
            output.append({"id": len(output), "reflect_imaginary_sign": reflection,
                           "quarter_turns": turns, "orientation0_1_2_3_4_commands": commands})
    assert len({tuple(a["orientation0_1_2_3_4_commands"]) for a in output}) == 8
    opposites = {"+": "-", "-": "+", ">": "<", "<": ">"}
    for assignment in output:
        c = assignment["orientation0_1_2_3_4_commands"]
        assert c[0] == "." and opposites[c[1]] == c[3] and opposites[c[2]] == c[4]
    return output


def execute(commands, initial: int) -> tuple[bytes, dict]:
    """Our own straight-line five-command interpreter; no source-program exec."""
    tape = {}
    pointer = 0
    minimum = maximum = 0
    output = []
    mutations = 0
    for command in commands:
        if command == ">":
            pointer += 1
        elif command == "<":
            pointer -= 1
        elif command == "+":
            tape[pointer] = (tape.get(pointer, initial) + 1) % 256
            mutations += 1
        elif command == "-":
            tape[pointer] = (tape.get(pointer, initial) - 1) % 256
            mutations += 1
        elif command == ".":
            output.append(tape.get(pointer, initial))
        else:
            raise ValueError("Only the five declared tape commands are permitted")
        minimum = min(minimum, pointer)
        maximum = max(maximum, pointer)
    return bytes(output), {"emitted_bytes": len(output), "mutating_commands": mutations,
                           "mutated_cell_count": len(tape), "minimum_pointer": minimum,
                           "maximum_pointer": maximum, "final_pointer": pointer}


def byte_token(value: int):
    # Fixed source byte-as-ASCII interpretation, not a fitted charset menu.
    if value == 32:
        return " "
    if 65 <= value <= 90:
        return chr(value)
    if 97 <= value <= 122:
        return chr(value - 32)
    return None


def fixtures(streams, models: dict, banks: list[dict]) -> dict:
    assert execute("+" * 65 + ".", 0)[0] == b"A"
    output, state = execute("<+>++.<.", 0)
    assert output == bytes((2, 1)) and state["minimum_pointer"] == -1
    assert execute("++>+++<.>.", 0)[0] == bytes((2, 3))
    assert execute("<-.>.", 0)[0] == bytes((255, 0))
    assert execute("+" * 256 + ".", 0)[0] == b"\x00"
    assert execute(".>.<.", 32)[0] == b"   "
    assert execute("+.", 0)[0] == execute("+.", 0)[0] == b"\x01"
    assert execute("+++", 0)[0] == b""
    try:
        execute("[+].", 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Special commands must not expand the subset")
    for m in models.values():
        scores, floor = m
        assert scores.get((" ", byte_token(0)), floor) == floor
        assert scores.get((byte_token(0), " "), floor) == floor
    assert byte_token(0) is None and byte_token(255) is None and byte_token(ord("!")) is None
    assert byte_token(ord("a")) == "A" and byte_token(32) == " "
    # Synthetic packet verifies true canonical reconstruction before physical
    # framing, header-cell masking and the non-glyph permutation policy.
    values = list(range(20))
    trigrams = [{"value": v, "coordinates": [[0, 3 * j + k] for k in range(3)]}
                for j, v in enumerate(values)]
    synthetic = {"sample": {"rows": [[0] * 60], "values": values, "trigrams": trigrams}}
    for relabel in (list(range(83)), [(v + 27) % 83 for v in range(83)]):
        expected = "".join(str(d) for v in values[16:]
                           for d in (relabel[v] // 25, (relabel[v] // 5) % 5, relabel[v] % 5))
        framed = streams(synthetic, relabel)
        assert framed["canonical_digits"] == framed["physical_rows"] == [expected]
    assert len(banks) == 8
    return {"known_straight_line_program": "65increments then output gives literalASCII A",
            "negative_pointer": "<+>++.<. gives bytes2,1 with minimum pointer-1",
            "persistent_mutable_cells": "++>+++<.>. gives2,3, restoring prior cell values on pointer return",
            "wrap_and_initialization": "Modulo256 overflow/underflow and all newly encountered space32 cells checked",
            "frame_reset": "Each interpreter call starts a fresh tape/pointer; no cross-frame state",
            "no_emission": "Commands without centre output yield empty bytes, not guessed text",
            "subset_rejection": "Loop syntax rejected; no special-command expansion",
            "invalid_output": "Controls/high bytes/punctuation stay floor tokens; even singleton invalid output has two floor boundary pairs",
            "canonical_reconstruction": "Synthetic identity and common-label permutation produce the exact original-trigram digits before both framings/header masking",
            "D4": "8/8 distinct banks; centre emits and both opposite pairs remain opposites",
            "scope": "Local implementation fixtures, not independent prediction or Eye recovery validation"}


def candidate_menu(banks: list[dict]) -> list[dict]:
    result = []
    for framing in ("canonical_digits", "physical_rows"):
        for reverse in (False, True):
            for initial in (0, 32):
                for bank in banks:
                    result.append({"id": len(result), "framing": framing,
                                   "reverse_each_frame": reverse, "initial_cell_value": initial,
                                   "assignment": bank})
    assert len(result) == 64
    return result


def evaluate(messages: dict, streams, models: dict, menu: list[dict], relabel: list[int], retain: bool = False) -> dict:
    framed = streams(messages, relabel)
    best_language = None
    best_printable = None
    diagnostics = []
    for candidate in menu:
        pairs = Counter()
        counts = Counter()
        commands = candidate["assignment"]["orientation0_1_2_3_4_commands"]
        for frame in framed[candidate["framing"]]:
            seq = frame[::-1] if candidate["reverse_each_frame"] else frame
            output, state = execute((commands[int(d)] for d in seq), candidate["initial_cell_value"])
            # Every centre, including repeated centres/singletons, is emitted.
            assert len(output) == seq.count("0")
            counts.update({"frames": 1, "glyph_commands": len(seq), "emitted_bytes": len(output),
                           "printable_ASCII_bytes": sum(32 <= value <= 126 for value in output),
                           "supported_letters_space_bytes": sum(byte_token(value) is not None for value in output),
                           "floor_control_high_punctuation_tokens": sum(byte_token(value) is None for value in output),
                           "empty_output_frames": int(not output), "singleton_output_frames": int(len(output) == 1)})
            if output:
                tokens = [" "] + [byte_token(value) for value in output] + [" "]
                pairs.update(zip(tokens, tokens[1:]))
        denominator = sum(pairs.values())
        counts["scored_pairs_with_frame_boundaries"] = denominator
        printable = counts["printable_ASCII_bytes"] / counts["emitted_bytes"] if counts["emitted_bytes"] else 0.0
        candidate_scores = {}
        for language, (scores, floor) in models.items():
            score = sum(count * scores.get(pair, floor) for pair, count in pairs.items()) / denominator if denominator else floor
            candidate_scores[language] = score
            if best_language is None or score > best_language["score"]:
                best_language = {"score": score, "candidate": candidate, "corpus": language, "counts": dict(counts)}
        if best_printable is None or printable > best_printable["score"]:
            best_printable = {"score": printable, "candidate": candidate, "counts": dict(counts)}
        if retain:
            diagnostics.append({"candidate": candidate, "language_scores": candidate_scores,
                                "printable_fraction": printable, "counts": dict(counts)})
    result = {"language": best_language, "printable_diagnostic": best_printable}
    if retain:
        result["menu_diagnostics"] = diagnostics
    return result


def winner_details(messages: dict, streams, candidate: dict) -> dict:
    result = {}
    commands = candidate["assignment"]["orientation0_1_2_3_4_commands"]
    for name, message in messages.items():
        parts = streams({name: message}, list(range(83)))[candidate["framing"]]
        frames = []
        for index, part in enumerate(parts):
            seq = part[::-1] if candidate["reverse_each_frame"] else part
            output, state = execute((commands[int(d)] for d in seq), candidate["initial_cell_value"])
            frames.append({"frame": index, "glyph_commands": len(seq), **state,
                           "printable_ASCII_bytes": sum(32 <= value <= 126 for value in output),
                           "floor_control_high_punctuation_tokens": sum(byte_token(value) is None for value in output),
                           "first24_emitted_byte_values": list(output[:24])})
        result[name] = {"frames": frames, "emitted_bytes": sum(f["emitted_bytes"] for f in frames),
                        "floor_tokens": sum(f["floor_control_high_punctuation_tokens"] for f in frames)}
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    root = args.root_inputs
    out = work / "results/tier1_memory_tape_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "finnish": work / "data/reference_texts/kalevala_finnish_pg7000.txt",
             "english": work / "data/reference_texts/kalevala_english_pg5186.txt",
             "idea_ledger": root / "notes/IDEAS.md", "research_map": root / "data/research-map.json",
             "guarded_stream_definition": root / "scripts/tier1_music.py",
             "guarded_unchanged_scorer_definition": root / "scripts/tier1_themes.py"}
    ledger = paths["idea_ledger"].read_text(encoding="utf-8")
    research = json.loads(paths["research_map"].read_text(encoding="utf-8"))
    rows = [line for line in ledger.splitlines() if "A50" in line]
    assert rows, "A50 must be declared in ledger before evaluation"
    duplicate = {"ledger_rows": rows,
                 "map_matches": [{k: n[k] for k in ("id", "title", "rule", "limits") if k in n}
                                 for n in research.get("nodes", [])
                                 if any(t in json.dumps(n).lower() for t in ("brainfuck", "memory tape", "tape cell"))],
                 "distinction": "Mutable persistent cell values distinguish this model from turtle shape or keypad navigation; no tree/book/opcode or unknown key fitted"}
    streams = guarded_definition(paths["guarded_stream_definition"], "streams", {}, {"len", "enumerate", "zip", "str", "map"})
    scorer = guarded_definition(paths["guarded_unchanged_scorer_definition"], "model",
                                {"Counter": Counter, "math": math, "unicodedata": unicodedata}, {"Counter", "zip", "sum", "len"})
    models = {language: scorer(paths[language]) for language in ("finnish", "english")}
    banks = assignments()
    local_checks = fixtures(streams, models, banks)
    print("known-program, negative-pointer, persistent cells, wrapping and guarded-reconstruction fixtures passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    assert len(messages) == 9
    for message in messages.values():
        assert len(message["values"]) == len(message["trigrams"])
        assert all(0 <= value < 83 and value == trigram["value"]
                   for value, trigram in zip(message["values"], message["trigrams"]))
    menu = candidate_menu(banks)
    actual = evaluate(messages, streams, models, menu, list(range(83)), retain=True)
    rng = random.Random(SEED)
    null = []
    for trial in range(TRIALS):
        relabel = list(range(83))
        rng.shuffle(relabel)
        null.append({"trial": trial, **evaluate(messages, streams, models, menu, relabel)})
        if (trial + 1) % 25 == 0:
            print(f"null {trial + 1}/{TRIALS}", flush=True)
    tails = {}
    for metric in ("language", "printable_diagnostic"):
        observed = actual[metric]["score"]
        values = [row[metric]["score"] for row in null]
        exceed = sum(value >= observed for value in values)
        tails[metric] = {"observed": observed, "exceedances": exceed,
                         "p_add_one_menu": (exceed + 1) / (TRIALS + 1),
                         "null_min": min(values), "null_max": max(values), "null_mean": sum(values) / len(values)}
    p = tails["language"]["p_add_one_menu"]
    status = "SIGNAL" if p <= .01 else "NOTHING"
    numerical = (f"A50 {status}:64 tape settings/128 language cases, best{actual['language']['score']:.9f}; "
                 f"{tails['language']['exceedances']}/{TRIALS} common-label menu null exceedances,p={p:.3f}; "
                 f"printable{actual['printable_diagnostic']['score']:.6f}, diagnosticp={tails['printable_diagnostic']['p_add_one_menu']:.3f}.")
    print(numerical, flush=True)
    diagnostics = actual.pop("menu_diagnostics")
    actual["language"]["per_message"] = winner_details(messages, streams, actual["language"]["candidate"])
    actual["printable_diagnostic"]["per_message"] = winner_details(messages, streams, actual["printable_diagnostic"]["candidate"])
    result = {
        "idea": "A50", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Four directions move/increment/decrement a memory tape; centre emits the current byte",
        "duplicate_check": duplicate,
        "primary_reference": {"author": "Daniel B. Cristofani", "title": "Yet another brainfuck reference",
                              "url": "https://www.brainfuck.org/brainfuck.html", "accessed": "2026-10-10",
                              "source_rule": "Pointer movement, increment/decrement, zero-initialized integer cells and byte output for the five-command subset><+-.",
                              "creative_variants": "Bi-infinite integer-address tape, per-frame reset and optional initial32 are our explicit screen variants; not supplied by the reference and not claims of standard Brainfuck programs",
                              "execution": "Reference text browsed read-only; no downloadable program/interpreter or external source execution"},
        "interpreter": {"commands": "centre0 emits.; four cardinal orientations mapped to><+- by8 D4 banks, opposite orientation pairs are opposite commands",
                        "initial_orientation_bank": [".", "+", ">", "-", "<"], "D4_banks": banks,
                        "tape": "Bi-infinite integer addresses, pointer starts0; every new cell initially0 or32; mutations persist while pointer moves within a frame",
                        "cells": "Literal byte cells modulo256 on every increment/decrement, no boundary rescue/key search",
                        "reset": "Fresh tape and pointer0 at every canonical-message or physical-row-fragment frame",
                        "output": "Every centre emits exactly one current byte, including controls/repeated values/singleton outputs; no dropped runs/tails",
                        "subset": "Straight-line five commands only; no loops, input, special commands, speculative expansion or fitted opcode interpretation"},
        "menu": {"byte_cases": 64, "language_cases": 128,
                 "formula": "8 D4 banks x2 framings x2 forward/reverse x2 initial0/32; two source-language scorer choices in whole language maximum",
                 "framing": "Unchanged guarded root tier1_music.streams: remove first16 canonical labels, reconstruct each relabeled label into its own original three base5 digits, then emit canonical stream or physical row fragments split by suppressed header cells",
                 "reverse": "Reverse commands independently within each declared frame; no arbitrary phase, window, bit or message joins",
                 "header_trim": HEADER, "messages": "All nine reused known messages, not a heldout packet"},
        "language": {"scorer": "Unchanged guarded root tier1_themes.model add-one source joint-bigram values/floor, and mean joint logscore",
                     "byte_interpretation": "Fixed ASCII byte letters uppercased and literal space supported; controls/high bytes/punctuation all retained as floor tokens. No Latin1/UTF8/charset menu",
                     "frames": "Virtual spaces at both ends of each nonempty output frame; floor rows/columns for unsupported tokens. Singleton invalid output therefore has two floor pairs; empty frames emit nothing, and all-empty candidate score is the corpus floor",
                     "source_variants": "Complete named English/Finnish Kalevala corpora; no training/tuning from Eye output",
                     "primary": "Single whole-menu language maximum; add-one upper tail<=.01 is SIGNAL",
                     "diagnostic": "PrintableASCII32..126 fraction separately calibrated over64-case whole menu but never triggers SIGNAL; initialization32/imposed byte validity is not evidence by itself"},
        "observed": actual,
        "null": {"trials": TRIALS, "seed": SEED,
                 "rule": "One common uniform label0..82 bijection per trial. Every new label is reconstructed with its own fixed original canonical trigram digits before physical/canonical framing; no independent glyph shuffle",
                 "preserves": "Message lengths, original83-label support, equality/shared starts/adjacent inequality, header mask/physical geometry and all interpreter/scorer settings",
                 "menu": "Identical full64/128-case maxima per null; no independent-case assumption; conservative ties count as exceedances",
                 "metrics": tails,
                 "family_policy": "Language alone is primary. Printable fraction is a descriptive null-calibrated diagnostic and cannot promote; no choice between their p values"},
        "implementation_checks": local_checks, "numerical_line": numerical,
        "limitations": [
            "Tier1 bounded mutable-tape screen, not a programming-language/cipher-family exclusion, plaintext/key recovery or solved message",
            "No authored mapping from Noita directions to tape commands; the D4 assignment/menu, resets, unlimited negative addresses and initial32 are exploratory choices",
            "All-nine known input reused; no independent predictions/heldout test or recovery gate. Local program fixtures check implementation only",
            "ASCII interpretation excludes non-ASCII text, loops/input and other tape/arithmetic encodings; finite full-menu negative result does not close those families",
            "Within-screen primary menu null has resolution1/200; broader accumulated idea search selection is not corrected",
        ], "elapsed_seconds": time.perf_counter() - started,
    }
    save(out / "generated/MENU_DIAGNOSTICS.json", diagnostics)
    save(out / "generated/NULL.json", {"seed": SEED, "rows": null})
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", {"idea": "A50", "inputs": {name: receipt(path) for name, path in paths.items()},
                              "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__)),
                              "generated": {name: receipt(out / "generated" / name) for name in ("MENU_DIAGNOSTICS.json", "NULL.json")},
                              "dependencies": "Python3 standard library; exact named repository streams/model definitions AST guarded, no module imports",
                              "seed": SEED,
                              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{root.resolve()}'"})
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
