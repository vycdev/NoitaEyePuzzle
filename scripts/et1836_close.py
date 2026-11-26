"""Check step 1836's receipts and inventory task-owned replay files."""
from collections import Counter, defaultdict
from itertools import combinations
from statistics import median

from et1836_run import OUT, WORK, checked, checkpoint
from ft1578_runtime import environment, pin, read


def baseline():
    from et1836_experiment import opened_answer
    from fs1795_reader import certify
    from fs1808_diagnose import rotated_witness

    record = read(OUT / "STAGE1.json")
    summary = {}
    for supply, rows in record["cases"].items():
        summary[supply] = []
        for tag, row in rows.items():
            data = checked(row["input"])
            assert sum(x is not None for line in data["packet"]["crib"] for x in line) == int(supply)
            trace = checked(row["output"]) if row["output"] else {}
            key_differences = None
            if row["status"] == "LEGAL_KEY":
                proof = certify(data["packet"], trace["key"])
                clean = read(WORK / "decks" / f"{tag}.json")
                count = sum(x == y for a, b in zip(clean["crib"], trace["key"]["plaintext"], strict=True)
                            for x, y in zip(a, b, strict=True))
                assert row["grade"] == proof | {"correct": count, "exact_text": count == 1027}
                (anchor,) = [x for x, menu in enumerate(data["menus"]) if menu == [0]]
                planted = rotated_witness(data["packet"], opened_answer(tag), anchor)
                key_differences = {
                    field: sum(x != y for x, y in zip(planted[field], trace["key"][field], strict=True))
                    for field in ("sites", "q", "T")}
            timing = row["timing"]
            assert timing["footprint_confirmed"] and timing["reaped"]
            assert timing["peak_sampled_threads"] == 1
            summary[supply].append(dict(deck=tag, status=row["status"], exact_text=row["exact"],
                                        cpu_seconds=row["cpu_seconds"], correct=(row["grade"] or {}).get("correct"),
                                        key_differences=key_differences))
    return dict(status=record["status"], working_supply=record["working_supply"], rows=summary)


def replay_disjoint_conflicts(packet, supports):
    """Verify the small conflict certificates directly from their printed coordinates."""
    from et1836_tolerant import split_terminal

    packet, _ = split_terminal(packet)
    text, glyphs = packet["crib"], packet["ciphertext"]
    used = set()
    for support in supports:
        cells = [tuple(cell) for cell in support]
        assert used.isdisjoint(cells)
        used.update(cells)
        if len(cells) == 2:
            (a, x), (b, y) = cells
            if (text[a][:x] == text[b][:y] and text[a][x] is not None and text[b][y] is not None
                    and (text[a][x] == text[b][y]) != (glyphs[a][x] == glyphs[b][y])):
                continue

        def compare(left, right):
            (m, i), (n, j) = sorted((left, right))
            if m == n and i < j:
                word = tuple(text[m][i:j + 1])
                if None not in word:
                    return word, glyphs[m][i] == glyphs[n][j]
            return None

        pairs = [pair for pair in combinations(cells, 2) if compare(*pair) is not None]
        assert any(set(left + right) == set(cells)
                   and compare(*left)[0] == compare(*right)[0]
                   and compare(*left)[1] != compare(*right)[1]
                   for left, right in combinations(pairs, 2))


