"""W239 exact same-chart windows with one optional local insertion or deletion."""

import itertools
import json
import random
import time
from collections import Counter

from replay import equality_exact, physical_replay
from screen import Panel, bind, literal_words, load_csv, sites, source_controls, variants, write_json


SEED = 239051


def omit(sequence, at):
    return sequence[:at] + sequence[at + 1:]


def possible_skips(short, long):
    """Independent skip replay from ranges of positions ruled out by each pair."""
    assert len(long) == len(short) + 1
    full = (1 << len(long)) - 1
    candidate = full
    for j in range(1, len(short)):
        through_j = (1 << (j + 1)) - 1
        for i in range(j):
            through_i = (1 << (i + 1)) - 1
            same = short[i] == short[j]
            if (long[i + 1] == long[j + 1]) != same:
                candidate &= full ^ through_i
            if (long[i] == long[j + 1]) != same:
                candidate &= full ^ (through_j ^ through_i)
            if (long[i] == long[j]) != same:
                candidate &= through_j
            if not candidate:
                return ()
    return tuple(i for i in range(len(long)) if candidate & (1 << i))


def tiny_checks():
    n = 0
    for length in range(1, 5):
        for short in itertools.product((0, 1), repeat=length):
            for long in itertools.product((0, 1), repeat=length + 1):
                brute = tuple(i for i in range(len(long)) if equality_exact(short, omit(long, i)))
                assert brute == possible_skips(short, long)
                n += 1
    assert n == 680
    return n


def survey(panels, quote):
    letters = quote.letters
    full = len(letters)
    nominal = Counter()
    accepted = []
    deletions = tuple(i for i in range(full) if i not in quote.root)
    for panel_id, panel in enumerate(panels):
        for start in panel.starts:
            for tag, width, candidates in (("exact", full, (-1,)), ("physical_skip", full + 1, range(full + 1)),
                                           ("source_skip", full - 1, deletions)):
                glyphs = panel.values[start:start + width]
                if len(glyphs) != width:
                    continue
                nominal[tag] += len(candidates)
                seen = []
                for skip in candidates:
                    text = omit(letters, skip) if tag == "source_skip" else letters
                    read = omit(glyphs, skip) if tag == "physical_skip" else glyphs
                    chart = bind(text, read)
                    if chart is not None:
                        if tag == "source_skip":
                            root = tuple(i - int(i > skip) for i in quote.root)
                        else:
                            root = quote.root
                        assert "".join(text[i] for i in root) == "SILM"
                        accepted.append(((panel_id, start, tag, skip), text, read, root, chart))
                        seen.append(skip)
                if tag == "exact":
                    verified = (-1,) if equality_exact(letters, glyphs) else ()
                elif tag == "physical_skip":
                    verified = possible_skips(letters, glyphs)
                else:
                    verified = tuple(i for i in possible_skips(glyphs, letters) if i not in quote.root)
                assert tuple(seen) == verified
    return dict(nominal), accepted


def scan(panels, quotes):
    a, b = [survey(panels, quote) for quote in quotes]
    pairs = []
    triples = []
    for left, right in itertools.product(a[1], b[1]):
        a_site, a_text, a_glyphs, _, a_chart = left
        b_site, b_text, b_glyphs, b_root, _ = right
        if a_site[0] == b_site[0]:
            continue
        combined = bind(b_text, b_glyphs, a_chart)
        assert (combined is not None) == equality_exact(a_text + b_text, a_glyphs + b_glyphs)
        if combined is None:
            continue
        forced = [i for i, letter in enumerate(b_text) if letter in a_chart[0]]
        if len(forced) < 6 or not set(b_root).issubset(forced):
            continue
        assert all(a_chart[0][b_text[i]] == b_glyphs[i] for i in forced)
        pairs.append((a_site, b_site))
        for k, third in enumerate((a[1], b[1])):
            for c_site, c_text, c_glyphs, _, _ in third:
                if len({a_site[0], b_site[0], c_site[0]}) != 3:
                    continue
                result = bind(c_text, c_glyphs, combined)
                assert (result is not None) == equality_exact(a_text + b_text + c_text, a_glyphs + b_glyphs + c_glyphs)
                if result is not None:
                    triples.append((a_site, b_site, k, c_site))
    return {
        "menu": [a[0], b[0]], "solo": [[w for w, *_ in part[1]] for part in (a, b)],
        "pairs": pairs, "triples": triples,
    }


