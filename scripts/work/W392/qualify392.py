"""Compare guarded assumptions with a fresh exhaustive chart-and-state oracle."""

import gzip
import random
from collections import Counter
from itertools import pairwise, product

from common import ANCHOR, GEN, RESULTS, check_witness, cpu, direct, save, tapes
from guarded import Guarded, compare, engine, independent, model_holds, proof_lines
from incremental_rup import verify


def literal(rows, chart):
    if set(chart.values()) != {0, 1, 2}:
        return False

    def enters(row, start):
        before = start
        for _, triple in row:
            counts = Counter(chart[g] for g in triple)
            after = [1 + (before == c) - counts[c] for c in range(3)]
            if sorted(after) != [0, 0, 1]:
                return False
            before = after.index(1)
        return True

    return all(any(enters(row, start) for start in range(3)) for row in rows.values())


def charts(labels, anchor):
    others = tuple(g for g in labels if g != anchor)
    return [{anchor: 0, **dict(zip(others, colors, strict=True))}
            for colors in product(range(3), repeat=len(others))]


def write_proof(path, lines):
    path.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode(), compresslevel=3, mtime=0))


def control_pair(i):
    labels = (*range(8), ANCHOR)
    phase = i % 3
    rng = random.Random(392000 + i)
    shuffle_rng = random.Random(392100 + i)
    layout = ((10, 9, 11), (12, 10, 9))
    for _ in range(1024):
        palette = rng.sample(labels, len(labels))
        groups = [palette[p:p+3] for p in (0, 3, 6)]
        anchored = next(k for k in range(3) if ANCHOR in groups[k])
        groups[0], groups[anchored] = groups[anchored], groups[0]
        chart = {g: c for c, group in enumerate(groups) for g in group}
        packet, histories = [], {}
        for p, panel_widths in enumerate(layout):
            rows, previous = [], None
            for r, width in enumerate(panel_widths):
                before = rng.randrange(3)
                trace = [before]
                prescribed = []
                for off in range(phase, width - 2, 3):
                    after = rng.randrange(3)
                    profile = [c for c in range(3) for _ in range(1 + (before == c) - (after == c))]
                    rng.shuffle(profile)
                    prescribed.extend(profile)
                    trace.append(after)
                    before = after
                row = []
                for off in range(width):
                    region = off - phase
                    choices = groups[prescribed[region]] if 0 <= region < len(prescribed) else labels
                    previous = rng.choice([g for g in choices if g != previous])
                    row.append(previous)
                histories[f"{p}:{r}"] = trace
                rows.append(tuple(row))
            packet.append(tuple(rows))
        plant = tuple(packet)
        used = {g for panel in plant for row in panel for g in row}
        forced_reset = any(
            old.split(":")[0] == new.split(":")[0]
            and histories[old][-1] != histories[new][0]
            and len(set(histories[old])) > 1 and len(set(histories[new])) > 1
            for old, new in pairwise(histories)
        )
        if used == set(labels) and forced_reset:
            break
    else:
        raise ValueError("control plant generation capped")

    shuffled = []
    for panel in plant:
        rows, previous = [], None
        for row in panel:
            for _ in range(1024):
                candidate = tuple(shuffle_rng.sample(row, len(row)))
                if candidate != row and candidate[0] != previous and all(a != b for a, b in pairwise(candidate)):
                    break
            else:
                raise ValueError("control shuffle capped")
            previous = candidate[-1]
            rows.append(candidate)
        shuffled.append(tuple(rows))
    return labels, phase, plant, tuple(shuffled), {"chart": chart, "states": histories}


