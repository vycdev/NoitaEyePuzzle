"""Matched source sheets using the step 1966 opening and step 1961 key builders."""
from collections import Counter, defaultdict
from itertools import pairwise
from random import Random

from pysat.formula import WCNF
from pysat.examples.rc2 import RC2

from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from el1774_model import paired_moves
from fm1577_common import decrypt, encrypt
from jp1746_model import Components
from mk1961_practice import canonical
from nj1775_model import bank
from nj1775_run import parse_body
from nj2009_clauses import obeys_n
from ra1941_model import derangement, key
from ra1941_practice import tokens
from wj1969_windows import equalities
from wl2011_runtime import CASES, EYE_LAYOUT, FRAME, FRESH, GEOMETRY, N, ROOT, check_clock, pin, read, seed

SPACE = 26
IDENTITY = list(range(N))

def pair_counts(windows):
    counts = {}
    for trim in (0, 4):
        pairs = {(i, s + d, j, t + d) for i, s, j, t, width in windows
                 for d in range(trim, width - trim)}
        cells = {(i, s) for i, s, _, _ in pairs} | {(j, t) for _, _, j, t in pairs}
        counts[f"pairs_trim_{trim}"] = len(pairs)
        counts[f"cells_trim_{trim}"] = len(cells)
    return counts

def intake_layout():
    frame = read(ROOT / FRAME)["framing"]
    published = read(ROOT / GEOMETRY)
    windows = published["eye"]["windows"]
    assert sorted(frame["planted_windows"]) == windows
    assert len(windows) == 18
    counts = pair_counts(windows)
    assert counts == dict(pairs_trim_0=365, pairs_trim_4=269, cells_trim_0=363, cells_trim_4=283)
    assert all(0 <= s < s + w <= frame["lengths"][i] and 0 <= t < t + w <= frame["lengths"][j]
               for i, s, j, t, w in windows)
    return {k: frame[k] for k in ("lengths", "opening_pairs", "opening_tree")} | {
        "windows": windows, "published_counts": counts, "n": N}

def book_path(edition):
    spec = read(ROOT / FRESH)["fresh_books"][edition]
    base = ROOT.with_name("NoitaEyePuzzle")
    options = [ROOT / spec["path"], base / spec["path"]]
    path = next(path for path in options if path.is_file())
    assert pin(path) == {k: spec[k] for k in ("bytes", "sha256")}
    return path

