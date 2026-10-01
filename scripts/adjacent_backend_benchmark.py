"""Optional exact cvc5 benchmark of an unchanged exported QF_BV formula.

The source formula contains no true initial order or known plaintext ranks.
Fixture truth is consulted only after a SAT model has been extracted.
Timing telemetry is optional research evidence, not a deterministic proof.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import re
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def portable_formula(text):
    """Lower only Z3's nonstandard Boolean at-most extension, exactly."""
    replacements = []
    def replace(match):
        bound = int(match.group(1))
        names = match.group(2).split()
        assert len(names) <= 16 and 0 <= bound < len(names)
        subsets = list(combinations(range(len(names)), bound + 1))
        checked = 0
        for valuation in product((False, True), repeat=len(names)):
            clauses = all(any(not valuation[i] for i in subset) for subset in subsets)
            assert clauses == (sum(valuation) <= bound)
            checked += 1
        clauses = ["(or " + " ".join(f"(not {names[i]})" for i in subset) + ")"
                   for subset in subsets]
        replacements.append({"extension": "Z3 indexed at-most", "bound": bound,
                             "booleans": names, "exact_boolean_clauses": len(clauses),
                             "exhaustive_equivalence_valuations": checked})
        return "(and " + " ".join(clauses) + ")"
    lowered = re.sub(r"\(\(_ at-most (\d+)\)\s+([A-Za-z0-9_\s]+)\)", replace, text)
    assert "at-most" not in lowered
    return lowered, replacements


def recover_and_check(values, case):
    import adjacent_rotation_bv as source

    if case == "small":
        plant = source.load_case("small")
    elif case == "ascii-prefix83":
        plant = source.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    else:
        raise ValueError(case)
    n = plant["size"]
    coordinates = [values[f"X0_{c}"] for c in range(n)]
    pointer = values["T0"]
    assert sorted(coordinates) == list(range(n)) and coordinates[0] == 0 and 0 <= pointer < n
    slots = [None] * n
    for card, slot in enumerate(coordinates):
        slots[slot] = card
    key = [slots[(pointer + k) % n] for k in range(n)]
    cipher, specs, withheld = source.select_training(plant["ciphertext"], plant["specs"])
    predictions = {name: source.decode(seq, key) for name, seq in plant["ciphertext"].items()}
    decoded = {name: predictions[name] for name in cipher}
    prior = plant.get("declared_codebook_prior")
    allowed = source.FROZEN_CODEBOOKS[prior] if prior else None
    support_bound = len(plant["codebook"])
    assert source.satisfies(decoded, specs, support_bound, allowed)
    assert all(source.flat_decode(seq, key) == predictions[name] and
               source.encode(predictions[name], key) == seq for name, seq in plant["ciphertext"].items())
    # An independent absolute card-to-slot simulator checks the decoder.
    positions = {card: slot for slot, card in enumerate(key)}
    for name, seq in plant["ciphertext"].items():
        current, head, ranks = dict(positions), 0, []
        for card in seq:
            selected = current[card]
            neighbor = next(c for c, x in current.items() if x == (selected + 1) % n)
            ranks.append((selected - head) % n)
            current[card] = (selected + 1) % n
            current[neighbor] = selected
            head = selected
        assert ranks == predictions[name]
    exact_cycle = source.canonical_cycle(key) == source.canonical_cycle(plant["initial_order"])
    exact_tail = all(predictions[name][1:] == plant["plaintext_positions"][name][1:] for name in withheld)
    exact_all = all(predictions[name] == plant["plaintext_positions"][name] for name in withheld)
    return {"fixture_seed": plant["seed"], "initial_coordinates": coordinates,
            "initial_pointer": pointer, "initial_order_candidate": key,
            "training_messages": list(cipher), "training_events": sum(map(len, cipher.values())),
            "wholly_withheld_messages": withheld,
            "wholly_withheld_events": sum(len(plant["ciphertext"][name]) for name in withheld),
            "training_replay_and_constraints_pass": True,
            "all_available_streams_independent_absolute_state_replays_pass": True,
            "all_available_streams": len(plant["ciphertext"]),
            "all_available_events": sum(map(len, plant["ciphertext"].values())),
            "matches_true_initial_order": key == plant["initial_order"],
            "matches_true_cyclic_order": exact_cycle,
            "withheld_after_first_exact": exact_tail,
            "withheld_exact_positions_recovered": exact_all,
            "keyblind_cyclic_recovery_success": exact_cycle and exact_tail,
            "training_positions": decoded,
            "withheld_predicted_positions": {name: predictions[name] for name in withheld},
            "declared_codebook_prior": prior,
            "declared_rank_set": allowed,
            "initial_order_supplied": False, "numeric_plaintext_positions_supplied": False,
            "truth_consulted_only_after_sat_model_extraction": True}


