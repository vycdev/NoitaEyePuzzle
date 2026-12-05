"""Enroll matched public-text continuation menus without scoring them."""

from collections import defaultdict
from dataclasses import dataclass
import re
import sys
import time
import unicodedata

from protocol import (
    ARMS, BINS, BULK, HEAD, OUT, PHASES, QUOTA, ROOT, SOURCE_PATHS, TAIL, WIDTH,
    digest, freeze, phase_path, pins, stream, utc, verify, write,
)

sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W214"))
from work.W214.source import ROMAN, RUNE_EN, RUNE_FI


@dataclass(frozen=True)
class Window:
    section: int
    start: int
    opening_letters: str
    tail_letters: str
    signature: tuple


def words(text):
    normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    return tuple("".join(c if c.isalpha() else " " for c in normalized).split())


def sections(source, relative):
    text = (ROOT / relative).read_text(encoding="utf-8-sig")
    if source == "epic_en":
        pieces = RUNE_EN.split(text.split("\nEPILOGUE\n", 1)[0])
        assert pieces[1::2] == ROMAN
        bodies = [piece.lstrip().split("\n", 1)[1] for piece in pieces[2::2]]
    elif source == "epic_fi":
        bodies = RUNE_FI.split(text.split("\n*** END OF THE PROJECT GUTENBERG", 1)[0])[1:]
    else:
        lines = text.splitlines()
        stop = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
        marks = [i for i in range(stop) if re.fullmatch(r"[0-9]+\.", lines[i])]
        assert [int(lines[i][:-1]) for i in marks] == list(range(1, 51))
        bodies = []
        for marker, end in zip(marks, marks[1:] + [stop]):
            title = next(i for i in range(marker + 1, end) if lines[i].strip())
            after_title = next(i for i in range(title + 1, end) if not lines[i].strip())
            bodies.append("\n".join(lines[after_title:end]))
    assert len(bodies) == 50
    result = {n: words(body) for n, body in enumerate(bodies, 1)}
    assert all(result.values())
    return result


def histogram(tokens):
    counts = [0] * 5
    for token in tokens:
        counts[BINS[min(len(token), 9) - 1]] += 1
    return tuple(counts)


def catalog(books, numbers):
    roots, donors = [], defaultdict(list)
    for n in numbers:
        tokens = books[n]
        tail_keys = [
            (tokens[start][0], histogram(tokens[start:start + TAIL]))
            for start in range(len(tokens) - TAIL + 1)
        ]
        for start, key in enumerate(tail_keys):
            donors[n, key].append(start)
        for start in range(len(tokens) - WIDTH + 1):
            cut = start + HEAD
            opener = "".join(tokens[start:cut])
            tail = "".join(tokens[cut:start + WIDTH])
            roots.append(Window(n, start, opener, tail, (
                opener[-3:], histogram(tokens[start:cut]), tail_keys[cut]
            )))
    return roots, donors


def free(start, width, intervals):
    return all(start + width <= lower or start >= upper for lower, upper in intervals)


def donor_for(books, donors, used, root, excluded):
    section, cut = root.section, root.start + HEAD
    starts = donors[section, root.signature[-1]]
    for start in sorted(starts, key=lambda a: (abs(a - cut), a)):
        if not free(start, TAIL, used[section] + [(root.start, root.start + WIDTH)]):
            continue
        tail = books[section][start:start + TAIL]
        if "".join(tail) not in excluded:
            return start, tail
    return None


def shuffled_tail(tail, rng, excluded):
    first_words = 1
    while sum(map(len, tail[:first_words])) < 3:
        first_words += 1
    suffix = tail[first_words:]
    for _ in range(128):
        trial = list(suffix)
        rng.shuffle(trial)
        shuffled = (*tail[:first_words], *trial)
        if "".join(shuffled) not in excluded:
            return shuffled
    return None


