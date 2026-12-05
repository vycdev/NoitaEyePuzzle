"""Find exactly how many raw-61 boundary triplets the accepted chart can retain."""

from collections import Counter

from common import RESULTS, cpu, load, prefix_check, reference, replay, save, sha, tapes
from frontier import direct


def history(row, chart):
    for entry in range(3):
        path = [entry]
        for _, triple in row:
            counts = Counter(chart[g] for g in triple)
            possible = [end for end in range(3)
                        if all(counts[c] == 1 + (path[-1] == c) - (end == c) for c in range(3))]
            if not possible:
                break
            assert len(possible) == 1
            path.append(possible[0])
        else:
            return path
    return None


def main():
    start = cpu()
    packet, physical, _ = reference()
    source = RESULTS / "accepted_upper.json"
    old = load(source)
    cutoff, phase = old["cutoff"], old["phase"]
    assert (cutoff, phase) == (62, 0)
    chart = {int(g): c for g, c in old["chart"].items()}
    predecessor = direct(physical, phase, cutoff - 1)
    permanent = direct(physical, phase, cutoff)
    assert predecessor == tapes(packet, phase, cutoff - 1)
    assert permanent == tapes(packet, phase, cutoff)
    solved, selected, kept, omitted = {}, {}, [], []
    for key, row in predecessor.items():
        path = history(row, chart)
        tail = permanent.get(key, ())
        if row != tail:
            assert row[1:] == tail and row[0][0] == 61
            if path is None:
                omitted.append(key)
                path = history(tail, chart)
                row = tail
            else:
                kept.append(key)
        assert path is not None
        if row:
            solved[key] = path
            selected[key] = row
    assert len(kept) + len(omitted) == 9
    witness = {"chart": chart, "states": solved}
    counts = replay(selected, chart, solved)
    counts.update(prefix_check(selected, witness))
    output = RESULTS / "fixed_chart_witness.json"
    save(output, {"phase": phase, "predecessor": cutoff - 1, "omitted_rows": omitted, **witness})
    result = {"source_witness_sha256": sha(source), "witness_sha256": sha(output), "witness": output.name,
              "fixed_chart_minimum_omissions": len(omitted), "omitted_rows": omitted,
              "retained_boundary_rows": kept, "replay": counts, "cpu_seconds": cpu() - start}
    save(RESULTS / "fixed_chart.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    main()