def physical(letters, chart, edit, marker):
    kind, index = edit
    digits = tuple(chart[letter] for letter in letters)
    if kind == "source_skip":
        return omit(digits, index)
    return digits[:index] + (marker,) + digits[index:]


def control_packets(panels, quotes):
    rng = random.Random(SEED)
    alphabet = sorted(set("".join(quote.letters for quote in quotes)))
    cert = []
    for case in range(24):
        a_edit = ("source_skip", 3) if case % 2 else ("physical_skip", 4)
        b_edit = ("source_skip", 1) if (case // 2) % 2 else ("physical_skip", 2)
        edits = (a_edit, b_edit)
        codes = rng.sample(range(83), len(alphabet) + 1)
        chart = dict(zip(alphabet, codes))
        l, r = rng.sample("SILM", 2)
        swapped = chart.copy()
        swapped[l], swapped[r] = chart[r], chart[l]
        planted = {}
        placements = []
        third_kind = (case // 4) % 2
        for k in (0, 1, third_kind):
            excerpt = quotes[k].letters
            shared = physical(excerpt, chart, edits[k], codes[-1])
            split = physical(excerpt, swapped if k == 1 else chart, edits[k], codes[-1])
            panel_id, start = rng.choice([pos for pos in sites(panels, len(shared)) if pos[0] not in planted])
            planted[panel_id] = (start, shared, split)
            placements.append((panel_id, start, *edits[k]))
        arms = ([], [])
        for panel_id, panel in enumerate(panels):
            start, shared, split = planted.get(panel_id, (-1, (), ()))
            streams = ([], [])
            for j in range(len(panel.values)):
                if start <= j < start + len(shared):
                    streams[0].append(shared[j - start])
                    streams[1].append(split[j - start])
                else:
                    excluded = {stream[-1] for stream in streams if stream}
                    if j == start - 1:
                        excluded.update((shared[0], split[0]))
                    common = rng.choice([glyph for glyph in range(83) if glyph not in excluded])
                    for stream in streams:
                        stream.append(common)
            for arm, stream in zip(arms, streams):
                assert all(x != y for x, y in zip(stream, stream[1:]))
                arm.append(Panel(tuple(stream), panel.starts))
        same, separate = (scan(arm, quotes) for arm in arms)
        triple = (*placements[:2], third_kind, placements[2])
        assert triple in same["triples"]
        assert all(placements[k] in separate["solo"][k] for k in (0, 1))
        assert not separate["triples"]
        cert.append({"triple": triple})
    return cert


def get_quotes(words):
    quotes, = variants(words, ("exact",)).values()
    return quotes


def score(result):
    return len(result["triples"]), len(result["pairs"])


def main():
    start = time.perf_counter()
    tiny = tiny_checks()
    words, _ = literal_words()
    quotes = get_quotes(words)
    panels, rows = load_csv()
    physical_replay(panels, rows)
    controls = control_packets(panels, quotes)
    observed = scan(panels, quotes)
    eye = score(observed)
    draws, proposals = source_controls(words)
    nulls = []
    for altered in draws:
        response = scan(panels, get_quotes(altered))
        nulls.append({"score": score(response), "solo_counts": list(map(len, response["solo"]))})
    tail = 1 + sum(row["score"] >= eye for row in nulls)
    report = {
        "eye": observed, "eye_score": eye, "tail": (tail, 400), "source_nulls": nulls,
        "controls": controls, "tiny_checks": tiny, "source_proposals": proposals, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json("one_indel.json", report)
    print(json.dumps({
        "eye_score": eye, "tail": (tail, 400), "menus": observed["menu"],
        "solo_counts": list(map(len, observed["solo"])), "elapsed": report["elapsed_seconds"],
    }))


if __name__ == "__main__":
    main()
