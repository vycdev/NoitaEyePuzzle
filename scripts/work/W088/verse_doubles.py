"""Audit plaintext-autokey doubles forced by equality of verse characters."""

import argparse
import hashlib
import json
import random
import time
import unicodedata
from collections import Counter
from itertools import accumulate, product
from pathlib import Path

from autokey import ALPHABET, BOOK_PATH, LETTERS, MASTER_SEED, NOTE_PATH, PRIMERS, RESULTS, ROOT, pin, write
from shape_bound import BODY_LENGTHS

ENGLISH = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
SOURCES = {
    "FI": (BOOK_PATH, (6516, 6934, 7568), ("Kuudestoista runo", "Seitsemästoista runo", "Kahdeksastoista runo")),
    "EN": (ENGLISH, (8451, 8953, 9579), ("RUNE XVI.", "RUNE XVII.", "RUNE XVIII.")),
}
PHRASES = (*PRIMERS, PRIMERS[1] + PRIMERS[2])
LISTED_LAGS = (15, 19, 20, 39)
ARMS = ("additive", "beaufort_signs")
PACKETS = 99


def read_verse(language):
    path, headers, expected = SOURCES[language]
    raw = path.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    assert tuple(lines[line - 1].strip() for line in headers) == expected
    title_skip = int(language == "EN")
    verse = ["\n".join(lines[lo + title_skip:hi - 1]) for lo, hi in zip(headers, headers[1:])]
    return raw, verse


def normalize(text, spaces):
    text = unicodedata.normalize("NFC", text.upper())
    return " ".join(
        "".join(ch for ch in token if ch in LETTERS) for token in text.split()
        if any(ch in LETTERS for ch in token)
    ) if spaces else "".join(ch for ch in text if ch in LETTERS)


def marks(text, lag):
    plus, minus = [False] * len(text), [False] * len(text)
    for t in range(lag + 1, len(text)):
        a, b = text[t - 1:t + 1]
        x, y = text[t - lag - 1:t - lag + 1]
        both_fixed = a == b and x == y
        plus[t] = both_fixed or (a == y and b == x)
        minus[t] = both_fixed or (a == x and b == y)
    return plus, minus


def integer_marks(text, lag):
    ranks = [1 << (3 * ALPHABET.index(ch)) for ch in text]
    plus = [False] * (lag + 1)
    minus = plus[:]
    for a, b, x, y in zip(ranks[lag:], ranks[lag + 1:], ranks, ranks[1:]):
        plus.append(a + x == b + y)
        minus.append(a - x == b - y)
    return plus, minus


def window_histogram(flags, replay, width, lag):
    prefix = list(accumulate(flags, initial=0))
    expected = Counter(prefix[start + width] - prefix[start + lag + 1]
                       for start in range(len(flags) - width + 1))
    total = sum(replay[lag + 1:width])
    direct = Counter({total: 1})
    for added, removed in zip(replay[width:], replay[lag + 1:]):
        total += added - removed
        direct[total] += 1
    assert expected == direct
    return dict(sorted(expected.items()))


def exhaustive_windows(texts, widths, lags):
    rows = []
    for lag in lags:
        for rune, text in zip((16, 17), texts):
            char_flags = marks(text, lag)
            int_flags = integer_marks(text, lag)
            assert char_flags == int_flags
            for arm, flags, replay in zip(ARMS, char_flags, int_flags):
                for width in widths:
                    assert len(text) > width > lag + 1
                    rows.append({
                        "lag": lag, "runo": rune, "rule": arm, "width": width,
                        "histogram": window_histogram(flags, replay, width, lag),
                    })
    return rows


def draw_packet(texts, widths, starts, rng):
    slices = []
    for width, allowed in zip(widths, starts):
        for _ in range(10_000):
            run, first = rng.choice(allowed)
            stop = first + width
            if not any(run == other_run and first < other_stop and other_first < stop
                       for other_run, other_first, other_stop in slices):
                slices.append((run, first, stop))
                break
        else:
            raise RuntimeError("Fixed non-overlapping window budget exceeded")
    return [texts[run][first:stop] for run, first, stop in slices], slices


def shuffled_packet(packet, rng):
    result = []
    for text in packet:
        chars = list(text)
        rng.shuffle(chars)
        assert Counter(text) == Counter(chars)
        result.append("".join(chars))
    return result


