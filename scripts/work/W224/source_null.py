"""Evaluate exact no-double opportunity under a frozen public verse law."""

import argparse
import math
import os
import random
import re
import struct
import subprocess
import time
import unicodedata
from collections import defaultdict
from itertools import product
from pathlib import Path

import independent
from copies import ORIGINS, qualify_origins
from screen import BASE, GENERATED, read_protocol, RESULTS, ROOT, WIDTH, dump, pin, utc
from framing import LENGTHS

BOOKS = {
    "en": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "fi": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SEED = 20267203224
WALL_LIMIT = 1200
SHUFFLES = 39
SKIPS = (0, 24)
LITERAL = tuple(ORIGINS.index((sign, h, k)) for sign in (1, -1) for h, k in ((0, 0), (1, 1)))


def normalize(book, language, with_spaces):
    lines = book.decode("utf-8-sig").splitlines()
    if language == "en":
        headings = [i for i, line in enumerate(lines) if re.fullmatch(r"RUNE [IVXL]+\.\s*", line)]
        end = next(i for i in range(headings[-1], len(lines)) if lines[i].strip() == "EPILOGUE")
    else:
        headings = [i for i, line in enumerate(lines) if re.fullmatch(r"\s*[A-ZÄÖÅ][a-zäöå]+ runo\s*", line)]
        end = next(i for i in range(headings[-1], len(lines)) if lines[i].startswith("*** END OF"))
    assert len(headings) == 50 and end > headings[-1]
    result = []
    transform = str.maketrans({char: chr(i) for i, char in enumerate(BASE[:30])})
    for begin, stop in zip(headings, headings[1:] + [end]):
        first = begin + 1
        if language == "en":
            while not lines[first].strip() or lines[first].strip().isupper():
                first += 1
        verse = unicodedata.normalize("NFC", "\n".join(lines[first:stop])).upper()
        verse = re.sub(r"[^A-ZÅÄÖ]+", " " if with_spaces else "", verse).strip()
        result.append(verse.translate(transform).encode("ascii"))
    return result


def compile_counter():
    source = Path(__file__).with_suffix(".c")
    binary = GENERATED / "source_window_counter_fast"
    subprocess.run(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror", "-O3", str(source), "-o", str(binary)],
                   check=True, env={**os.environ, "TMPDIR": str(GENERATED)}, timeout=60)
    return binary, pin(source.read_bytes())


def pack_ints(*values):
    return struct.pack(f"<{len(values)}I", *values)


def submit(binary, segments, signs, steps, lengths, literal, timeout, starts=None):
    probes = len(starts[0]) if starts is not None else 0
    assert len(signs) == len(steps) and len(literal) == 4
    packet = bytearray(pack_ints(len(segments), len(steps), len(lengths), probes))
    packet.extend(pack_ints(*lengths, *literal))
    packet.extend(bytes(signs))
    packet.extend(b"".join(steps))
    if starts is not None:
        packet.extend(pack_ints(*(value for row in starts for value in row)))
    for segment in segments:
        packet.extend(pack_ints(len(segment)))
        packet.extend(segment)
    result = subprocess.run([str(binary)], input=packet, stdout=subprocess.PIPE, check=True, timeout=timeout).stdout
    bucket_count = 2 * len(lengths)
    count = len(lengths) + bucket_count * (len(steps) * (1 + probes) + 3 + 15)
    ints = struct.unpack(f"<{count}I", result)
    denoms = ints[:len(lengths)]
    rest = ints[len(lengths):]
    regular = [rest[i:i + bucket_count] for i in range(0, (len(steps) + 18) * bucket_count, bucket_count)]
    flags = rest[(len(steps) + 18) * bucket_count:]
    return denoms, regular[:len(steps)], regular[len(steps):len(steps) + 3], regular[-15:], flags


def no_double(ranks, steps, skip):
    phase = 0
    emitted = []
    wheel = tuple((37 * i + 11) % WIDTH for i in range(WIDTH))
    for i, plain in enumerate(ranks):
        emitted.append(wheel[(plain + phase) % WIDTH])
        if i < len(steps):
            phase = (phase + steps[i]) % WIDTH
    return all(a != b for a, b in zip(emitted[skip:], emitted[skip + 1:]))


def direct_window_sets(segments, signs, steps, lengths, literal):
    windows = []
    for length in lengths:
        index = 0
        allowed = {}
        for segment in segments:
            allowed.update({index + i: segment[i:i + length] for i in range(max(0, len(segment) - length + 1))})
            index += len(segment)
        windows.append(allowed)
    menu = [[{i for i, window in candidates.items() if no_double(window, trace, skip)}
             for skip, candidates in product(SKIPS, windows)] for trace in steps]
    buckets = len(lengths) * 2
    sign_sets = [[set.union(*(row[k] for s, row in zip(signs, menu) if s == sign)) for k in range(buckets)]
                 for sign in (0, 1)]
    both = [a & b for a, b in zip(*sign_sets)]
    literals = [[set.intersection(*(menu[literal[i]][k] for i in range(4) if subset & (1 << i)))
                 for k in range(buckets)] for subset in range(1, 16)]
    return [len(row) for row in windows], menu, [*sign_sets, both], literals


def qualify_small(binary):
    rng = random.Random(SEED + 2)
    checks = 0
    for case in range(64):
        segments = [bytes(rng.choice((0, 1, 2, 6, 25, 82)) for _ in range(size))
                    for size in (23 + case % 5, 28 + case % 5, 39 + case % 5)]
        lengths = [2, 13, 26, 34]
        steps = [bytes(rng.choice((0, 1, 2, 6, 25, 82)) for _ in range(max(lengths) - 1)) for _ in range(5)]
        signs, literal = (0, 1, 0, 1, 1), (0, 1, 2, 3)
        starts = [[0, 22, 38, 63] for _ in lengths]
        denominators, menu, any_phase, intersection, flags = submit(
            binary, segments, signs, steps, lengths, literal, 10, starts)
        oracle, direct, union, exact = direct_window_sets(segments, signs, steps, lengths, literal)
        assert list(denominators) == oracle
        for fast, slow in ((menu, direct), (any_phase, union), (intersection, exact)):
            assert [list(row) for row in fast] == [[len(s) for s in row] for row in slow]
            checks += sum(map(len, fast))
        expected = [int(start in by_origin[bucket]) for by_origin in direct
                    for bucket in range(2 * len(lengths)) for start in starts[bucket % len(lengths)]]
        assert list(flags) == expected
        checks += len(flags)
    return {"exhaustive_fixture_streams": 64, "exact_fixture_counts_and_memberships": checks}


def sample_starts(segments, lengths, rng):
    origin = 0
    by_length = defaultdict(list)
    for segment in segments:
        for length in lengths:
            for t in range(max(0, len(segment) - length + 1)):
                by_length[length].append(origin + t)
        origin += len(segment)
    return [rng.sample(by_length[length], 4) for length in lengths]


def verify_samples(segments, lengths, steps, phases, starts, flags):
    stream = b"".join(segments)
    width = len(lengths)
    count = 0
    chart = [129 + ((11 + 37 * i) % WIDTH) for i in range(WIDTH)]
    for origin, phase, trace in zip(ORIGINS, phases, steps):
        sign, h, k = origin
        reference = [independent.displacement(t, 1, sign, h, k) for t in range(max(lengths))]
        assert reference == phase
        assert list(trace) == [(phase[i + 1] - phase[i]) % WIDTH for i in range(len(trace))]
        for skip, j in product(SKIPS, range(width)):
            for start in starts[j]:
                body = stream[start:start + lengths[j]]
                encoded = [chart[(plain + shift) % WIDTH] for plain, shift in zip(body, reference)]
                check = all(a != b for a, b in zip(encoded[skip:], encoded[skip + 1:]))
                assert check == bool(flags[count])
                count += 1
    assert count == len(flags)
    return count


def summarize(data, count):
    denoms, menu, any_phase, intersection, _ = data
    normalizer = math.prod(denoms)
    assert normalizer > 0
    outcomes = {}
    for j, skip in enumerate(SKIPS):
        def numerators(table):
            return [math.prod(row[j * count:(j + 1) * count]) for row in table]

        shared = numerators(menu)
        plus, minus, overlap = numerators(any_phase)
        exact = sum(n if bin(subset).count("1") % 2 else -n
                    for subset, n in enumerate(numerators(intersection), 1))
        individual = plus + minus - overlap
        assert 0 <= exact <= min(sum(shared), normalizer)
        assert 0 <= individual <= normalizer and max(shared) <= individual
        outcomes[str(skip)] = {"four_literal_exact": exact / normalizer,
                               "common_lower": max(shared) / normalizer,
                               "common_upper": min(sum(shared), normalizer) / normalizer,
                               "independent_origins_exact": individual / normalizer,
                               "independent_plus_exact": plus / normalizer,
                               "independent_minus_exact": minus / normalizer,
                               "largest_common_by_sign": [max(shared[:391]) / normalizer,
                                                          max(shared[391:]) / normalizer]}
    return outcomes


def run():
    timer = time.perf_counter()
    started = utc()
    protocol = read_protocol(b"### Follow-up 6 ")
    deadline = timer + WALL_LIMIT
    binary, source = compile_counter()
    controls = qualify_small(binary)
    lengths = sorted(LENGTHS)
    assert len(lengths) == len(set(lengths))
    phases = list(qualify_origins(max(lengths)).values())
    steps = [bytes((b - a) % WIDTH for a, b in zip(p, p[1:])) for p in phases]
    signs = [int(sign == -1) for sign, _, _ in ORIGINS]
    rng = random.Random(SEED)
    permutations = [bytes(rng.sample(range(WIDTH), WIDTH) + list(range(WIDTH, 256))) for _ in range(SHUFFLES)]
    sample_rng = random.Random(SEED + 1)
    inputs, reports, bulk = {}, {}, {}
    for language, path in BOOKS.items():
        book = path.read_bytes()
        inputs[str(path.relative_to(ROOT))] = pin(book)
        for with_spaces in (False, True):
            key = f"{language}:{'space' if with_spaces else 'letters'}"
            segments = normalize(book, language, with_spaces)
            reports[key] = {"segments": len(segments), "characters": sum(map(len, segments)), "controls": []}
            bulk[key] = {"rows": []}
            starts = sample_starts(segments, lengths, sample_rng)
            try:
                counts = submit(binary, segments, signs, steps, lengths, LITERAL,
                                max(0.01, deadline - time.perf_counter()), starts)
            except subprocess.TimeoutExpired:
                reports[key]["status"] = "UNKNOWN: source counter capped"
                continue
            direct = verify_samples(segments, lengths, steps, phases, starts, counts[-1])
            assert list(counts[0]) == [sum(max(0, len(verse) - length + 1) for verse in segments)
                                       for length in lengths]
            reports[key].update({"direct_checks": direct, "eligible_starts": counts[0],
                                 "natural": summarize(counts, len(lengths))})
            bulk[key]["rows"].append(counts[:-1])
            for replicate, perm in enumerate(permutations, 1):
                left = deadline - time.perf_counter()
                if left <= 0:
                    break
                try:
                    shuffled = [segment.translate(perm) for segment in segments]
                    counts = submit(binary, shuffled, signs, steps, lengths, LITERAL, left)
                except subprocess.TimeoutExpired:
                    break
                reports[key]["controls"].append({"replicate": replicate, **summarize(counts, len(lengths))})
                bulk[key]["rows"].append(counts[:-1])
            reports[key]["status"] = "complete" if len(reports[key]["controls"]) == SHUFFLES else "UNKNOWN: control cap"
            print(f"{key}: {reports[key]['status']}", flush=True)
    bulk_pin = dump(GENERATED / "source_window_counts_fast.json", {"lengths": lengths, "literal": LITERAL, "rows": bulk})
    print(dump(RESULTS / "source_null_fast.json", {"started": started, "ended": utc(), "inputs": inputs,
               "seconds": time.perf_counter() - timer, "protocol": pin(protocol), "source": source,
               "controls": controls, "origins": len(ORIGINS), "literal_origins": [ORIGINS[i] for i in LITERAL],
               "master_seed": SEED, "shuffle_count_per_arm": SHUFFLES, "arms": reports, "bulk": bulk_pin}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
