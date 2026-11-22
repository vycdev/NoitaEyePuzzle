"""Independent physical replay and whole-deck oracles for step 1627."""

from collections import Counter
from itertools import permutations, product


def rename(glyphs):
    order = tuple(dict.fromkeys(glyphs))
    return tuple(order.index(glyph) for glyph in glyphs)


def replay(reset, letters, moves, readers, width):
    """Move each named physical card by its position rather than pulling a deck."""
    size = len(reset)
    assert sorted(reset) == list(range(size))
    assert len(readers) == len(set(readers)) == len(moves)
    assert set(readers) <= set(range(size))
    assert all(0 <= a < len(readers) for a in letters)
    pushes = []
    for letter, row in enumerate(moves):
        sources = {source for source, _ in row}
        destinations = {site for _, site in row}
        assert len(row) == len(sources) and sources == destinations <= set(range(size))
        assert all(source != target for source, target in row)
        assert len(row) <= width
        override = dict(row)
        push = tuple(override.get((site - 1) % size, (site - 1) % size)
                     for site in range(size))
        assert sorted(push) == list(range(size)) and push[readers[letter]] not in readers
        pushes.append(push)
    locations = tuple(reset.index(glyph) for glyph in range(size))
    emitted = []
    for letter in letters:
        emitted.append(locations.index(readers[letter]))
        locations = tuple(pushes[letter][site] for site in locations)
    assert all(a != b for a, b in zip(emitted, emitted[1:]))
    return tuple(emitted)


def check_witness(witness, gap, expected, readers, width, tied):
    assert len(witness.letters) == gap + 3
    assert (witness.letters[0] == witness.letters[gap]) == tied
    emitted = replay(witness.reset, witness.letters, witness.moves, readers, width)
    observed = emitted[:3] + emitted[gap:gap + 3]
    # Check every equality and inequality without the constructor's canonicalizer.
    assert all((observed[i] == observed[j]) == (expected[i] == expected[j])
               for i in range(6) for j in range(i))
    return emitted


def whole_deck_oracle(size, readers, gap, max_width, check):
    """Enumerate pull keys and all letter histories from the identity-label deck."""
    initial = tuple(range(size))
    advance = initial[1:] + initial[:1]
    legal = []
    for reader in readers:
        rows = []
        for pull in permutations(initial):
            width = sum(actual != pure for actual, pure in zip(pull, advance, strict=True))
            if width <= max_width and pull.index(reader) not in readers:
                rows.append((pull, width))
        legal.append(rows)
    answers = {}
    counts = Counter()

    def visit(deck, word, start, tail):
        time = len(word)
        for letter, reader in enumerate(readers):
            card = deck[reader]
            if time == gap and card != start[0]:
                continue
            next_word = word + (letter,)
            next_start = start + (card,) if time <= 2 else start
            next_tail = tail + (card,) if time >= gap else tail
            if time == gap + 2:
                relation = (next_word[0] == next_word[gap], rename(next_start + next_tail))
                counts[relation] += 1
                if relation not in answers or width < answers[relation][0]:
                    answers[relation] = (width, next_word, pulls)
            else:
                visit(tuple(deck[site] for site in pulls[letter]), next_word, next_start, next_tail)

    keys = 0
    for key in product(*legal):
        if keys % 64 == 0:
            check()
        pulls, widths = zip(*key, strict=True)
        width = max(widths)
        visit(initial, (), (), ())
        keys += 1
    return keys, answers, counts


def backward_oracle(size, readers, gap, max_width, check):
    """Independently enumerate push keys and trace each sighting to time zero."""
    sites = range(size)
    pushes = [
        [p for p in permutations(sites) if p[reader] not in readers
         and sum((s - v) % size != 1 for s, v in enumerate(p)) <= max_width]
        for reader in readers
    ]
    words = tuple(product(range(len(readers)), repeat=gap + 3))
    minimum = {}
    counts = Counter()
    keys = 0
    for key in product(*pushes):
        if keys % 64 == 0:
            check()
        inverse = tuple(tuple(row.index(s) for s in sites) for row in key)
        width = max(sum((s - v) % size != 1 for s, v in enumerate(row)) for row in key)

        def initial_site(t, word):
            site = readers[word[t]]
            for k in range(t - 1, -1, -1):
                site = inverse[word[k]][site]
            return site

        for word in words:
            first = readers[word[0]]
            if first != initial_site(gap, word):
                continue
            observed = (first, initial_site(1, word), initial_site(2, word), first,
                        initial_site(gap + 1, word), initial_site(gap + 2, word))
            relation = (word[0] == word[gap], rename(observed))
            minimum[relation] = min(width, minimum.get(relation, size + 1))
            counts[relation] += 1
        keys += 1
    return keys, minimum, counts


def sparse_from_pulls(pulls, size):
    return tuple(tuple(sorted(((source - 1) % size, target)
                              for target, source in enumerate(row)
                              if (source - 1) % size != target)) for row in pulls)
