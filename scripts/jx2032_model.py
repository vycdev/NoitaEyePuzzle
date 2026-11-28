"""Scaled Separator practice sheets, with independent physical replay."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise
from math import comb, factorial, log2
from random import Random
import re

from cz1759_sources import normalize
from ft1578_runtime import ROOT, read, verify
from wb2008_model import complete_bank

RUNGS = (31, 39, 47, 59, 71, 83)
DIAGNOSTIC = 27
READERS = 27
WORD_CAP = 20
GEOMETRY = ROOT / "results/forkdrift3_1850_20261126/STAGE0.json"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
CO_PROTOCOL = LANE3 / "results/cipheronly_2000_20261128/PROTOCOL.json"
SCALE_RATIO = 652 / 6550
CORPUS_BANDS = 16


def seed(label):
    return int.from_bytes(sha256(f"jx2032-v1/{label}".encode()).digest()[:8], "big")


def inverse(values):
    result = [0] * len(values)
    for source, target in enumerate(values):
        result[target] = source
    return result


def width(n):
    return max(4, round(16*n/83))


def subfactorial(n):
    previous, current = 1, 0
    for i in range(2, n+1):
        previous, current = current, (i-1)*(previous+current)
    return (1, 0)[n] if n < 2 else current


def separation(n, readers=READERS):
    return 2*readers <= n


def key_count(n, readers=READERS):
    # Reader zero fixes the rotation. A fixed relative move size counts once.
    banks = comb(n-readers-1, readers-1) if separation(n, readers) else comb(n-1, readers-1)
    return factorial(n) * banks * factorial(readers-1) * comb(n, width(n)) * subfactorial(width(n))


def frame(n):
    original = read(GEOMETRY)["geometry"]["frame"]
    bits = log2(key_count(n))
    total = round(bits / (SCALE_RATIO * log2(n)))
    scale = total / sum(original["lengths"])
    quotas = [length * scale for length in original["lengths"]]
    lengths = list(map(int, quotas))
    for i in sorted(range(9), key=lambda i: quotas[i] - lengths[i], reverse=True)[:total-sum(lengths)]:
        lengths[i] += 1
    forks = [[i, j, max(1, round(t*scale))] for i, j, t in original["opening_pairs"]]
    return dict(n=n, width=width(n), total=total, lengths=lengths, forks=forks, key_bits=bits,
                ciphertext_bits=total*log2(n), ratio=bits/(total*log2(n)),
                separated=separation(n))


def prefix_forks(bodies):
    return [[i, j, next((t for t, (x, y) in enumerate(zip(bodies[i], bodies[j])) if x != y),
                         min(len(bodies[i]), len(bodies[j])))]
            for i, j in combinations(range(len(bodies)), 2)]


def legal_bank(sites, row, n, separated):
    if not sites or sites[-1] != 0 or len(set(sites)) != len(sites):
        return False
    if not all(0 <= site < n for site in sites):
        return False
    occupied = set(sites)
    return (not separated or
            (row[n-1] not in occupied and all((site+1) % n not in occupied for site in sites)))


def update(deck, row, space):
    advanced = deck[1:] + deck[:1]
    return [advanced[source] for source in row] if space else advanced


def encrypt(plain, deck, row, sites):
    bodies = []
    for body in plain:
        state = deck
        glyphs = []
        for symbol in body:
            site = sites[symbol]
            glyphs.append(state[site])
            state = update(state, row, site == 0)
        bodies.append(glyphs)
    return bodies


def physical_scan(cipher, deck, row, word_cap, flags=None):
    """Literal card arrays, with no use of the SAT phase or chart clauses."""
    traces, occupied = [], {0}
    for b, body in enumerate(cipher):
        state, run = deck, 0
        trace = []
        for t, glyph in enumerate(body):
            site = state.index(glyph)
            space = site == 0
            if (space and t and trace[-1] == 0) or (not space and run == word_cap):
                return None
            if flags is not None and flags[b][t] >= 0 and space != flags[b][t]:
                return None
            run = 0 if space else run + 1
            occupied.add(site)
            trace.append(site)
            state = update(state, row, space)
        traces.append(trace)
    return traces, occupied


def extend_bank(required, row, n, readers, separated):
    if len(required) > readers:
        return None
    if separated:
        return complete_bank(required, row[n-1], readers, n)
    available = sorted(set(range(n)) - required)
    return sorted(required | set(available[:readers-len(required)]))


def reencrypt(packet, witness):
    deck, row, sites = (witness[k] for k in ("deck", "row", "sites"))
    n = packet["n"]
    if sorted(deck) != list(range(n)) or sorted(row) != list(range(n)):
        return None
    if len(sites) != packet["readers"] or not legal_bank(sites, row, n, packet["separated"]):
        return None
    scan = physical_scan(packet["ciphertext"], deck, row, packet["word_cap"], packet.get("flags"))
    if scan is None or not scan[1] <= set(sites):
        return None
    if "row" in packet and packet["row"] != row:
        return None
    lookup = {site: token for token, site in enumerate(sites)}
    plain = [[lookup[site] for site in body] for body in scan[0]]
    if encrypt(plain, deck, row, sites) != packet["ciphertext"]:
        return None
    return plain


@cache
def source_specs():
    return read(CO_PROTOCOL)["plant_specs"]


@cache
def corpus(label):
    spec = source_specs()[label]
    path = next((LANE3 / spec[name]["path"] for name in ("raw", "source_pin")
                 if (LANE3 / spec[name]["path"]).is_file()), None)
    if path is None:
        raise FileNotFoundError(f"Pinned public Gutenberg text {spec['id']} in lane 3")
    verify(spec["raw"], path)
    raw = path.read_text(encoding="utf-8-sig")
    _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                          raw, maxsplit=2, flags=re.M)
    body = normalize(body)
    assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
    return bytes(26 if letter == " " else ord(letter)-97 for letter in body)


def random_key(rng, n, readers, m, separated):
    deck = rng.sample(range(n), n)
    if separated:
        # Compositions of the spare sites amongst the cyclic gaps from space zero.
        bars = sorted(rng.sample(range(n-readers-1), readers-1))
        sites, previous = [0], -1
        for bar in bars:
            sites.append(sites[-1] + bar-previous+1)
            previous = bar
        sites = rng.sample(sites[1:], readers-1) + [0]
    else:
        sites = rng.sample(range(1, n), readers-1) + [0]
    while True:
        support = rng.sample(range(n), m)
        shuffled = rng.sample(support, m)
        if any(x == y for x, y in zip(support, shuffled)):
            continue
        row = list(range(n))
        for dst, src in zip(support, shuffled):
            row[dst] = src
        if legal_bank(sites, row, n, separated):
            return dict(deck=deck, row=row, sites=sites)


def practice(n, name, language, book_index, band, check):
    info = frame(n)
    src = corpus(f"{language}{book_index}")
    lo = len(src)//4 + band*(len(src)//2)//CORPUS_BANDS
    hi = len(src)//4 + (band+1)*(len(src)//2)//CORPUS_BANDS
    rng = Random(seed(name))
    forks = {(i,j): t for i,j,t in info["forks"]}
    forks |= {(j,i): t for (i,j),t in forks.items()}
    lengths = info["lengths"]
    used = []
    for attempt in range(1, 81):
        check()
        key = random_key(rng, n, READERS, width(n), info["separated"])
        row, sites = key["row"], key["sites"]
        texts, glyphs = [None]*9, [None]*9
        used.clear()

        def branch(group, prefix, out, state, excludes):
            start = len(prefix)
            stop = lengths[group[0]] if len(group) == 1 else min(
                forks[i,j] for i,j in combinations(group,2))
            size = stop - start
            for _ in range(3600):
                offset = rng.randrange(lo, hi-size+1)
                block = src[offset:offset+size]
                if block[0] in excludes or (prefix and prefix[-1] == block[0] == READERS-1):
                    continue
                that = prefix + list(block)
                if max(len(word) for word in bytes(that).split(bytes([READERS-1]))) > WORD_CAP:
                    continue
                new, end = [], state
                last = out[-1] if out else -1
                for token in block:
                    site = sites[token]
                    glyph = end[site]
                    if glyph == last:
                        break
                    new.append(glyph)
                    end = update(end, row, site == 0)
                    last = glyph
                else:
                    break
            else:
                return None
            used.append([group, start, offset, size])
            out = out + new
            if len(group) == 1:
                texts[group[0]], glyphs[group[0]] = that, out
                return block[0]
            parts = []
            for i in group:
                other = next((part for part in parts if forks[i,part[0]] > stop), None)
                if other is None:
                    parts.append([i])
                else:
                    other.append(i)
            seen = set()
            for part in parts:
                first = branch(part, that, out, end, seen)
                if first is None:
                    return None
                seen.add(first)
            return block[0]

        assert min(forks.values()) >= 1
        if branch(list(range(9)), [], [], key["deck"], set()) is None:
            continue
        assert prefix_forks(glyphs) == prefix_forks(texts) == info["forks"]
        assert all(x != y for body in glyphs for x,y in pairwise(body))
        assert all(any(token == READERS-1 for token in body) for body in texts)
        packet = dict(n=n, readers=READERS, separated=info["separated"], word_cap=WORD_CAP,
                      ciphertext=glyphs)
        assert reencrypt(packet, key) == texts
        return packet, key | dict(plaintext=texts), dict(
            seed=seed(name), book=source_specs()[f"{language}{book_index}"]["id"], band=band,
            attempts=attempt, fragments=list(used), cells=sum(lengths))
    raise RuntimeError(f"Source retries exhausted for {name}")


def shuffle(packet, label):
    rng = Random(seed(label))
    bodies = packet["ciphertext"]
    forks = prefix_forks(bodies)
    result, attempts = [], []
    for i, original in enumerate(bodies):
        # Protect every shared opening and its first divergent glyph.
        split = 1 + max(t for a,b,t in forks if i in (a,b))
        tail = original[split:]
        for attempt in range(1, 8193):
            rng.shuffle(tail)
            body = original[:split] + tail
            if body != original and all(x != y for x,y in pairwise(body)):
                break
        else:
            raise RuntimeError(f"Shuffle retries exhausted for {label} body {i}")
        assert Counter(body) == Counter(original)
        result.append(body)
        attempts.append(attempt)
    assert prefix_forks(result) == forks
    return packet | dict(ciphertext=result), dict(seed=seed(label), attempts=attempts)


def equivalence(decoded, planted, readers):
    # Space is named by the law. Every other name can only be applied once.
    forward = {readers-1: readers-1}
    backward = forward.copy()
    for row, truth in zip(decoded, planted, strict=True):
        for x,y in zip(row, truth, strict=True):
            if forward.setdefault(x,y) != y or backward.setdefault(y,x) != x:
                return None
    return forward
