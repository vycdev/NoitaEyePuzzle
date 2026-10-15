#!/usr/bin/env python3
"""Compare already sealed gate21 outputs with separately held fresh answers."""
import argparse
import hashlib
import json
from pathlib import Path


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path):
    return json.loads(path.read_bytes())


def encode(text, alphabet, book, offset):
    deck = list(book)
    output = []
    for char in text:
        cut = (alphabet.index(char) + offset) % 83
        output.append(deck[cut])
        deck = [deck[(cut + (pow(i, -1, 83) if i else 0)) % 83] for i in range(83)]
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-dir", type=Path, required=True)
    parser.add_argument("--evaluator-dir", type=Path, required=True)
    parser.add_argument("--sealed-sha256", required=True)
    args = parser.parse_args()
    sealed_path = args.result_dir / "SEALED_OUTPUTS.json"
    sealed_pin = pin(sealed_path)
    assert sealed_pin["sha256"] == args.sealed_sha256
    sealed = load(sealed_path)
    assert sealed["status"] == "FOUR_OUTPUTS_SEALED_AWAIT_INDEPENDENT_EVALUATION"
    assert len(sealed["cases"]) == 4 and sealed["canonical_reads"] == 0
    # Answers are opened only after the complete output seal has been verified.
    manifest = load(args.evaluator_dir / "MANIFEST.json")
    assert pin(args.evaluator_dir / "ANSWERS.json") == manifest["ANSWERS.json"]
    assert pin(args.evaluator_dir / "INPUT_PACKET.json") == manifest["INPUT_PACKET.json"] == sealed["packet_pin"]
    truth = load(args.evaluator_dir / "ANSWERS.json")
    packet = load(args.evaluator_dir / "INPUT_PACKET.json")
    alphabets = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
                 "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?" )
    rows = []
    for actual, expected, inputs, alphabet in zip(sealed["cases"], truth["cases"], packet["cases"], alphabets):
        assert actual["id"] == expected["id"] == inputs["id"]
        for name, text in expected["plaintext"].items():
            assert encode(text, alphabet, expected["B"], expected["v"]) == inputs["messages"][name][1:]
        complete = actual["status"] == "COMPLETE_SOLUTION"
        in_budget = actual["nodes"] <= 250000 and actual["elapsed_seconds"] <= 120
        key_equal = actual.get("B") == expected["B"] and actual.get("v") == expected["v"]
        text_equal = actual.get("plaintext") == expected["plaintext"]
        candidate_replays = False
        if complete:
            candidate_replays = all(encode(actual["plaintext"][name], alphabet, actual["B"], actual["v"])
                                    == cipher[1:] for name, cipher in inputs["messages"].items())
        rows.append({"id": actual["id"], "inventory": inputs["inventory_id"], "status": actual["status"],
                     "nodes": actual["nodes"], "elapsed_seconds": actual["elapsed_seconds"],
                     "all_v_initialized": actual["all_v_initialized"],
                     "crib_characters": len(inputs["crib"]["text"]),
                     "planted_observed_labels": expected["observed_labels"],
                     "planted_book_nonaffine": not expected["initial_book_affine"],
                     "planted_wire_replays": 9, "candidate_wire_replays_pass": candidate_replays,
                     "exact_key_equal": key_equal, "exact_plaintext_equal": text_equal,
                     "exact_key_recovery_within_budget": complete and in_budget and key_equal,
                     "exact_plaintext_recovery_within_budget": complete and in_budget and text_equal,
                     "gate_case_pass": complete and in_budget and key_equal and text_equal and candidate_replays})
    passed = sum(r["gate_case_pass"] for r in rows)
    result = {"status": "PASS_GATE_ONLY" if passed >= 3 else "FAILED_STOP_METHOD",
              "exact_key_recoveries": sum(r["exact_key_recovery_within_budget"] for r in rows),
              "exact_plaintext_recoveries": sum(r["exact_plaintext_recovery_within_budget"] for r in rows),
              "passing_cases": passed, "required": 3, "cases_total": 4, "cases": rows,
              "actual_input_authorized": False, "canonical_reads": 0, "resamples": 0, "solver_reruns": 0,
              "sealed_outputs_pin": sealed_pin, "generator_manifest": manifest,
              "reproduction_seed_hex_released_after_evaluation": truth["seed_hex"],
              "evaluator_source_pin": pin(Path(__file__)),
              "limits": ["Caps fail recovery; no cipher-family exclusion.",
                         "Uniform filler with two declared shared-opening groups; not the complete Eye prefix trie or natural-language distribution.",
                         "Answers held outside solver worktree, without OS-enforced blinding.",
                         "No unique-key proof or equivalence credit; a complete alternate key would fail exact recovery."]}
    target = args.result_dir / "EVALUATION.json"
    with target.open("x", encoding="ascii", newline="\n") as out:
        json.dump(result, out, ensure_ascii=True, indent=2)
        out.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "exact_key_recoveries", "exact_plaintext_recoveries", "passing_cases", "canonical_reads")}))


if __name__ == "__main__":
    main()
