"""A permutation-deck plaintext-change bound; no key or language search."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/deck_plaintext_change_v1"


def conflict(left, right, start=0):
    forward, reverse = {}, {}
    for t in range(start, len(left)):
        a, b = left[t], right[t]
        if a in forward and forward[a][0] != b:
            return {"kind": "one_source_two_images", "indices": [forward[a][1], t],
                    "pairs": [[a, forward[a][0]], [a, b]]}
        if b in reverse and reverse[b][0] != a:
            return {"kind": "two_sources_one_image", "indices": [reverse[b][1], t],
                    "pairs": [[reverse[b][0], b], [a, b]]}
        forward[a] = b, t
        reverse[b] = a, t
    return None


def change_bound(left, right):
    assert len(left) == len(right)
    initial = next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), len(left))
    starts, witnesses = [], []
    start = initial
    while start < len(left):
        starts.append(start)
        witness = conflict(left, right, start)
        if witness is None:
            break
        witnesses.append(witness)
        start = witness["indices"][1]
    return {"minimum_arbitrary_bijection_changes": len(starts),
            "identity_prefix_length": initial, "relaxed_segment_starts": starts,
            "conflicts": witnesses}


def exact_dp(left, right):
    """Independent optimal segmentation recurrence for abstract tiny controls."""
    best = [0]
    for end in range(1, len(left) + 1):
        if left[:end] == right[:end]:
            best.append(0)
            continue
        options = []
        for start in range(end):
            pairs = set(zip(left[start:end], right[start:end]))
            valid = len(pairs) == len({a for a, _ in pairs}) == len({b for _, b in pairs})
            if valid:
                options.append(best[start] + 1)
        best.append(min(options))
    return best[-1]


def encode(initial, actions, word, hold=0):
    deck, output = tuple(initial), []
    for p in word:
        deck = tuple(deck[j] for j in actions[p])
        output.append(deck[hold])
    return output


def controls(protocol):
    started = time.monotonic()
    abstract_pairs = encoded_pairs = direct_single_changes = 0
    for length in range(protocol["abstract_max_length"] + 1):
        words = list(itertools.product(range(2), repeat=length))
        for left in words:
            for right in words:
                assert change_bound(left, right)["minimum_arbitrary_bijection_changes"] == exact_dp(left, right)
                abstract_pairs += 1
    for n, length in protocol["deck_controls"]:
        permutations = list(itertools.permutations(range(n)))
        words = list(itertools.product(range(2), repeat=length))
        for actions in itertools.product(permutations, repeat=2):
            for initial in permutations:
                tapes = [encode(initial, actions, word) for word in words]
                for i, left in enumerate(words):
                    for j, right in enumerate(words):
                        differences = [t for t, (a, b) in enumerate(zip(left, right)) if a != b]
                        bound = change_bound(tapes[i], tapes[j])["minimum_arbitrary_bijection_changes"]
                        assert bound <= len(differences)
                        if len(differences) == 1:
                            at = differences[0]
                            assert tapes[i][:at] == tapes[j][:at]
                            assert conflict(tapes[i], tapes[j], at) is None
                            direct_single_changes += 1
                        encoded_pairs += 1
            assert time.monotonic() - started < protocol["control_budget_seconds"]
    assert change_bound([0, 1, 0], [1, 0, 2])["minimum_arbitrary_bijection_changes"] == 2
    return {"status": "PASS_SYNTHETIC_FAMILY_CHECKS", "abstract_pairs": abstract_pairs,
            "encoded_word_pairs": encoded_pairs, "direct_single_change_checks": direct_single_changes,
            "nonvacuous_two_change_example": [[0, 1, 0], [1, 0, 2]],
            "scope": "All stated tiny action permutations and initial decks; no sampled language, unknown-key recovery or Eye access."}


def actual(protocol):
    started = time.monotonic()
    receipt = json.loads((OUT / "CONTROLS.json").read_text())
    assert receipt["status"] == "PASS_SYNTHETIC_FAMILY_CHECKS"
    raw = (ROOT / protocol["packet_path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["packet_sha256"]
    body_rows = json.loads(raw)["body_rows"]
    assert len(body_rows) == 8
    tapes = {}
    for name, body in body_rows:
        key = str(name).lower().replace("_", "").replace("-", "").replace(" ", "")
        if key in {"e1", "east1"}:
            tapes["E1"] = body
        if key in {"w1", "west1"}:
            tapes["W1"] = body
    assert set(tapes) == {"E1", "W1"}
    end, at = protocol["body_prefix_length"], protocol["changed_body_index"]
    assert all(len(b) >= end and all(type(c) is int and 0 <= c < 83 for c in b) for b in tapes.values())
    left, right = tapes["E1"][:end], tapes["W1"][:end]
    identity = left[:at] == right[:at]
    witness = conflict(left, right, at)
    result = change_bound(left, right)
    result.update({"status": "ONE_CHANGE_CLAIM_REJECTED" if not identity or witness else "ONE_CHANGE_RELAXATION_SURVIVES",
                   "prefix_identity_before_claimed_change": identity, "claimed_suffix_conflict": witness,
                   "pair": ["E1", "W1"], "body_prefix_length": end,
                   "changed_body_index": at, "packet_sha256": protocol["packet_sha256"],
                   "indexing": "Zero-based body indices; add 2 for one-based full-message positions including marker.",
                   "scope": "Retrospective test of the published one-change claim under a common-reset, post-update fixed-readout deck. Lower bound only; segment starts are not inferred plaintext edit locations. No general deck exclusion or decoder."})
    assert time.monotonic() - started < protocol["actual_budget_seconds"]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["controls", "claim"])
    args = parser.parse_args()
    protocol_raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(protocol_raw)
    for path, digest in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    result = controls(protocol) if args.mode == "controls" else actual(protocol)
    result["protocol_sha256"] = hashlib.sha256(protocol_raw).hexdigest()
    target = OUT / ("CONTROLS.json" if args.mode == "controls" else "RESULT.json")
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    if target.exists():
        assert target.read_bytes() == rendered, "Preserve existing results."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(rendered.decode(), end="")


if __name__ == "__main__":
    main()
