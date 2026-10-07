"""Exhaustive tiny-world oracle for the fixed-depth insertion solver.

The encoder below is intentionally independent of solver.encrypt: it performs
the literal emission, removal, and insertion with an adjacent-swap sequence.
Run only after STARTED.json pins this source, menu, and solver hash.
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOLVER = ROOT / "results/fixed_insertion_exact_v2/solver.py"
MENU = OUT / "menu.json"


def literal_encode(deck, insertion_rank, rank_map, plaintext):
    """Emit at stationary rank, then move emitted card by adjacent swaps."""
    state = list(deck)
    ciphertext = []
    for char in plaintext:
        source = rank_map[char]
        emitted = state[source]
        ciphertext.append(emitted)
        state.pop(source)
        # Reintroduce at the end, then bubble left by adjacent swaps.
        state.append(emitted)
        for index in range(len(state) - 1, insertion_rank, -1):
            state[index], state[index - 1] = state[index - 1], state[index]
    return tuple(ciphertext)


def load_solver():
    spec = importlib.util.spec_from_file_location("pinned_fixed_insertion_solver", SOLVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generated_truth(template, n):
    plains = template
    used = sorted(set("".join(plains)))
    truth = set()
    witnesses = {}
    counts = Counter()
    for deck in itertools.permutations(range(n)):
        for k in range(n):
            for ranks in itertools.permutations(range(n), len(used)):
                rank_map = dict(zip(used, ranks))
                counts["worlds"] += 1
                pair = tuple(literal_encode(deck, k, rank_map, body) for body in plains)
                if pair[0][0] == 0 and pair[1][0] == 0:
                    truth.add(pair)
                    witnesses.setdefault(pair, {"initial_deck": deck, "insertion_rank": k, "rank_map": rank_map})
    return truth, witnesses, counts


def candidate_pairs(n, length):
    tail_count = n ** (length - 1)
    for first_tail in itertools.product(range(n), repeat=length - 1):
        first = (0,) + first_tail
        for second_tail in itertools.product(range(n), repeat=length - 1):
            yield first, (0,) + second_tail


def verify_match(result, cipher_pair, plain_pair, n):
    deck = result["initial_deck"]
    k = result["insertion_rank"]
    rank_map = result["rank_map"]
    if sorted(deck) != list(range(n)):
        return "initial_deck is not a permutation"
    if type(k) is not int or not 0 <= k < n:
        return "insertion_rank out of range"
    if len(set(rank_map.values())) != len(rank_map) or any(type(r) is not int or not 0 <= r < n for r in rank_map.values()):
        return "rank_map is not injective into range(N)"
    if any(ch not in rank_map for body in plain_pair for ch in body):
        return "rank_map omits a used character"
    decoded = tuple(literal_encode(deck, k, rank_map, body) for body in plain_pair)
    if decoded != tuple(tuple(body) for body in cipher_pair):
        return {"decoded": decoded, "expected": cipher_pair}
    return None


def main():
    menu = json.loads(MENU.read_text(encoding="utf-8"))
    solver = load_solver()
    started = json.loads((OUT / "STARTED.json").read_text(encoding="utf-8-sig"))
    current = {"solver": sha(SOLVER), "menu": sha(MENU), "oracle": sha(Path(__file__))}
    if current != started["sha256"]:
        raise SystemExit(f"pinned input hash mismatch: {current}")

    rows = []
    false_matches = []
    false_exclusions = []
    unknowns = []
    total = Counter()
    for index, item in enumerate(menu["templates"], 1):
        n = item["n"]
        plains = tuple(item["plain_bodies"])
        truth, generator_witnesses, gen_counts = generated_truth(plains, n)
        total.update(gen_counts)
        expected_per = n ** (2 * (n - 1))
        seen = 0
        counts = Counter()
        for cipher in candidate_pairs(n, len(plains[0])):
            seen += 1
            expected = cipher in truth
            result = solver.recover(cipher, plains, n)
            status = result["status"]
            counts[status] += 1
            if status == "MATCH":
                problem = verify_match(result, cipher, plains, n)
                if problem:
                    false_matches.append({"template_index": index, "cipher": cipher, "problem": problem})
                if not expected:
                    false_matches.append({"template_index": index, "cipher": cipher, "result": result})
            elif status == "EXCLUDED" and expected:
                false_exclusions.append({"template_index": index, "cipher": cipher, "generator_witness": generator_witnesses[cipher], "result": result})
            elif status == "UNKNOWN":
                unknowns.append({"template_index": index, "cipher": cipher, "expected_match": expected, "result": result})
            elif status not in ("MATCH", "EXCLUDED"):
                raise RuntimeError(f"unexpected status {status!r}")
            # EXCLUDED on a nonmember and MATCH on a member are the exact statuses.
            if expected and status == "EXCLUDED":
                continue
            if not expected and status == "MATCH":
                continue
            if status in ("MATCH", "EXCLUDED") and ((status == "MATCH") != expected):
                continue
        if seen != expected_per:
            raise AssertionError((seen, expected_per, n, plains))
        rows.append({
            "template_index": index,
            "n": n,
            "plain_bodies": plains,
            "candidate_count": seen,
            "generated_world_count": gen_counts["worlds"],
            "truth_pair_count": len(truth),
            "statuses": dict(counts),
        })
    summary = {
        "solver_sha256": current["solver"],
        "oracle_sha256": current["oracle"],
        "menu_sha256": current["menu"],
        "template_count": len(rows),
        "comparison_count": sum(r["candidate_count"] for r in rows),
        "generated_world_count": total["worlds"],
        "status_totals": dict(sum((Counter(r["statuses"]) for r in rows), Counter())),
        "false_matches": false_matches,
        "false_exclusions": false_exclusions,
        "unknown_count": len(unknowns),
        "unknowns": unknowns,
        "templates": rows,
    }
    (OUT / "VERDICTS.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "solver_sha256": current["solver"],
        "oracle_sha256": current["oracle"],
        "menu_sha256": current["menu"],
        "template_count": len(rows),
        "comparison_count": summary["comparison_count"],
        "generated_world_count": summary["generated_world_count"],
        "status_totals": summary["status_totals"],
        "false_matches": len(false_matches),
        "false_exclusions": len(false_exclusions),
        "unknown_count": len(unknowns),
        "truth_pair_counts": [row["truth_pair_count"] for row in rows],
    }, indent=2, sort_keys=True))
    if false_matches or false_exclusions or unknowns:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