def stage_summary(stage):
    from fs1795_reader import certify
    from et1836_tolerant import physical_grade

    record = read(OUT / f"STAGE{stage}.json")
    if not record or "cases" not in record:
        return dict(status="NOT_RUN")

    counts = defaultdict(Counter)
    exact_per_deck = defaultdict(Counter)
    ratios = defaultdict(list)
    replay_ratios = []
    checked_fast_proofs = 0
    for row in record["cases"].values():
        kind = str(row["kind"])
        count = counts[kind]
        for arm, decision in row["arms"].items():
            count[f"{arm}/{decision['status']}"] += 1
            data = checked(decision["input"])
            if decision.get("output"):
                trace = checked(decision["output"])
                support = trace.get("disjoint_conflicts", [])
                if support:
                    replay_disjoint_conflicts(data["packet"], support)
                if (decision["status"] == "PROVED_KEYLESS"
                        and len(support) > 3):
                    checked_fast_proofs += 1
                if arm == "plant_tolerant" and support:
                    count["independent_exact_impossibility_proofs"] += 1
            if timing := decision.get("timing"):
                assert timing["footprint_confirmed"] and timing["reaped"]
                assert timing["peak_sampled_threads"] == 1
            if decision["status"] == "LEGAL_KEY":
                if arm.endswith("_tolerant"):
                    proof = physical_grade(data["packet"], trace["key"],
                                           trace["proof"]["misreads"], data["menus"])
                    assert proof == decision["proof"]
                else:
                    assert certify(data["packet"], trace["key"]) == {
                        k: v for k, v in decision["proof"].items() if k != "misreads"}
            if arm != "plant_tolerant":
                continue
            ratios[kind].append(decision["cpu_seconds"] / row["clean_reader_cpu"])
            grade = decision.get("grade") or {}
            exact = grade.get("exact_key") and (grade.get("located") or grade.get("replays_clean_cipher"))
            if exact:
                count["exact_key"] += 1
                exact_per_deck[kind][row["deck"]] += 1
            if grade.get("replays_clean_cipher"):
                count["replays_original"] += 1
                replay_ratios.append(ratios[kind][-1])
            if grade.get("located"):
                count["located"] += 1
            if decision["status"] == "LEGAL_KEY":
                actual = {tuple(cell) for cell in decision["proof"]["misreads"]}
                planted = {tuple(cell[:2]) for cell in row["seeded_changes"]["plant"] if cell[2] is not None}
                if actual - planted:
                    count["trials_with_spurious_erasures"] += 1
                    count["spurious_erasures"] += len(actual - planted)
                if planted - actual:
                    count["trials_with_missed_errors"] += 1
    overall = [ratio for cell in ratios.values() for ratio in cell]
    return dict(status=record["status"], supply=record["working_supply"], cases=len(record["cases"]),
                totals={kind: dict(bucket) for kind, bucket in counts.items()},
                exact_key_draws_per_deck={kind: dict(decks) for kind, decks in exact_per_deck.items()},
                independently_replayed_disjoint_proofs=checked_fast_proofs,
                median_tolerant_to_clean_cpu_ratio=median(overall) if overall else None,
                median_replayed_to_clean_cpu_ratio=median(replay_ratios) if replay_ratios else None,
                median_cpu_ratio_by_cell={kind: median(cell) for kind, cell in ratios.items()})


def retention():
    disposable_suffixes = (".npz", ".prefix", ".jsonl", ".banks.json")
    bound = 1 << 30
    files = sorted(x for x in WORK.rglob("*") if x.is_file())
    total = sum(x.stat().st_size for x in files)
    removed = []
    if total > bound:
        disposable = sorted((x for x in files if x.name.endswith(disposable_suffixes)),
                            key=lambda x: x.stat().st_size, reverse=True)
        for path in disposable:
            if total <= bound:
                break
            spec = pin(path)
            path.unlink()
            total -= spec["bytes"]
            files.remove(path)
            removed.append(spec)
    kept = [pin(path) for path in files]
    return checkpoint("RETENTION", status="RECORDED", kept_bytes=sum(row["bytes"] for row in kept),
                      files=kept, removed=removed,
                      reason="Retain clean preparations, reader inputs and outputs, keys for replay, "
                             "timings and frozen native asset copies.",
                      protocol_and_seeds_tracked=all((OUT / name).exists()
                                                     for name in ("PROTOCOL.json", "SEEDS.json")))


if __name__ == "__main__":
    environment(WORK / "tmp")
    checkpoint("SUMMARY", status="VERIFIED", baseline=baseline(),
               **{f"stage{stage}": stage_summary(stage) for stage in (2, 3, 4)})
    retention()
