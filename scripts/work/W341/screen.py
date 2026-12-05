"""W341's paired crib screen. Run the plants before opening the Eye inputs."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from random import Random
from time import perf_counter
from unicodedata import normalize

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W134 import framing
from scripts.work.W221.screen import add_binding, maximum_disjoint_bodies

OUT = ROOT / "results/work/W341"
SOURCE = "data/reference_texts/kalevala_finnish_pg7000.txt"
GATHER = "notes/gather/GATHER_2253.md"
SEED = 20261203341
DRAWS = 399
MOD = 83
ARMS = (("letters", 0), ("letters", 1), ("syllables", 0), ("syllables", 1))
OFFSETS = (0, 4)
WORD_LINES = (("SILMÄT", "SELVÄNÄ", "TULENA"), ("SEN", "SILMÄT", "PALOI", "TULENA"))
SYLLABLE_LINES = (
    (("SIL", "MÄT"), ("SEL", "VÄ", "NÄ"), ("TU", "LE", "NA")),
    (("SEN",), ("SIL", "MÄT"), ("PA", "LOI"), ("TU", "LE", "NA")),
)
FORMS = {"letters": WORD_LINES, "syllables": SYLLABLE_LINES}
HEADERS = ("Yhdeksästoista runo", "Kahdeksaskolmatta runo")
RAW_SOURCE = ("silmät selvänä tulena:", "- sen silmät paloi tulena")


@dataclass(frozen=True)
class Text:
    eagle: tuple
    hawk: tuple
    shared_ranges: tuple

    @property
    def held(self):
        return tuple(cell for start, end in self.shared_ranges for cell in range(start, end))


@dataclass(frozen=True)
class Site:
    row: str
    offset: int
    swap: bool
    eagle: tuple
    hawk: tuple
    width: int

    @property
    def edge(self):
        return tuple(sorted((self.eagle[0], self.hawk[0]), key=framing.ORDER.index))


def source_audit(hashes):
    lines = framing.load_text(SOURCE, hashes).splitlines()
    gather = framing.load_text(GATHER, hashes)
    fact = next(line for line in gather.splitlines() if line.startswith("| F2253-13 |"))
    verified = []
    for literal, header, words in zip(RAW_SOURCE, HEADERS, WORD_LINES):
        hit, = (i for i, line in enumerate(lines) if line.strip() == literal)
        heading = next(i for i in range(hit - 1, -1, -1) if lines[i].strip().endswith(" runo"))
        assert lines[heading].strip() == header
        raw_words = literal.strip("- :").split()
        assert tuple(normalize("NFC", word.upper()) for word in raw_words) == words
        assert literal.strip("- :") in fact
        verified.append({
            "runo_heading": header, "runo_line": heading + 1, "line": hit + 1,
            "context": [line.strip() for line in lines[hit - 3:hit + 3]],
        })
    for words, syllables in zip(WORD_LINES, SYLLABLE_LINES):
        assert tuple("".join(word) for word in syllables) == words
    return verified


def text_from_words(eagle_words, hawk_words):
    starts = [0]
    for word in hawk_words:
        starts.append(starts[-1] + len(word))
    return Text(
        tuple(token for word in eagle_words for token in word),
        tuple(token for word in hawk_words for token in word),
        tuple((starts[i], starts[i + 1]) for i in (1, 3)),
    )


def original_texts():
    return {name: text_from_words(*lines) for name, lines in FORMS.items()}


def shuffled_texts(rng):
    result = {}
    for units, lines in FORMS.items():
        new = []
        for words in lines:
            shuffled_line = []
            for word in words:
                tokens = list(word)
                rng.shuffle(tokens)
                shuffled_line.append(tokens)
            new.append(shuffled_line)
        result[units] = text_from_words(*new)
    return result


def signatures(texts):
    signatures = []
    for text in texts.values():
        seen = {}
        signatures.append(tuple(seen.setdefault(token, len(seen)) for token in text.eagle + text.hawk))
    return tuple(signatures)


def site_for(row, offset, swap):
    legs = row.legs[::-1] if swap else row.legs
    eagle, hawk = tuple((panel, start + offset) for panel, start in legs)
    return Site(row.identifier, offset, swap, eagle, hawk, row.width)


def sites_for(rows, offsets=OFFSETS):
    return [site_for(row, off, swap) for row in rows for off in offsets for swap in (False, True)]


def values_at(text, site, bodies, clock):
    output = []
    for (panel, start), tokens in zip((site.eagle, site.hawk), (text.eagle, text.hawk)):
        assert site.offset + len(tokens) <= site.width
        assert start + len(tokens) <= len(bodies[panel])
        output.append(tuple((bodies[panel][i] - clock * i) % MOD
                            for i in range(start, start + len(tokens))))
    return output


def assess(text, ranks):
    """The returned positions index the concatenated eagle/hawk span."""
    eagle, hawk = ranks
    split = len(eagle)
    forward, reverse = {}, {}
    for i, token in enumerate(text.eagle):
        fault = add_binding(token, eagle[i], i, forward, reverse)
        if fault is not None:
            return ("training", (), fault)

    forecasts = tuple((i, forward[text.hawk[i]][0], hawk[i]) for i in text.held)
    assert len(forecasts) >= 4
    for i, expected, actual in forecasts:
        if expected != actual:
            return ("shared", forecasts, (forward[text.hawk[i]][1], split + i, "letter"))

    for i, token in enumerate(text.hawk):
        if i not in text.held:
            fault = add_binding(token, hawk[i], split + i, forward, reverse)
            if fault is not None:
                return ("extension", forecasts, fault)
    return ("pass", forecasts, None)


def prepare(sites, bodies, texts):
    return [(site, units, clock, values_at(texts[units], site, bodies, clock))
            for site in sites for units, clock in ARMS]


def arm_name(units, clock):
    return f"{units}/{'clock' if clock else 'raw'}"


def grade(prepared, texts, details=False):
    edges = {arm_name(*arm): set() for arm in ARMS}
    counts = {name: Counter() for name in edges}
    rows = []
    for site, units, clock, values in prepared:
        name = arm_name(units, clock)
        state, forecasts, conflict = assess(texts[units], values)
        counts[name][state] += 1
        if state == "pass":
            edges[name].add(site.edge)
        if details:
            rows.append(dict(site=vars(site), arm=name, state=state,
                             forecasts=forecasts, conflict=conflict))
    scores = {name: maximum_disjoint_bodies(body_pairs) for name, body_pairs in edges.items()}
    return dict(score=max(scores.values()), scores=scores, counts=counts,
                edges={name: sorted(pairs) for name, pairs in edges.items()}, rows=rows)


def chart_for(tokens, rng):
    return dict(zip(dict.fromkeys(tokens), rng.sample(range(MOD), len(set(tokens)))))


def emit(tokens, chart, start, clock):
    return tuple((chart[token] + clock * (start + i)) % MOD for i, token in enumerate(tokens))


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def draw_chart(legs, tokens, clock, rng):
    for attempt in range(1, 1001):
        chart = chart_for(tokens, rng)
        spans = [emit(sequence, chart, start, clock) for sequence, start in legs]
        if all(map(no_doubles, spans)):
            return chart, spans, attempt
    raise RuntimeError("no legal no-double chart after 1,000 draws")


def carrier(start, span, rng):
    result = [66]
    for i in range(1, 150):
        if start <= i < start + len(span):
            result.append(span[i - start])
        else:
            excluded = {result[-1]}
            if i + 1 == start:
                excluded.add(span[0])
            result.append(rng.choice([value for value in range(MOD) if value not in excluded]))
    assert no_doubles(result)
    return result


def plants(rows, texts, rng):
    order = list(rows)
    rng.shuffle(order)
    out = []
    for idx, row in enumerate(order + order[:6]):
        units, clock = ARMS[idx % 4]
        offset = OFFSETS[(idx // 4) % 2]
        swap = bool((idx // 8 + idx // 4) % 2)
        site = site_for(row, offset, swap)
        text = texts[units]
        eagle, hawk = site.eagle, site.hawk
        all_tokens = text.eagle + text.hawk
        chart, spans, attempts = draw_chart(
            [(text.eagle, eagle[1]), (text.hawk, hawk[1])], all_tokens, clock, rng
        )
        positive = {panel: carrier(start, span, rng)
                    for (panel, start), span in zip((eagle, hawk), spans)}
        negative = {panel: values.copy() for panel, values in positive.items()}
        adverse_chart = None
        adverse_attempts = None
        change = None
        if idx < 12:
            word = idx % 2
            start, end = text.shared_ranges[word]
            j = hawk[1] + rng.randrange(start, end)
            left, right = negative[hawk[0]][j - 1], negative[hawk[0]][j + 1]
            unused = [r for r in range(MOD)
                      if r not in chart.values() and (r + clock * j) % MOD not in (left, right)]
            r = rng.choice(unused)
            negative[hawk[0]][j] = (r + clock * j) % MOD
            change = dict(index=j, corrected=r, shared_word=word)
        else:
            adverse_chart, new_spans, adverse_attempts = draw_chart(
                [(text.hawk, hawk[1])], all_tokens, clock, rng
            )
            negative[hawk[0]] = carrier(hawk[1], new_spans[0], rng)
        assert all(map(no_doubles, negative.values()))
        passed, failed = [
            assess(text, values_at(text, site, payload, clock)) for payload in (positive, negative)
        ]
        out.append(dict(site=vars(site), units=units, clock=clock, chart=chart,
                        attempts=attempts, positive=positive, positive_result=passed,
                        adverse=negative, adverse_result=failed, change=change,
                        adverse_chart=adverse_chart, adverse_attempts=adverse_attempts))
    positive = sum(case["positive_result"][0] == "pass" for case in out)
    adverse = sum(case["adverse_result"][0] == "pass" for case in out)
    return dict(positive=positive, adverse=adverse, qualified=positive >= 18 and adverse <= 2,
                shuffled_order=[row.identifier for row in order], cases=out)


def dump(name, item):
    serialized = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    target = OUT / name
    target.write_text(serialized, encoding="utf-8")
    print(f"{target.relative_to(ROOT)} {len(serialized.encode('utf-8'))} bytes "
          f"{sha256(serialized.encode('utf-8')).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    hashes = {}
    rows = framing.passages(hashes)
    source = source_audit(hashes)
    texts = original_texts()
    rng = Random(SEED)
    plant = plants(rows, texts, rng)
    if args.stage == "plants":
        dump("plants.json", dict(seed=SEED, hashes=hashes, source=source,
                                 seconds=perf_counter() - start, **plant))
        print(f"Positive {plant['positive']}/24, adverse {plant['adverse']}/24")
        return

    prior = json.loads((OUT / "plants.json").read_text(encoding="utf-8"))
    replay = json.loads((OUT / "plant_replay.json").read_text(encoding="utf-8"))
    assert prior["qualified"] and replay["qualified"] and plant["qualified"]
    assert all(prior[key] == plant[key] for key in ("positive", "adverse", "shuffled_order"))
    assert prior["hashes"] == hashes
    assert replay["input_sha256"] == sha256((OUT / "plants.json").read_bytes()).hexdigest()

    bodies = framing.eye_bodies(hashes)
    assert {rank for values in bodies.values() for rank in values} == set(range(MOD))
    framing.atlas_windows(bodies, rows)
    sites = sites_for(rows)
    prepared = prepare(sites, bodies, texts)
    assert len(prepared) == len(rows) * 2 * len(OFFSETS) * len(ARMS) == 288
    observed = grade(prepared, texts, details=True)
    draws = []
    controls = set()
    original_signature = signatures(texts)
    aliases = 0
    draw_seeds = [rng.getrandbits(64) for _ in range(DRAWS)]
    for sub_seed in draw_seeds:
        control = shuffled_texts(Random(sub_seed))
        signature = signatures(control)
        controls.add(signature)
        aliases += signature == original_signature
        draws.append(grade(prepared, control)["score"])
    tail = (1 + sum(score >= observed["score"] for score in draws)) / (DRAWS + 1)
    dump("screen.json", dict(
        seed=SEED, hashes=hashes, source=source, settings=len(prepared),
        lengths={panel: len(body) for panel, body in bodies.items()},
        observed=observed, draw_histogram=Counter(draws), draw_scores=draws, draw_seeds=draw_seeds,
        null_signatures=len(controls), null_original_aliases=aliases, tail=tail,
        seconds=perf_counter() - start,
    ))
    print(f"Eye statistic {observed['score']}, null tail {tail:.4f}; {observed['counts']}")


if __name__ == "__main__":
    main()
