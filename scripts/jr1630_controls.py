"""Independent exhaustive toy oracles and known-key physical controls."""

from collections import Counter
from itertools import permutations, product
from random import Random

from jr1630_exact import check_proof, solve
from jr1630_model import (A, N, READERS, digest, endpoints, from_pulls, positions, replay,
                          tie_mask, witness_row)

TOYS = ((4, (0, 2), (4, 1, 4), (2, 4)), (5, (0, 2), (4, 2, 4), (0, 2)))
KNOWN_SEED = 16300091


def projected(output, times):
    sequence = tuple(output[t] for t in times)
    labels = tuple(dict.fromkeys(sequence))
    return tuple(labels.index(value) for value in sequence)


def direct(size, readers, geometry, max_width, check):
    """Enumerate perturbations and push full decks from a canonical reset."""
    times = positions(geometry)
    span = times[-1] + 1
    identity = tuple(range(size))
    menu = []
    for reader in readers:
        legal = []
        for row in permutations(identity):
            width = sum(a != b for a, b in zip(identity, row, strict=True))
            if width <= max_width and row[(reader - 1) % size] not in readers:
                legal.append((width, row))
        menu.append(legal)
    counts, samples, keys = Counter(), {}, 0

    def visit(history, output, deck):
        if len(history) == span:
            if all(output[a] == output[b] for a, b in endpoints(geometry)):
                relation = (width, tie_mask(history, geometry), projected(output, times))
                counts[relation] += 1
                samples.setdefault(relation, (history, pulls))
            return
        for letter, (reader, push) in enumerate(zip(readers, pushes, strict=True)):
            moved = [None] * size
            for origin, glyph in enumerate(deck):
                moved[push[origin]] = glyph
            visit(history + (letter,), output + (deck[reader],), moved)

    for rows in product(*menu):
        check()
        keys += 1
        width = max(w for w, _ in rows)
        pushes = tuple(tuple(row[(p - 1) % size] for p in identity) for _, row in rows)
        pulls = tuple(tuple(push.index(p) for p in identity) for push in pushes)
        visit((), (), identity)
    return counts, samples, keys


def backward(size, readers, geometry, max_width, check):
    """Enumerate full pull rows, deriving each observation by tracing its reader backward."""
    times = positions(geometry)
    span = times[-1] + 1
    menu = []
    for reader in readers:
        legal = []
        for pull in permutations(range(size)):
            width = sum(p != (target + 1) % size for target, p in enumerate(pull))
            if width <= max_width and all(pull[target] != reader for target in readers):
                legal.append((width, pull))
        menu.append(legal)
    counts, keys = Counter(), 0
    for chosen in product(*menu):
        check()
        keys += 1
        width = max(w for w, _ in chosen)
        pulls = [row for _, row in chosen]
        for word in product(range(len(readers)), repeat=span):
            labels = []
            for time in times:
                origin = readers[word[time]]
                for before in range(time - 1, -1, -1):
                    origin = pulls[word[before]][origin]
                labels.append(origin)
            if not all(labels[times.index(a)] == labels[times.index(b)] for a, b in endpoints(geometry)):
                continue
            first, second = endpoints(geometry)
            mask = int(word[first[0]] == word[first[1]]) + 2 * int(word[second[0]] == word[second[1]])
            seen = []
            for glyph in labels:
                if glyph not in seen:
                    seen.append(glyph)
            counts[width, mask, tuple(seen.index(g) for g in labels)] += 1
    return counts, keys


def all_patterns(size, geometry):
    times = positions(geometry)
    paired = {b: a for a, b in endpoints(geometry)}

    def enumerate_prefix(known, largest):
        if len(known) == len(times):
            yield known
            return
        t = times[len(known)]
        choices = (known[times.index(paired[t])],) if t in paired else range(min(size, largest + 2))
        for glyph in choices:
            if known and times[len(known) - 1] + 1 == t and known[-1] == glyph:
                continue
            yield from enumerate_prefix(known + (glyph,), max(largest, glyph))

    return tuple(enumerate_prefix((), -1))


