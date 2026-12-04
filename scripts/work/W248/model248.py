"""Corpus, legal carrier triples and exact tagged-window indexes for W248."""

import json
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W114"))
from extend import (  # noqa: E402
    EXTENDED, ROOT, W012, Placement, chart, direct_types, finish_chart,
    induced_bijection, inventory, pattern, tagged, verse_menu,
)
from body_support import carrier, intrinsic, natural_runes, near_join  # noqa: E402
from independent import equal_pairs, no_double  # noqa: E402
from replay import words  # noqa: E402

LEFT, RIGHT = EXTENDED
FLANK = slice(12, 40)
READS = LEFT, RIGHT, FLANK
WIDTH = 40
INSERT = 16
RESULTS = ROOT / "results/work/W248"


def load(path, inputs):
    return json.loads(W012.read_input(path, inputs))


def write(name, result):
    path = RESULTS / name
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def coordinate(row):
    return row.rune, row.offset


def overlaps(a, b, width=WIDTH):
    return a.rune == b.rune and abs(a.offset - b.offset) < width


def independent_placements(path, language):
    """Parse physical verse lines and grow each 40-letter string word by word."""
    text = path.read_text(encoding="utf-8-sig")
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    runes = []
    inside = skip_title = False
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "):
            inside = True
            continue
        if not inside:
            continue
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK "):
            break
        line = line.rstrip()
        tokens = words(line)
        if language == "EN":
            if line == "EPILOGUE":
                break
            heading = (len(tokens) == 2 and line == f"RUNE {tokens[1]}."
                       and set(tokens[1]) <= set("IVXL"))
        else:
            leading = len(line) - len(line.lstrip(" "))
            heading = (leading in (2, 4) and len(tokens) == 2
                       and line[leading:] == f"{tokens[0]} RUNO")
        if heading:
            runes.append([])
            skip_title = language == "EN"
        elif tokens and runes:
            if skip_title:
                skip_title = False
                continue
            runes[-1].extend((line_no, index, token) for index, token in enumerate(tokens))

    assert len(runes) == 50
    result = []
    for rune, entries in enumerate(runes, 1):
        offset = 0
        for start, (line, word_index, token) in enumerate(entries):
            tail = []
            remaining = WIDTH
            for stop in range(start, len(entries)):
                piece = entries[stop][2][:remaining]
                tail.append(piece)
                remaining -= len(piece)
                if remaining == 0:
                    result.append(Placement(rune, line, word_index, offset, "".join(tail)))
                    break
            offset += len(token)
    return result


def corpus(language, inputs):
    path = W012.CORPORA[language]
    short, alphabet = verse_menu(language, path, inputs)
    runes = natural_runes(language, path, inputs)
    long = []
    for row in short:
        letters = runes[row.rune][row.offset:row.offset + WIDTH]
        assert letters[:32] == row.text
        if len(letters) == WIDTH:
            long.append(Placement(row.rune, row.line, row.word, row.offset, letters))
    assert long == independent_placements(ROOT / path, language)
    return short, long, alphabet


def compatible_hosts(hosts):
    return (len({host.final_two for host in hosts}) == len(hosts)
            and len({host.suffix for host in hosts}) == len(hosts))


def representative_hosts(candidates):
    """Keep five disjoint hosts, or the complete pool if five cannot be found."""
    checked = []
    matching = []
    for host in candidates:
        checked.append(host)
        if compatible_hosts((*matching, host)):
            matching.append(host)
            if len(matching) == 5:
                # Each of the other two hosts can forbid one prefix and one
                # suffix. At most four members of the matching are excluded.
                return tuple(matching), True
    return tuple(checked), False


def body(source, host):
    return host[:INSERT] + source + host[INSERT:]


def observe(glyphs, span, shift=0):
    return tuple(glyphs[INSERT + span.start + shift:INSERT + span.stop + shift])