def verify_and_score(packet, charts, keys):
    totals = Counter()
    for text in packet:
        for lag, key in keys.items():
            plus, minus = marks(text, lag)
            totals[lag, "additive"] += sum(plus)
            totals[lag, "beaufort_signs"] += sum(minus)
            for chart in charts:
                plain = [chart[ch] for ch in text]
                shifts = [chart[ch] for ch in key] + plain
                c_plus = [(p + k) % 83 for p, k in zip(plain, shifts)]
                c_minus = [(p - k) % 83 for p, k in zip(plain, shifts)]
                assert all(not forced or c_plus[t - 1] == c_plus[t] for t, forced in enumerate(plus))
                assert all(not forced or c_minus[t - 1] == c_minus[t] for t, forced in enumerate(minus))
    return totals


def sample_packets(texts, widths, rng, charts, keys):
    starts = [[(run, start) for run, text in enumerate(texts)
               for start in range(len(text) - width + 1)] for width in widths]
    genuine, shuffled, draw_log = [], [], []
    for _ in range(PACKETS):
        packet, slices = draw_packet(texts, widths, starts, rng)
        null_packet = shuffled_packet(packet, rng)
        genuine.append(verify_and_score(packet, charts, keys))
        shuffled.append(verify_and_score(null_packet, charts, keys))
        draw_log.append(slices)
    summary = []
    for lag, arm in product(keys, ARMS):
        g = [packet[lag, arm] for packet in genuine]
        s = [packet[lag, arm] for packet in shuffled]
        summary.append({"lag": lag, "rule": arm, "natural_zero": g.count(0), "shuffled_zero": s.count(0),
                        "natural_forced": sum(g), "shuffled_forced": sum(s),
                        "natural_range": [min(g), max(g)], "shuffled_range": [min(s), max(s)]})
    return summary, draw_log


def main():
    time_start = time.perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listed-lags", action="store_true", help="use the written numeric lag menu")
    listed_lags = parser.parse_args().listed_lags
    heading = b"### Follow-up 4 replay" if listed_lags else b"### Follow-up 4"
    protocol = NOTE_PATH.read_bytes().split(heading, 1)[1]
    protocol = protocol.split(b"\n### Follow-up ", 1)[0].split(b"\n## Results\n", 1)[0].strip()
    lags = LISTED_LAGS if listed_lags else tuple(map(len, PHRASES))
    keys = {lag: phrase[:lag] for lag, phrase in zip(lags, PHRASES)}
    assert all(len(key) == lag for lag, key in keys.items())
    rng = random.Random(MASTER_SEED)
    ranks = list(range(83))
    alternate = random.Random(MASTER_SEED).sample(ranks, len(ranks))
    charts = [dict(zip(ALPHABET, rank_order)) for rank_order in (ranks, alternate)]
    inputs, counts, draws = [], [], []
    for language, (path, _, _) in SOURCES.items():
        raw, verse = read_verse(language)
        inputs.append(pin(path, raw))
        for spaces, start in product((False, True), (0, 1)):
            texts = [normalize(body, spaces) for body in verse]
            widths = [length - start for length in BODY_LENGTHS]
            census = exhaustive_windows(texts, widths, lags)
            paired, draw_log = sample_packets(texts, widths, rng, charts, keys)
            excluded = []
            for lag, arm in product(lags, ARMS):
                blocked = [width for width in widths if not any(
                    row["histogram"].get(0, 0) for row in census
                    if (row["lag"], row["rule"], row["width"]) == (lag, arm, width)
                )]
                if blocked:
                    excluded.append([lag, arm, blocked])
            counts.append({"lang": language, "spaces": spaces, "start": start,
                           "runo_lengths": list(map(len, texts)), "window_census": census,
                           "length_exclusions": excluded, "paired_sampling": paired})
            draws.append(draw_log)
    receipt_name = "verse_listed_lags.json" if listed_lags else "verse_doubles.json"
    draws_name = "verse_draws_listed.json" if listed_lags else "verse_draws.json"
    command = "python3 -B scripts/work/W088/verse_doubles.py"
    receipt = {
        "command": command + (" --listed-lags" if listed_lags else ""),
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "implementation": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "inputs": inputs,
        "seed": MASTER_SEED,
        "lags": lags,
        "paired_packets": len(counts) * PACKETS,
        "draws": write(ROOT / "generated/work_W088/scratch" / draws_name, draws),
        "setting_window_checks": sum(sum(sum(row["histogram"].values()) for row in arm["window_census"])
                                     for arm in counts),
        "cases": counts,
        "elapsed_seconds": time.perf_counter() - time_start,
    }
    write(RESULTS / receipt_name, receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
