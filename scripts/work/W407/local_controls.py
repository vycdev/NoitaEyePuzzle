"""Replay interruption-neighborhood controls preserving either panel or column histograms."""

import json
import random
import time
from collections import Counter

from trial import (
    ALPHABET, EXPANDED_PALETTE, HEAD, LENGTHS, NAMES, PATTERNS, RESULT,
    STRICT_PALETTE, describe, eye_input, menu, primary_decode, replay, trace, verify,
)
from corpus import triangles
from latin_homophonic_search import constrained_shuffle

PREFIX = 36
SEEDS = (202612054074, 202612054075)


def no_doubles(wire):
    return all(a != b for a, b in zip(wire[1:], wire[2:]))


def panel_draw(wires, rng):
    suffixes, attempts = constrained_shuffle(
        [wire[PREFIX + 2:] for wire in wires], rng.getrandbits(64)
    )
    return [wire[:PREFIX + 2] + tuple(suffix) for wire, suffix in zip(wires, suffixes)], sum(attempts)


def column_draw(wires, rng):
    built = [list(wire[:PREFIX + 2]) for wire in wires]
    attempts = 0
    for cell in range(PREFIX + 2, max(map(len, wires))):
        active = [index for index, wire in enumerate(wires) if cell < len(wire)]
        labels = [wires[index][cell] for index in active]
        for _ in range(1_000):
            attempts += 1
            rng.shuffle(labels)
            if all(built[index][-1] != label for index, label in zip(active, labels)):
                for index, label in zip(active, labels):
                    built[index].append(label)
                break
        else:
            return None, attempts
    return list(map(tuple, built)), attempts


def column_histograms(wires):
    return [Counter(wire[cell] for wire in wires if cell < len(wire))
            for cell in range(max(map(len, wires)))]


def earliest_longest(packets, offer):
    return max(packets, key=lambda packet: packet["metrics"][offer][2])


def independent_describe(text):
    def longest(palette):
        current = maximum = 0
        for letter in text:
            current = current + 1 if letter in palette else 0
            maximum = max(maximum, current)
        return maximum
    histogram = Counter(text)
    return [sum(histogram[letter] for letter in HEAD),
            longest(STRICT_PALETTE), longest(EXPANDED_PALETTE)]


def packet_metrics(texts):
    values = tuple(map(describe, texts))
    assert values == tuple(map(independent_describe, texts))
    return [sum(item[0] for item in values),
            max(item[1] for item in values), max(item[2] for item in values)]


def execute(wires, rows, labels, offers, mode, draw, seed):
    rng = random.Random(seed)
    source = list(wires.values())
    widths = {name: list(map(len, panel)) for name, panel in rows.items()}
    ranks = {label: rank for rank, label in enumerate(labels)}
    original_hists = list(map(Counter, source))
    columns = column_histograms(source)
    phases = {offer.name: trace(offer, max(LENGTHS)) for offer in offers}
    checks = {offer.name: replay.phases(offer.order, offer.title, offer.count,
                                        offer.repeat, max(LENGTHS)) for offer in offers}
    assert phases == checks
    original = {
        offer.name: [primary_decode(wire, ALPHABET, ranks, phases[offer.name][:len(wire) - 1])
                     for wire in source]
        for offer in offers
    }
    original_counts = {name: Counter("".join(bodies)) for name, bodies in original.items()}
    packets = []
    positions = 0
    largest_attempts = 0
    retries = 0
    strict_spans = []
    changed = []
    for index in range(1, 100):
        for number in range(1, 101):
            wires_null, attempts = draw(source, rng)
            if wires_null and wires_null != source and all(map(no_doubles, wires_null)):
                break
        else:
            raise RuntimeError(f"unable to construct {mode} null {index}")
        retries += number - 1
        largest_attempts = max(largest_attempts, attempts)
        assert list(map(len, wires_null)) == list(map(len, source))
        assert all(wire[:PREFIX + 2] == before[:PREFIX + 2]
                   for wire, before in zip(wires_null, source))
        changed.append(sum(a != b for wire, before in zip(wires_null, source)
                           for a, b in zip(wire, before)))
        if mode == "panel":
            assert list(map(Counter, wires_null)) == original_hists
        else:
            assert column_histograms(wires_null) == columns
        physical = {name: replay.rows_from_wire(wire, widths[name])
                    for name, wire in zip(NAMES, wires_null)}
        for name, wire in zip(NAMES, wires_null):
            assert tuple(item["value"] for item in triangles(physical[name])) == wire

        packet = {"draw": index, "metrics": {}, "texts": {}}
        for offer in offers:
            text = []
            for name, wire in zip(NAMES, wires_null):
                decoded = primary_decode(wire, ALPHABET, ranks, phases[offer.name][:len(wire) - 1])
                verify(decoded, wire[0], widths[name], physical[name], wire, ALPHABET, labels,
                       checks[offer.name])
                positions += len(wire)
                text.append(decoded)
                for match in PATTERNS[0].finditer(decoded):
                    if len(match.group()) >= 24 and match.end() > PREFIX:
                        strict_spans.append([index, offer.name, name, match.start(), match.group()])
            if mode == "column":
                assert Counter("".join(text)) == original_counts[offer.name]
            packet["metrics"][offer.name] = packet_metrics(text)
            packet["texts"][offer.name] = text
        packets.append(packet)

    def ranges(offer):
        return [[min(values), max(values)] for values in
                zip(*(packet["metrics"][offer] for packet in packets))]

    return {
        "seed": seed,
        "retries": retries,
        "largest_successful_draw_attempts": largest_attempts,
        "changed_range": [min(changed), max(changed)],
        "raw_trigrams_replayed": positions,
        "metric_ranges": {offer.name: ranges(offer.name) for offer in offers},
        "eye_metrics": {offer.name: packet_metrics(original[offer.name]) for offer in offers},
        "metric_differences": [
            [min(values), max(values)] for values in zip(*(
                [a - b for a, b in zip(packet["metrics"]["one-shot"], packet["metrics"]["regular"])]
                for packet in packets
            ))
        ],
        "selected": {
            offer.name: [chosen["draw"], chosen["texts"][offer.name]]
            for offer in offers for chosen in (earliest_longest(packets, offer.name),)
        },
        "strict_spans_at_least_24": strict_spans,
        "packet_metrics": [packet["metrics"] for packet in packets],
    }


def main():
    started = time.monotonic()
    wires, labels, rows = eye_input()
    offers = menu()[:5]
    result = {
        mode: execute(wires, rows, labels, offers, mode, draw, seed)
        for mode, draw, seed in zip(("panel", "column"), (panel_draw, column_draw), SEEDS)
    }
    result["seconds"] = time.monotonic() - started
    (RESULT / "controls.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    print(json.dumps({tag: {key: value for key, value in result[tag].items()
                            if key not in {"packet_metrics", "selected"}}
                      for tag in ("panel", "column")}))
    print(f"{result['seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
