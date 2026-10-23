"""Independent literal class-XGAK oracle and bounded structural audit (no fitting)."""
import argparse
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
PARTITIONS = {
    "Q_green": ["MGICRTK", "ABDEFHJLNOPQ", "SUVWXYZ0123456789"],
    "Q_blue": ["MGICRTK", "ABDEFHJLNOP", "SUVWXYZ0123456789Q"],
}
PUBLIC_TEXTS = [
    "MAGICK0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "THESHAREDDECKREADSEACHLETTERTHENSHUFFLES",
    "QGREENQBLUE0123456789REPEATREPEATSYNCHRONY",
]
PACKET = [("east4", 68, 102, "west4", 71, 105),
          ("east4", 68, 98, "east5", 69, 99),
          ("east5", 66, 99, "west4", 68, 101),
          ("east3", 86, 109, "west1", 55, 78)]


def class_map(alphabet, groups):
    assert len(set("".join(groups))) == len("".join(groups))
    assert set(alphabet) <= set("".join(groups))
    return [next(i for i, g in enumerate(groups) if a in g) for a in alphabet]


def validate(key):
    n, a = len(key["deck"]), len(key["read"])
    assert sorted(key["deck"]) == list(range(n))
    assert len(set(key["read"])) == a
    assert all(0 <= x < n for x in key["read"])
    assert len(key["classes"]) == a
    assert all(sorted(s) == list(range(n)) for s in key["shuffles"])


def make_key(n, classes, seed):
    """Fill read-site images first, excluding the emitting class's read sites.

    This directly enforces s_class(a)[k_b] != k_a for every a,b. It does not
    use the upstream inverse-permutation generator or its encryption code.
    """
    rng = random.Random(seed)
    read = rng.sample(range(n), len(classes))
    shuffles = []
    for c in range(max(classes) + 1):
        forbidden = {read[a] for a, ca in enumerate(classes) if ca == c}
        candidates = [p for p in range(n) if p not in forbidden]
        assert len(candidates) >= len(read), "No all-pairs no-double key exists"
        images = rng.sample(candidates, len(read))
        s = [None] * n
        for p, q in zip(read, images):
            s[p] = q
        remaining = [p for p in range(n) if p not in images]
        rng.shuffle(remaining)
        for p in range(n):
            if s[p] is None:
                s[p] = remaining.pop()
        shuffles.append(s)
    deck = rng.sample(range(n), n)
    key = dict(deck=deck, read=read, classes=list(classes), shuffles=shuffles)
    validate(key)
    return key


def encode(key, plaintext, trace=False):
    d, out, states = key["deck"][:], [], []
    for a in plaintext:
        if trace:
            states.append(d[:])
        out.append(d[key["read"][a]])
        s = key["shuffles"][key["classes"][a]]
        d = [d[q] for q in s]
    if trace:
        return out, states + [d]
    return out


def decode(key, ciphertext):
    d, out = key["deck"][:], []
    for c in ciphertext:
        matches = [a for a, p in enumerate(key["read"]) if d[p] == c]
        if len(matches) != 1:
            raise ValueError("ciphertext has no unique legal readout")
        a = matches[0]
        out.append(a)
        d = [d[q] for q in key["shuffles"][key["classes"][a]]]
    return out


def forbidden_pairs(key):
    k, cls, sig = key["read"], key["classes"], key["shuffles"]
    return [[a, b] for a in range(len(k)) for b in range(len(k))
            if sig[cls[a]][k[b]] == k[a]]


def intervals(positions):
    result = []
    for _, run in itertools.groupby(enumerate(positions), lambda x: x[1] - x[0]):
        run = [p for _, p in run]
        result.append([run[0], run[-1] + 1])
    return result


