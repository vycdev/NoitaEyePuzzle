"""Generate registered natural copies, ciphertext edits and matched controls."""

import bisect
import random
import sys
import time
from collections import Counter

from common import (
    ALPHABET, ARMS, CARRIER, CONTINUATION, CORE, CORPORA, EXCESSES, GENERATED,
    HALO, HERE, OUTER, RESULTS, SOURCE_WIDTH, STARTS, WARM, no_doubles, record, save, utc,
)

sys.path.insert(0, str(HERE.parent / "W099"))
from model import HEADING, W012, chart, tagged

assert W012.ALPHABET == ALPHABET


def read_book(language, receipts):
    body, _ = W012.book_body(W012.read_input(CORPORA[language], receipts))
    lines = body.splitlines()
    headings = [i for i, line in enumerate(lines) if HEADING[language].fullmatch(line.rstrip())]
    assert len(headings) == 50
    end = lines.index("EPILOGUE") if language == "EN" else len(lines)
    runes = {}
    for rune, (lo, hi) in enumerate(zip(headings, headings[1:] + [end]), 1):
        verse = [W012.WORDS.findall(line) for line in lines[lo + 1:hi]]
        words = [group for group in verse if group]
        if language == "EN":
            words = words[1:]
        runes[rune] = "".join(word for line in words for word in line)
    alphabet = tuple(letter for letter in ALPHABET if any(letter in v for v in runes.values()))
    return runes, alphabet


class SourceDraws:
    """Consume one random ordering of start coordinates per edition."""

    def __init__(self, runes, rng, width=SOURCE_WIDTH):
        self.width = width
        self.runes = runes
        self.coordinates = [(rune, i) for rune in range(26, 51)
                            for i in range(len(runes[rune]) - width + 1)]
        rng.shuffle(self.coordinates)
        self.cursor = 0
        self.used = {rune: [] for rune in range(26, 51)}
        self.strings = set()
        self.rejections = Counter()

    def draw(self, group, accept):
        while self.cursor < len(self.coordinates):
            rune, offset = self.coordinates[self.cursor]
            self.cursor += 1
            text = self.runes[rune][offset:offset + self.width]
            locations = self.used[rune]
            slot = bisect.bisect_left(locations, offset)
            if ((slot and locations[slot - 1] + self.width > offset)
                    or (slot < len(locations) and offset + self.width > locations[slot])
                    or text in self.strings):
                self.rejections[group, "nonfresh"] += 1
                continue
            reason = accept(rune, tagged(text))
            if reason:
                self.rejections[group, reason] += 1
                continue
            locations.insert(slot, offset)
            self.strings.add(text)
            return {"rune": rune, "offset": offset, "text": text}
        raise RuntimeError(f"source quota unresolved for {group} after {self.cursor} coordinates")

    def receipt(self):
        return {
            "menu": len(self.coordinates), "examined": self.cursor, "enrolled": len(self.strings),
            "rejections": {group: dict((r, n) for (g, r), n in self.rejections.items() if g == group)
                           for group in sorted({group for group, _ in self.rejections})},
        }


def accept_source(types, density, arm, site):
    if CORE - len(set(types[WARM:WARM + CORE])) not in EXCESSES[density]:
        return "core_repeat_excess"
    if not no_doubles(types):
        return "source_double"
    edit_index = WARM + CORE + site
    if arm == "deletion" and types[edit_index - 1] == types[edit_index + 1]:
        return "deletion_double"
    return None


def draw_carrier(length, labels, adjacent, prefix, rng):
    for _ in range(10_000):
        values = rng.choices(range(labels), k=length)
        joined = values + [adjacent] if prefix else [adjacent] + values
        if no_doubles(joined):
            return values
    raise RuntimeError("no-double carrier cap")


def encrypt_types(types, encoding):
    return [encoding[item] for item in types]


