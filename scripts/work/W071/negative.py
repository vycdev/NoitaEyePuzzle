"""Plant an all-bias successor contradiction with matched Eye inventories."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import time

from nulls import lcp, lcp_profile, no_double
from screen import RESULT, build_constraints, load_bodies, solve, trie
from verify import check_certificate, comparisons, graph_from_prefixes

OUTPUT = Path(RESULT).with_name('negative.json')


def plant(body, cut, pins, depth, residue, seed):
    rng = random.Random(seed)
    pins = {k - 1: v for k, v in pins.items()}
    assert all(cut <= p < len(body) for p in pins)
    shuffled = body[cut:]
    for value in pins.values():
        shuffled.remove(value)
    for attempt in range(1, 65537):
        rng.shuffle(shuffled)
        remain = iter(shuffled)
        word = [*body[:cut], *(pins[p] if p in pins else next(remain) for p in range(cut, len(body)))]
        if sum(word[:depth]) % 101 == residue and no_double(word):
            return word, attempt
    return None, 65536


def structural_replay(bodies, bias):
    graph = graph_from_prefixes(bodies, bias, 101)
    prefixes, residues, _ = graph
    bad, rules = comparisons(graph)
    u, v, w = [prefixes[tuple(bodies[i][:50])] for i in range(3)]
    x, y = [prefixes[tuple(bodies[i][:51])] for i in range(2)]
    a, b = [prefixes[tuple(bodies[i][:51])] for i in range(3, 5)]
    assert len({u, v, w, x, y, a, b}) == 7
    assert residues[u] == residues[v] == residues[w]
    assert residues[x] == residues[y] == residues[a] == residues[b]
    assert all(tuple(sorted(edge)) in bad for edge in [(u, w), (v, w), (x, a), (a, b), (b, y)])
    assert (u, v, x, y) in rules or (v, u, y, x) in rules
    return {'source_residue': residues[u], 'target_residue': residues[x]}


def save(receipt):
    with OUTPUT.open('x') as out:
        out.write(json.dumps(receipt, separators=(',', ':')) + '\n')


def main():
    started = time.monotonic()
    eye = load_bodies()
    cuts = [min(len(word), 1 + max(lcp(word, other) for j, other in enumerate(eye) if j != i))
            for i, word in enumerate(eye)]
    common = set.intersection(*(set(eye[i][cuts[i]:]) for i in range(5)))
    if len(common) < 7:
        save({'status': 'UNKNOWN', 'reason': 'fewer_than_seven_common_tail_glyphs'})
        return
    k, a, c, d, h, j, l = sorted(common)[:7]
    plan = [({50: h, 51: k, 52: a}, 50, 0), ({50: j, 51: k, 52: c}, 50, 0),
            ({50: k, 51: l}, 50, 0), ({51: a, 52: c}, 51, k), ({51: c, 52: d}, 51, k)]
    words, attempts = [], []
    for i, (pins, depth, residue) in enumerate(plan):
        word, tried = plant(eye[i], cuts[i], pins, depth, residue, 711701 + i)
        attempts.append(tried)
        if word is None:
            save({'status': 'UNKNOWN', 'reason': 'shuffle_cap', 'attempts': attempts})
            return
        words.append(word)
    words.extend(eye[5:])
    assert lcp_profile(words) == lcp_profile(eye)
    for original, planted, cut in zip(eye, words, cuts):
        assert original[:cut] == planted[:cut] and Counter(original) == Counter(planted) and no_double(planted)
    nodes = trie(words)
    original_nodes = trie(eye)
    assert len(nodes) == len(original_nodes)
    assert sum(node['incoming'] for node in nodes[1:]) == sum(node['incoming'] for node in original_nodes[1:])
    rows = []
    for bias in range(101):
        proof = structural_replay(words, bias)
        _, conflicts, implications, _ = build_constraints(nodes, bias, 101)
        cert = solve(len(nodes), conflicts, implications)
        assert cert['status'] == 'UNSAT'
        replay = check_certificate(words, bias, 101, cert)
        pair_only = solve(len(nodes), conflicts, [])
        rows.append(dict(proof, bias=bias, pair_only=pair_only['status'], full=cert['status'],
                         propagation_leaves=replay['closure_leaves']))
    counts = dict(Counter(row['pair_only'] for row in rows))
    assert counts.get('SAT', 0) > 0
    save({'status': 'PASS', 'seconds': time.monotonic() - started, 'glyphs': [k, a, c, d, h, j, l],
          'attempts': attempts, 'cuts': cuts, 'pair_only': counts,
          'body_sha256': hashlib.sha256(json.dumps(words, separators=(',', ':')).encode()).hexdigest(),
          'biases': rows})
    print({'pair_only': counts, 'successor_unsat': len(rows), 'attempts': attempts})


if __name__ == '__main__':
    main()
