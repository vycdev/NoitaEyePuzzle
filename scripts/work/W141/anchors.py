"""Complete W114 source observations under absolute type-to-glyph bindings."""

import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W114"))

from extend import (  # noqa: E402
    ROOT, W012, CleanCarriers, Placement, carrier_labels, chart, compatible,
    direct_types, encode, full_body, induced_bijection, inventory, pattern,
    tagged, verse_menu,
)
from audit import audit_menu  # noqa: E402
from body_support import intrinsic, near_join  # noqa: E402
from boundary import counts  # noqa: E402
from clean_false_copies import representatives  # noqa: E402
from full_source import RESIDUES, warm_types  # noqa: E402
from independent import compatible_count, equal_pairs, no_double  # noqa: E402
from model import RANK  # noqa: E402


SPAN = slice(16, 48)
OVERLAP = slice(2, 30)
HISTORIES = tuple(product(range(3), repeat=2))
SETTINGS = ("zero", "fixed_two", "fixed_four", "random_four", "swapped_one")
OUTPUT = ROOT / "results/work/W141"


def write_receipt(language, name, data):
    report = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert len(report.encode("utf-8")) < 1024 * 1024
    (OUTPUT / f"{language}_{name}.json").write_text(report, encoding="utf-8")


def residue_history(host):
    return tuple(RESIDUES[letter] for letter in host.final_two)


def last_thirty(text):
    return tagged(text)[2:]


def excerpts(physical):
    return tuple(body[SPAN] for body in physical)


def count_types(early):
    """All 32 cells of each early word start, using continuous rune history."""
    starts = defaultdict(dict)
    ends = {}
    for row in early:
        starts[row.rune][row.offset] = row
        ends[row.rune] = row
    frequencies = Counter()
    for rune, windows in starts.items():
        last = ends[rune]
        replay = [""] * (last.offset + len(last.text))
        for offset, row in windows.items():
            replay[offset:offset + 32] = row.text
        assert all(replay)
        first = tagged(replay)
        other = direct_types(replay)
        assert first == other
        for offset, row in windows.items():
            assert "".join(replay[offset:offset + 32]) == row.text
            frequencies.update(first[offset:offset + 32])
    assert sum(frequencies.values()) == 32 * len(early)
    return frequencies


def rank_types(frequencies):
    return sorted(frequencies, key=lambda item: (-frequencies[item], RANK[item[0]], item[1]))


def options(text):
    tail = last_thirty(text)
    return {history: warm_types(text, history, tail) for history in HISTORIES}


def extend_bindings(stream, observed, anchors):
    """Match both directions, including anchored types outside these 32 cells."""
    types = (*stream, *(item for item, _ in anchors))
    glyphs = (*observed, *(label for _, label in anchors))
    assert len(types) == len(glyphs)
    return induced_bijection(types, glyphs)


def direct_bindings(stream, observed, anchors):
    """Check the named chart against the forced local bijection."""
    local = dict(zip(stream, observed))
    back = dict(zip(observed, stream))
    if not all(local[item] == label and back[label] == item for item, label in zip(stream, observed)):
        return False
    return all(local.get(item, label) == label and back.get(label, item) == item
               for item, label in anchors)


def witness(row, host, observed, anchors, slots):
    stream = tagged(full_body(row, host.text))
    fixed = extend_bindings(stream[SPAN], observed, anchors)
    assert fixed is not None
    free = iter(sorted(set(range(len(slots))) - set(fixed.values())))
    names = {item: fixed[item] if item in fixed else next(free) for item in slots}
    cipher = encode(row, host.text, names)
    independently_tagged = direct_types(full_body(row, host.text))
    assert cipher == tuple(names[item] for item in independently_tagged)
    assert cipher[SPAN] == observed and no_double(cipher)
    assert all(names[item] == glyph for item, glyph in anchors)
    return {"carrier": host.text, "chart": tuple(names.values()), "glyphs": cipher}


class Carriers:
    def __init__(self, early):
        self.support = CleanCarriers(early)
        self.buckets = defaultdict(list)
        for host in self.support.early:
            if host.internal_clean:
                self.buckets[residue_history(host)].append(host)

    def legal(self, text, histories):
        if not intrinsic(text):
            front, back = text[:3], text[-3:]
            for history in histories:
                for host in self.buckets[history]:
                    if not near_join(host.prefix_tail, front) and not near_join(back, host.suffix_head):
                        yield host

    @lru_cache(maxsize=4096)
    def small(self, text, histories):
        return representatives(self.legal(text, histories), carrier_labels)

    @lru_cache(maxsize=64)
    def all_counts(self, text, histories):
        return counts(self.legal(text, histories))

    @staticmethod
    def pair(left, right):
        return next(((a, b) for a, b in product(left, right)
                     if compatible(carrier_labels(a), carrier_labels(b))), None)

    def exists(self, text, histories):
        return self.pair(*(self.small(text, history_set) for history_set in histories)) is not None


