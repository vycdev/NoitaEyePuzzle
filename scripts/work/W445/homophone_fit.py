"""Pass anonymous homophone tapes through the independently compiled balanced fit."""

import json
import subprocess
import time

from balance import BULK, HEADER, persist
from omission_fit import heldout


def native_select(tapes):
    order = sorted(tapes)
    lines = [str(len(order))]
    for ticket in order:
        for tape in tapes[ticket][:6]:
            lines.append(" ".join(map(str, [len(tape), *tape])))
    child = subprocess.run([str(BULK / "balance_native")], check=True, text=True,
                           input="\n".join(lines) + "\n", capture_output=True)
    parsed = {}
    for ticket, line in zip(order, child.stdout.splitlines()):
        count, trials, *result = map(int, line.split())
        if count < 0:
            parsed[ticket] = {"capped": True, "comparisons": trials}
            continue
        training_d, *role = result
        assert len(role) == 6
        roles = tuple(role[:3]), tuple(role[3:])
        if not count:
            assert roles == ((-1, -1, -1), (-1, -1, -1))
            roles = ((), ())
        record = heldout([tape[HEADER:] for tape in tapes[ticket][6:]], (roles, training_d, count))
        record["comparisons"] = trials
        record["capped"] = False
        parsed[ticket] = record
    assert len(parsed) == len(tapes)
    return parsed


def main():
    start = time.monotonic()
    blob = (BULK / "homophone_tapes.json").read_bytes()
    scores = native_select(json.loads(blob))
    digest = persist("homophone", blob, scores)
    print(f"{len(scores)} native fits, {sum(x['capped'] for x in scores.values())} caps, "
          f"{digest}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
