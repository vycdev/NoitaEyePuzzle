"""Generate paired packets and separate public training, holdout and answer files."""

import argparse
import bisect
import random
import re
import time
import unicodedata
from collections import Counter, defaultdict

from common import BOOK, GENERATED, LABELS, NOTE, PACKETS, RATE, WIDTHS, digest, dump, utc

HEADING = re.compile(r"RUNE [IVXL]+\.")
WORD = re.compile("[A-Z]+")
ARMS = ("insertion", "contextual", "drift")
PRIMARY_SEED = 168000


def read_book(path):
    raw = path.read_text(encoding="utf-8-sig")
    body = raw.split("*** START OF THE PROJECT GUTENBERG EBOOK ", 1)[1]
    body = body.split("\n", 1)[1].split("*** END OF THE PROJECT GUTENBERG EBOOK ", 1)[0]
    lines = unicodedata.normalize("NFC", unicodedata.normalize("NFC", body).upper()).splitlines()
    headings = [index for index, line in enumerate(lines) if HEADING.fullmatch(line.rstrip())]
    assert len(headings) == 50
    runes = {}
    for rune, (first, last) in enumerate(zip(headings, headings[1:]), 1):
        title = next(index for index in range(first + 1, last) if WORD.search(lines[index]))
        line_starts = []
        words = []
        offset = 0
        for line in lines[title + 1:last]:
            tokens = WORD.findall(line)
            if tokens:
                line_starts.append(offset)
            for word in tokens:
                words.append(word)
                offset += len(word) + 1
        runes[rune] = (" ".join(words), line_starts)
    return runes


def top_contexts(runes):
    counts = Counter(pair for rune in range(1, 11)
                     for pair in map("".join, zip(runes[rune][0], runes[rune][0][1:])))
    return sorted(counts, key=lambda pair: (-counts[pair], pair))[:19]


def source_windows(runes, first=11, last=41, length=128):
    windows = []
    for rune in range(first, last + 1):
        source, line_starts = runes[rune]
        ends = [i for i, char in enumerate(source) if char == " "] + [len(source)]
        for start in line_starts:
            stop = ends[bisect.bisect_right(ends, start + length) - 1]
            if length - 8 <= stop - start <= length:
                windows.append((rune, start, stop, source[start:stop]))
    return windows


def cribs(text, letter_count):
    starts = [0] + [i + 1 for i, char in enumerate(text) if char == " "]
    stops = [i - 1 for i, char in enumerate(text) if char == " "] + [len(text) - 1]
    letters_at = [position for position, char in enumerate(text) if char != " "]
    end_letters = set(stops[:-1])
    rank = {offset: index for index, offset in enumerate(letters_at)}
    for start in starts[1:]:
        last = rank[start] + letter_count - 1
        if last < len(letters_at) and letters_at[last] in end_letters:
            yield start, letters_at[last]


def new_chart(rng):
    labels = list(LABELS)
    rng.shuffle(labels)
    chart = {}
    offset = 0
    for letter, width in WIDTHS.items():
        chart[letter] = labels[offset:offset + width]
        offset += width
    return chart, labels[offset:]


def encode(text, chart, marks):
    phase = Counter()
    ordinary_positions = []
    glyphs = []
    for position, letter in enumerate(text):
        pool = chart[letter]
        ordinary_positions.append(len(glyphs))
        glyphs.append(pool[phase[letter] % len(pool)])
        phase[letter] += 1
        if position in marks:
            glyphs.append(marks[position])
    return glyphs, ordinary_positions


def select_body(windows, occupied, contexts, randoms, letter_count):
    source, _, insert, context, _, crib, _ = randoms
    for attempt in range(1, 65):
        # Overlap rejection draws from exactly the unused-window menu.
        while True:
            rune, start, stop, text = source.choice(windows)
            if all(stop <= left or right <= start for left, right in occupied[rune]):
                break
        gaps = [position for position in range(len(text) - 1) if insert.random() < RATE]
        eligible = [position for position in range(1, len(text) - 1)
                    if text[position - 1:position + 1] in contexts]
        spans = list(cribs(text, letter_count)) if letter_count else []
        if len(eligible) >= len(gaps) and (not letter_count or spans):
            occupied[rune].append((start, stop))
            return {
                "location": [rune, start, stop],
                "text": text,
                "span": crib.choice(spans) if letter_count else None,
                "gaps": gaps,
                "context_gaps": sorted(context.sample(eligible, len(gaps))),
                "eligible": len(eligible),
                "attempt": attempt,
            }
    return None