def run(formula, case, dependency, timeout_ms, extra_options):
    sys.path.insert(0, str(dependency))
    import cvc5

    started = time.perf_counter()
    solver = cvc5.Solver()
    options = {"produce-models": "true", "tlimit-per": str(timeout_ms), "incremental": "false"}
    options.update(extra_options)
    for name, value in options.items():
        solver.setOption(name, value)
    solver.setLogic("QF_BV")
    raw_text = formula.read_text(encoding="utf-8")
    portable_text, replacements = portable_formula(raw_text)
    parser = cvc5.InputParser(solver)
    parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, portable_text, str(formula))
    manager = parser.getSymbolManager()
    counts = Counter()
    while True:
        command = parser.nextCommand()
        if command.isNull():
            break
        name = command.getCommandName()
        counts[name] += 1
        if name == "check-sat":
            continue
        assert name in ("declare-fun", "assert", "set-info", "set-logic"), name
        response = command.invoke(solver, manager)
        assert not response.strip(), response
    terms = {term.getSymbol(): term for term in manager.getDeclaredTerms()}
    n = 11 if case == "small" else 83
    assert all(f"X0_{c}" in terms for c in range(n)) and "T0" in terms
    parse_seconds = time.perf_counter() - started
    print(json.dumps({"phase": "parsed", "case": case, "seconds": round(parse_seconds, 3),
                      "commands": counts, "declared_terms": len(terms)}), flush=True)
    solve_started = time.perf_counter()
    outcome = solver.checkSat()
    result = {"status": "OPTIONAL BACKEND CALIBRATION; NO EYE ATTEMPT",
              "backend": "cvc5", "backend_version": cvc5.__version__, "logic": "QF_BV",
              "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
              "formula_bytes": formula.stat().st_size, "case": case,
              "portable_formula_sha256": hashlib.sha256(portable_text.encode("utf-8")).hexdigest(),
              "exact_syntax_lowerings": replacements,
              "options": options, "command_counts": dict(counts),
              "declared_terms": len(terms), "parse_seconds": round(parse_seconds, 3),
              "solve_seconds": round(time.perf_counter() - solve_started, 3),
              "outcome": str(outcome), "timeout_ms": timeout_ms,
              "scope": "Unchanged exported hidden-key formula. An unknown timeout neither excludes the cipher nor demonstrates recovery."}
    if outcome.isUnknown():
        result["reason"] = str(outcome.getUnknownExplanation())
    elif outcome.isSat():
        key_values = {name: int(solver.getValue(terms[name]).getBitVectorValue(10))
                      for name in [f"X0_{c}" for c in range(n)] + ["T0"]}
        result["model_validation"] = recover_and_check(key_values, case)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--formula", type=Path)
    parser.add_argument("--case", choices=("small", "ascii-prefix83"))
    parser.add_argument("--dependency", type=Path, default=Path(tempfile.gettempdir()) / "noita_cvc5_backend")
    parser.add_argument("--timeout-ms", type=int, default=120000)
    parser.add_argument("--option", action="append", default=[], help="cvc5 name=value option")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--replay-result", type=Path, help="Independently replay saved SAT keys with no solver dependency")
    args = parser.parse_args()
    if args.replay_result:
        saved = json.loads(args.replay_result.read_text("utf-8"))
        attempts = saved.get("attempts", [saved])
        checked = 0
        for row in attempts:
            if row["outcome"] != "sat":
                continue
            original = row["model_validation"]
            values = {f"X0_{i}": x for i, x in enumerate(original["initial_coordinates"])}
            values["T0"] = original["initial_pointer"]
            assert recover_and_check(values, row["case"]) == original
            checked += 1
        assert checked > 0
        print(json.dumps({"sat_key_models_replayed": checked, "solver_dependency_needed": False}))
        return
    assert args.formula and args.case and args.output, "Supply --formula, --case, --output, or --replay-result"
    assert 0 < args.timeout_ms <= 120000
    options = dict(item.split("=", 1) for item in args.option)
    result = run(args.formula, args.case, args.dependency, args.timeout_ms, options)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"outcome": result["outcome"], "solve_seconds": result["solve_seconds"],
                      "validation": {k: v for k, v in result.get("model_validation", {}).items()
                                     if isinstance(v, bool)}, "output": str(args.output)}), flush=True)


if __name__ == "__main__":
    main()
