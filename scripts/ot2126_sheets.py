"""Fresh public-book Separator16 sheets and independent physical replay."""
from collections import defaultdict
from itertools import combinations, pairwise, permutations
from random import Random
import re
import unicodedata

from ot2126_protocol import GEOMETRY, SEED, WIDTH, WORK, check, pin, read, write

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
N, SPACE = 83, 26


def corpus(path):
    raw = path.read_text(encoding="utf-8-sig")
    _, prose, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                           raw, maxsplit=2, flags=re.M)
    decomposed = unicodedata.normalize("NFKD", prose.lower())
    bare = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    text = re.sub("[^a-z]+", " ", bare).strip()
    left = text.index(" ", len(text) // 4) + 1
    right = text.rindex(" ", left, 3 * len(text) // 4)
    return text[left:right]


def starts_index(text):
    starts = defaultdict(list)
    for word in re.finditer(r"[a-z]+", text):
        for k in range(min(20, len(word[0])) + 1):
            starts[word[0][:k]].append(word.start() + k)
    return starts


def draw_text(text, geometry, tag, deadline):
    starts = starts_index(text)
    rng = Random(f"{SEED}/{tag}/text")
    lengths = geometry["lengths"]
    first_fork = {(i, j): d for i, j, d in geometry["opening_pairs"]}
    output = [[] for _ in lengths]
    segments = []

    def grow(group, prefix, forbidden):
        begin = len(prefix)
        leaf = len(group) == 1
        end = lengths[group[0]] if leaf else min(first_fork[a, b] for a, b in combinations(group, 2))
        stem = prefix.rsplit(" ", 1)[-1]
        choices = starts[stem]
        if not choices:
            return None
        for _ in range(min(100, len(choices) * 4)):
            offset = rng.choice(choices)
            if offset + end - begin > len(text) or text[offset] in forbidden:
                continue
            row = prefix + text[offset:offset + end - begin]
            if any(len(word) > 20 for word in row.split()):
                continue
            break
        else:
            return None
        segments.append(dict(bodies=group, start_clock=begin, stop_clock=end, source_offset=offset))
        if leaf:
            output[group[0]] = [ALPHABET.index(c) for c in row]
        else:
            subgroups = []
            for i in group:
                peer = next((subset for subset in subgroups if first_fork[subset[0], i] > end), None)
                if peer is None:
                    subgroups.append([i])
                else:
                    peer.append(i)
            used = set()
            for subset in subgroups:
                c = grow(subset, row, used)
                if c is None:
                    return None
                used.add(c)
        return row[begin]

    for draw in range(1, 2049):
        check(deadline)
        segments.clear()
        if grow(list(range(len(lengths))), "", set()) is not None:
            return output, dict(source_draws=draw, segments=segments)
    raise RuntimeError(f"No fork-compatible natural text from {tag} in 2,048 draws")


def geometry_ok(rows, geometry):
    return (list(map(len, rows)) == geometry["lengths"]
            and all(rows[i][:d] == rows[j][:d] and rows[i][d] != rows[j][d]
                    for i, j, d in geometry["opening_pairs"]))


def replay(key, glyphs):
    """Track the physical position of each card directly, with no deck-list replay."""
    sites, q, move = (key[name] for name in ("sites", "reset", "move"))
    position = [q.index(g) for g in range(N)]
    destination = [move.index(p) for p in range(N)]
    bank = {position: token for token, position in enumerate(sites)}
    recovered = []
    for row in glyphs:
        at = position.copy()
        plain = []
        for glyph in row:
            label = bank[at[glyph]]
            plain.append(label)
            if label == SPACE:
                at = [destination[(p - 1) % N] for p in at]
            else:
                at = [(p - 1) % N for p in at]
        recovered.append(plain)
    return recovered


def draw_key(plain, tag, size, deadline):
    rng = Random(f"{SEED}/{tag}/key")
    # Sample separated readers uniformly conditional on the cycle gap.
    sites = sorted(rng.sample(range(N - len(ALPHABET)), len(ALPHABET)))
    shift = rng.randrange(N)
    sites = [(site + i + shift) % N for i, site in enumerate(sites)]
    rng.shuffle(sites)
    space = sites[SPACE]
    reset = rng.sample(range(N), N)
    for draw in range(1, 4097):
        check(deadline)
        support = rng.sample(range(N), size)
        image = rng.sample(support, size)
        if any(a == b for a, b in zip(support, image, strict=True)):
            continue
        move = list(range(N))
        for a, b in zip(support, image, strict=True):
            move[a] = b
        if all((move[p] + 1) % N != space for p in sites):
            break
    else:
        raise RuntimeError("No universally double-free space move in 4,096 draws")
    assert all((p + 1) % N not in sites for p in sites)
    assert sum(a != b for a, b in enumerate(move)) == size
    glyphs = []
    for row in plain:
        deck = reset
        cipher = []
        for label in row:
            cipher.append(deck[sites[label]])
            rotated = deck[1:] + deck[:1]
            deck = [rotated[p] for p in move] if label == SPACE else rotated
        glyphs.append(cipher)
    key = dict(sites=sites, reset=reset, move=move)
    assert replay(key, glyphs) == plain
    return glyphs, key, draw


def draw_sheet(tag, book, deadline):
    text = corpus(WORK / "books" / f"pg{book}.txt")
    geometry = read(GEOMETRY)
    size = Random(f"{SEED}/{tag}/size").randint(*WIDTH)
    plain, detail = draw_text(text, geometry, tag, deadline)
    ciphertext, key, draws = draw_key(plain, tag, size, deadline)
    assert geometry_ok(plain, geometry) and geometry_ok(ciphertext, geometry)
    assert all(a != b for row in ciphertext for a, b in pairwise(row))
    assert sum(map(len, ciphertext)) == 1027
    box = WORK / "sheets"
    input_path = box / f"{tag}.json"
    answer_path = box / f"{tag}.answer.json"
    write(input_path, dict(ciphertext=ciphertext))
    write(answer_path, dict(plaintext=plain, key=key, support=size))
    return dict(id=tag, book=book, input=pin(input_path), answer=pin(answer_path),
                roundtrip_characters=1027, adjacent_doubles=0, move_draws=draws, **detail)
