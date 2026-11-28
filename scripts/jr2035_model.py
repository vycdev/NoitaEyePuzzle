"""Redundancy-matched synthetic Separator sheets for the joint SAT ladder."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise
from math import log2
from random import Random
from string import ascii_lowercase

from jx2032_model import (CORPUS_BANDS, GEOMETRY, RUNGS, WORD_CAP, corpus, encrypt, key_count,
                         prefix_forks, random_key, reencrypt, seed, update, width)
from ft1578_runtime import read


@cache
def geometry():
    return read(GEOMETRY)["geometry"]["frame"]


@cache
def frame(n):
    shape = geometry()
    eye_cells = sum(shape["lengths"])
    eye_ratio = eye_cells * log2(83 / 27) / log2(key_count(83, 27))
    readers = round(27*n/83)
    assert 2*readers <= n
    key_bits = log2(key_count(n, readers))
    bits_per_cell = log2(n / readers)
    cells = round(eye_ratio * key_bits / bits_per_cell)
    scale = cells / eye_cells
    quotas = [size * scale for size in shape["lengths"]]
    lengths = list(map(int, quotas))
    extras = sorted(range(9), key=lambda i: quotas[i]-lengths[i], reverse=True)
    for i in extras[:cells-sum(lengths)]:
        lengths[i] += 1
    forks = [[i, j, max(1, round(t*scale))] for i, j, t in shape["opening_pairs"]]
    return dict(n=n, readers=readers, moved=width(n), cells=cells, lengths=lengths, forks=forks,
                nominal_key_bits=key_bits, bits_per_cell=bits_per_cell,
                constraint_bits=cells*bits_per_cell, redundancy=cells*bits_per_cell/key_bits)


@cache
def classes(language, readers):
    """Freeze a least-loaded frequency merge on book zero, preserving space."""
    frequencies = Counter(corpus(language+"0"))
    count = readers-1
    if count == 26:
        groups = [[i] for i in range(26)]
    else:
        groups, totals = [[] for _ in range(count)], [0]*count
        for i in sorted(range(26), key=lambda t: (-frequencies[t], t)):
            target = min(range(count), key=lambda t: (totals[t], len(groups[t]), t))
            groups[target].append(i)
            totals[target] += frequencies[i]
    alphabet, names = [count]*27, []
    for token, group in enumerate(groups):
        assert group
        for i in group:
            alphabet[i] = token
        names.append("".join(ascii_lowercase[i] for i in sorted(group)))
    return bytes(alphabet), dict(letters=names, space=count,
                                 book0_letter_counts=[sum(frequencies[i] for i in g) for g in groups])


def practice(n, label, language, book, band, check):
    info = frame(n)
    readers, space = info["readers"], info["readers"]-1
    alphabet, _ = classes(language, readers)
    src = corpus(f"{language}{book}").translate(alphabet + bytes(range(len(alphabet), 256)))
    lo = len(src)//4 + band*(len(src)//2)//CORPUS_BANDS
    hi = len(src)//4 + (band+1)*(len(src)//2)//CORPUS_BANDS
    draw_seed = seed(f"jr2035/plant/{label}")
    rng = Random(draw_seed)
    lengths = info["lengths"]
    forks = {(i, j): t for i, j, t in info["forks"]}
    forks.update({(j, i): t for i, j, t in info["forks"]})
    space_byte = bytes([space])

    for attempt in range(1, 81):
        check()
        key = random_key(rng, n, readers, info["moved"], separated=True)
        texts, fragments = [None]*9, []

        def branch(group, prefix, excludes):
            start = len(prefix)
            stop = lengths[group[0]] if len(group) == 1 else min(
                forks[i, j] for i, j in combinations(group, 2))
            size = stop-start
            assert size > 0
            for _ in range(3600):
                offset = rng.randrange(lo, hi-size+1)
                part = src[offset:offset+size]
                if part[0] in excludes:
                    continue
                joined = prefix + part
                if space_byte*2 in joined or max(map(len, joined.split(space_byte))) > WORD_CAP:
                    continue
                break
            else:
                return None

            fragments.append([group, start, offset, size])
            if len(group) == 1:
                texts[group[0]] = list(joined)
                return part[0]
            children = []
            for i in group:
                peers = next((child for child in children if forks[i, child[0]] > stop), None)
                if peers is None:
                    children.append([i])
                else:
                    peers.append(i)
            seen = set()
            for child in children:
                token = branch(child, joined, seen)
                if token is None:
                    return None
                seen.add(token)
            return part[0]

        if branch(list(range(9)), b"", set()) is None:
            continue
        glyphs = encrypt(texts, **key)
        assert prefix_forks(glyphs) == prefix_forks(texts) == info["forks"]
        assert all(a != b for line in glyphs for a, b in pairwise(line))
        assert sum(a != b for a, b in enumerate(key["row"])) == info["moved"]
        packet = dict(n=n, readers=readers, separated=True, word_cap=WORD_CAP, ciphertext=glyphs)
        assert reencrypt(packet, key) == texts
        answer = key | dict(plaintext=texts)
        return packet, answer, dict(seed=draw_seed, book=f"{language}{book}", band=band,
                                    attempts=attempt, fragments=fragments, cells=info["cells"])
    raise RuntimeError(f"Source retries exhausted for {label}")


def scan_unrestricted(ciphertext, key):
    symbols = {position: token for token, position in enumerate(key["sites"])}
    texts = []
    for body in ciphertext:
        state, text = key["deck"], []
        for glyph in body:
            p = state.index(glyph)
            text.append(symbols[p])
            state = update(state, key["row"], p == 0)
        texts.append(text)
    return texts
