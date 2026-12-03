"""Audit copy support at the subword edges and construct authentic compensating sources."""

from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from replay import letters, primitive
from primary import (BOOK, MODULUS, OUT, PERIODS, WINDOW, Donors, file_hash, keys, seed, utc, word,
                     write)


BOUNDARY = "W186|boundary-v1"
COMPENSATION = "W186|compensation-v1"
EDGES = ((0, 0), (1, 1), (0, 1))
SUBSPANS = [(a, b) for a in range(9) for b in range(a + 1, 10)]


def background(length, root, period, index):
    rng = seed(root, "filler", period, index)
    return [rng.randrange(MODULUS) for _ in range(length)]


def fill_copy_frame(base, shift_key, sites, copies, origin):
    plain = base.copy()
    for (a, b, _), donor in zip(sites, copies):
        x, y = a + origin[0], b + origin[1]
        assert x + len(donor) < y and y + len(donor) <= len(plain)
        plain[x:x + len(donor)] = donor
        plain[y:y + len(donor)] = donor
    return [(x + shift_key[i % len(shift_key)]) % MODULUS for i, x in enumerate(plain)]


def boundary_case(period, index, sources, verified_runes):
    block, key, _ = keys(period, index, BOUNDARY)
    assert primitive(key) == period
    rng = seed(BOUNDARY, "geometry", period, index)
    sites = []
    for slot in range(12):
        if slot < 6:
            a = b = rng.randrange(period)
        else:
            left = (slot - 6) % 2
            a, b = (block[left] - 1) % period, (block[1 - left] - 1) % period
        base = slot * 5 * period
        sites.append((base + period + a, base + 3 * period + b, slot >= 6))
    frozen = {}
    for origin in EDGES:
        rows = []
        for a, b, _ in sites:
            a += origin[0]
            b += origin[1]
            rows.append([word(key, a + lo, hi - lo) == word(key, b + lo, hi - lo)
                         for lo, hi in SUBSPANS])
        frozen[origin] = rows
    rng = seed(BOUNDARY, "sources", period, index)
    draws = [sources.draw(rng, 9) for _ in sites]
    copy_ranks = []
    for (runo, _, start), ranks in draws:
        independently_read = verified_runes[runo][start:start + 9]
        assert [sources.alphabet.index(char) for char in independently_read] == ranks
        copy_ranks.append(ranks)
    filler = background(len(sites) * 5 * period, BOUNDARY, period, index)
    results = []
    for origin in EDGES:
        glyphs = fill_copy_frame(filler, key, sites, copy_ranks, origin)
        arm = []
        for (a, b, off), target in zip(sites, frozen[origin]):
            a += origin[0]
            b += origin[1]
            delta = [(glyphs[b + i] - glyphs[a + i]) % MODULUS for i in range(9)]
            reference = [0] * 10
            for i, value in enumerate(delta):
                assert value == (key[(b + i) % period] - key[(a + i) % period]) % MODULUS
                reference[i + 1] = reference[i] + int(bool(value))
            calls = [reference[lo] == reference[hi] for lo, hi in SUBSPANS]
            assert calls == target
            supported = [(lo, hi) for (lo, hi), match in zip(SUBSPANS, calls) if match]
            longest = max((hi - lo for lo, hi in supported), default=0)
            extra = [(lo, hi) for lo, hi in ((0, 8), (1, 9), (0, 9)) if (lo, hi) not in supported]
            extensions = [hi - lo for lo, hi in extra] if (1, 8) in supported else []
            arm.append({"deltas": delta, "longest": longest, "false_extensions": extensions})
        results.append(arm)
    return {"period": period, "index": index, "key": key, "block": block, "sites": sites,
            "sources": [at for at, _ in draws], "arms": results}


def central(width):
    return (width - 1) // 2


def flip(literal):
    i = central(len(literal))
    return literal[:i] + literal[i + 1] + literal[i] + literal[i + 2:]


def reference_pair(left, right):
    for a in left:
        for b in right:
            if a[:2] != b[:2]:
                return a, b
    return None


def pair_library(runes, windows, excluded, width):
    positions = {}
    for runo, start in windows:
        if (runo, start) in excluded:
            continue
        for offset in range(start, start + WINDOW - width + 1):
            literal = runes[runo][offset:offset + width]
            i = central(width)
            if literal[i] == literal[i + 1]:
                continue
            occurrences = positions.setdefault(literal, [])
            if len(occurrences) < 2 and (not occurrences or occurrences[0][:2] != (runo, start)):
                occurrences.append((runo, start, offset))
    pairs = []
    for literal, locations in positions.items():
        partner = flip(literal)
        if literal < partner and partner in positions:
            witness = reference_pair(locations, positions[partner])
            if witness is not None:
                pairs.append(witness)
    seed(COMPENSATION, "source-pairs", width, 0).shuffle(pairs)
    return len(positions), pairs


def compensating_keys(period, index, donor, width):
    rng = seed(COMPENSATION, "key", period, index)
    i = central(width)
    first = rng.randrange(period)
    second = (first + rng.randint(8, period - 8)) % period
    y = rng.randrange(MODULUS)
    x = (y + donor[i + 1] - donor[i]) % MODULUS
    assert x != y
    ranks = rng.sample([rank for rank in range(MODULUS) if rank not in (x, y)], period - 9)
    shared = ranks[:i] + [x, y] + ranks[i:5]
    nominal = [-1] * period
    for j, rank in enumerate(shared):
        nominal[(first + j) % period] = nominal[(second + j) % period] = rank
    remaining = iter(ranks[5:])
    nominal = [rank if rank != -1 else next(remaining) for rank in nominal]
    shuffled = nominal.copy()
    a, b = (second + i) % period, (second + i + 1) % period
    shuffled[a], shuffled[b] = shuffled[b], shuffled[a]
    return first, second, nominal, shuffled


