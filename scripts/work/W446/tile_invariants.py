"""Compare key-free tile multiplicities with complete finite donor windows."""

import itertools
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from time import perf_counter

import rank_conventions
import trial


FORMATS = ("w060", "no_space", "case_preserving")
SEED = 20261205446
UNIT = (0,) + tuple(1 << (5 * i) for i in range(30))


def multiplicities(tile):
    return tuple(sorted(Counter(tile).values(), reverse=True))


def tile_partitions(row):
    return tuple(multiplicities(row[i:i + 30]) for i in range(0, len(row), 30))


def histogram_profiles(blocks):
    tiles = [Counter(block) for block in blocks]
    symbols = set().union(*tiles)
    return Counter(tuple(tile[symbol] for tile in tiles) for symbol in symbols)


def profile(row):
    return histogram_profiles(row[i:i + 30] for i in range(0, len(row), 30))


def direct_cost(observed, donor):
    return sum(observed) - sum(min(a, b) for a, b in zip(observed, donor))


def layered_cost(observed, donor):
    excess = 0
    for level in range(1, max(observed) + 1):
        needed = sum(n >= level for n in observed)
        available = sum(n >= level for n in donor)
        excess += max(needed - available, 0)
    return excess


def coded(partition):
    return sum(UNIT[count] for count in partition)


def uncoded(partition):
    result = []
    for count in range(30, 0, -1):
        multiplicity = (partition >> (5 * (count - 1))) & 31
        result.extend([count] * multiplicity)
    return tuple(result)


def rolling_codes(source, width):
    counts = [0] * 256
    for symbol in source[:width]:
        counts[symbol] += 1
    code = sum(map(UNIT.__getitem__, counts))
    codes = [code]
    for gone, added in zip(source, source[width:]):
        if gone != added:
            count = counts[gone]
            code += UNIT[count - 1] - UNIT[count]
            counts[gone] = count - 1
            count = counts[added]
            code += UNIT[count + 1] - UNIT[count]
            counts[added] = count + 1
        codes.append(code)
    return codes


def independent_partitions(source, width):
    return [multiplicities(source[start:start + width]) for start in range(len(source) - width + 1)]


def cost_tracks(source, targets):
    by_width = defaultdict(set)
    for tiles in targets:
        for tile in tiles:
            by_width[sum(tile)].add(tile)
    tracks = {}
    for width, observed in sorted(by_width.items()):
        codes = rolling_codes(source, width)
        reference = independent_partitions(source, width)
        partitions = {key: uncoded(key) for key in set(codes)}
        assert len(codes) == len(reference)
        assert all(partitions[key] == expected for key, expected in zip(codes, reference))
        for target in observed:
            costs = {key: direct_cost(target, tile) for key, tile in partitions.items()}
            replayed_costs = {tile: layered_cost(target, tile) for tile in set(reference)}
            track = bytes(map(costs.__getitem__, codes))
            assert track == bytes(map(replayed_costs.__getitem__, reference))
            tracks[target] = track
    return tracks


def cost_summary(tracks, windows):
    aggregate = bytes(map(sum, zip(*tracks)))
    by_integer_sum = sum(int.from_bytes(track, 'little') for track in tracks).to_bytes(windows, 'little')
    assert aggregate == by_integer_sum
    floor = min(aggregate)
    return {"min": floor, "at_min": aggregate.count(floor), "zero": aggregate.count(0)}, aggregate


def scan_body(eye, source, tracks):
    windows = len(source) - len(eye) + 1
    local = [tracks[tile][30 * i:30 * i + windows] for i, tile in enumerate(tile_partitions(eye))]
    result = {"windows": windows}
    for name, first in (("full", 0), ("after_first", 1), ("tail", len(local) - 1)):
        metrics, summed = cost_summary(local[first:], windows)
        if name != "tail":
            offset = 30 * first
            wanted = profile(eye[offset:])
            metrics["joint_zero"] = sum(profile(source[i + offset:i + len(eye)]) == wanted
                                        for i, cost in enumerate(summed) if cost == 0)
        result[name] = metrics
    return result


def source_case_preserving(language):
    lines = trial.w060.EDITIONS[language].read_text(encoding="utf-8-sig").splitlines()
    if language == "EN":
        start = lines.index("RUNE XXVI.")
        end = lines.index("EPILOGUE")
        header = re.compile(r"RUNE [IVXL]+\.")
        skip = 2
    else:
        start = next(i for i, line in enumerate(lines) if line.strip() == "Kuudeskolmatta runo")
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        header = re.compile(r"\s*[^\W\d_]+ runo")
        skip = 1
    starts = [i for i in range(start, end) if header.fullmatch(lines[i])]
    assert len(starts) == 25 and starts[0] == start
    verse = unicodedata.normalize("NFC", " ".join(line for lo, hi in zip(starts, starts[1:] + [end])
                                                   for line in lines[lo + skip:hi]))
    verse = re.sub(r"[^\x20-\x7eÅÄÖåäö]+", " ", verse)
    chart = {letter: i for i, letter in enumerate(map(chr, range(32, 127)))}
    chart.update({letter: i for i, letter in enumerate("ÅÄÖåäö", start=len(chart))})
    return bytes(chart[letter] for letter in re.sub(" +", " ", verse).strip())


def donors():
    space = trial.ALPHABET.index(" ")
    for language in trial.LANGUAGES:
        _, heldout = trial.w060.halves(language)
        yield language, "w060", heldout
        yield language, "no_space", heldout.replace(bytes([space]), b"")
        yield language, "case_preserving", source_case_preserving(language)


