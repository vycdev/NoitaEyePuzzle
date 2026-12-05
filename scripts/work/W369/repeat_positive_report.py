"""Check the engineered exits and replay pooled repeat tails."""

from collections import Counter
import json
from pathlib import Path
import sys

from equal_replay import ordinal_repeats, packet
from primary_report import read_table


def main():
    table, parents_path, chosen_path, output = sys.argv[1:]
    rows = read_table(table)
    groups = {name: {"parents": 0, "pseudo": 0, "references_at_least_eight": 0} for name in ("branched", "forced")}
    ref_count = 0
    with open(parents_path, "rb") as parents, open(chosen_path, "rb") as selected:
        for index in range(64):
            prior = None
            for kind, name in enumerate(groups):
                seq = packet(parents)
                suffix = seq[4][25:]
                motif = suffix[:8]
                assert len(set(motif)) == 8 and 52 not in motif
                assert motif == suffix[24:32]
                edge_counts = Counter(zip(seq[4][24:], suffix))
                if kind == 0:
                    decoys = suffix[41:56:2] + suffix[65:80:2]
                    assert len(set(decoys + motif)) == 24
                    assert motif == suffix[40:56:2] == suffix[64:80:2]
                    for gate, glyph in enumerate(motif[:7]):
                        assert edge_counts[glyph, motif[gate + 1]] >= 2
                        assert edge_counts[glyph, decoys[gate]] >= 1
                        assert edge_counts[glyph, decoys[8 + gate]] >= 1
                    prior = seq
                else:
                    assert motif == prior[4][25:33]
                    assert all(a == b for j, (a, b) in enumerate(zip(prior, seq)) if j != 4)
                    assert all(suffix.count(glyph) == 2 for glyph in motif)
                    for left, right in zip(motif, motif[1:]):
                        assert {b: n for (a, b), n in edge_counts.items() if a == left} == {right: 2}

                row = rows[2 * index + kind]
                assert (int(row["index"]), int(row["kind"])) == (index, kind)
                width = ordinal_repeats(seq)[0]
                assert width == int(row["parent_width"])
                group = groups[name]
                group["parents"] += int(row["parent_ge"]) <= 9
                group["pseudo"] += int(row["pseudo_ge"]) <= 9
                group["references_at_least_eight"] += int(row["references_width8"])
                if index >= 4:
                    continue

                digest = [Counter(zip(panel, panel[1:])) for panel in seq]
                widths = []
                for _ in range(200):
                    control = packet(selected)
                    assert all(b[-1] == a[-1] and Counter(zip(b, b[1:])) == h for a, b, h in zip(seq, control, digest))
                    widths.append(ordinal_repeats(control)[0])
                    ref_count += 1
                pseudo, *references = widths
                assert int(row["pseudo_width"]) == pseudo
                assert int(row["parent_ge"]) == sum(x >= width for x in references)
                assert int(row["pseudo_ge"]) == sum(x >= pseudo for x in references)
                assert int(row["references_width8"]) == sum(x >= 8 for x in references)
        assert not parents.read(1) and not selected.read(1)
    assert ref_count == 1600
    passed = (groups["branched"]["parents"] >= 56 and groups["forced"]["parents"] <= 4
              and all(group["pseudo"] <= 4 for group in groups.values()))
    payload = {"passed": passed, "counts": groups, "replayed_parents": 128, "replayed_controls": ref_count}
    Path(output).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