class Carriers:
    """Certify compatibility with two other roles or retain the full host pool."""

    def __init__(self, early):
        self.early = tuple(
            host for host in map(carrier, dict.fromkeys(row.text for row in early))
            if host.internal_clean
        )
        self.counts = Counter()

    def candidates(self, text):
        front, back = text[:3], text[-3:]
        return (host for host in self.early if not near_join(host.prefix_tail, front)
                and not near_join(back, host.suffix_head))

    @lru_cache(maxsize=None)
    def pool(self, text):
        if intrinsic(text):
            assert not no_double(direct_types(text)[2:])
            self.counts["intrinsically_blocked"] += 1
            return ()
        checked, universal = representative_hosts(self.candidates(text))
        if universal:
            self.counts["universal_five_host_sets"] += 1
            return checked
        direct = tuple(host for host in self.early if no_double(direct_types(body(text, host.text))))
        assert checked == direct
        self.counts["full_pool_audits"] += 1
        self.counts["direct_body_trials"] += len(self.early)
        return checked

    def assign(self, sources):
        pools = (self.pool(text) for text in sources)
        return next((hosts for hosts in product(*pools) if compatible_hosts(hosts)), None)


class Index:
    def __init__(self, long, hosts):
        self.occurrences = defaultdict(list)
        for row in long:
            self.occurrences[row.text].append(row)
        self.indexes = tuple(defaultdict(set) for _ in READS)
        self.legal = []
        self.counts = Counter()
        for source, locations in self.occurrences.items():
            support = hosts.assign((source,) * 3)
            if support is None:
                continue
            representatives = hosts.pool(source)
            assert all(no_double(direct_types(body(source, host.text))) for host in representatives)
            self.legal.append(source)
            self.counts["direct_legal_bodies"] += len(representatives)
            self.counts["legal_placements"] += len(locations)
            stream = tagged(source)
            for span, index in zip(READS, self.indexes):
                index[pattern(stream[span])].add(source)

    def views(self, observed):
        return tuple(index.get(pattern(glyphs), set()) for index, glyphs in zip(self.indexes, observed))

    def select(self, pair, flank, repeated):
        left, right, third = self.views((*pair, flank))
        base = left & right
        repeat = base & self.indexes[1].get(pattern(repeated), set())
        return {"pair": base, "repeat": repeat, "flank": base & third}

    def outside_rune(self, texts, truth):
        return {text for text in texts - {truth.text}
                if any(row.rune != truth.rune for row in self.occurrences[text])}


def physical(source, host, names):
    assert set(names.values()) == set(range(len(names)))
    plain = body(source, host)
    cipher = tuple(names[item] for item in tagged(plain))
    assert cipher == tuple(names[item] for item in direct_types(plain))
    assert no_double(cipher)
    return {
        "carrier": host, "body_glyphs": cipher,
        "chart_in_inventory_order": tuple(
            names[letter, tag] for letter in W012.ALPHABET for tag in range(3)
            if (letter, tag) in names
        ),
    }


def encode_copies(sources, hosts, alphabet, rng):
    return tuple(physical(source, host.text, chart(alphabet, rng))
                 for source, host in zip(sources, hosts))


def bind_replay(source, host, observed, span, slots):
    """Bind on source-local tags, then replay from the actual body reset."""
    types = direct_types(source)[span]
    partial = induced_bijection(types, observed)
    indexed = pattern(tagged(source)[span]) == pattern(observed)
    assert indexed == (partial is not None) == (equal_pairs(types) == equal_pairs(observed))
    if partial is None:
        return None
    packet = physical(source, host.text, finish_chart(slots, partial))
    assert observe(packet["body_glyphs"], span) == tuple(observed)
    return packet


def brute_fresh(index, truth, pair, third, repeated, shifted, shifted_repeat):
    expected = {arm: {setting: set() for setting in ("pair", "repeat", "flank")}
                for arm in ("truth", "removed", "shifted")}
    for source in index.legal:
        types = direct_types(source)
        if induced_bijection(types[LEFT], pair[0]) is None:
            continue
        if induced_bijection(types[RIGHT], pair[1]) is None:
            continue
        plain = expected["truth"]
        displaced = expected["shifted"]
        plain["pair"].add(source)
        displaced["pair"].add(source)
        for target, glyphs, third_slice, setting in (
            (plain, third, FLANK, "flank"), (plain, repeated, RIGHT, "repeat"),
            (displaced, shifted, FLANK, "flank"), (displaced, shifted_repeat, RIGHT, "repeat"),
        ):
            if induced_bijection(types[third_slice], glyphs) is not None:
                target[setting].add(source)
        if source != truth.text and any(row.rune != truth.rune for row in index.occurrences[source]):
            for setting, candidates in plain.items():
                if source in candidates:
                    expected["removed"][setting].add(source)
    return expected