def multi_profile(tiles):
    return Counter(tuple(tile.count(symbol) for tile in tiles) for symbol in set(itertools.chain(*tiles)))


def check_small():
    chart_checks, distance_checks = 0, 0
    for palette, max_length in ((2, 6), (3, 4)):
        substitutions = [bytes(p) + bytes(256 - palette) for p in itertools.permutations(range(palette))]
        for length in range(1, max_length + 1):
            strings = [bytes(row) for row in itertools.product(range(palette), repeat=length)]
            for left in strings:
                for right in strings:
                    left_counts = multiplicities(left)
                    right_counts = multiplicities(right)
                    costs = [sum((Counter(left) - Counter(right.translate(chart))).values())
                             for chart in substitutions]
                    assert min(costs) == direct_cost(left_counts, right_counts) == layered_cost(left_counts, right_counts)
                    distance_checks += 1
                    for seams in ((), *((i,) for i in range(1, length)),
                                  *itertools.combinations(range(1, length), 2)):
                        bounds = tuple(zip((0, *seams), (*seams, length)))
                        target = tuple(left[a:b] for a, b in bounds)
                        donor = tuple(right[a:b] for a, b in bounds)
                        target_profile = histogram_profiles(target)
                        donor_profile = histogram_profiles(donor)
                        assert target_profile == multi_profile(target) and donor_profile == multi_profile(donor)
                        direct = target_profile == donor_profile
                        witness = any(all(sorted(right[a:b].translate(chart)) == sorted(block)
                                          for (a, b), block in zip(bounds, target)) for chart in substitutions)
                        assert direct == witness
                        chart_checks += 1
    equal_local = (b"aa", b"aa"), (b"aa", b"bb")
    assert tuple(map(multiplicities, equal_local[0])) == tuple(map(multiplicities, equal_local[1]))
    assert multi_profile(equal_local[0]) != multi_profile(equal_local[1])
    return {"brute_profile_cases": chart_checks, "brute_edit_cases": distance_checks, "crossed_tile_witness": True}


def plants(source, rng):
    supplied = []
    mapping = list(range(125))
    rng.shuffle(mapping)
    for _ in range(4):
        length = rng.choice(trial.LENGTHS)
        start = rng.randrange(len(source) - length + 1)
        plaintext = source[start:start + length]
        output = []
        for first in range(0, length, 30):
            tile = [mapping[symbol] for symbol in plaintext[first:first + 30]]
            rng.shuffle(tile)
            output.extend(tile)
        assert tile_partitions(plaintext) == tile_partitions(output) and profile(plaintext) == profile(output)
        assert [coded(tile) for tile in tile_partitions(output)] == [
            rolling_codes(source, width)[start + i * 30]
            for i, width in enumerate(map(sum, tile_partitions(output)))]
        edited = output[:]
        repeated_positions = []
        for first in range(0, length, 30):
            tile = output[first:first + 30]
            counts = Counter(tile)
            repeated_positions.extend(first + i for i, symbol in enumerate(tile) if counts[symbol] > 1)
        edited[rng.choice(repeated_positions)] = 125
        cost = sum(direct_cost(a, b) for a, b in zip(tile_partitions(plaintext), tile_partitions(edited)))
        assert cost == 1 and profile(plaintext) != profile(edited)
        supplied.append({"length": length, "start": start, "local_cost_after_one_change": cost})
    return supplied


def load_and_check_wires():
    panels, _ = trial.load_eyes()
    eye = tuple(panel.values for panel in panels)
    from work.W004.replay import read_trigram_digits
    digits = read_trigram_digits(trial.CSV)
    digit_tiles = [tile_partitions(digits[name][trial.FRAME_LEN:]) for name in trial.NAMES]
    physical_tiles = [tile_partitions(panel.physical.values[trial.FRAME_LEN:]) for panel in panels]
    assert digit_tiles == physical_tiles
    primary = json.loads((trial.RESULTS / "primary.json").read_text())
    checked = 0
    for arm, _, packets, _ in rank_conventions.controls(eye, primary["draws"]):
        if arm == "tile":
            assert [tile_partitions(packet[trial.FRAME_LEN:]) for packet in packets] == physical_tiles
            checked += len(packets)
    assert checked == 39 * 9
    return tuple(wire[trial.FRAME_LEN:] for wire in eye), physical_tiles, checked


def main():
    started, start = trial.utc(), perf_counter()
    trial_protocol = trial.followup_protocol(2)
    tiny = check_small()
    eyes, target, twins = load_and_check_wires()
    rng = random.Random(SEED)
    results = []
    for language, format_name, source in donors():
        tracks = cost_tracks(source, target)
        controls = plants(source, rng)
        bodies = {panel: scan_body(eye, source, tracks) for panel, eye in zip(trial.LABELS, eyes)}
        results.append({"language": language, "rendering": format_name, "characters": len(source),
                        "source_sha256": trial.digest(source), "plants": controls, "bodies": bodies})
        print(language, format_name, "complete", trial.utc(), flush=True)
    record = {"start_utc": started, "end_utc": trial.utc(), "wall_seconds": perf_counter() - start,
              "protocol_section_sha256": trial.digest(trial_protocol.encode()),
              "code": [trial.pin(trial.HERE / filename) for filename in
                       ("tile_invariants.py", "rank_conventions.py", "trial.py", "coordinate_replay.py")],
              "tiny": tiny, "twins_checked": twins, "eye_partitions": dict(zip(trial.LABELS, target)), "donors": results}
    trial.write_json(trial.RESULTS / "tile_invariants.json", record)


if __name__ == "__main__":
    main()
