"""Audit the full three-class state using only endpoint-band maxima and minima."""

from functools import lru_cache
import itertools
from time import process_time

from model import GENERATED, RESULTS, class_events, literal_segment, make_tapes, read, write_json


def entering_one_hot(segment):
    prefix = [0, 0, 0]
    low = [0, 0, 0]
    high = [0, 0, 0]
    for profile in segment:
        for color, count in enumerate(profile):
            prefix[color] += count - 1
            low[color] = min(low[color], prefix[color])
            high[color] = max(high[color], prefix[color])
    return (all(top - bottom <= 1 for top, bottom in zip(high, low))
            and sum(high) <= 1 <= 3 + sum(low))


@lru_cache(maxsize=125_000)
def compare_segment(segment):
    expected, _ = literal_segment(segment)
    actual = entering_one_hot(segment)
    if actual != expected:
        raise ValueError(f"full prefix condition disagrees at {segment}")
    return actual


def audit():
    began = process_time()
    profiles = tuple(p for p in itertools.product(range(4), repeat=3) if sum(p) == 3)
    words = splits = split_legal = 0
    for size in range(6):
        for tape in itertools.product(profiles, repeat=size):
            words += 1
            split_legal += compare_segment(tape)
            splits += 1
            for cut in range(1, size):
                # Compare both sides even if one of them is already illegal.
                left, right = compare_segment(tape[:cut]), compare_segment(tape[cut:])
                split_legal += left and right
                splits += 1

    supplied = supplied_splits = 0
    for item in read(GENERATED / "packets.json"):
        chart = dict(item["chart"])
        for arm, bodies in item["arms"].items():
            choices = [(phase,) for phase in item["phases"]]
            for options in make_tapes(bodies, choices):
                tape = tuple(class_events(options[0][1], chart))
                compare_segment(tape)
                for cut in range(1, len(tape)):
                    compare_segment(tape[:cut])
                    compare_segment(tape[cut:])
                supplied += 1
                supplied_splits += len(tape)
    row = {"small_profile_words": words, "small_split_options": splits,
           "small_legal_split_options": split_legal, "supplied_panels": supplied,
           "supplied_split_options": supplied_splits, "cpu_seconds": process_time() - began}
    write_json(RESULTS, "full_prefix_tiny.json", row)
    print(row, flush=True)


if __name__ == "__main__":
    audit()
