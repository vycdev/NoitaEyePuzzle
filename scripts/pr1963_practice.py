"""Extend step 1961's matched synthetic sheets with fork-local spaces."""

from random import Random

from cz1759_model import signature_hits
from el1774_model import universal_no_double
from mk1961_practice import IDENTITY, N, SPACE, Key, build_bank, decrypt, encrypt, make_key, patterns
from nc1957_model import audit
from ra1941_model import derangement

PLANT = 'guarded'
CONTROLS = ('Separator16', 'W4')
ARMS = (PLANT, *CONTROLS)


def separator_key(readers, rng, guarded):
    assert len(set(readers)) == 27
    successors = {(r + 1) % N for r in readers}
    assert not successors.intersection(readers)
    allowed = sorted(set(range(N)) - set(readers) - successors)
    assert len(allowed) == 29
    sites = allowed if guarded else range(N)
    for _ in range(1000):
        space = derangement(rng, sorted(rng.sample(sites, 16)))
        if universal_no_double(space, SPACE, readers):
            return Key(list(readers), rng.sample(range(N), N), IDENTITY, space, frozenset())
    raise RuntimeError('Separator16 space-row draw exhausted')


def matched_source(frame, template, seed, nodes):
    """Reuse the 1961 source and make the source draw common to all three arms."""
    source, _, _ = template
    rng = Random(f'{seed}/source')
    pinned = frame.protected()
    ends = [max(t for body, t in pinned if i == body) for i in range(len(frame.lengths))]
    text = [
        [source[0][0], SPACE] + [
            original[t] if (i, t) in pinned else
            SPACE if t > ends[i] and rng.randrange(5) == 0 else rng.randrange(SPACE)
            for t in range(2, len(original))
        ] for i, original in enumerate(source)
    ]
    root, secondary = nodes[:2]
    assert root['depth'] == 2 and len(root['children']) == 2 and secondary['depth'] == 5
    leaf_children = [[3], [5]]  # W2 and W3 have no nominated windows.
    assert all(group in secondary['children'] for group in leaf_children)
    assert all(any(i in child and j in child for child in root['children'])
               and i not in (3, 5) and j not in (3, 5) for i, _, j, _, _ in frame.windows)
    # Each eligible child has a 1/5 chance to emit space at its fork edge.
    # Select at most one child because space has only one glyph in a common state.
    for depth, children in ((2, root['children']), (5, leaf_children)):
        choice = rng.randrange(5)
        if choice < len(children):
            for i in children[choice]:
                text[i][depth] = SPACE
    # W2/W3 can also emit space on the second clock of their fan.
    for i in (3, 5):
        text[i][6] = SPACE if rng.randrange(5) == 0 else rng.randrange(SPACE)
    return text


def panel(arm, frame, template, source, seed, *, replay):
    _, logical_readers, window_patterns = template
    rng = Random(f'{seed}/key/{arm}')
    key = (make_key(arm, logical_readers, rng) if arm == 'W4'
           else separator_key(logical_readers, rng, guarded=arm == PLANT))
    assert universal_no_double(key.space, SPACE, key.readers)
    assert sum(i != old for i, old in enumerate(key.space)) == (4 if arm == 'W4' else 16)
    bodies = [encrypt(row, key) for row in source]
    if replay:
        for body, row in zip(bodies, source, strict=True):
            recovered = decrypt(body, key)
            assert recovered == row and encrypt(recovered, key) == body
    audit(bodies, frame, 'anchors')
    assert patterns(bodies, frame) == window_patterns
    return bodies, len(signature_hits(bodies))


def roundtrips(frame, seed, n, tick):
    rng = Random(seed)
    cells = 0
    consecutive_spaces = 0
    for i in range(n):
        tick()
        key = separator_key(build_bank(rng), rng, guarded=True)
        text = [SPACE if rng.randrange(5) == 0 else rng.randrange(SPACE)
                for _ in range(frame.lengths[i % len(frame.lengths)])]
        text[6:8] = [SPACE, SPACE]
        cipher = encrypt(text, key)
        recovered = decrypt(cipher, key)
        assert recovered == text and encrypt(recovered, key) == cipher
        assert all(a != b for a, b in zip(cipher, cipher[1:]))
        cells += len(text)
        consecutive_spaces += sum(a == b == SPACE for a, b in zip(text, text[1:]))
    return dict(messages=n, glyphs=cells, consecutive_space_pairs=consecutive_spaces)