def build_packets(windows, contexts, base_seed, packet_count, letter_count=24, occupied=None):
    randoms = [random.Random(base_seed + stream) for stream in range(1, 8)]
    _, chart_rng, insert, context, drift, _, order = randoms
    if occupied is None:
        occupied = defaultdict(list)
    packets = []
    failures = []
    for pair in range(packet_count):
        chart, reserves = new_chart(chart_rng)
        context_tags = dict(zip(contexts, context.sample(reserves, len(reserves))))
        swaps = list(zip(drift.sample(reserves, 4), drift.sample(sorted(set(LABELS) - set(reserves)), 4)))
        perm = {left: right for left, right in swaps}
        perm.update({right: left for left, right in swaps})
        bodies = []
        for body_index in range(8):
            body = select_body(windows, occupied, contexts, randoms, letter_count if body_index < 4 else 0)
            if body is None:
                failures.append([pair, body_index])
                break
            text = body["text"]
            mute_marks = {position: insert.choice(reserves) for position in body["gaps"]}
            context_marks = {position: context_tags[text[position - 1:position + 1]]
                             for position in body["context_gaps"]}
            inc, ip = encode(text, chart, mute_marks)
            ctx, cp = encode(text, chart, context_marks)
            changed = [perm.get(label, label) for label in inc] if body_index >= 4 else inc
            assert len(inc) == len(ctx) == len(changed)
            body["glyphs"] = {"insertion": inc, "contextual": ctx, "drift": changed}
            body["positions"] = {"insertion": ip, "contextual": cp, "drift": ip}
            body["markers"] = {"insertion": sorted(mute_marks.items()),
                               "contextual": sorted(context_marks.items())}
            bodies.append(body)
        if len(bodies) == 8:
            packets.append({"pair": pair, "chart": chart, "reserve": sorted(reserves),
                            "context_tags": context_tags, "swaps": swaps, "bodies": bodies})
    identifiers = [(packet["pair"], arm) for packet in packets for arm in ARMS]
    order.shuffle(identifiers)
    return packets, identifiers, failures


def disclose(body_index, text, span, glyphs, ordinary_positions):
    start, stop = span
    cipher_start = ordinary_positions[start]
    cipher_stop = ordinary_positions[stop] + 1
    return {"body": body_index, "start": cipher_start, "stop": cipher_stop,
            "text": text[start:stop + 1], "glyphs": glyphs[cipher_start:cipher_stop]}


def split_packets(prefix, packets, identifiers, contexts, meta, spans=None):
    by_pair = {packet["pair"]: packet for packet in packets}
    training = []
    holdout = []
    answers = {}
    for index, (pair, arm) in enumerate(identifiers):
        packet = by_pair[pair]
        bodies = packet["bodies"]
        ident = f"{prefix}-{index:03d}"
        answers[ident] = [pair, arm]
        windows = []
        for body_index, body in enumerate(bodies[:4]):
            positions = [body["span"]] if spans is None else spans[pair][body_index]
            for span in positions:
                windows.append(disclose(body_index, body["text"], span,
                                        body["glyphs"][arm], body["positions"][arm]))
        training.append({"id": ident, "cribs": windows})
        holdout.append({"id": ident, "bodies": [body["glyphs"][arm] for body in bodies[4:]]})
    dump(GENERATED / f"{prefix}_training.json", {"contexts": contexts, "packets": training, **meta})
    dump(GENERATED / f"{prefix}_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / f"{prefix}_answers.json", {"ids": answers, "pairs": packets, **meta})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", default="primary")
    args = parser.parse_args()
    start = utc()
    cpu_start = time.process_time()
    runes = read_book(BOOK)
    windows = source_windows(runes)
    contexts = top_contexts(runes)
    packets, identifiers, failures = build_packets(windows, contexts, PRIMARY_SEED, PACKETS)
    split_packets(args.prefix, packets, identifiers, contexts,
                  {"seed": PRIMARY_SEED, "start": start, "end": utc(), "windows": len(windows),
                   "failures": failures, "book": digest(BOOK), "protocol": digest(NOTE),
                   "generation_cpu_seconds": time.process_time() - cpu_start})


if __name__ == "__main__":
    main()
