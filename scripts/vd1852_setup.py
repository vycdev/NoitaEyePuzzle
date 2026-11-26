"""Rebuild the public Noita opening tree and replay synthetic reset decks."""

from collections import Counter
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import time

from cz1760_packets import practice_recipe
from el1774_model import paired_moves, verify_archive_predicates
from en1840_measure import rebuild
from fd1847_setup import digest, git, pin, source_inputs
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated
from vd1852_sources import BASE, OUT, TEMP, book_text, corpus
from vd1852_stat import DEPTHS, N, affine_aliases, catalog, opening_geometry, trie_pairs

GEO = Path("results/glyph_orders_998_20261104/GEO_ORDERS998.json")
FRAME = Path("results/endfield2_1845_20261126/PROTOCOL.json")
PRIOR = {
    "GLYPH_GEOMETRY_ORDERS_20261104": "Same 720 orders. Legal A27/A30 and scalar letter-step searches, not de-advanced collision ranks.",
    "LAG83_AND_PROGRESSIVE_FORM_20261027": "Periodic same-glyph lag and progressive adjacency screens, not natural order ranks.",
    "PROGRESSIVE_DECOMPOSITION_20261027": "Fit an arbitrary bijection and bank on synthetic data; no 720-order Eye score.",
    "IDPRIOR_20261111": "Counts same-glyph returns at forbidden gaps with a fixed advance and reader bank.",
    "PHASEPOS_20261111": "Fourier summaries of phase after centering on prior glyph occurrences; no natural deck menu.",
    "GAPLAYOUT_20261126": "Return-gap and supplied-bank ranking using random natural-zero practice.",
    "FORKDRIFT3_20261126": "Latest opening-tree practice ancestry; same-clock post-fork agreement with shared relabeling.",
    "FORKDRIFT2_20261126": "Opening-child relabeling; same-clock comparison between messages.",
    "ENDFIELD2_20261126": "Closing-field tests with the inherited opening-tree geometry.",
}
LEDGER_TERMS = (
    r"value[- ]order(?:ed|ing)?|natural (?:glyph|card|deck) order|de[- ]?(?:advanc|rotat)"
    r"|initial (?:glyph|card|deck) order|glyph[- ]geometry|\bIDPRIOR\b|\bLAG83\b"
    r"|progressive.decomposition|[cq](?:\[.*?\]|_t)?\s*[-−]\s*m\s*[·*]?\s*t"
)
LANGS = ("en", "fi")
LAWS = ("L1249", "W4", "W6")


def read(path):
    return json.loads(Path(path).read_bytes())


def write(name, value):
    target = OUT / name
    assert not target.exists(), target
    tmp = TEMP / f"vd1852_{name}.tmp"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(target)


@cache
def start():
    return read(OUT / "START.json")


def elapsed():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - start()["start_awake_estimate"]


def check():
    if elapsed() >= start()["limit_awake_seconds"]:
        raise TimeoutError("Step 1852 awake cap")


def checkpoint(event, **details):
    check()
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(elapsed(), 3), **details)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    print(event, details, flush=True)


def seed(label):
    return int.from_bytes(sha256(f"VALUEDECK1852/{label}".encode()).digest(), "big")


@cache
def orders():
    archived = read(GEO)["orders"]
    menu, inverse = catalog(archived)
    return archived, menu, inverse


def framing():
    packet, names, headers, directions = rebuild()
    forks, tree = opening_geometry(packet)
    archive = read(FRAME)["practice"]["frame"]
    lengths = list(map(len, packet))
    assert (forks, tree, lengths) == (archive["opening_pairs"], archive["opening_tree"], archive["lengths"])
    prior = read("results/forkdrift3_1850_20261126/STAGE0.json")["geometry"]
    assert prior["body_sha256"] == digest(packet)
    return packet, dict(names=names, headers=headers, directions=directions, lengths=lengths,
                        body_sha256=digest(packet), opening_pairs=forks, opening_tree=tree)


def stage0():
    check()
    assert git("rev-parse", BASE[:9]).decode().strip() == BASE
    ledgers = {}
    pattern = re.compile(LEDGER_TERMS, re.I)
    for path in ("notes/IDEAS.md", "data/research-map.json"):
        blob = git("show", f"{BASE}:{path}")
        matches = [number for number, line in enumerate(blob.decode().splitlines(), 1) if pattern.search(line)]
        ledgers[path] = dict(path=path, sha256=sha256(blob).hexdigest(), bytes=len(blob),
                             matching_line_numbers=matches)
    _, geometry = framing()
    _, menu, inverse = orders()
    aliases = affine_aliases(inverse)
    assert len(aliases) * 2 == len(menu) and all(len(group) == 2 for group in aliases)
    assert all(list(menu[a]) == list(menu[b][::-1]) for a, b in aliases)
    numeric, = [i for i, row in enumerate(menu) if list(row) == list(range(N))]
    assert numeric == 0
    prior = {title: dict(pin=pin(f"notes/{title}.md"), relationship=relationship)
             for title, relationship in PRIOR.items()}
    result = dict(ledger_revision=BASE, ledger_query=LEDGER_TERMS, ledgers=ledgers, related_work=prior,
                  exact_duplicate=False, eye_score_opened=False,
                  framing=geometry, archived_order_pin=pin(GEO), orders=720, nominal_conventions=1440,
                  numeric_order_id=numeric, distinct_affine_order_groups=len(aliases),
                  hypotheses=720 * 82, distinct_after_reversal=360 * 82,
                  prefix_pair_counts={k: int(trie_pairs(geometry["opening_pairs"], k).shape[1])
                                      for k in DEPTHS},
                  eye_geometry_pins=[pin(path) for path in (
                      "data/derived/messages.json", "data/derived/trigrams.csv", FRAME,
                      "results/forkdrift3_1850_20261126/STAGE0.json")])
    write("STAGE0.json", result)
    checkpoint("stage0_complete", bodies=sum(geometry["lengths"]), hypotheses=result["hypotheses"],
               exact_duplicate=False, eye_scores=0)