def decisions(packet, labels, anchor, candidates, phase, cutoffs, reverse, keep_proofs=False):
    first, last = cutoffs[0], cutoffs[-1]
    full = tapes(packet, phase, first)
    independent_rows = direct(packet, phase, first)
    assert full == independent_rows
    cnf = Guarded(full, first, last, labels, anchor)
    rebuilt, top = independent(independent_rows, first, last, labels, anchor)
    compare(cnf, rebuilt, top)
    checked = {}
    by_tape = {}
    order = tuple(reversed(cutoffs)) if reverse else cutoffs
    with engine(cnf.clauses, proof=keep_proofs) as kernel:
        for cutoff in order:
            rows = direct(packet, phase, cutoff)
            assert rows == tapes(packet, phase, cutoff)
            signature = tuple(rows.items())
            if signature in by_tape:
                checked[cutoff] = by_tape[signature]
                continue
            expected = any(literal(rows, chart) for chart in candidates)
            units = cnf.units(cutoff)
            solved = kernel.solve(assumptions=units)
            assert solved == expected, (packet, phase, cutoff, solved, expected)
            if solved:
                model = kernel.get_model()
                model_holds(rebuilt, units, model)
                witness = cnf.witness(model, rows)
                check_witness(packet, packet, phase, cutoff, witness, labels, anchor)
            elif keep_proofs:
                path = GEN / "control_stream.rup.gz"
                write_proof(path, proof_lines(kernel))
                audit = verify([*rebuilt, *((v,) for v in units)], top, path, 10)
                assert audit["status"] == "UNSAT", (packet, phase, cutoff, audit)
                path.unlink()
            checked[cutoff] = by_tape[signature] = solved
    ordered = [int(checked[c]) for c in cutoffs]
    assert ordered == sorted(ordered)
    return ordered, len(by_tape)


def injected():
    valid = GEN / "valid_tiny.rup.gz"
    invalid = GEN / "invalid_tiny.rup.gz"
    formula = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
    write_proof(valid, ["1 0", "0"])
    write_proof(invalid, ["0"])
    yes = verify(formula, 2, valid, 3)
    no = verify(formula, 2, invalid, 3)
    assert yes["status"] == "UNSAT" and no["reason"].startswith("RUP failure")
    labels, phase, packet, _, witness = control_pair(0)
    check_witness(packet, packet, phase, 0, witness, labels)
    key = next(iter(witness["states"]))
    path = witness["states"][key]
    path[-1] = (path[-1] + 1) % 3
    rejected = 0
    from common import prefix_check, replay
    rows = direct(packet, phase, 0)
    for check in (lambda: prefix_check(rows, witness),
                  lambda: replay(rows, witness["chart"], witness["states"], labels, ANCHOR)):
        try:
            check()
        except (ValueError, AssertionError):
            rejected += 1
    assert rejected == 2
    return {"proof_valid": yes, "proof_invalid": no, "bad_witness_rejections": rejected}


def tiny():
    packets = []
    for size in (3, 6):
        for word in product(range(3), repeat=size):
            if all(a != b for a, b in pairwise(word)):
                packets.append((tuple(range(3)), (word,)))
                packets.extend((tuple(range(3)), (word[:i], word[i:])) for i in range(1, size))
    packets.extend((tuple(range(4)), (word,)) for word in product(range(4), repeat=3))
    tests = unique = 0
    for i, (labels, rows) in enumerate(packets):
        options = charts(labels, 0)
        for phase in range(3):
            _, n = decisions((rows,), labels, 0, options, phase, tuple(range(4)),
                             reverse=bool((i + phase) % 2))
            unique += n
            tests += 4
    return {"packets": len(packets), "settings": tests, "distinct_phase_tapes": unique}


def main():
    start = cpu()
    report = {"injected": injected(), "tiny": tiny(), "pairs": []}
    target = RESULTS / "controls.json"
    for i in range(12):
        labels, phase, plant, shuffled, witness = control_pair(i)
        check_witness(plant, plant, phase, 0, witness, labels)
        item = {"plant_seed": 392000 + i, "shuffle_seed": 392100 + i, "generating_phase": phase}
        palette = charts(labels, ANCHOR)
        for name, packet in (("plant", plant), ("shuffle", shuffled)):
            item[name] = [decisions(packet, labels, ANCHOR, palette, p, tuple(range(5)),
                                    reverse=bool(i % 2), keep_proofs=True) for p in range(3)]
        assert item["plant"][phase][0][0] == 1
        report["pairs"].append(item)
        report["cpu_seconds"] = cpu() - start
        save(target, report)
        print("control pair", i, flush=True)


if __name__ == "__main__":
    main()
