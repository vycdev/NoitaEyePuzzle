"""Generate role-free observations and a separate evaluator manifest."""

import bisect
import random
import time
from collections import Counter, defaultdict

from setup_w266 import (BODY_WIDTH, BOUNDARY, CORPORA, EXCESSES, NOTE, PREFIX, RESULTS,
                    SEEDS, SITES, SOURCE_WIDTH, STARTS, TYPES, WARM, WORK,
                    chart, chart_rows, draw_carrier, no_doubles, partition, record,
                    save, substitute, tagged, transposed, utc)
from generate import HEADING, W012
from plant import carriers as paired_carriers


def books(language, receipts):
    body, _ = W012.book_body(W012.read_input(CORPORA[language], receipts))
    lines = body.splitlines()
    headings = [i for i, line in enumerate(lines) if HEADING[language].fullmatch(line.rstrip())]
    assert len(headings) == 50
    end = lines.index("EPILOGUE") if language == "EN" else len(lines)
    texts, tokens, placements = {}, {}, defaultdict(list)
    for rune, (lo, hi) in enumerate(zip(headings, headings[1:] + [end]), 1):
        verse = [W012.WORDS.findall(line) for line in lines[lo + 1:hi]]
        verse = [row for row in verse if row][1 if language == "EN" else 0:]
        offset, words = 0, {}
        for word in (word for row in verse for word in row):
            words[offset] = word
            if 26 <= rune <= 50 and 6 <= len(word) <= 10:
                placements[word].append((rune, offset))
            offset += len(word)
        texts[rune] = "".join(words.values())
        tokens[rune] = words
    alphabet = tuple(letter for letter in W012.ALPHABET
                     if any(letter in text for text in texts.values()))
    return texts, tokens, placements, alphabet


def crib_for(text, words, offset):
    for j in range(6, min(PREFIX - 1, SOURCE_WIDTH - 6)):
        word = words.get(offset + j, "")
        end = j + len(word)
        if (6 <= len(word) <= 10 and end + 6 <= SOURCE_WIDTH and end < PREFIX
                and (end + 6 <= BOUNDARY or j - 6 >= BOUNDARY + 6)
                and text.find(word) == text.rfind(word) == j):
            return j, word
    return None


def swap_menu(type_run, crib):
    at, word = crib
    fixed = set(type_run[:BOUNDARY]) | set(type_run[at:at + len(word)])
    return fixed, set(type_run[BOUNDARY:PREFIX]) - fixed


def edits_for(text, alphabet, kind, site):
    at = BOUNDARY + site
    options = (None,) if kind == "deletion" else alphabet
    return [letter for letter in options
            if (kind != "substitution" or letter != text[at])
            and no_doubles(tagged(substitute(text, (site, kind, letter))))]


class Draws:
    def __init__(self, texts, tokens, placements, alphabet, rng):
        self.texts, self.tokens, self.placements = texts, tokens, placements
        self.alphabet = alphabet
        self.starts = [(rune, start) for rune in range(26, 51)
                       for start in range(len(texts[rune]) - SOURCE_WIDTH + 1)]
        rng.shuffle(self.starts)
        self.cursor = 0
        self.used = defaultdict(list)
        self.strings = set()
        self.rejections = Counter()

    def free(self, rune, start, text):
        used = self.used[rune]
        i = bisect.bisect_left(used, start)
        return (text not in self.strings
                and (i == 0 or used[i - 1] + SOURCE_WIDTH <= start)
                and (i == len(used) or start + SOURCE_WIDTH <= used[i]))

    def enroll(self, rune, start, text):
        bisect.insort(self.used[rune], start)
        self.strings.add(text)
        return {"rune": rune, "start": start, "text": text}

    def sources(self, design_rng):
        for density in EXCESSES:
            for kind in TYPES:
                sites = list(SITES)
                design_rng.shuffle(sites)
                for site in sites:
                    yield self.source(density, kind, site, design_rng)

    def source(self, density, kind, site, rng):
        while self.cursor < len(self.starts):
            rune, at = self.starts[self.cursor]
            self.cursor += 1
            text = self.texts[rune][at:at + SOURCE_WIDTH]
            if not self.free(rune, at, text):
                self.rejections["nonfresh"] += 1
                continue
            tags = tagged(text)
            if BOUNDARY - WARM - len(set(tags[WARM:BOUNDARY])) not in EXCESSES[density]:
                self.rejections["repeat_excess"] += 1
                continue
            if not no_doubles(tags):
                self.rejections["clean_double"] += 1
                continue
            crib = crib_for(text, self.tokens[rune], at)
            if crib is None:
                self.rejections["no_crib"] += 1
                continue
            fixed, visible = swap_menu(tags, crib)
            if not visible or len(fixed) > 3 * len(self.alphabet) - 2:
                self.rejections["no_visible_swap"] += 1
                continue
            legal = edits_for(text, self.alphabet, kind, site)
            if not legal:
                self.rejections["no_legal_edit"] += 1
                continue
            return self.enroll(rune, at, text), density, (site, kind, rng.choice(legal)), crib
        raise RuntimeError(f"source quota unresolved for {density} {kind} {site}")

    def donor(self, source, crib, rng):
        j, word = crib
        context = slice(j - 6, j + len(word) + 6)
        profile = partition(source["text"][context])
        places = [loc for loc in self.placements[word] if loc[0] != source["rune"]]
        rng.shuffle(places)
        attempts = 0
        reasons = Counter()
        for rune, word_at in places[:128]:
            attempts += 1
            start = word_at - j
            text = self.texts[rune][start:start + SOURCE_WIDTH] if start >= 0 else ""
            if len(text) != SOURCE_WIDTH or not self.free(rune, start, text):
                reasons["nonfresh_or_edge"] += 1
            elif text.find(word) != j or text.rfind(word) != j:
                reasons["nonunique_crib"] += 1
            elif partition(text[context]) != profile:
                reasons["context_partition"] += 1
            elif not no_doubles(tagged(text)):
                reasons["donor_double"] += 1
            else:
                return self.enroll(rune, start, text), attempts, len(places), reasons
        return None, attempts, len(places), reasons


