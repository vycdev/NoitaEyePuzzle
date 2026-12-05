"""Count name-invariant read tapes while changing only the five short cycles."""

import json
from pathlib import Path
import time

from w375_main import (
    HOLD, REPLAY_LIMIT, RESULTS, SOURCE, demand_inverse, digest, emit, hex_digest,
    read_eyes, require, selector_tape, utc, write,
)
from physical import sites_used


def pairings(items):
    if not items:
        yield []
        return
    first = items[0]
    for i, second in enumerate(items[1:], 1):
        for other in pairings(items[1:i] + items[i + 1:]):
            yield [[first, second], *other]


def remove_names(tape):
    names = {}
    return tuple(names.setdefault(site, len(names)) for panel in tape for row in panel for site in row)


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    require(report["status"] == "EXACT", "Primary minimum remains open")
    survey = json.loads((RESULTS / "optimum_splits.json").read_bytes())
    previous = survey["aggregate_replay_cpu_seconds"]
    for filename in ("complement.json", "cardinality.json", "anchor.json"):
        path = RESULTS / filename
        if path.exists():
            previous += json.loads(path.read_bytes())["cpu_seconds"]
    available = min(60, REPLAY_LIMIT - previous - 3)
    if available <= 0.1:
        return
    started, start_utc = time.process_time(), utc()
    wire, alternate, _ = read_eyes()
    ticks, traces, conflicts = demand_inverse(alternate, "clock", HOLD, 83)
    require(not conflicts, "Clock carried its hold into a read")
    winner = report["incumbents"][-1]
    short = sorted(label for cycle in winner["cycle_orders"][:5] for label in cycle)
    long = winner["cycle_orders"][-2:]
    true_even = [label for label in short if any(tick % 2 == 0 for tick in ticks[label])]
    require(all(any(tick % 2 for tick in ticks[label]) for label in short), "Short odd anchor missing")
    by_tape, by_partner = {}, {}
    samples, tested = [], 0
    for grouping in pairings(short):
        if time.process_time() - started >= available:
            break
        cycles = [*grouping, *long]
        tape = selector_tape(cycles, traces)
        require(sum(sites_used(tape, cycles)) == report["upper"] and emit(tape, cycles, "clock", HOLD) == wire,
                "Paired-cycle witness failed physical re-emission")
        identity = remove_names(tape)
        partner = {card: pair[1 - i] for pair in grouping for i, card in enumerate(pair)}
        projection = tuple(partner[label] for label in true_even)
        require(by_tape.setdefault(identity, projection) == projection
                and by_partner.setdefault(projection, identity) == identity,
                "Independent equality classifications differ")
        if len(samples) < 2:
            tag = hex_digest(identity)
            if not any(entry["equality_sha256"] == tag for entry in samples):
                samples.append(dict(short_cycles=grouping, equality_sha256=tag,
                                    selector_sha256=hex_digest(tape)))
        tested += 1
    complete = tested == 945
    receipt = dict(start_utc=start_utc, end_utc=utc(), cpu_seconds=time.process_time() - started,
                   searched_pairings=tested, complete=complete, named_even_labels=true_even,
                   same_site_partitions=len(by_tape), first_two_examples=samples,
                   charged_previous_replay_cpu_seconds=previous, source_sha256=digest(Path(__file__)))
    write(RESULTS / "pairings.json", receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