class Catalogue:
    def __init__(self, placements, audit_placements):
        self.locations = defaultdict(list)
        self.tails = defaultdict(set)
        self.audit_tails = defaultdict(set)
        self.overlaps = defaultdict(list)
        self.audit_overlaps = defaultdict(list)
        for row in placements:
            self.locations[row.text].append(row)
        for text in self.locations:
            self.tails[pattern(last_thirty(text))].add(text)
        for text in dict.fromkeys(row.text for row in audit_placements):
            self.audit_tails[equal_pairs(direct_types(text)[2:])].add(text)
        for rows, table, tagger, keyer in (
            (placements, self.overlaps, tagged, pattern),
            (audit_placements, self.audit_overlaps, direct_types, equal_pairs),
        ):
            by_text = {}
            for row in rows:
                if row.text not in by_text:
                    by_text[row.text] = keyer(tagger(row.text)[OVERLAP])
                table[by_text[row.text]].append(row)

    def tail_pool(self, observed):
        left, right = observed
        key_left, key_right = pattern(left[2:]), pattern(right[2:])
        pool = self.tails[key_left] if key_left == key_right else set()
        alt_left, alt_right = equal_pairs(left[2:]), equal_pairs(right[2:])
        independent = self.audit_tails[alt_left] if alt_left == alt_right else set()
        assert pool == independent
        return pool

    def control_bin(self, truth):
        primary = self.overlaps[pattern(tagged(truth.text)[OVERLAP])]
        independent = self.audit_overlaps[equal_pairs(direct_types(truth.text)[OVERLAP])]
        assert primary == independent
        return primary


def packet(rows, hosts, names):
    physical = tuple(encode(*args) for args in zip(rows, (host.text for host in hosts), names))
    return excerpts(physical), physical


def bindings_for(names, fixed, slots, random_rng, error_rng):
    movable = tuple(item for item in slots if item not in fixed)
    four = tuple(tuple((item, mapping[item]) for item in fixed) for mapping in names)
    random_four = tuple(tuple((item, mapping[item]) for item in random_rng.sample(movable, 4))
                        for mapping in names)
    side, position = divmod(error_rng.randrange(8), 4)
    impostor = error_rng.choice(movable)
    false = [list(leg) for leg in four]
    target, old = false[side][position]
    false[side][position] = (target, names[side][impostor])
    assert old != false[side][position][1]
    sets = {
        "zero": ((), ()),
        "fixed_two": tuple(leg[:2] for leg in four),
        "fixed_four": four,
        "random_four": random_four,
        "swapped_one": tuple(map(tuple, false)),
    }
    return sets, {"side": side, "target": target, "label_type": impostor}


class Filter:
    def __init__(self, catalogue, carriers, slots):
        self.catalogue = catalogue
        self.carriers = carriers
        self.slots = slots
        self.audit = Counter()

    def baseline(self, observed):
        """Fast census of unanchored candidates before any chart draws."""
        pool = self.catalogue.tail_pool(observed)
        answer = set()
        for text in pool:
            streams = options(text)
            allowed = tuple(
                tuple(history for history, stream in streams.items()
                      if pattern(stream) == pattern(labels)) for labels in observed
            )
            if self.carriers.exists(text, allowed):
                answer.add(text)
        return answer

    def direct_carriers(self, text, streams):
        """Re-tag all 64 cells, without the join or boundary-residue shortcuts."""
        by_history = defaultdict(list)
        if not no_double(direct_types(text)[2:]):
            self.audit["intrinsic_direct_rejections"] += 1
            return by_history
        for host in self.carriers.support.early:
            typed = direct_types(host.text[:16] + text + host.text[16:])
            if no_double(typed):
                history = residue_history(host)
                assert typed[SPAN] == streams[history]
                by_history[history].append(host)
        self.audit["physical_carrier_bodies"] += len(self.carriers.support.early)
        return by_history

    def run(self, observed, sets):
        answers = {setting: {} for setting in sets}
        for text in sorted(self.catalogue.tail_pool(observed)):
            streams = options(text)
            matches = {}
            for setting, sides in sets.items():
                matches[setting] = []
                for labels, anchors in zip(observed, sides):
                    allowed = []
                    desired = equal_pairs(labels)
                    for history, stream in streams.items():
                        agrees = extend_bindings(stream, labels, anchors) is not None
                        independently = equal_pairs(stream) == desired and direct_bindings(
                            stream, labels, anchors
                        )
                        assert agrees == independently
                        self.audit["history_binding_checks"] += 1
                        if agrees:
                            allowed.append(history)
                    matches[setting].append(tuple(allowed))
            if not all(matches["zero"]):
                continue
            bodies = self.direct_carriers(text, streams)
            representatives_by_history = {}
            for setting, histories in matches.items():
                for keys in histories:
                    if keys in representatives_by_history:
                        continue
                    found = self.carriers.all_counts(text, keys)
                    alternate = counts(host for key in keys for host in bodies[key])
                    assert found == alternate
                    representatives_by_history[keys] = found
                a, b = (representatives_by_history[keys] for keys in histories)
                cardinality = compatible_count(a, b)
                hosts = self.carriers.pair(*(self.carriers.small(text, keys) for keys in histories))
                assert (cardinality > 0) == (hosts is not None)
                if hosts:
                    row = self.catalogue.locations[text][0]
                    pair = tuple(witness(row, host, labels, anchors, self.slots)
                                 for host, labels, anchors in zip(hosts, observed, sets[setting]))
                    answers[setting][text] = {"carrier_pairs": cardinality,
                                              "histories": histories, "witness": pair}
                    self.audit["full_body_witnesses"] += 2
        return answers