def practice_recipe_for(frame):
    recipe = practice_recipe(list(map(tuple, frame["opening_pairs"])), frame["opening_tree"])
    scope = recipe["tree_source"].__globals__
    scope["A"] = 27
    return recipe["tree_source"]


class Sources:
    def __init__(self, frame, specs=None):
        self.draw = practice_recipe_for(frame)
        if specs is None:
            old_specs, old_bodies = source_inputs()
            self.books = {lang: [(old_specs[f"{lang}{i}"]["id"],
                                  corpus(old_bodies[old_specs[f"{lang}{i}"]["id"]]))
                                 for i in range(2)] for lang in LANGS}
        else:
            self.books = {lang: [] for lang in LANGS}
            for spec in specs:
                path = spec["raw"]["path"]
                assert pin(path) == spec["raw"]
                _, body = book_text(Path(path).read_bytes())
                assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
                assert len(corpus(body)) == spec["middle_half_tokens"]
                self.books[spec["language"]].append((spec["id"], corpus(body)))
        self.used_fragments = set()
        self.intervals = Counter()

    def packet(self, label, lang, index, *, unique=False):
        choice = self.books[lang]
        book, tokens = choice[index % len(choice)]
        for attempt in range(1024):
            check()
            text_seed = seed(f"{label}/text/{attempt}")
            bodies, offsets = self.draw(list(tokens), text_seed, "P")
            hashes = [sha256(tokens[offset:offset+136]).hexdigest() for offset in offsets]
            if not unique or (len(set(hashes)) == len(hashes)
                              and self.used_fragments.isdisjoint(hashes)):
                self.used_fragments.update(hashes)
                self.intervals[book] += len(hashes)
                return bodies, dict(book=book, text_seed=str(text_seed), source_offsets=offsets,
                                    source_attempt=attempt, fragment_sha256=hashes,
                                    plaintext_sha256=digest(bodies))
        raise RuntimeError(f"Exhausted source draws for {label}")


def inverse_physical(cipher, reset, moves, readers, advance):
    # Push positions independently of the forward deck update.
    pushes = []
    for row in moves:
        push = [0] * N
        for dest, source in enumerate(row):
            push[(source + advance) % N] = dest
        pushes.append(push)
    reset_positions = [reset.index(glyph) for glyph in range(N)]
    letters = {reader: letter for letter, reader in enumerate(readers)}
    decoded = []
    for body in cipher:
        positions = reset_positions.copy()
        text = []
        for glyph in body:
            letter = letters[positions[glyph]]
            text.append(letter)
            positions = list(map(pushes[letter].__getitem__, positions))
        decoded.append(text)
    return decoded


def practice_deck(text, label, law, frame, menu, *, ordered):
    draw = Random(seed(f"{label}/advance"))
    advance = draw.randrange(1, N)
    reset_rng = Random(seed(f"{label}/reset"))
    order = reset_rng.randrange(len(menu)) if ordered else None
    reset = list(map(int, menu[order])) if ordered else reset_rng.sample(range(N), N)
    readers = bank("no-adjacent", seed(f"{label}/bank"))
    assert separated(readers, N)
    _, _, moves, _, rejected = paired_moves(law, readers, readers, seed(f"{label}/moves"), check)
    verify_archive_predicates(law, reset, moves, readers)
    # The inherited advance-1 law is expressed in units of the sampled advance.
    # Multiplying site coordinates carries the bank and move rows together.
    to_physical = [(advance * i) % N for i in range(N)]
    from_physical = [to_physical.index(i) for i in range(N)]
    physical_bank = [to_physical[i] for i in readers]
    physical_moves = [[to_physical[row[from_physical[i]]] for i in range(N)] for row in moves]
    assert all((row[site] + advance) % N != physical_bank[letter]
               for letter, row in enumerate(physical_moves) for site in physical_bank)
    normalized_reset = [reset[i] for i in to_physical]
    cipher = encrypt(text, normalized_reset, moves, readers)
    advanced_site = [(i + advance) % N for i in range(N)]
    physical = []
    for body in text:
        deck, result = reset.copy(), []
        for letter in body:
            result.append(deck[physical_bank[letter]])
            deck = [deck[advanced_site[old]] for old in physical_moves[letter]]
        physical.append(result)
    assert cipher == physical
    assert decrypt(cipher, normalized_reset, moves, readers) == text
    assert inverse_physical(cipher, reset, physical_moves, physical_bank, advance) == text
    assert list(map(len, cipher)) == frame["lengths"]
    assert opening_geometry(cipher)[0] == frame["opening_pairs"]
    assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
    if ordered:
        q = [reset.index(label) for label in range(N)]
        for body, glyphs in zip(text, cipher):
            touched = set()
            current = reset.copy()
            for t, (letter, glyph) in enumerate(zip(body, glyphs)):
                if glyph not in touched:
                    assert (q[glyph] - advance * t) % N == physical_bank[letter]
                shifted = [current[site] for site in advanced_site]
                row = physical_moves[letter]
                touched.update(shifted[i] for i, old in enumerate(row) if i != old)
                current = [shifted[old] for old in row]
    return cipher, dict(order=order, advance=advance, law=law, rejected_rows=rejected,
                        key_sha256=digest([reset, physical_bank, physical_moves, advance]),
                        ciphertext_sha256=digest(cipher), replayed=sum(frame["lengths"]))
