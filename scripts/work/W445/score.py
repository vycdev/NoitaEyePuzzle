"""Pass flat-tape inputs to the exhaustive scorer and seal each conditional trace."""

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W445"


def score(tickets, train_size):
    order = sorted(tickets)
    lines = [str(len(order))]
    for ticket in order:
        bodies = tickets[ticket]
        lines.append(f"{len(bodies)} {train_size}")
        lines.extend(" ".join(map(str, [len(tape), *tape])) for tape in bodies)
    native = subprocess.run(
        [str(BULK / "detect")], input="\n".join(lines) + "\n",
        text=True, capture_output=True, check=True,
    )
    output = iter(native.stdout.splitlines())
    traces = {}
    for ticket in order:
        rows = []
        for _ in range(1 << train_size):
            training, a0, a1, a2, b0, b1, b2, size, *data = map(int, next(output).split())
            shortlist = data[:size]
            values = data[size:]
            assert len(values) == 2 * (1 << (len(tickets[ticket]) - train_size))
            rows.append([training, [a0, a1, a2], [b0, b1, b2], shortlist,
                         list(zip(values[::2], values[1::2]))])
        traces[ticket] = rows
    assert next(output, None) is None
    return traces


def decision(rows, floor=12):
    training, a, b, shortlist, heldout = rows[0]
    forward, reverse = heldout[0]
    difference = forward - reverse
    rank = sum(f - r >= difference for row in rows for f, r in row[4])
    total = sum(len(row[4]) for row in rows)
    hit = forward + reverse >= floor and 20 * rank <= total
    return dict(training=training, a=a, b=b, shortlist=shortlist, forward=forward,
                reverse=reverse, rank=rank, total=total, hit=hit)


def main():
    stage = sys.argv[1]
    train_size = int(sys.argv[2])
    start = time.monotonic()
    inputs = (BULK / f"{stage}_tapes.json").read_bytes()
    traces = score(json.loads(inputs), train_size)
    path = BULK / f"{stage}_scores.json"
    receipts = json.dumps({
        "input_sha256": hashlib.sha256(inputs).hexdigest(),
        "train": train_size, "traces": traces,
    }, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    with path.open("xb") as file:
        file.write(receipts)
    seal = hashlib.sha256(receipts).hexdigest()
    with (BULK / f"{stage}_scores.sha256").open("x", encoding="ascii") as file:
        file.write(seal + "\n")
    print(f"{len(traces)} cases, {seal}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