def synthetic_checks():
    rows = []
    idx = {a: i for i, a in enumerate(ALPHABET)}
    pts = [[idx[a] for a in text] for text in PUBLIC_TEXTS]
    for version, groups in PARTITIONS.items():
        cls = class_map(ALPHABET, groups)
        counts = Counter(cls)
        for trial in range(21):
            if trial:
                shuffled = list(ALPHABET)
                random.Random(2026102300 + trial).shuffle(shuffled)
                sizes = [len(g) for g in groups]
                offset, random_groups = 0, []
                for size in sizes:
                    random_groups.append("".join(shuffled[offset:offset + size]))
                    offset += size
                used = class_map(ALPHABET, random_groups)
            else:
                used = cls
            key = make_key(83, used, 202610230 + trial)
            assert not forbidden_pairs(key)
            for a, b in itertools.product(range(36), repeat=2):
                pair = encode(key, [a, b])
                assert pair[0] != pair[1]
            for pt in pts:
                ct = encode(key, pt)
                assert decode(key, ct) == pt
                assert all(x != y for x, y in zip(ct, ct[1:]))
            # Every ordered letter pair, with a common prefix and a fixed suffix.
            pt = pts[0][:6] + [0] + pts[1]
            same, different, later_visible = 0, 0, 0
            for a, b in itertools.product(range(36), repeat=2):
                if a == b:
                    continue
                left, right = pt[:], pt[:]
                left[6], right[6] = a, b
                x, dx = encode(key, left, True)
                y, dy = encode(key, right, True)
                assert x[6] != y[6]
                if used[a] == used[b]:
                    assert [i for i in range(len(x)) if x[i] != y[i]] == [6]
                    assert dx == dy
                    same += 1
                else:
                    assert all(dx[i] != dy[i] for i in range(7, len(dx)))
                    later_visible += any(u != v for u, v in zip(x[7:], y[7:]))
                    different += 1
            # Same class-word opportunities on fixed literal substrings, not a
            # mined language claim; count ordered distinct four-character words.
            words = sorted({text[i:i + 4] for text in PUBLIC_TEXTS
                            for i in range(len(text) - 3)})
            candidates = len(words) * (len(words) - 1)
            equivalent_words = sum(
                tuple(used[idx[a]] for a in x) == tuple(used[idx[a]] for a in y)
                for x in words for y in words if x != y)
            rows.append(dict(partition=version, random_trial=trial,
                             class_sizes=sorted(counts.values()), round_trips=len(pts),
                             pair_legality_checks=36 * 36,
                             same_class_substitutions=same,
                             different_class_substitutions=different,
                             different_class_later_output_diff=later_visible,
                             distinct_fourgrams=len(words), ordered_fourgram_pairs=candidates,
                             matching_class_fourgram_pairs=equivalent_words))
    # Explicit exceptional case: unequal states can have an identical suffix
    # of observed outputs. The two shuffles differ only on never-read sites.
    key = dict(deck=list(range(6)), read=[0, 1], classes=[0, 1],
               shuffles=[[2, 3, 0, 1, 4, 5], [2, 3, 0, 1, 5, 4]])
    x, dx = encode(key, [0] + [0] * 20, True)
    y, dy = encode(key, [1] + [0] * 20, True)
    assert not forbidden_pairs(key)
    assert x[0] != y[0] and x[1:] == y[1:]
    assert all(a != b for a, b in zip(dx[1:], dy[1:]))
    # Distinct, commuting legal shuffles allow compensated AB/BA class edits.
    key2 = dict(deck=list(range(6)), read=[0, 1], classes=[0, 1],
                shuffles=[[2, 3, 4, 5, 0, 1], [4, 5, 0, 1, 2, 3]])
    assert not forbidden_pairs(key2)
    _, da = encode(key2, [0, 1], True)
    _, db = encode(key2, [1, 0], True)
    assert da[1] != db[1] and da[2] == db[2]
    # A second original key differs on an entirely unobserved invariant orbit.
    # This changes a generator's cycle type, so even without fixing D0 it is
    # not conjugate. It produces identical outputs for EVERY plaintext word.
    alternative = json.loads(json.dumps(key))
    alternative["shuffles"][0][4:6] = [5, 4]
    assert not forbidden_pairs(alternative)
    checked = 0
    for length in range(11):
        for pt in itertools.product(range(2), repeat=length):
            assert encode(key, pt) == encode(alternative, pt)
            checked += 1
    return dict(rows=rows, trials_per_partition=21,
                unequal_states_identical_20_output_suffix=dict(key=key, left=x, right=y),
                compensating_different_class_edits=dict(key=key2, left=[0, 1], right=[1, 0]),
                nonidentifiable_original_key=dict(original=key, alternative=alternative,
                    exhaustive_words_through_length_10=checked,
                    proof="Read-site orbits stay in {0,1,2,3}; the generators differ only on {4,5}. "
                          "Class 0 has cycle types (2,2,1,1) versus (2,2,2), so no position gauge relates them."))


def structural_checks():
    """Only exact approved public message file; no solver or plaintext guesses."""
    path = ROOT / "data/derived/messages.json"
    raw = path.read_bytes()
    messages = {name: m["values"] for name, m in json.loads(raw)["messages"].items()}
    groups = [("east1", "west1", "east2", 24), ("east4", "west4", "east5", 20)]
    pairs = []
    for a, b, c, end in groups:
        assert messages[a][1:end + 1] == messages[b][1:end + 1] == messages[c][1:end + 1]
        for left, right in itertools.combinations([a, b, c], 2):
            x, y = messages[left], messages[right]
            eq = [i for i in range(1, min(len(x), len(y))) if x[i] == y[i]]
            neq = [i for i in range(1, min(len(x), len(y))) if x[i] != y[i]]
            pairs.append(dict(left=left, right=right, shared_opening=[1, end + 1],
                              equal_intervals=intervals(eq), different_intervals=intervals(neq),
                              isolated_mismatches=[i for i in neq if i > 1 and i + 1 < min(len(x), len(y))
                                                   and x[i-1] == y[i-1] and x[i+1] == y[i+1]],
                              first_divergence=end+1,
                              single_substitution_only=len(neq) == 1))
    packet = []
    for left, a, b, right, c, d in PACKET:
        x, y = messages[left][a:b], messages[right][c:d]
        forward, inverse, conflicts = {}, {}, []
        for i, (u, v) in enumerate(zip(x, y)):
            if (u in forward and forward[u] != v) or (v in inverse and inverse[v] != u):
                conflicts.append(i)
            forward[u], inverse[v] = v, u
        witnesses = []
        for i, j in itertools.combinations(range(len(x)), 2):
            if x[i] == x[j]:
                witnesses.append(dict(left=[a+i, a+j], right=[c+i, c+j],
                                      labels=[x[i], y[i]], matches=y[i] == y[j]))
        packet.append(dict(left=left, left_span=[a,b], right=right, right_span=[c,d],
                           length=len(x), bijective=not conflicts, conflicts=conflicts,
                           partial_map=sorted([u,v] for u,v in forward.items()),
                           equal_label_offsets=[i for i,(u,v) in enumerate(zip(x,y)) if u == v],
                           repeated_symbol_pairs=witnesses,
                           repeat_pair_count=len(witnesses),
                           extra_occurrences=len(x)-len(set(x)),
                           singleton_count=sum(n==1 for n in Counter(x).values())))
    return dict(input=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest(),
                coordinates="zero-based original c positions; half-open intervals; c0 metadata/no update",
                pair_checks=pairs, sparse_packet=packet)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["synthetic", "structural"])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    result = synthetic_checks() if args.mode == "synthetic" else structural_checks()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {args.mode}: {args.out}")
