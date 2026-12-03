"""Sharp one-error correction counterexample and final exact checks."""

from collections import Counter
from itertools import combinations, permutations
import json
from time import perf_counter

from bound import route_disclosures
from repair import (FRESH_CASES, FRESH_SEED, brute_repairs, edges_in, independent_completion,
                    locally_legal, possible_repairs, replays, replace_letter)
from screen import P, RECEIPTS, plants, prefixes
from trades import confirm


MAX_SUPPORT = 9
PACKET_NODES = 1_000_000
TOTAL_LIMIT_SECONDS = 6 * 60


def tiny_distance_audit():
    audit = {}
    for p in (3, 5, 7):
        legal = [perm for perm in permutations(range(p))
                 if len({(y - d) % p for d, y in enumerate(perm)}) == p]
        distance = min(sum(a != b for a, b in zip(left, right)) for left, right in combinations(legal, 2))
        assert distance >= 3
        audit[p] = {"legal_keys": len(legal), "minimum_distance": distance}
    return audit


def correction_demo(witness):
    old, h, new, blocker = witness["switch"]
    shift = witness["true_theta"][blocker]
    original = tuple((y - shift) % P for y in witness["true_theta"])
    alternative = tuple((y - shift) % P for y in witness["alternative_theta"])
    assert original[blocker] == 0
    b2 = (blocker - new) % P
    required = {0, h, b2}
    letters = sorted(required | set([b for b in range(P) if b not in required][:6 - len(required)]))
    differences = [old, new] + [d for d in range(P) if d not in (old, new, blocker)]
    routed = route_disclosures(original, letters, differences)
    if routed["status"] != "SAT":
        return routed
    supplied = [routed["trace"][i] for i in routed["disclosed_indices"]]
    assert len(supplied) == 82 and replays(supplied, original)
    reported = replace_letter(supplied, 0, h)
    alt_repair = replace_letter(reported, 1, b2)
    assert replays(alt_repair, alternative)
    assert not replays(reported, original) and not replays(reported, alternative)
    conflicts = edges_in(reported)
    assert conflicts
    repairs = possible_repairs(reported, letters, conflicts)
    assert repairs == brute_repairs(reported, letters)
    assert {(0, 0), (1, b2)} <= set(repairs)
    return {**routed, "letters": letters, "switch": witness["switch"], "original_theta": original,
            "alternative_theta": alternative, "reported_error_index": 0, "reported_letter": h,
            "conflicts": conflicts, "local_repairs": repairs,
            "one_edit_certificates": ((0, 0), (1, b2))}


def finish_completions(repair, trades, deadline):
    unresolved = [cell for cell in trades["results"] if cell["status"] != "SAT"]
    errors = []
    alternative_repairs = []
    for case_number, (_, theta, trace) in enumerate(plants(FRESH_SEED, FRESH_CASES), start=1):
        _, rows = next(prefixes(trace, (24,)))
        for cell in unresolved:
            if cell["cohort"] == "fresh" and cell["case"] == case_number:
                result = confirm(rows, cell["row"], cell["wrong"], theta, deadline,
                                 max_support=MAX_SUPPORT, node_limit=PACKET_NODES)
                errors.append({"case": case_number, "row": cell["row"], "wrong": cell["wrong"], **result})

        example = repair["fresh"][case_number - 1]["crosschecked_examples"].get("ambiguous")
        if not example:
            continue
        altered = replace_letter(rows, example["row_index"], example["wrong"])
        for (index, letter), prior in zip(example["repairs"], example["completion"]):
            if prior["status"] != "UNKNOWN":
                continue
            packet = replace_letter(altered, index, letter)
            partial = locally_legal(packet)
            assert partial is not None
            if perf_counter() >= deadline:
                status, key, nodes = "NOT_RUN", None, 0
            else:
                status, key, nodes = independent_completion(partial)
            if key is not None:
                assert replays(packet, key)
            alternative_repairs.append({"case": case_number, "index": index, "letter": letter,
                                        "status": "SAT" if key is not None else "UNKNOWN",
                                        "search_status": status, "nodes": nodes,
                                        "key_hex": bytes(key).hex() if key is not None else None})
    assert len(errors) == len(unresolved)
    return errors, alternative_repairs


def run():
    started = perf_counter()
    deadline = started + TOTAL_LIMIT_SECONDS
    bound, repair, trades = [json.loads((RECEIPTS / name).read_text(encoding="utf-8"))
                             for name in ("bound.json", "repair.json", "trades.json")]
    audit = tiny_distance_audit()
    demo = correction_demo(bound["witness"])
    errors, alternatives = finish_completions(repair, trades, deadline)
    receipt = {"tiny_audit": audit, "correction_witness": demo, "extended_errors": errors,
               "alternative_repairs": alternatives,
               "summary": {"extended_errors": Counter(cell["status"] for cell in errors),
                           "alternative_repairs": Counter(cell["status"] for cell in alternatives)},
               "seconds": perf_counter() - started}
    (RECEIPTS / "correction.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("tiny_audit", "summary", "seconds")}, indent=2))
    print("Correction witness:", demo["status"], len(demo.get("trace", ())), "trace rows")


if __name__ == "__main__":
    run()