def sample_for(samples, size, readers, geometry, pattern, mask, width):
    key = min(key for key in samples if key[1:] == (mask, pattern) and key[0] <= width)
    history, pulls = samples[key]
    witness = from_pulls(tuple(range(size)), history, pulls)
    return witness_row(witness, (geometry, pattern), mask, readers, width, keep=True)


def tiny(check):
    reports, contrast = [], None
    for size, readers, geometry, widths in TOYS:
        width_cap = max(widths)
        counts, samples, keys = direct(size, readers, geometry, width_cap, check)
        alt_counts, alt_keys = backward(size, readers, geometry, width_cap, check)
        assert counts == alt_counts and keys == alt_keys
        patterns = all_patterns(size, geometry)
        assert all(pattern in patterns for _, _, pattern in counts)
        rows = []
        for width in widths:
            feasible, excluded = 0, 0
            for pattern in patterns:
                for mask in range(4):
                    check()
                    expected = any((w, mask, pattern) in counts for w in range(width + 1))
                    state, data = solve(size, readers, width, (geometry, pattern), mask, check, limited=False, certify=False)
                    if expected:
                        assert state == "FEASIBLE", (size, width, pattern, mask, state)
                        witness_row(data, (geometry, pattern), mask, readers, width)
                        feasible += 1
                    else:
                        assert state == "UNSAT", (size, width, pattern, mask, state)
                        excluded += 1
            rows.append(dict(width=width, feasible=feasible, exclusions_verified_by_both_enumerators=excluded))
        reports.append(dict(sites=size, readers=readers, geometry=geometry, widths=rows,
                            keys=keys, histories=keys * len(readers) ** (positions(geometry)[-1] + 1),
                            matching_histories=sum(counts.values()), patterns=len(patterns),
                            count_digest=digest(sorted(counts.items()))))
        narrow, unrestricted = widths
        for pattern in patterns:
            def attainable(mask, cap):
                return any((w, mask, pattern) in counts for w in range(cap + 1))

            if not attainable(3, narrow) and attainable(3, unrestricted) and all(
                    attainable(mask, narrow) for mask in (1, 2)):
                state, proof = solve(size, readers, narrow, (geometry, pattern), 3, check, limited=False)
                assert state == "VERIFIED_EXCLUSION"
                contrast = dict(sites=size, readers=readers, geometry=geometry, pattern=pattern,
                                narrow=narrow, wider=unrestricted,
                                checked_proof_id=digest((proof["clauses"], proof["proof"])),
                                proof_steps=len(proof["proof"]), proof_lines=proof["proof"],
                                first_only=sample_for(samples, size, readers, geometry, pattern, 1, narrow),
                                second_only=sample_for(samples, size, readers, geometry, pattern, 2, narrow),
                                wider_both=sample_for(samples, size, readers, geometry, pattern, 3, unrestricted))
                break
    assert contrast is not None, "Toy contrast missing"
    return reports, contrast


def known_key(check):
    from mt1626_packets import encrypt, moves

    rng = Random(KNOWN_SEED)
    audits = []
    for arm in ("W4", "FREE"):
        check()
        reset = list(range(N))
        rng.shuffle(reset)
        word = [rng.randrange(A) for _ in range(149)]
        pulls, _ = moves(arm, KNOWN_SEED)
        output = encrypt([word], reset, pulls, READERS)[0]
        width = 4 if arm == "W4" else N
        actual = replay(from_pulls(reset, word, pulls), READERS, width)
        assert tuple(output) == actual
        relabelled = [(7 * g + 19) % N for g in reset]
        renamed_output = replay(from_pulls(relabelled, word, pulls), READERS, width)
        assert renamed_output == tuple((7 * g + 19) % N for g in actual)
        audits.append(dict(arm=arm, characters=len(actual), sha256=digest(actual)))
    return audits


def precheck(check):
    clauses = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
    assert check_proof(clauses, ["2 0", "0"], 2, check)
    assert not check_proof(clauses, ["0"], 2, check)
    assert not check_proof(clauses, ["2 0"], 2, check)
    assert not check_proof(clauses, ["3 0", "0"], 2, check)
    reports, contrast = tiny(check)
    return dict(toys=reports, toy_contrast=contrast, known_key=known_key(check),
                proof_tamper_rejections=3)
