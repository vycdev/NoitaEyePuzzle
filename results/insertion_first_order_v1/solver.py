"""Exact tiny first-occurrence order gate for fixed insertion.

For a body with pivot first, partition the post-first deck around pivot k. The
relative order of never-emitted labels on each side is preserved forever; seen
outputs can alter ranks only through deterministic recent-output ordering.
For a first output c on the left, emitted left labels are packed nearest
 the pivot, after the still-never-emitted left labels, so its rank is exactly
 the number of never-emitted left labels preceding c in the unknown initial
 order. For a first output c on the right, emitted right labels are packed
 nearest the pivot, so its rank is N-1 minus the number of never-emitted
 right labels following c. Thus first events impose subset-count membership constraints in P (with the right
count mirrored). Repeated events have ranks independent of this unknown order:
recent same-side outputs determine them. They can constrain side assignment and
P membership, but they do not observe or resolve any still-unseen initial-order
comparisons. P ranks absent from the repeat-event rank set remain unobserved by
that part of the tape.

The solver below enumerates all within-side orders (an exact tiny oracle), then
checks each with literal fixed-insertion replay. Common reset means every body
starts from the same candidate post-first deck. No plaintext or initial deck is
provided as solver input. Calibration only; P is explicitly supplied.
"""
from itertools import permutations


def replay(deck, k, cipher, palette):
    d = list(deck)
    ranks = []
    states = []
    for label in cipher:
        rank = d.index(label)
        if rank not in palette:
            return None
        ranks.append(rank)
        d.pop(rank)
        d.insert(k, label)
        states.append(tuple(d))
    return {"ranks": ranks, "states": states, "ending_deck": d}


def recover(cipher_bodies, n, k, sidebits, palette, node_cap=1000000):
    if type(n) is not int or not 2 <= n <= 7:
        raise ValueError("tiny oracle requires integer 2 <= N <= 7")
    if type(k) is not int or not 1 <= k < n:
        raise ValueError("k must satisfy 1 <= k < N")
    bodies = [list(b) for b in cipher_bodies]
    if not bodies or any(not b for b in bodies):
        raise ValueError("nonempty cipher bodies required")
    if any(type(x) is not int or not 0 <= x < n for b in bodies for x in b):
        raise ValueError("cipher labels must be integers in [0,N)")
    pivot = bodies[0][0]
    if any(b[0] != pivot for b in bodies):
        raise ValueError("common reset requires common first pivot")
    if set(sidebits) != set(range(n)) - {pivot}:
        raise ValueError("sidebits must cover every nonpivot label exactly")
    left = sorted(x for x, bit in sidebits.items() if bool(bit))
    right = sorted(x for x, bit in sidebits.items() if not bool(bit))
    if len(left) != k or len(right) != n-k-1:
        raise ValueError("side counts must match pivot position k")
    P = frozenset(palette)
    if not P or any(type(r) is not int or not 0 <= r < n for r in P):
        raise ValueError("P must be a nonempty set of ranks in [0,N)")
    total = _fact(len(left)) * _fact(len(right))
    if total > node_cap:
        return {"status":"UNKNOWN", "reason":"order enumeration cap", "candidates_examined":0, "candidate_space":total}
    survivors = []
    examined = 0
    for lo in permutations(left):
        for ro in permutations(right):
            deck = list(lo) + [pivot] + list(ro)
            examined += 1
            traces = [replay(deck, k, body, P) for body in bodies]
            if all(t is not None for t in traces):
                survivors.append({"postfirst_deck":deck, "body_traces":traces})
    return {"status":"MATCH" if survivors else "EXCLUDED", "candidates_examined":examined,
            "candidate_space":total, "compatible_decks":survivors}


def _fact(x):
    out = 1
    for q in range(2, x+1): out *= q
    return out


def direct_oracle(cipher_bodies, n, k, sidebits, palette):
    """Independent brute oracle over all N! post-first permutations."""
    pivot = cipher_bodies[0][0]
    expected_left = {x for x in range(n) if x != pivot and sidebits[x]}
    expected_right = set(range(n)) - expected_left - {pivot}
    out = []
    for perm in permutations(range(n)):
        if perm[k] != pivot or set(perm[:k]) != expected_left or set(perm[k+1:]) != expected_right:
            continue
        traces = []
        valid = True
        for body in cipher_bodies:
            d = list(perm); ranks=[]; states=[]
            for label in body:
                rank = d.index(label)
                if rank not in palette:
                    valid = False; break
                ranks.append(rank); d.pop(rank); d.insert(k,label); states.append(tuple(d))
            if not valid: break
            traces.append({"ranks":ranks,"states":states,"ending_deck":d})
        if valid: out.append((list(perm),traces))
    return out


def validate():
    import random
    rng = random.Random(20261008)
    cases = []
    for n in range(3, 8):
        for trial in range(4):
            k = rng.randrange(1, n); pivot = rng.randrange(n)
            others = [x for x in range(n) if x != pivot]; rng.shuffle(others)
            left = others[:k]; side = {x: x in left for x in others}
            deck = left + [pivot] + others[k:]
            tape = [pivot] + [rng.randrange(n) for _ in range(13)]
            positive = recover([tape], n, k, side, range(n))
            oracle = direct_oracle([tape], n, k, side, range(n))
            got = {tuple(x['postfirst_deck']) for x in positive['compatible_decks']}
            assert got == {tuple(x[0]) for x in oracle}
            trace = replay(deck, k, tape, range(n))
            palette = set(trace['ranks'])
            restricted = recover([tape], n, k, side, palette)
            assert tuple(deck) in {tuple(x['postfirst_deck']) for x in restricted['compatible_decks']}
            excluded_palette = set(range(n)) - {trace['ranks'][0]}
            negative = recover([tape], n, k, side, excluded_palette)
            assert negative['status'] == 'EXCLUDED'
            repeated_ranks = {trace['ranks'][i] for i, label in enumerate(tape) if label in tape[:i]}
            cases.append({"N":n,"k":k,"pivot":pivot,"positive_witnesses":len(got),
                "restricted_palette_witnesses":len(restricted['compatible_decks']),
                "negative":"EXCLUDED","supplied_palette":sorted(palette),
                "repeat_event_ranks":sorted(repeated_ranks),
                "palette_ranks_unobserved_at_repeats":sorted(palette-repeated_ranks)})
    # Shared-reset positive/negative check across two bodies.
    n,k,pivot=5,2,4; deck=[1,3,4,0,2]; side={1:True,3:True,0:False,2:False}
    b1=[pivot,1,4,0,1,2,3]; b2=[pivot,0,3,2,1,4]
    traces=[replay(deck,k,b,range(n)) for b in (b1,b2)]
    commonP=set(x for t in traces for x in t['ranks'])
    multi=recover([b1,b2],n,k,side,commonP)
    assert tuple(deck) in {tuple(x['postfirst_deck']) for x in multi['compatible_decks']}
    return {"cases":len(cases),"all_passed":True,"shared_reset_case":"MATCH",
            "case_summaries":cases}

