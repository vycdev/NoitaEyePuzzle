"""Frozen synthetic audit of a known-machine classifier, not key recovery."""
from collections import Counter, deque
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import time

from perfect_isomorphism_machine import classify, decode


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/perfect_isomorphism_machine_v1"


def direct_pattern_oracle(transitions, outputs):
    """Check the definition by a finite state-pair/partial-bijection graph."""
    n, actions = len(transitions[0]), range(len(transitions))
    explored = 0
    for left in range(n):
        for right in range(left + 1, n):
            start = (left, right, ())
            queue, seen = deque([start]), {start}
            while queue:
                q, r, pairs = queue.popleft()
                explored += 1
                forward, backward = dict(pairs), {v: k for k, v in pairs}
                for a in actions:
                    x, y = outputs[a][q], outputs[a][r]
                    if (x in forward and forward[x] != y) or (y in backward and backward[y] != x):
                        return False, explored
                    extension = forward | {x: y}
                    following = (transitions[a][q], transitions[a][r], tuple(sorted(extension.items())))
                    if following not in seen:
                        seen.add(following)
                        queue.append(following)
    return True, explored


def transitive(transitions):
    reachable = {0}
    while True:
        following = reachable | {row[q] for row in transitions for q in reachable}
        if following == reachable:
            return len(reachable) == len(transitions[0])
        reachable = following


def literal(transitions, outputs, q, word):
    result = []
    for a in word:
        result.append(outputs[a][q])
        q = transitions[a][q]
    return result


def check_representation(transitions, outputs, model):
    decks = model["decks_by_original_state"]
    positions, permutations = model["output_positions_before_update"], model["permutations"]
    alphabet = set(itertools.chain.from_iterable(outputs))
    n, m = len(decks), len(transitions)
    assert all(set(d) == alphabet and len(d) == len(alphabet) for d in decks)
    for q in range(n):
        for a in range(m):
            assert decks[q][positions[a]] == outputs[a][q]
            assert [decks[q][r] for r in permutations[a]] == decks[transitions[a][q]]
    reversible = all(len({outputs[a][q] for a in range(m)}) == m for q in range(n))
    no_repeat = all(outputs[a][q] != outputs[b][transitions[a][q]]
                    for q in range(n) for a in range(m) for b in range(m))
    assert reversible == model["one_step_reversible"]
    assert no_repeat == model["no_adjacent_repeats_for_any_word"]
    if reversible:
        word = list(range(m)) + list(reversed(range(m))) + list(range(m)) * 2
        for q in range(n):
            assert decode(model, q, literal(transitions, outputs, q, word)) == word


def check_countercertificate(transitions, outputs, model):
    witness = model["witness"]
    word = [a for a, repeat in witness["positive_word_runs"] for _ in range(repeat)]
    assert len(word) == witness["word_length"]
    i, j = witness["output_indices"]
    assert 0 <= i < j < len(word)
    for field, expected in (("equal_start", True), ("unequal_start", False)):
        emitted = literal(transitions, outputs, witness[field], word)
        assert (emitted[i] == emitted[j]) == expected


