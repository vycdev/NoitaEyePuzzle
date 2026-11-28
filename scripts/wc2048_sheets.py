"""Build dictionary-legal practice sheets without adding solver-side clues."""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import islice, pairwise
from random import Random
from unittest.mock import patch

from cz1759_model import prefix_lengths
from el1774_model import paired_moves
from fm1577_common import decrypt, encrypt
from nj1775_run import parse_body
from nj2009_clauses import obeys_n
from ra1941_model import derangement, key
from wj1969_model import chart, overlap_conflicts
from wj1969_windows import agrees, equalities
import wl2011_cases as source

SPACE = source.SPACE
DRAW_LIMIT = 96
LEXICAL_LIMIT = 4_000


def seed(root, path):
    return int.from_bytes(sha256(f"wc2048-v1/{root}/{path}".encode()).digest()[:8], "big")


def word_ranges(line):
    start = 0
    for p, a in enumerate(line):
        if a == SPACE:
            if start < p:
                yield start, p
            start = p + 1
    if start < len(line):
        yield start, len(line)


def values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Lexicon:
    def __init__(self, path, limit):
        middle = parse_body(path.read_text(encoding="utf-8-sig"))[1].split()
        middle = middle[len(middle) // 4:3 * len(middle) // 4]
        self.corpus = source.tokens(" ".join(middle))
        counts = Counter(word for word in middle if len(word) <= limit)
        self.words = defaultdict(list)
        for word, _ in counts.most_common():
            self.words[len(word)].append(tuple(source.tokens(word)))
        self.indices = {}
        for length, words in self.words.items():
            size = (len(words) + 7) // 8
            table = [[bytearray(size) for _ in range(SPACE)] for _ in range(length)]
            for w, word in enumerate(words):
                for p, a in enumerate(word):
                    table[p][a][w // 8] |= 1 << (w % 8)
            self.indices[length] = [[int.from_bytes(bits, "little") for bits in row] for row in table]
        self.word_ids = {length: {word: i for i, word in enumerate(words)}
                         for length, words in self.words.items()}

    def complete(self, guide, parts, rng, check):
        groups, flags, forks = parts
        neighbors = defaultdict(list)
        for a, b in forks:
            neighbors[a].append(b)
            neighbors[b].append(a)
        linked = [g for g, cells in enumerate(groups, 1)
                  if (len(cells) > 1 or g in neighbors) and guide[cells[0][0]][cells[0][1]] != SPACE]
        stamp = {}
        wanted = {}
        for g in linked:
            stamp[g] = []
            i, p = groups[g - 1][0]
            wanted[g] = guide[i][p]
        slots = []
        for i, line in enumerate(guide):
            for s, t in word_ranges(line):
                if t - s not in self.indices:
                    return None, 0
                entries = [(p - s, flags[i, p]) for p in range(s, t) if flags[i, p] in stamp]
                for p, g in entries:
                    stamp[g].append((len(slots), p))
                slots.append((i, s, t, entries))
        masks = {g: (1 << SPACE) - 1 for g in stamp}
        words = [(1 << len(self.words[t - s])) - 1 for _, s, t, _ in slots]
        indices = [self.indices[t - s] for _, s, t, _ in slots]
        nodes = 0

        def propagate(domains, choices, first):
            todo = deque(first)
            queued = set(first)
            while todo:
                g = todo.popleft()
                queued.remove(g)

                def tighten(other, allowed):
                    if other in domains and domains[other] & allowed != domains[other]:
                        domains[other] &= allowed
                        if other not in queued:
                            todo.append(other)
                            queued.add(other)

                allowed = domains[g]
                if not allowed:
                    return False
                if allowed.bit_count() == 1:
                    for h in neighbors[g]:
                        tighten(h, ~allowed)
                for w, p in stamp[g]:
                    old = choices[w]
                    keep = 0
                    for a in values(allowed):
                        keep |= indices[w][p][a]
                    remaining = old & keep
                    if not remaining:
                        return False
                    if remaining == old:
                        continue
                    choices[w] = remaining
                    for j, h in slots[w][3]:
                        support = sum(1 << a for a in values(domains[h])
                                      if indices[w][j][a] & remaining)
                        tighten(h, support)
            return True

        def search(domains, choices, first):
            nonlocal nodes
            nodes += 1
            if nodes % 128 == 0:
                check()
            if nodes > LEXICAL_LIMIT or not propagate(domains, choices, first):
                return None
            unresolved = [g for g, mask in domains.items() if mask.bit_count() > 1]
            if not unresolved:
                return choices
            g = min(unresolved, key=lambda h: (domains[h].bit_count(), -len(stamp[h]), h))
            order = list(values(domains[g]))
            rng.shuffle(order)
            order.sort(key=lambda a: a != wanted[g])
            for a in order:
                if nodes >= LEXICAL_LIMIT:
                    return None
                found = search(domains | {g: 1 << a}, choices.copy(), [g])
                if found is not None:
                    return found
            return None

        # Seed every shared-letter domain with one-step lexical support.
        for g, locations in stamp.items():
            for w, p in locations:
                masks[g] &= sum(1 << a for a, bits in enumerate(indices[w][p]) if bits)
        choices = search(masks, words, list(masks))
        if choices is None:
            return None, nodes
        text = [line.copy() for line in guide]
        for (i, s, t, _), options in zip(slots, choices, strict=True):
            template = tuple(guide[i][s:t])
            pool = self.words[t - s]
            exact = self.word_ids[t - s].get(template)
            if exact is not None and options & (1 << exact):
                continue
            winners = [pool[w] for w in islice(values(options), 64)]
            rng.shuffle(winners)
            text[i][s:t] = min(winners, key=lambda word: sum(
                a != b for a, b in zip(word, template, strict=True)))
        return text, nodes

    def audit(self, text):
        words = [tuple(line[s:t]) for line in text for s, t in word_ranges(line)]
        assert all(word in self.word_ids[len(word)] for word in words)
        assert all(line[0] != SPACE and (SPACE, SPACE) not in pairwise(line) for line in text)
        return dict(words=len(words), distinct_words=len(set(words)), max_word=max(map(len, words)))


def draw_source(layout, lexicon, parts, root, label, max_word, check):
    retried = 0
    for attempt in range(DRAW_LIMIT):
        check()
        path = f"{label}/source/{attempt}"
        with patch.object(source, "seed", lambda name: seed(root, f"{path}/{name}")):
            guide, detail = source.draw_source(layout, lexicon.corpus, label, parts, max_word)
        text, nodes = lexicon.complete(guide, parts, Random(seed(root, f"{path}/lexicon")), check)
        if text is not None:
            assert prefix_lengths(text) == list(map(tuple, layout["opening_pairs"]))
            assert agrees(text, equalities(layout["windows"]))
            return text, detail | lexicon.audit(text) | dict(source_attempt=attempt, lexical_nodes=nodes,
                                                            rejected_lexical_nodes=retried)
        retried += nodes
    raise RuntimeError(f"{label} exhausted {DRAW_LIMIT} lexical draws ({retried} search nodes)")


def draw_key(layout, text, root, label, check):
    n = layout["n"]
    deck, rows, sites = key("Separator16", seed(root, f"{label}/bank"), seed(root, f"{label}/move"))
    rng = Random(seed(root, f"{label}/move-retries"))
    attempt = 0
    while not obeys_n(sites, rows[-1]):
        check()
        if attempt >= 1_000:
            raise RuntimeError(f"{label} exhausted the no-double move draws")
        rows[-1] = derangement(rng, rng.sample(range(n), 16))
        attempt += 1
    glyphs = encrypt(text, deck, rows, sites)
    audit_sheet(layout, text, glyphs)
    assert decrypt(glyphs, deck, rows, sites) == text
    return glyphs, dict(q=deck, sites=sites, separator_row=rows[-1], plaintext=text), attempt


def audit_sheet(layout, text, cipher):
    assert list(map(len, cipher)) == layout["lengths"]
    opening = list(map(tuple, layout["opening_pairs"]))
    assert prefix_lengths(cipher) == prefix_lengths(text) == opening
    assert all(a != b for line in cipher for a, b in pairwise(line))
    for span in layout["windows"]:
        assert chart(cipher, span) is not None
    assert not list(overlap_conflicts(cipher, layout["windows"]))


def wrong_windows(layout, text, k):
    """Shift diagonal groups intact and make each of their 246 ties false."""
    opening = {(i, j): d for i, j, d in layout["opening_pairs"]}
    groups = defaultdict(list)
    for index, (i, s, j, t, width) in enumerate(layout["windows"]):
        groups[i, j, t - s].append((index, s, t, width))
    candidates = []
    for (i, j, _), spans in groups.items():
        floor = max(k, opening[i, j] + 1)
        left = range(floor - min(s for _, s, _, _ in spans),
                     len(text[i]) - max(s + w for _, s, _, w in spans) + 1)
        right = range(floor - min(t for _, _, t, _ in spans),
                      len(text[j]) - max(t + w for _, _, t, w in spans) + 1)
        shifts = sorted(((ds, dt) for ds in left for dt in right if ds != dt),
                        key=lambda pair: (sum(map(abs, pair)), abs(pair[0]), pair))
        options = []
        for ds, dt in shifts:
            rows = [(index, (i, s + ds, j, t + dt, width)) for index, s, t, width in spans]
            pairs = set(equalities(span for _, span in rows))
            if all(text[a][s] != text[b][t] for (a, s), (b, t) in pairs):
                options.append((rows, pairs))
        candidates.append(options)
    candidates.sort(key=len)

    def choose(depth, used):
        if depth == len(candidates):
            return []
        for rows, pairs in candidates[depth]:
            if used.isdisjoint(pairs):
                rest = choose(depth + 1, used | pairs)
                if rest is not None:
                    return rows + rest
        return None

    selected = choose(0, set())
    if selected is None:
        return None
    result = [span for _, span in sorted(selected)]
    pairs = set(equalities(result))
    assert len(pairs) == len(layout["cell_pairs"])
    assert all(not agrees(text, [edge]) for edge in pairs)
    return result


def shuffled(layout, cipher, root, label, check):
    # The inherited shuffle freezes every touched window cell and opening fork.
    with patch.object(source, "seed", lambda name: seed(root, name)), patch.object(
            source, "check_clock", check):
        packet, _, info = source.shuffle(layout, {"glyphs": cipher}, label)
    return packet["glyphs"], info


def wide4(layout, answer, root, label, check):
    n = layout["n"]
    sites, deck, text = (answer[k] for k in ("sites", "q", "plaintext"))
    _, _, rows, _, rejected = paired_moves("W4", sites, sites, seed(root, label), check)
    glyphs = encrypt(text, deck, rows, sites)
    assert prefix_lengths(glyphs) == list(map(tuple, layout["opening_pairs"]))
    assert all(a != b for line in glyphs for a, b in pairwise(line))
    assert decrypt(glyphs, deck, rows, sites) == text
    return glyphs, dict(rejected=rejected, moved_cells=[sum(i != p for i, p in enumerate(row))
                                                       for row in rows], cards=n)
