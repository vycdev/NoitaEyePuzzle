"""Check the 13/34 framing before launching the frozen Noita practice union."""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import json

from lb1394_common import LENGTHS, awake, utc


FRACTION = Fraction(13, 34)
PREVIOUS_FRACTION = Fraction(7, 18)
EXPECTED_PREFIXES = (37, 39, 45, 39, 52, 47, 45, 46, 43)
AWAKE_LIMIT = 4 * 60 * 60


def prefix_sizes(lengths, fraction=FRACTION):
    return tuple(round(fraction * n) for n in lengths)


def preflight(start_utc):
    stage_start = awake()
    stage_start_utc = utc()
    # The loop began with a UTC sample on a Mac that stays awake. Map that
    # conservative start to the awake clock, then measure this stage with it.
    pre_stage_seconds = (datetime.fromisoformat(stage_start_utc) - start_utc).total_seconds()
    remaining = AWAKE_LIMIT - pre_stage_seconds
    if not 0 < remaining <= AWAKE_LIMIT:
        raise ValueError("Stage 0 must start within the four-hour awake window")

    previous = prefix_sizes(LENGTHS, PREVIOUS_FRACTION)
    current = prefix_sizes(LENGTHS)
    pairs = tuple(zip(current, previous, strict=True))
    non_strict = [i for i, (new, old) in enumerate(pairs, 1) if new >= old]
    prefix_sizes_match = current == EXPECTED_PREFIXES and sum(current) == 393
    passed = prefix_sizes_match and not non_strict
    stage_seconds = awake() - stage_start
    return dict(
        status="PASS" if passed else "FAIL",
        check="Stage 0 framing",
        start_utc=start_utc.isoformat(),
        stage_start_utc=stage_start_utc,
        checkpoint_utc=utc(),
        awake_limit_seconds=AWAKE_LIMIT,
        awake_elapsed_seconds=round(pre_stage_seconds + stage_seconds, 3),
        awake_remaining_before_stage_seconds=round(remaining, 3),
        stage_awake_seconds=round(stage_seconds, 6),
        message_lengths=LENGTHS,
        previous_fraction=str(PREVIOUS_FRACTION),
        previous_prefixes=previous,
        previous_known=sum(previous),
        fraction=str(FRACTION),
        prefixes=current,
        expected_prefixes_match=prefix_sizes_match,
        known=sum(current),
        total=sum(LENGTHS),
        strict_prefixes=len(pairs) - len(non_strict),
        non_strict_messages=non_strict,
        maximum_known_if_all_prefixes_strict=sum(n - 1 for n in previous),
        entrypoint_reference="scripts/k718_1520_run.py",
        entrypoint_diff=["-FRACTION = Fraction(7, 18)", "+FRACTION = Fraction(13, 34)"],
        solver_children=0,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight",))
    parser.add_argument("--start-utc", type=datetime.fromisoformat,
                        help="UTC sample at the beginning of the loop run")
    args = parser.parse_args()
    result = preflight(args.start_utc or datetime.now(timezone.utc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