def load_books():
    result = {}
    for label in ("EN1", "EN2", "FI1", "FI2"):
        prose = parse_body(book_path(label).read_text(encoding="utf-8-sig"))[1]
        middle = prose[len(prose) // 4:3 * len(prose) // 4]
        result[label] = tokens(middle)
    return result

def source_parts(layout):
    lengths, windows, opening = (layout[k] for k in ("lengths", "windows", "opening_pairs"))
    components = Components()
    for i, count in enumerate(lengths):
        for t in range(count):
            components.root((i, t))
    for a, b in equalities(windows):
        components.join(a, b)
    for i, j, depth in opening:
        for t in range(depth):
            components.join((i, t), (j, t))
    groups = sorted(map(sorted, components.groups()))
    flags = {cell: group + 1 for group, cells in enumerate(groups) for cell in cells}
    forks = sorted({tuple(sorted((flags[i, d], flags[j, d]))) for i, j, d in opening})
    assert all(a != b for a, b in forks)
    return groups, flags, forks

def word_clauses(layout, flags, forks, max_word):
    """No initial/adjacent spaces and no run of more than max_word letters."""
    clauses = set()
    for i, n in enumerate(layout["lengths"]):
        row = [flags[i, t] for t in range(n)]
        clauses.add((-row[0],))
        clauses.update(tuple(sorted({-a, -b})) for a, b in pairwise(row))
        clauses.update(tuple(sorted(set(row[t:t + max_word + 1]))) for t in range(n - max_word))
    # At a fork the preceding deck is common. Two space reads would emit one glyph.
    clauses.update((-a, -b) for a, b in forks)
    return sorted(clauses)

def draw_source(layout, corpus, label, parts, max_word=12):
    opening = list(map(tuple, layout["opening_pairs"]))
    recipe = practice_recipe(opening, layout["opening_tree"])
    recipe["A"] = 27
    prose, offsets = recipe["tree_source"](corpus, seed(f"source/{label}"), "P")
    groups, flags, forks = parts
    problem = WCNF()
    for clause in word_clauses(layout, flags, forks, max_word):
        problem.append(list(clause))
    for g, cells in enumerate(groups, 1):
        spaces = sum(prose[i][t] == SPACE for i, t in cells)
        letters = len(cells) - spaces
        if spaces:
            problem.append([g], weight=spaces)
        if letters:
            problem.append([-g], weight=letters)
    with RC2(problem, solver="cadical195") as solver:
        model = solver.compute()
        assert model is not None, "Word premise is impossible for this opening and copy geometry"
        edits = solver.cost
    is_space = {lit for lit in model if 0 < lit <= len(groups)}
    connected = defaultdict(set)
    for a, b in forks:
        connected[a].add(b)
        connected[b].add(a)
    text = [[None] * n for n in layout["lengths"]]
    ranks = {g: SPACE for g in is_space}
    rng = Random(seed(f"source/fork-colors/{label}"))
    for g, cells in enumerate(groups, 1):
        if g not in ranks:
            banned = {ranks[h] for h in connected[g] if h in ranks}
            choices = [prose[i][t] for i, t in cells if prose[i][t] != SPACE and prose[i][t] not in banned]
            ranks[g] = choices[0] if choices else rng.choice(sorted(set(range(SPACE)) - banned))
        for i, t in cells:
            text[i][t] = ranks[g]
    assert prefix_lengths(text) == opening
    assert all(text[i][s] == text[j][t] for (i, s), (j, t) in equalities(layout["windows"]))
    return text, dict(source_seed=seed(f"source/{label}"), source_offsets=offsets, adjusted_space_cells=edits)

def schedule(text):
    return [[int(a == SPACE) for a in row] for row in text]

def shift_gauge(deck, rows, sites):
    """Rotate coordinates to put the space reader at zero without changing glyphs."""
    shift = sites[-1]
    return (deck[shift:] + deck[:shift],
            [[(row[(p + shift) % N] - shift) % N for p in range(N)] for row in rows],
            [(site - shift) % N for site in sites])

def make_packet(layout, glyphs):
    return {"n": layout["n"], "lengths": layout["lengths"], "windows": layout["windows"],
            "opening_pairs": layout["opening_pairs"], "glyphs": glyphs}

def validate_sheet(layout, glyphs, text=None, known=None):
    assert list(map(len, glyphs)) == layout["lengths"]
    assert prefix_lengths(glyphs) == list(map(tuple, layout["opening_pairs"]))
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    patterns = []
    for i, s, j, t, w in layout["windows"]:
        a, b = canonical(glyphs[i][s:s + w]), canonical(glyphs[j][t:t + w])
        assert a == b
        patterns.append(list(a))
    if known is not None:
        deck, rows, sites = known
        assert decrypt(glyphs, deck, rows, sites) == text
        assert encrypt(text, deck, rows, sites) == glyphs
    return patterns

def draw(layout, law, label, text, info):
    bank_seed, move_seed = (seed(f"{label}/{part}") for part in ("bank", "moves"))
    if law == "A":
        deck, rows, sites = key("Separator16", bank_seed, move_seed)
        rng = Random(seed(f"{label}/conditional-space"))
        tries = 1
        while not obeys_n(sites, rows[-1]):
            check_clock()
            rows[-1] = derangement(rng, rng.sample(range(N), 16))
            tries += 1
    else:
        sites = bank("no-adjacent", bank_seed)
        deck, _, rows, _, rejected = paired_moves(law, sites, sites, move_seed, check_clock)
        tries = 1 + rejected
    deck, rows, sites = shift_gauge(deck, rows, sites)
    glyphs = encrypt(text, deck, rows, sites)
    patterns = validate_sheet(layout, glyphs, text, (deck, rows, sites))
    witness = dict(deck=deck, move=rows[-1], schedule=schedule(text))
    return make_packet(layout, glyphs), witness, info | dict(law=law, bank_seed=bank_seed,
        move_seed=move_seed, key_attempts=tries, window_patterns=patterns, spaces=sum(map(sum, witness["schedule"])))

def shuffle(layout, packet, label):
    source = packet["glyphs"]
    keep = [set() for _ in source]
    for i, j, depth in layout["opening_pairs"]:
        for b in (i, j):
            keep[b].update(range(depth + 1))
    for i, s, j, t, width in layout["windows"]:
        keep[i].update(range(s, s + width))
        keep[j].update(range(t, t + width))
    rng = Random(seed(label))
    glyphs = []
    for i, body in enumerate(source):
        cells = [t for t in range(len(body)) if t not in keep[i]]
        pool = [body[t] for t in cells]
        for _ in range(20000):
            check_clock()
            rng.shuffle(pool)
            trial = body.copy()
            for t, glyph in zip(cells, pool, strict=True):
                trial[t] = glyph
            if all(a != b for a, b in pairwise(trial)):
                break
        else:
            raise RuntimeError(f"No count-preserving shuffle for body {i}")
        assert Counter(trial) == Counter(body)
        glyphs.append(trial)
    assert glyphs != source
    patterns = validate_sheet(layout, glyphs)
    assert patterns == validate_sheet(layout, source)
    return make_packet(layout, glyphs), None, dict(law="shuffle", seed=seed(label),
        protected_cells=sum(map(len, keep)), changed_cells=sum(a != b for x, y in zip(glyphs, source)
        for a, b in zip(x, y)), window_patterns=patterns)

def practice(layout):
    books, parts = load_books(), source_parts(layout)
    donors = {label: draw_source(layout, books[label], f"fresh/{label}", parts) for label in books}
    results = {}
    for label, law in CASES.items():
        edition = label.rsplit("-", 1)[-1]
        if law == "shuffle":
            results[label] = shuffle(layout, results[edition][0], label)
        else:
            text, info = donors[edition]
            results[label] = draw(layout, law, label, text, info)
    return results
