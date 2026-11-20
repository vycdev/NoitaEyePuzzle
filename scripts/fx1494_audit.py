"""Replay FIXEDGLYPH synthetic receipts without accessing Eye glyph positions."""

from collections import Counter
import itertools
import json
import math

from fx1494_fixedglyph import (
    GENERATED, L, N, READERS, RESULTS, SOURCES_PATH, clock, contracts, key_for,
    pin, predecessor, read, save, source_for, verify_pins,
)


def audit():
    clock("audit_before")
    verify_pins()
    pilot = read(RESULTS / "STAGE1.json")
    packet_path = GENERATED / "S3_plants.jsonl"
    assert pilot["generated"] == [pin(packet_path)]
    assert not pilot["passed"] and not read(RESULTS / "STAGE2_SKIP.json")["eye_candidate_scoring"]
    branch = contracts()["S3"]
    holes = set(map(tuple, branch["best_edit_cells"]))
    comparisons = []
    for w in branch["original_windows"]:
        left = [(w["i"], clock) for clock in range(w["s"], w["s"] + w["n"])]
        right = [(w["j"], clock) for clock in range(w["t"], w["t"] + w["n"])]
        comparisons.extend((a, b) for a, b in zip(left, right) if not {a, b} & holes)
    cells = set(itertools.chain.from_iterable(comparisons))
    generator = predecessor()
    corpora = generator["corpora"](SOURCES_PATH)
    packets = seeds = glyph_rows = 0
    counts = Counter()
    with packet_path.open() as lines:
        for line in lines:
            packet = json.loads(line)
            packets += 1
            cipher, text = packet["ciphertext"], packet["plaintext"]
            deck, moves = packet["deck"], packet["moves"]
            pins = {deck[s]: READERS.index(s) for s in READERS if all(m[s] == s for m in moves)}
            assert pins == {int(g): a for g, a in packet["planted"].items()}
            assert len(pins) == (2 if packet["fixed"] else 0)
            assert list(map(len, cipher)) == list(map(len, text)) == L
            symbols = {(b, i): g for b, row in enumerate(cipher) for i, g in enumerate(row)}
            totals = Counter(symbols.values())
            candidate_cells = Counter(symbols[c] for c in cells)
            counts_at_offsets = Counter((symbols[a], symbols[b]) for a, b in comparisons)
            differing = {symbols[c] for a, b in branch["background"]
                         if symbols[tuple(a)] != symbols[tuple(b)] for c in (tuple(a), tuple(b))}
            positives = []
            matches = []
            for row in packet["rows"]:
                g = row["glyph"]
                assert row["total"] == totals[g] and row["window_cells"] == candidate_cells[g]
                assert row["aligned_offsets"] == counts_at_offsets[g, g]
                misaligned = sum(n for (x, y), n in counts_at_offsets.items() if (x == g) != (y == g))
                assert row["misaligned_offsets"] == misaligned
                assert row["passes"] == (not misaligned and g not in differing)
                glyph_rows += 1
                if g in pins:
                    assert all((v == g) == (text[b][t] == pins[g]) for (b, t), v in symbols.items())
                    assert row["passes"]
                elif not packet["fixed"]:
                    if row["passes"]:
                        positives.append(g)
                    if totals[g] and not candidate_cells[g]:
                        matches.append(g)
            if not packet["fixed"]:
                matched_passes = len(set(positives) & set(matches))
                counts.update(glyph_pass=len(positives), glyph_total=N,
                              pair_pass=math.comb(len(positives), 2), pair_total=math.comb(N, 2),
                              matched_pass=matched_passes, matched_total=len(matches),
                              matched_pair_pass=math.comb(matched_passes, 2),
                              matched_pair_total=math.comb(len(matches), 2))
            if packet["index"] in (0, 1):
                replay, source = source_for(generator, corpora, packet["index"], packet["source"]["seed"], "S3")
                assert replay == text and source == packet["source"]
                assert key_for(packet["law"], replay, packet["key_seed"], packet["fixed"]) == (deck, moves, pins)
                seeds += 1
    assert (packets, seeds, glyph_rows) == (160, 8, 13280)
    summary = pilot["pooled_no_fixed"]
    for key, rate in (("glyph", summary["false_glyph"]), ("pair", summary["false_pair"]),
                      ("matched", summary["matched"]["0"]["glyph"]),
                      ("matched_pair", summary["matched"]["0"]["pair"])):
        assert counts[key + "_pass"] == rate["numerator"]
        assert counts[key + "_total"] == rate["denominator"]
    save("AUDIT.json", dict(passed=True, packets=packets, glyph_rows=glyph_rows, seed_replays=seeds,
                            null_counts=counts, eye_values_accessed_during_audit=False))
    clock("audit_complete")


if __name__ == "__main__":
    audit()
