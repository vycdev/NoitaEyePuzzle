"""Tiny exact calibration for a shared stationary homophone map + one null label."""
from itertools import product
import random

MENU = {
    "seed": 20261005,
    "positive": {
        "source": "ABACADABBCADABACAD",
        "bodies": [[0, 7, 2, 7, 1], [2, 7, 0, 3, 7, 1]],
        "expected_null": 7,
        "expected_map_partial": {0: "A", 1: "C", 2: "B", 3: "A"},
    },
    "negative_two_nulls": {
        "source": "ABACADABBCADABACAD",
        "bodies": [[0, 7, 2, 8, 1], [2, 7, 0, 3, 8, 1]],
    },
    "degenerate_one_character": {
        "source": "AAAAAAAA",
        "bodies": [[0, 7, 0, 7], [0, 7, 0]],
    },
    "incompatible_shared_key": {
        "source": "ABACADABBCADABACAD",
        "bodies": [[0, 7, 2, 7, 1], [2, 7, 0, 3, 7, 4]],
    },
}


def local_options(cipher, source, null_label):
    projected = [x for x in cipher if x != null_label]
    if not projected or not source:
        return []
    opts = []
    for start in range(len(source) - len(projected) + 1):
        mapping = {}
        ok = True
        for label, ch in zip(projected, source[start:start + len(projected)]):
            if label in mapping and mapping[label] != ch:
                ok = False
                break
            mapping[label] = ch
        if ok:
            opts.append((start, mapping))
    return opts


def fast_witnesses(bodies, source, min_chars=2):
    labels = sorted(set().union(*(set(b) for b in bodies)))
    all_witnesses = []
    for null_label in labels:
        by_body = [local_options(body, source, null_label) for body in bodies]
        if any(not opts for opts in by_body):
            continue
        def join(i, shared, starts):
            if i == len(by_body):
                chars = set(shared.values())
                if len(chars) >= min_chars:
                    all_witnesses.append((null_label, tuple(starts), tuple(sorted(shared.items()))))
                return
            for start, local in by_body[i]:
                merged = dict(shared)
                if all(k not in merged or merged[k] == v for k, v in local.items()):
                    merged.update(local)
                    join(i + 1, merged, starts + [start])
        join(0, {}, [])
    return sorted(set(all_witnesses))


def oracle_witnesses(bodies, source, min_chars=2):
    """Literal alignment oracle, directly testing each source position."""
    labels = sorted(set().union(*(set(b) for b in bodies)))
    out = set()
    for null_label in labels:
        choices = []
        for body in bodies:
            projected = [x for x in body if x != null_label]
            if not projected:
                choices = []
                break
            choices.append(range(len(source) - len(projected) + 1))
        if len(choices) != len(bodies):
            continue
        for starts in product(*choices):
            mapping = {}
            valid = True
            for body, start in zip(bodies, starts):
                projected = [x for x in body if x != null_label]
                window = source[start:start + len(projected)]
                if len(window) != len(projected):
                    valid = False
                    break
                for label, ch in zip(projected, window):
                    if label in mapping and mapping[label] != ch:
                        valid = False
                        break
                    mapping[label] = ch
                if not valid:
                    break
            if valid and len(set(mapping.values())) >= min_chars:
                out.add((null_label, tuple(starts), tuple(sorted(mapping.items()))))
    return sorted(out)


def encode(source_window, key, null_label, insert_after):
    out = []
    for i, ch in enumerate(source_window):
        out.append(key[ch][i % len(key[ch])])
        if i in insert_after:
            out.append(null_label)
    return out


def self_test():
    checks = 0
    pos = MENU["positive"]
    fast = fast_witnesses(pos["bodies"], pos["source"])
    oracle = oracle_witnesses(pos["bodies"], pos["source"])
    if fast != oracle:
        raise AssertionError("fast/oracle positive witness mismatch")
    if not any(w[0] == pos["expected_null"] for w in fast):
        raise AssertionError("planted null label not among exact witnesses")
    checks += 1

    for name in ("negative_two_nulls", "incompatible_shared_key"):
        case = MENU[name]
        if fast_witnesses(case["bodies"], case["source"]):
            raise AssertionError(f"{name} unexpectedly matched")
        checks += 1
    if fast_witnesses(MENU["degenerate_one_character"]["bodies"], MENU["degenerate_one_character"]["source"]):
        raise AssertionError("one-character degeneracy guard failed")
    checks += 1

    # Deterministic small exhaustive sample; both algorithms see only toy strings.
    rng = random.Random(MENU["seed"])
    for _ in range(250):
        source = "".join(rng.choice("ABC") for _ in range(7))
        bodies = [[rng.randrange(4) for _ in range(rng.randrange(3, 7))] for _ in range(2)]
        if fast_witnesses(bodies, source) != oracle_witnesses(bodies, source):
            raise AssertionError("random tiny oracle disagreement")
        checks += 1
    return {"status": "PASS", "checks": checks, "positive_witness_count": len(fast),
            "positive_candidate_null_labels": sorted({w[0] for w in fast}),
            "positive_expected_null_recovered_uniquely": sorted({w[0] for w in fast}) == [pos["expected_null"]],
            "fast_oracle_exact_set_equal": True}


if __name__ == "__main__":
    import json
    print(json.dumps(self_test(), sort_keys=True))