"""Synthetic-only exact variable-length codeword prototype; no puzzle input.

Each observed cipher label emits one shared, nonempty Unicode string of length
1..L. Concatenation must equal each supplied complete target, without padding,
skips, reversal, hidden state or a separate key per body. This is a stationary
polygraphic codebook, not a one-character homophone or a general compression
decoder. The tiny input bounds below are deliberate; no production solver is
claimed. A future fixed-source screen must predeclare sources and length bound.
"""

from itertools import product
import json


class NodeLimit(Exception):
    pass


def solve(cipher_bodies, target_bodies, max_token_length=3, node_cap=20000):
    """Find one exact shared key, exhaust the finite search, or return UNKNOWN.

    At an unseen label the only candidates are the next target prefixes of
    lengths 1..L. Every feasible key must take one of those branches. Repeated
    labels use the assigned string literally. Remaining-length bounds only
    remove impossible branches. Bodies preserve the shared key and reset their
    target cursor. The budget counts entered DFS nodes, including the root.
    """
    if type(max_token_length) is not int or not 1 <= max_token_length <= 3:
        raise ValueError("token length must be an integer in 1..3")
    if type(node_cap) is not int or not 1 <= node_cap <= 1000000:
        raise ValueError("node cap must be an integer in 1..1000000")
    if not isinstance(cipher_bodies, (tuple, list)) or not 1 <= len(cipher_bodies) <= 2:
        raise ValueError("one or two tiny bodies required")
    if not isinstance(target_bodies, (tuple, list)) or len(target_bodies) != len(cipher_bodies):
        raise ValueError("one complete target per body required")
    bodies = tuple(tuple(body) for body in cipher_bodies)
    targets = tuple(target_bodies)
    if not all(body and all(type(c) is int and 0 <= c < 83 for c in body) for body in bodies):
        raise ValueError("nonempty bodies of integer labels 0..82 required")
    if sum(map(len, bodies)) > 16 or not all(type(t) is str and len(t) <= 48 for t in targets):
        raise ValueError("synthetic bounds: 16 cipher positions and 48 target characters per body")
    key = {}
    nodes = 0

    def feasible_lengths(b, i, j):
        for k in range(b, len(bodies)):
            start = i if k == b else 0
            remaining = len(targets[k]) - (j if k == b else 0)
            lo = sum(len(key[c]) if c in key else 1 for c in bodies[k][start:])
            hi = sum(len(key[c]) if c in key else max_token_length for c in bodies[k][start:])
            if not lo <= remaining <= hi:
                return False
        return True

    def visit(b, i, j):
        nonlocal nodes
        if nodes == node_cap:
            raise NodeLimit
        nodes += 1
        while i == len(bodies[b]):
            if j != len(targets[b]):
                return None
            b += 1
            if b == len(bodies):
                return dict(key)
            i = j = 0
        if not feasible_lengths(b, i, j):
            return None
        c = bodies[b][i]
        if c in key:
            token = key[c]
            if targets[b].startswith(token, j):
                return visit(b, i + 1, j + len(token))
            return None
        for length in range(1, max_token_length + 1):
            if j + length > len(targets[b]):
                break
            key[c] = targets[b][j:j + length]
            found = visit(b, i + 1, j + length)
            del key[c]
            if found is not None:
                return found
        return None

    try:
        found = visit(0, 0, 0)
        status = "MATCHED_FIXED_TARGET" if found is not None else "EXCLUDED_FIXED_TARGET"
    except NodeLimit:
        found = None
        status = "UNKNOWN_NODE_LIMIT"
    return {
        "schema": "synthetic-polygraphic-word-equation-v1",
        "status": status,
        "nodes": nodes,
        "max_token_length": max_token_length,
        "key": None if found is None else [[c, found[c]] for c in sorted(found)],
    }


def check_witness(bodies, targets, record):
    """Independent literal concatenation; never trusts a returned target copy."""
    if record["status"] != "MATCHED_FIXED_TARGET":
        assert record["key"] is None
        return
    key = dict(record["key"])
    assert set(key) == {c for body in bodies for c in body}
    assert all(1 <= len(token) <= record["max_token_length"] for token in key.values())
    assert ["".join(key[c] for c in body) for body in bodies] == list(targets)


def literal_oracle_targets(body):
    """Enumerate every A/B codeword assignment of lengths 1..2, without DFS.

    The exhaustive corpus below has at most two observed labels, so this uses
    at most 6**2 assignments. No prefix, length-pruning or owner search calls.
    """
    vocabulary = ("A", "B", "AA", "AB", "BA", "BB")
    labels = sorted(set(body))
    outputs = set()
    for words in product(vocabulary, repeat=len(labels)):
        key = dict(zip(labels, words))
        outputs.add("".join(key[c] for c in body))
    return outputs


def controls():
    cases = [
        ("digraph_plant", ((0, 1, 0, 2, 1), (2, 0)), ("THETHREE", "RETH"), 3, 20000, "MATCHED_FIXED_TARGET"),
        ("same_plant_character_model", ((0, 1, 0, 2, 1), (2, 0)), ("THETHREE", "RETH"), 1, 20000, "EXCLUDED_FIXED_TARGET"),
        ("trigraph_plant", ((0, 1, 0), (0,)), ("THEXTHE", "THE"), 3, 20000, "MATCHED_FIXED_TARGET"),
        ("same_plant_two_character_bound", ((0, 1, 0), (0,)), ("THEXTHE", "THE"), 2, 20000, "EXCLUDED_FIXED_TARGET"),
        ("repeat_contradiction", ((0, 0),), ("AB",), 3, 20000, "EXCLUDED_FIXED_TARGET"),
        ("shared_body_key_contradiction", ((0, 0), (0, 0)), ("AA", "BB"), 3, 20000, "EXCLUDED_FIXED_TARGET"),
        ("separate_body_key_a", ((0, 0),), ("AA",), 3, 20000, "MATCHED_FIXED_TARGET"),
        ("separate_body_key_b", ((0, 0),), ("BB",), 3, 20000, "MATCHED_FIXED_TARGET"),
        ("bounded_unknown", ((0, 1, 0, 2, 1), (2, 0)), ("THETHREE", "RETH"), 3, 1, "UNKNOWN_NODE_LIMIT"),
    ]
    named = []
    for name, bodies, targets, limit, cap, expected in cases:
        result = solve(bodies, targets, limit, cap)
        assert result["status"] == expected, (name, result)
        check_witness(bodies, targets, result)
        named.append({"name": name, "record": result})
    exact_checks = 0
    matches = 0
    for length in range(1, 5):
        for body in product((0, 1), repeat=length):
            oracle = literal_oracle_targets(body)
            for target_length in range(0, 9):
                for chars in product("AB", repeat=target_length):
                    target = "".join(chars)
                    result = solve((body,), (target,), 2, 20000)
                    expected = target in oracle
                    assert result["status"] != "UNKNOWN_NODE_LIMIT"
                    assert (result["status"] == "MATCHED_FIXED_TARGET") == expected
                    check_witness((body,), (target,), result)
                    exact_checks += 1
                    matches += expected
    assert exact_checks == 15330
    return {
        "scope": "synthetic-only; no Eye data or source-text screen",
        "named_controls": named,
        "exhaustive_cases": exact_checks,
        "exhaustive_matches": matches,
        "exhaustive_mismatches": 0,
        "cipher_model_excluded": False,
        "plaintext_or_key_recovered": False,
    }


if __name__ == "__main__":
    print(json.dumps(controls(), indent=2, sort_keys=True))