def choose_roots(books, source, phase):
    roots, donors = catalog(books, PHASES[phase])
    stream("enroll", phase, source).shuffle(roots)
    index = defaultdict(list)
    for rank, root in enumerate(roots):
        index[root.signature].append(rank)
    eligible_buckets = sum(len({roots[i].section for i in group}) >= 2 for group in index.values())
    used = defaultdict(list)
    selected = []
    for require_donors in (True, False):
        for i, left in enumerate(roots):
            if not free(left.start, WIDTH, used[left.section]):
                continue
            for j in index[left.signature]:
                right = roots[j]
                if (j <= i or right.section == left.section
                        or left.opening_letters == right.opening_letters
                        or left.tail_letters == right.tail_letters
                        or not free(right.start, WIDTH, used[right.section])):
                    continue
                excluded = {left.tail_letters, right.tail_letters}
                first = donor_for(books, donors, used, left, excluded)
                if first:
                    excluded.add("".join(first[1]))
                second = donor_for(books, donors, used, right, excluded)
                alternatives = (first, second) if first and second else None
                if require_donors and alternatives is None:
                    continue
                selected.append((left, right, alternatives))
                for root in (left, right):
                    used[root.section].append((root.start, root.start + WIDTH))
                if alternatives:
                    for root, (start, _) in zip((left, right), alternatives):
                        used[root.section].append((start, start + TAIL))
                break
            if len(selected) == QUOTA:
                break
        if len(selected) == QUOTA:
            break
    return selected, {
        "root_starts": len(roots),
        "signature_buckets": len(index),
        "buckets_spanning_sections": eligible_buckets,
        "root_sections_used": len({r.section for pair in selected for r in pair[:2]}),
        "signatures_used": len({a.signature for a, _, _ in selected}),
    }


def packet(books, phase, source, slot, left, right, alternatives):
    roots = (left, right)
    windows = [books[r.section][r.start:r.start + WIDTH] for r in roots]
    openers = [window[:HEAD] for window in windows]
    tails = [window[HEAD:] for window in windows]
    excluded = set(map("".join, tails))
    shuffles = []
    for side, tail in enumerate(tails):
        shuffled = shuffled_tail(tail, stream("shuffle", phase, source, slot, side), excluded)
        if shuffled is None:
            shuffles = None
            break
        shuffles.append(shuffled)
        excluded.add("".join(shuffled))
    options = dict(zip(ARMS, (tails, shuffles, [t for _, t in alternatives] if alternatives else None)))
    offers, order = {}, {}
    for arm, pair in options.items():
        if pair is None:
            offers[arm] = None
            continue
        order[arm] = [0, 1]
        stream("order", phase, source, slot, arm).shuffle(order[arm])
        offers[arm] = [pair[i] for i in order[arm]]
    uid = f"{phase}/{source}/{slot:02d}"
    return (
        {"id": uid, "source": source, "openers": openers, "offers": offers},
        {"id": uid, "roots": [[r.section, r.start] for r in roots], "column_order": order,
         "donors": [[r.section, option[0]] for r, option in zip(roots, alternatives)]
         if alternatives else None},
    )


def main():
    start = time.perf_counter()
    frozen = freeze()
    verify(frozen["sources"])
    books = {source: sections(source, relative) for source, relative in SOURCE_PATHS.items()}
    training = BULK / "training.json.gz"
    write(training, {source: [book[n] for n in range(1, 17)] for source, book in books.items()})
    bulk = [training]
    census = {}
    for phase in PHASES:
        menus, truths = [], []
        census[phase] = {}
        for source, book in books.items():
            rows, stats = choose_roots(book, source, phase)
            new = [packet(book, phase, source, i, *row) for i, row in enumerate(rows)]
            menus.extend(menu for menu, _ in new)
            truths.extend(truth for _, truth in new)
            census[phase][source] = {
                **stats,
                "menus": {arm: sum(menu["offers"][arm] is not None for menu, _ in new)
                          for arm in ARMS},
            }
        inputs, answers = phase_path(phase, "menus"), phase_path(phase, "truth")
        write(inputs, menus)
        write(answers, truths)
        bulk.extend((inputs, answers))
    write(OUT / "input_seal.json", {
        "utc": utc(),
        "freeze": pins([OUT / "freeze.json"]),
        "bulk": pins(bulk),
        "census": census,
        "section_words": {source: {
            n: [len(seq), digest(" ".join(seq).encode())] for n, seq in book.items()
        } for source, book in books.items()},
        "wall_seconds": time.perf_counter() - start,
        "regenerate": "python3 -B scripts/work/W421/enroll.py",
    })


if __name__ == "__main__":
    main()