def encipher(text, table):
    return [table[tag] for tag in tagged(text)]


def matching_carrier(whole, at, a_pair, q, rng):
    for _ in range(10_000):
        pre = draw_carrier(at, q, whole[0], True, rng)
        post = draw_carrier(BODY_WIDTH - at - len(whole), q, whole[-1], False, rng)
        if (all(x != y for x, y in zip(reversed(pre), reversed(a_pair[0])))
                and all(x != y for x, y in zip(post, a_pair[1]))):
            return pre, post
    raise RuntimeError("C carrier draws exhausted")


def build_set(language, alphabet, source, density, edit, crib, donor, rng):
    intact = source["text"]
    a_chart, shared = chart(alphabet, rng), chart(alphabet, rng)
    while a_chart == shared:
        a_chart = chart(alphabet, rng)
    clean_a, clean_c = encipher(intact, a_chart), encipher(intact, shared)
    starts = (*STARTS[density], 12)
    sa, sb, sc = (start - WARM for start in starts)
    q = len(shared)
    a_carrier, c_carrier = paired_carriers(clean_a, clean_c, starts, q, rng)
    b_front = draw_carrier(sb, q, clean_c[0], True, rng)

    at, word = crib
    fixed, visible = swap_menu(tagged(intact), crib)
    movable = sorted(set(range(q)) - {shared[tag] for tag in fixed})
    visible_glyphs = {shared[tag] for tag in visible}
    pairs = [(left, right) for i, left in enumerate(movable) for right in movable[i + 1:]
             if left in visible_glyphs or right in visible_glyphs]
    swap = rng.choice(pairs)
    swapped = transposed(clean_c, swap)
    edited = substitute(intact, edit)
    encrypted_edit = encipher(edited, shared)
    b_last = {clean_c[-1], encrypted_edit[-1], swapped[-1]}
    for _ in range(10_000):
        b_tail = draw_carrier(BODY_WIDTH - sb - (SOURCE_WIDTH - 1), q, clean_c[-1], False, rng)
        if b_tail[0] not in b_last:
            break
    else:
        raise RuntimeError("B carrier draws exhausted")

    def build(arm, b, c, cp, crib_b, edits, other=None, pair=None):
        tails = b_tail[:BODY_WIDTH - sb - len(b)]
        carriers = (a_carrier, (b_front, tails), cp)
        bodies = [front + mid + tail for (front, tail), mid
                  in zip(carriers, (clean_a, b, c))]
        assert all(len(body) == BODY_WIDTH and no_doubles(body) for body in bodies)
        packet = {"registered": [clean_a[:PREFIX], b[:PREFIX], c], "offsets": [sa, sb, sc],
                  "alphabet": alphabet, "word": word, "crib_cells": [sa + at, sb + crib_b, sc + at]}
        answer = {"source": source, "density": density, "language": language, "arm": arm,
                  "edits": edits, "donor": other, "swap": pair, "carriers": carriers, "bodies": bodies,
                  "charts": [chart_rows(a_chart), chart_rows(shared)], "crib_at": at}
        return packet, answer

    site, kind, _ = edit
    at_b = at + ((kind == "insertion") - (kind == "deletion")) * (at > BOUNDARY + site)
    yield build("plant", encrypted_edit, clean_c, c_carrier, at_b, [edit])
    yield build("swap", swapped, clean_c, c_carrier, at, [], pair=swap)
    if donor is not None:
        c = encipher(donor["text"], shared)
        yield build("donor", clean_c, c, matching_carrier(c, sc, a_carrier, q, rng),
                    at, [], other=donor)


def main():
    start, clock = utc(), time.perf_counter()
    source_rng, design_rng, donor_rng, id_rng = [random.Random(SEEDS[k])
                                                for k in ("source", "design", "donor", "ids")]
    cases, source_draws, corpora, donor_log = [], {}, {}, []
    for language in CORPORA:
        draw = Draws(*books(language, corpora), source_rng)
        enrolled = list(draw.sources(design_rng))
        for source, density, edit, crib in enrolled:
            donor, attempts, pool, reasons = draw.donor(source, crib, donor_rng)
            donor_log.append({"language": language, "source": [source["rune"], source["start"]],
                              "found": donor is not None, "attempts": attempts,
                              "pool": pool, "reasons": dict(reasons)})
            cases.extend(build_set(language, draw.alphabet, source, density, edit, crib, donor, design_rng))
        source_draws[language] = {"menu": len(draw.starts), "examined": draw.cursor,
                                  "rejections": dict(draw.rejections)}
    id_rng.shuffle(cases)
    packets, truth = {}, {}
    for i, (packet, answer) in enumerate(cases, 1):
        ident = f"W266-{i:03}"
        packets[ident], truth[ident] = packet, answer
    receipt = {"observations": save(WORK / "packets.json", packets, compact=True),
               "answers": save(WORK / "answers.json", truth, compact=True),
               "protocol": record(NOTE), "seeds": SEEDS, "corpora": corpora,
               "sources": source_draws, "donors": donor_log, "cases": len(cases),
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "inputs.json", receipt)
    print({"cases": len(cases), "sources": source_draws, "seconds": receipt["seconds"],
           "donors": dict(Counter(x["language"] for x in donor_log if x["found"]))})


if __name__ == "__main__":
    main()