def at_source(runes, source, width):
    runo, window, start = source
    assert window % WINDOW == 0 and window <= start <= window + WINDOW - width
    return runes[runo][start:start + width]


def compensation_case(period, index, width, pair, source_runes, audit_runes, alphabet):
    if seed(COMPENSATION, "orientation", period, index).randrange(2):
        pair = pair[::-1]
    normal, moved = [at_source(source_runes, at, width) for at in pair]
    assert [normal, moved] == [at_source(audit_runes, at, width) for at in pair]
    assert normal != moved == flip(normal) and sorted(normal) == sorted(moved)
    regular, competing = [[alphabet.index(char) for char in literal] for literal in (normal, moved)]
    first, second, nominal, shuffled = compensating_keys(period, index, regular, width)
    assert Counter(nominal) == Counter(shuffled)
    assert primitive(nominal) == primitive(shuffled) == period
    a, b = period + first, 3 * period + second
    expected = word(nominal, a, width) == word(nominal, b, width)
    assert expected and word(shuffled, a, width) != word(shuffled, b, width)
    filler = background(5 * period, COMPENSATION, period, index)
    nominal_cipher = fill_copy_frame(filler, nominal, [(a, b, True)], [regular], (0, 0))
    assert nominal_cipher[a:a + width] == nominal_cipher[b:b + width]
    alternate_plain = [(cipher - shuffled[t % period]) % MODULUS for t, cipher in enumerate(nominal_cipher)]
    assert alternate_plain[a:a + width] == regular
    assert alternate_plain[b:b + width] == competing

    nominal_plain = filler.copy()
    nominal_plain[a:a + width] = nominal_plain[b:b + width] = regular
    restated = []
    for plain, key in ((nominal_plain, nominal), (alternate_plain, shuffled)):
        stream = key * 5
        ciphertext = bytes((symbol + shift) % MODULUS for symbol, shift in zip(plain, stream))
        assert ciphertext == bytes(nominal_cipher)
        restated.append(ciphertext)
    assert restated[0] == restated[1]
    return {"period": period, "index": index, "width": width, "sources": pair, "sites": [a, b],
            "keys": [nominal, shuffled], "donor_ranks": regular, "alternate_receiver_ranks": competing,
            "equal_ciphertext_span": nominal_cipher[a:a + width],
            "changed_rank_cells_in_alternate_world": sum(x != y for x, y in zip(nominal_plain, alternate_plain))}


def main():
    before, clock = utc(), perf_counter()
    primary = json.loads((OUT / "primary.json").read_text())
    excluded = {tuple(at[:2]) for case in primary["cases"] for at in case["sources"]}
    verified_runes = letters()
    donor_pool = Donors(BOUNDARY)
    assert verified_runes == donor_pool.runes
    donor_pool.unused = (item for item in donor_pool.windows if item not in excluded)
    edges = [boundary_case(period, i, donor_pool, verified_runes) for period in PERIODS for i in range(32)]
    edge_windows = {tuple(at[:2]) for case in edges for at in case["sources"]}
    assert not edge_windows & excluded and len(edge_windows) == 12 * len(edges)
    excluded.update(edge_windows)
    counts = {}
    cases = []
    windows = sorted(donor_pool.windows)
    used = excluded.copy()
    seen = set()
    for width in (6, 7):
        literal_count, pairs = pair_library(donor_pool.runes, windows, excluded, width)
        counts[width] = {"literals": literal_count, "pair_witnesses": len(pairs)}
        available = iter(pairs)
        for period in PERIODS:
            for within_width in range(16):
                for pair in available:
                    windows_used = {at[:2] for at in pair}
                    texts = {at_source(donor_pool.runes, at, width) for at in pair}
                    if windows_used.isdisjoint(used) and texts.isdisjoint(seen):
                        used.update(windows_used)
                        seen.update(texts)
                        index = (width - 6) * 16 + within_width
                        cases.append(compensation_case(period, index, width, pair, donor_pool.runes,
                                                       verified_runes, donor_pool.alphabet))
                        break
    report = {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
              "program_sha256": file_hash(Path(__file__)), "book_sha256": file_hash(BOOK),
              "boundary_seed": BOUNDARY, "compensation_seed": COMPENSATION, "boundary_cases": edges,
              "compensation_cases": cases, "source_census": counts}
    write(OUT / "boundaries.json", report)
    for period in PERIODS:
        for arm, origin in enumerate(EDGES):
            for off in (False, True):
                cases_at_site = [point for case in edges if case["period"] == period
                                 for point, site in zip(case["arms"][arm], case["sites"]) if site[2] == off]
                print(period, origin, "off" if off else "on", dict(Counter(x["longest"] for x in cases_at_site)),
                      "wrong extensions", dict(Counter(w for x in cases_at_site for w in x["false_extensions"])))
    print("Authentic transpositions", counts, dict(Counter((c["period"], c["width"]) for c in cases)))
    print("seconds", report["seconds"])


if __name__ == "__main__":
    main()