def matched_case(language, density, source, arm, site, alphabet, rng, donor=None):
    starts = STARTS[density]
    encoding = [chart(alphabet, rng) for _ in starts]
    types = tagged(source["text"])
    clean = [encrypt_types(types, mapping) for mapping in encoding]
    carriers = []
    for glyphs, start, mapping in zip(clean, starts, encoding):
        width = start - WARM
        carriers.append([
            draw_carrier(width, len(mapping), glyphs[0], True, rng),
            draw_carrier(CARRIER - width, len(mapping), glyphs[-1], False, rng),
        ])
    before, after = carriers[1]
    target = clean[1].copy()
    target_origins = list(range(len(target)))
    absolute = WARM + CORE + site
    if arm in ("insertion", "substitution"):
        banned = {target[absolute - 1], target[absolute]}
        if arm == "substitution":
            banned.add(target[absolute + 1])
        extra = rng.choice([glyph for glyph in range(len(encoding[1])) if glyph not in banned])
        if arm == "insertion":
            target.insert(absolute, extra)
            target_origins.insert(absolute, None)
            after = after[:-1]
        else:
            target[absolute] = extra
            target_origins[absolute] = None
    else:
        extra = None
        assert arm == "deletion"
        target.pop(absolute)
        target_origins.pop(absolute)
        after = after + [rng.choice([x for x in range(len(encoding[1])) if x != after[-1]])]
    first = carriers[0][0] + clean[0] + carriers[0][1]
    edited = before + target + after
    assert len(first) == len(edited) == len(types) + CARRIER
    assert no_doubles(first) and no_doubles(edited)
    common = {
        "language": language, "density": density, "source": source, "starts": starts,
        "charts": [[list(item) + [glyph] for item, glyph in mapping.items()] for mapping in encoding],
        "first_carriers": carriers[0], "first_origins": [None] * len(carriers[0][0])
        + list(range(len(types))) + [None] * len(carriers[0][1]),
    }

    def case(kind, second, pre, post, origins, at=None, value=None, other=None):
        assert len(second) == len(first) and no_doubles(second)
        packet = {"starts": starts, "bodies": [first, second]}
        truth = {
            **common, "arm": kind, "site": at, "edit_glyph": value, "donor": other,
            "second_carriers": [pre, post],
            "second_origins": [None] * len(pre) + origins + [None] * len(post),
        }
        return packet, truth

    yield case(arm, edited, before, after, target_origins, site, extra)
    if donor is not None:
        end_core = WARM + CORE
        clean_after = carriers[1][1]
        yield case("clean", before + clean[1] + clean_after, before, clean_after, list(range(len(types))))
        donor_types = tagged(donor["text"])
        replacement = clean[1][:end_core] + encrypt_types(donor_types[end_core:], encoding[1])
        assert no_doubles(replacement)
        graft_after = draw_carrier(len(clean_after), len(encoding[1]), replacement[-1], False, rng)
        yield case("unrelated", before + replacement + graft_after, before, graft_after,
                   list(range(end_core)) + [None] * CONTINUATION, other=donor)


def opportunity(answer):
    if answer["arm"] == "unrelated":
        return None
    types = tagged(answer["source"]["text"])
    end_core = WARM + CORE
    known = set(types[WARM:end_core])
    origins = []
    for registration, key in zip(answer["starts"], ("first_origins", "second_origins")):
        origins.append(answer[key][registration + CORE:])
    rows = {}
    for width in OUTER:
        shared = set(origins[0][HALO:HALO + width]) & set(origins[1][HALO:HALO + width])
        observed = [types[pos] for pos in sorted(shared - {None}) if types[pos] in known]
        rows[str(width)] = {"occurrences": len(observed), "distinct": len(set(observed))}
    return rows


def main():
    start_utc, started = utc(), time.perf_counter()
    rng = random.Random(1370302)
    source_rng = random.Random(1370301)
    corpus_receipts = {}
    cases = []
    draws = {}
    for language in CORPORA:
        runes, alphabet = read_book(language, corpus_receipts)
        sources = SourceDraws(runes, source_rng)
        for density in STARTS:
            for arm in ARMS[:3]:
                sites = list(range(4)) * 3
                rng.shuffle(sites)
                for i, site in enumerate(sites):
                    source = sources.draw(arm + density, lambda _, ts: accept_source(ts, density, arm, site))
                    donor = None
                    if i < 4:
                        boundary = tagged(source["text"])[WARM + CORE - 1]

                        def check_donor(rune, types):
                            if rune == source["rune"]:
                                return "same_rune"
                            if not no_doubles((boundary,) + types[WARM + CORE:]):
                                return "donor_double"
                            return None

                        donor = sources.draw("unrelated", check_donor)
                    cases.extend(matched_case(language, density, source, arm, site, alphabet, rng, donor))
        draws[language] = sources.receipt() | {"alphabet": "".join(alphabet)}
    assert len(cases) == 240
    rng.shuffle(cases)
    packets = {}
    answers = {}
    oracle = {}
    for i, (packet, answer) in enumerate(cases, 1):
        ident = f"W137-{i:03}"
        packets[ident], answers[ident] = packet, answer
        oracle[ident] = opportunity(answer)
    output = {
        "packets": save(GENERATED / "packets.json", packets, compact=True),
        "answers": save(GENERATED / "answers.json", answers, compact=True),
        "oracle": save(GENERATED / "oracle.json", oracle, compact=True),
        "sources": corpus_receipts, "source_draws": draws, "start_utc": start_utc, "end_utc": utc(),
        "seconds": time.perf_counter() - started,
        "code": [record(HERE / file) for file in ("common.py", "generate.py", "score.py", "replay.py")]
        + [record(HERE.parent / folder / file) for folder, file in (
            ("W099", "model.py"), ("W119", "phase_neutral.py"), ("W119", "boundary.py"))],
    }
    save(RESULTS / "inputs.json", output)
    print({"cases": len(cases), "source_positions_examined": {k: v["examined"] for k, v in draws.items()},
           "wall_seconds": output["seconds"]})


if __name__ == "__main__":
    main()
