"""Rebuild the p04 full-context swap witness without the scoring helpers."""

import itertools
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W149"
RESULT = ROOT / "results/work/W149/full_context_witness.json"


def stored(filename):
    return json.loads((GENERATED / filename).read_text())


def profiles(body, phase, key):
    return [(p, tuple(key[x] for x in body[p:p + 3])) for p in range(phase, len(body) - 2, 3)]


def repeated(values):
    if values[0] == values[1] == values[2]:
        return (0, 1, 2)
    return tuple(i for i, value in enumerate(values) if values.count(value) == 2)


def faults(rows):
    bad, broken, preceding = [], [], None
    for p, values in rows:
        mask = repeated(values)
        if len(mask) == 3:
            bad.append(p)
        elif len(mask) == 2:
            doubled = values[mask[0]]
            unused = (set(range(3)) - set(values)).pop()
            if preceding and preceding[1] != doubled:
                broken.append((preceding[0], p, preceding[1], doubled))
            preceding = (p, unused)
    return bad, broken


def main():
    case = "p04"
    receipt = stored("answers.json")[case]
    phase, generating = (receipt["truth"][name] for name in ("phase", "chart"))
    reference = receipt["arms"]["plant"]
    training = stored("training.json")[case]
    keys = [tuple(map(int, key)) for row in stored("chart_census.json")["packets"][case]["phases"]
            for key in row["charts"]]
    all_witnesses = []
    minimum_count = 0
    for bi, stream in enumerate(reference):
        shape = [repeated(values) for _, values in profiles(stream, phase, generating)]
        for a, b in itertools.combinations(range(21, len(stream)), 2):
            if generating[stream[a]] == generating[stream[b]]:
                continue
            changed = stream.copy()
            changed[a], changed[b] = changed[b], changed[a]
            if any(x == y for x, y in zip(changed, changed[1:])):
                continue
            score = profiles(changed, phase, generating)
            if [repeated(values) for _, values in score] != shape:
                continue
            illegal, broken = faults(score)
            if illegal or len(broken) != receipt["truth"]["swap"]["violations"]:
                continue
            minimum_count += 1
            holdout = reference.copy()
            holdout[bi] = changed
            for key in keys:
                if all(faults(profiles(body, phase, key)) == ([], []) for body in training + holdout):
                    assert tuple(key.count(i) for i in range(3)) == (28, 28, 27)
                    assert sorted(stream) == sorted(changed)
                    all_witnesses.append({
                        "edit": (bi, a, b), "alternate_chart": "".join(map(str, key)),
                        "generating_chart_break": broken,
                        "triplets_replayed": sum(len(profiles(row, phase, key)) for row in training + holdout),
                    })
    assert len({tuple(row["edit"]) for row in all_witnesses}) == 1
    assert minimum_count == receipt["truth"]["swap"]["menu"][str(receipt["truth"]["swap"]["violations"])]
    stamp = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    out = {"utc": stamp, "case": case, "phase": phase, "eligible": minimum_count, "witnesses": all_witnesses}
    with RESULT.open("x") as f:
        json.dump(out, f, sort_keys=True, separators=(",", ":"))
        f.write("\n")
    print(out)


if __name__ == "__main__":
    main()
