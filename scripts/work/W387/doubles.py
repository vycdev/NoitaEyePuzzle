"""Exact no-double window census over the two local W060 source editions."""

import hashlib
from collections import Counter, defaultdict
from random import Random
from time import perf_counter

import clocks
import palettes
import replay
import trial
from gate import EDITIONS, halves


SEED = 20261205390
CAP = 900
ZERO = (0, 0, 0)
IDENTITY = (ZERO,)


def chart_bytes(delta, arithmetic):
    chart = bytes(rank for rank, _ in arithmetic[delta][1])
    return chart + bytes(256 - len(chart))


def bit_positions(seq, alphabet_size):
    rows = [bytearray((len(seq) + 7) // 8) for _ in range(alphabet_size)]
    for i, rank in enumerate(seq):
        rows[rank][i // 8] |= 1 << (i % 8)
    return [int.from_bytes(row, "little") for row in rows]


def equal_forward(seq, words, pair):
    a, b = pair
    left = seq[:-1].translate(words[a])
    right = seq[1:].translate(words[b])
    marked = bytearray((len(left) + 7) // 8)
    for i, (x, y) in enumerate(zip(left, right)):
        if x == y:
            marked[i // 8] |= 1 << (i % 8)
    return int.from_bytes(marked, "little")


def compose_bits(positions, oracle, pair):
    a, b = pair
    forward = oracle[a][1]
    inverse = oracle[b][-1]
    marked = 0
    for x, cell in enumerate(positions):
        y = inverse[forward[x][0]][0]
        marked |= cell & (positions[y] >> 1)
    return marked


def pair_sequence(schedule, reset, rows, coords):
    direct = [schedule[p] for p in clocks.clock(rows, reset, len(schedule), 0)]
    reference = [schedule[q % len(schedule)]
                 for n in clocks.ref_lengths(coords, reset) for q in range(n)]
    return direct, reference


def admissible(seq_len, forward, reference, bad, ref_bad):
    starts = seq_len - len(forward) + 1
    assert starts > 0 and len(forward) == len(reference)
    mask = (1 << starts) - 1
    failure = 0
    for t, transition in enumerate(zip(forward, forward[1:])):
        failure |= bad[transition] >> t
    valid = mask & ~failure

    # Separate physical segments produced the second phase sequence. Use a
    # complement mask expressed in source coordinates before shifting it.
    verifies = mask
    for t, transition in enumerate(zip(reference, reference[1:])):
        verifies &= ((mask << t) & ~ref_bad[transition]) >> t
    assert valid == verifies
    return valid


def tiny(direct, oracle):
    rng = Random(SEED)
    comparisons = 0
    for arm in range(96):
        seq = bytes(rng.randrange(83) for _ in range(49 + arm % 17))
        period = (4, 5)[arm % 2]
        schedule = tuple(tuple(rng.randrange(5) for _ in range(3)) for _ in range(period))
        width = 2 + arm % 17
        cut = rng.randrange(1, width)
        reset = ("body", "row")[(arm // 2) % 2]
        tags = [0] * cut + [1] * (width - cut)
        coords = [((0, 0),)] + [((2 * row, t),) for t, row in enumerate(tags)]
        seq1, seq2 = pair_sequence(schedule, reset, tags, coords)
        pairs = set(zip(seq1, seq1[1:]))
        chart = {p: chart_bytes(p, direct) for p in schedule}
        marks = {pair: equal_forward(seq, chart, pair) for pair in pairs}
        positions = bit_positions(seq, 83)
        ref_marks = {pair: compose_bits(positions, oracle, pair) for pair in pairs}
        bits = admissible(len(seq), seq1, seq2, marks, ref_marks)
        for offset in range(len(seq) - width + 1):
            cipher = [oracle[delta][1][rank][0] for delta, rank in zip(seq2, seq[offset:offset + width])]
            assert bool(bits & (1 << offset)) == all(x != y for x, y in zip(cipher, cipher[1:]))
            comparisons += 1

    a, b = ZERO, (1, 0, 0)
    left = 5
    right = oracle[b][-1][left][0]
    forced = bytes([left, right])
    chart = {p: chart_bytes(p, direct) for p in (a, b)}
    assert right != left and equal_forward(forced, chart, (a, b)) == 1
    assert compose_bits(bit_positions(forced, 83), oracle, (a, b)) == 1
    assert equal_forward(forced, chart, (a, a)) == 0
    assert equal_forward(bytes([left, left]), chart, (a, a)) == 1
    return comparisons


def menu():
    output = [("identity", "body", "identity", "printed", 0, trial.IDENTITY, IDENTITY)]
    for reset, name, direction, beat in clocks.settings():
        schedule = palettes.remapped_schedule(name, direction, trial.IDENTITY, beat)
        output.append(("literal", reset, name, direction, beat, trial.IDENTITY, schedule))
    for name, direction, remap in trial.menu()[6:]:
        schedule = palettes.remapped_schedule(name, direction, remap, 0)
        output.append(("remapped", "body", name, direction, 0, remap, schedule))
    return output


def build_clocks(configurations, physical, rows):
    clocks_cache, clocks_by_setting = {}, []
    used = set()
    for _, reset, _, _, _, _, schedule in configurations:
        key = (reset, schedule)
        if key not in clocks_cache:
            seqs = [pair_sequence(schedule, reset, tags, raw[1]) for tags, raw in zip(rows, physical)]
            assert all(a == b for a, b in seqs)
            for series, _ in seqs:
                used.update(zip(series, series[1:]))
            clocks_cache[key] = seqs
        clocks_by_setting.append(clocks_cache[key])
    return clocks_by_setting, sorted(used)


def source_census(text, shift_pairs, series_by_setting, code, oracle, start):
    positions = bit_positions(text, 83)
    words = {delta: chart_bytes(delta, code) for pair in shift_pairs for delta in pair}
    bad, ref_bad = {}, {}
    for pair in shift_pairs:
        assert perf_counter() - start < CAP, "capped before all collision masks completed"
        bad[pair] = equal_forward(text, words, pair)
        ref_bad[pair] = compose_bits(positions, oracle, pair)
        assert bad[pair] == ref_bad[pair]

    computed = {}
    for series in series_by_setting:
        for a, b in series:
            key = tuple(a)
            if key not in computed:
                assert perf_counter() - start < CAP, "capped before all window counts completed"
                bits = admissible(len(text), a, b, bad, ref_bad)
                computed[key] = bin(bits).count("1")
    counts = [[computed[tuple(a)] for a, _ in series] for series in series_by_setting]
    return counts, len(computed)


def main():
    start = perf_counter()
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    tiny_starts = tiny(direct, oracle)
    _, _, _, physical, eye_pins = trial.read_eye()
    rows = clocks.csv_body_rows()
    settings = menu()
    series_by_setting, shift_pairs = build_clocks(settings, physical, rows)
    sources = defaultdict(dict)
    for language in ("EN", "FI"):
        file = EDITIONS[language]
        sources[language]["sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
        sources[language]["path"] = str(file.relative_to(trial.ROOT))
        for half, seq in enumerate(halves(language), 1):
            counts, unique = source_census(seq, shift_pairs, series_by_setting, direct, oracle, start)
            sources[language][half] = {"size": len(seq), "counts": counts, "distinct_geometries": unique,
                                       "rank_counts": dict(sorted(Counter(seq).items()))}

    trial.write_json(clocks.OUT / "doubles.json", {
        "sha256": eye_pins, "seed": SEED, "lengths": trial.LENGTHS, "settings": [s[:-1] for s in settings],
        "tiny_exact_windows": tiny_starts, "adjacent_shift_pairs": len(shift_pairs), "sources": sources,
        "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
