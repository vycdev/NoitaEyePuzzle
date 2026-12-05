"""Replay selected late witnesses by literal profile cases and test their omitted rows."""

from collections import Counter

from framing import ANCHOR, DERIVED, GEN, PHASES, RESULTS, digest, from_physical, read, save


def transition(triple, chart, previous):
    profile = [sum(chart[g] == c for g in triple) for c in range(3)]
    if profile == [1, 1, 1]:
        return previous
    if sorted(profile) == [0, 1, 2] and profile[previous] == 2:
        return profile.index(0)
    return None


def binary_next(count, previous):
    if count == 1:
        return previous
    if count == 0 and previous == 0:
        return 1
    if count == 2 and previous == 1:
        return 0
    return None


def native_ranges(packet, phase, cutoff):
    retained, skipped = {}, {}
    for panel_index, panel in enumerate(packet):
        cursor = 0
        for row_index, row in enumerate(panel):
            key = f"{panel_index}:{row_index}"
            for col in range(len(row) - 2):
                position = cursor + col
                if col % 3 == phase and position >= 25:
                    section = retained if position >= cutoff else skipped
                    section.setdefault(key, []).append((position, tuple(row[col:col + 3])))
            cursor += len(row)
    return retained, skipped


def main():
    framing = read(RESULTS / "framing.json")
    assert all(digest(DERIVED / path) == expected for path, expected in framing["input_sha256"].items())
    physical = from_physical()
    audited = []
    for cutoff in (52, 78):
        for phase in PHASES:
            stem = f"alignment_late_free_{phase}_{cutoff}"
            decision = read(RESULTS / f"{stem}.json")
            retained, skipped = native_ranges(physical, phase, cutoff)
            assert decision["triplets"] == sum(map(len, retained.values()))
            if decision["status"] != "SAT":
                continue
            binary_path = GEN / f"{stem}_projection.json"
            assert digest(binary_path) == decision["projection"]["witness_sha256"]
            binary = read(binary_path)
            members = set(binary["members"])
            assert ANCHOR in members and set(binary["states"]) == set(retained)
            for key, tape in retained.items():
                states = binary["states"][key]
                assert len(states) == len(tape) + 1 and set(states) <= {0, 1}
                for i, (_, triple) in enumerate(tape):
                    count = sum(g in members for g in triple)
                    assert binary_next(count, states[i]) == states[i + 1]
            row = {"cutoff": cutoff, "phase": phase, "binary_triplets": decision["triplets"]}
            if decision["complement"]["status"] == "SAT":
                full_path = GEN / f"{stem}_complement.json"
                assert digest(full_path) == decision["complement"]["witness_sha256"]
                full = read(full_path)
                chart = {int(g): c for g, c in full["chart"].items()}
                assert {g for g, c in chart.items() if c == 0} == members
                assert set(full["states"]) == set(retained)
                for key, tape in retained.items():
                    states = full["states"][key]
                    assert len(states) == len(tape) + 1 and set(states) <= {0, 1, 2}
                    for i, (_, triple) in enumerate(tape):
                        assert transition(triple, chart, states[i]) == states[i + 1]
                breaks = {}
                for key, tape in skipped.items():
                    possible = {0, 1, 2}
                    for position, triple in tape:
                        possible = {new for previous in possible
                                    if (new := transition(triple, chart, previous)) is not None}
                        if not possible:
                            breaks[key] = position
                            break
                row.update(full_triplets=decision["triplets"], full_rows=len(retained),
                           class_sizes=Counter(chart.values()), skipped_rows=len(skipped),
                           skipped_rows_without_history=breaks)
            audited.append(row)
    save(RESULTS / "late_independent_replay.json", {"audits": audited})
    print(audited, flush=True)


if __name__ == "__main__":
    main()