def larger_controls():
    fixtures = []
    # Redundant hidden bit; the first action cycles through all 2*p states.
    for p, steps in ((3, (1, 2)), (83, (1, 2, 3))):
        transition = [[2 * ((q // 2 + s) % p) + ((q % 2) ^ (s % 2))
                       for q in range(2 * p)] for s in steps]
        output = [[(37 * ((q // 2 + s) % p) + 11) % p
                   for q in range(2 * p)] for s in steps]
        fixtures.append((f"hidden_bit_{p}", transition, output,
                         {"output_alphabet_size": p, "observational_state_count": p,
                          "one_step_reversible": True, "no_adjacent_repeats_for_any_word": True}))
    fixtures.append(("overlapping_images", [[1, 2, 0], [1, 2, 0]], [[0, 1, 2], [1, 2, 0]],
                     {"output_alphabet_size": 3, "observational_state_count": 3,
                      "one_step_reversible": True, "no_adjacent_repeats_for_any_word": False,
                      "common_post_update_slot_in_this_representation": False}))
    fixtures.append(("constant_readout", [[1, 2, 0]], [[0, 0, 0]],
                     {"output_alphabet_size": 1, "observational_state_count": 1,
                      "one_step_reversible": True, "no_adjacent_repeats_for_any_word": False}))
    # Right regular action of S3. The slot shuffles do not commute.
    group = list(itertools.permutations(range(3)))
    number = {p: i for i, p in enumerate(group)}
    for include_identity in (False, True):
        generators = group if include_identity else group[1:]
        transition = [[number[tuple(q[g[i]] for i in range(3))] for q in group] for g in generators]
        fixtures.append(("s3_with_identity" if include_identity else "s3_without_identity",
                         transition, [list(row) for row in transition],
                         {"output_alphabet_size": 6, "observational_state_count": 6,
                          "one_step_reversible": True,
                          "no_adjacent_repeats_for_any_word": not include_identity}))
    return fixtures


def run():
    protocol = json.loads((OUT / "PROTOCOL.json").read_text())
    for name, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    started = time.monotonic()
    counts, census, row_hash = Counter(), {}, hashlib.sha256()
    complete = True
    for n in range(1, 4):
        local = Counter()
        for pair in itertools.product(itertools.permutations(range(n)), repeat=2):
            transitions = [list(row) for row in pair]
            for values in itertools.product(range(3), repeat=2 * n):
                if time.monotonic() - started > protocol["budget_seconds"]:
                    complete = False
                    break
                outputs = [list(values[:n]), list(values[n:])]
                model = classify(transitions, outputs)
                status = model["status"]
                if not transitive(transitions):
                    assert status == "OUTSIDE_CLASS_NOT_TRANSITIVE"
                else:
                    accepted, explored = direct_pattern_oracle(transitions, outputs)
                    counts["oracle_product_states_explored"] += explored
                    assert accepted == (status == "EXACT_DECK_REPRESENTATION")
                    if accepted:
                        check_representation(transitions, outputs, model)
                    else:
                        assert status == "NOT_PERFECTLY_ISOMORPHIC"
                        check_countercertificate(transitions, outputs, model)
                local[status] += 1
                counts["machines"] += 1
                row = [transitions, outputs, model]
                row_hash.update((json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n").encode())
            if not complete:
                break
        census[str(n)] = dict(sorted(local.items()))
        if not complete:
            break
    controls = []
    if complete:
        for name, transition, output, expected in larger_controls():
            if time.monotonic() - started > protocol["budget_seconds"]:
                complete = False
                break
            model = classify(transition, output)
            assert model["status"] == "EXACT_DECK_REPRESENTATION"
            check_representation(transition, output, model)
            assert all(model[k] == v for k, v in expected.items()), name
            if name.startswith("s3_"):
                permutations = model["permutations"]
                assert any([a[b[i]] for i in range(6)] != [b[a[i]] for i in range(6)]
                           for a in permutations for b in permutations)
            controls.append({"name": name, "state_count": len(transition[0]), **expected,
                             "model_sha256": hashlib.sha256(json.dumps(model, sort_keys=True).encode()).hexdigest()})
        assert classify([[0, 0]], [[0, 1]])["status"] == "OUTSIDE_CLASS_NONBIJECTIVE_TRANSITION"
        assert classify([[1, 0, 3, 2]], [[0, 1, 0, 1]])["status"] == "OUTSIDE_CLASS_NOT_TRANSITIVE"
    complete = complete and time.monotonic() - started <= protocol["budget_seconds"]
    return {"status": "PASS" if complete else "UNKNOWN_BUDGET_CAP", "counts": dict(counts),
            "census": census, "census_rows_sha256": row_hash.hexdigest(), "larger_controls": controls,
            "boundary_controls": "PASS" if complete else "INCOMPLETE",
            "scope": "Synthetic known-machine classification and representation only; no Eye input or key recovery."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = run()
    if args.verify:
        assert result == json.loads((OUT / "RESULT.json").read_text())
    else:
        with (OUT / "RESULT.json").open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
