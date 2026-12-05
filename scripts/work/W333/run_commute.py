"""Decide the three declared W333 catalogues and store compact certificates."""

import argparse
import json
import resource
import sys
from itertools import combinations
from pathlib import Path
from time import monotonic, process_time

from commute_controls import controls
from commute_linear import (
    BudgetReached, evaluate, find_injective, gauged_forms, independent_collisions,
    independent_exhaustion, independent_prefix_replay, prefix_collisions, prefix_system,
    replay_deck, scalar_witness,
)

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W286"))
from reset_graph import RECIPES, TARGET, catalogue_inputs, eye_inputs
from replay_reset import replay_decks

PRIME = 83
RESULTS = ROOT / "results/work/W333"
CATALOGUE_CPU = 900
DEADLINE_RESERVE = 30


def save(name, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    assert len(encoded.encode()) < 2 ** 20
    (RESULTS / f"{name}.json").write_text(encoded, encoding="utf-8")


def run_catalogue(name):
    cpu_start, wall_start = process_time(), monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (CATALOGUE_CPU, CATALOGUE_CPU))
    deadline = cpu_start + CATALOGUE_CPU - DEADLINE_RESERVE
    result = {"catalogue": name, "prime": PRIME, "cpu_limit": CATALOGUE_CPU, "status": "UNKNOWN"}
    try:
        framed, csv = eye_inputs()
        words, independent_words, origins, alternative, stats = catalogue_inputs(framed, csv, name)
        assert words == independent_words and len(alternative) == stats["patterns"]
        rows = tuple(row[1:] for row in framed)
        independent_rows = tuple(row[1:] for row in csv)
        assert sum(map(len, rows)) == 1027
        result.update({
            "framed_values": sum(map(len, framed)), "observations": sum(map(len, rows)),
            "patterns": stats["patterns"], "instances": stats["instances"],
            "replayed_direct_links": len(origins.edges), "unique_unlinked_cell": TARGET,
        })
        system, cards, actions = prefix_system(words, rows, PRIME, deadline)
        assert len(cards) == PRIME
        pairs, certificates, groups = prefix_collisions(system, cards)
        other_pairs, rank = independent_collisions(independent_words, independent_rows, cards, PRIME)
        assert pairs == other_pairs == {pair for group in groups for pair in combinations(group, 2)}
        assert len(system.pivots) == rank + len(actions)
        result.update({
            "operation_classes": len(actions),
            "prefix_rank": len(system.pivots), "difference_rank": rank,
            "nullity": PRIME + 1 - rank,
            "tested_glyph_pairs": PRIME * (PRIME - 1) // 2, "forced_pairs": len(pairs),
        })
        if pairs:
            terms = independent_prefix_replay(certificates, independent_words, independent_rows, PRIME)
            result.update({
                "status": "COLLISION", "forced_equalities": groups,
                "certificates": certificates, "replayed_original_row_terms": terms,
            })
        else:
            forms = gauged_forms(system, PRIME)
            assignment, nodes = find_injective(forms, PRIME, deadline)
            result.update({"completion_dimension": len(forms[0]) - 1, "completion_nodes": nodes})
            if assignment is None:
                complete, count = independent_exhaustion(
                    independent_words, independent_rows, cards, PRIME, deadline,
                )
                assert complete
                result.update({"status": "EXHAUSTED", "independent_assignments": count})
            else:
                witness = scalar_witness(evaluate(forms, assignment, PRIME), cards, words, rows, PRIME)
                verification = replay_deck(witness, independent_words, independent_rows, PRIME)
                start, coordinates, shifts = witness
                result.update({"status": "FEASIBLE", "start": start, "coordinates": coordinates,
                               "action_scalars": shifts, "replay": verification})
    except BudgetReached:
        result["capped"] = True
    result.update({"cpu_seconds": process_time() - cpu_start, "wall_seconds": monotonic() - wall_start})
    assert result["cpu_seconds"] < CATALOGUE_CPU
    save(name, result)
    print(name, {key: result.get(key) for key in ("status", "forced_pairs", "nullity", "cpu_seconds")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        started = process_time()
        receipt = controls(replay_decks)
        receipt["cpu_seconds"] = process_time() - started
        save("controls", receipt)
        print(receipt)
    else:
        run_catalogue(stage)


if __name__ == "__main__":
    main()
