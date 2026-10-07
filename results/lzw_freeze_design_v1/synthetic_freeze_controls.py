import itertools
import json
import pathlib

OUT = pathlib.Path.cwd() / "results" / "lzw_freeze_design_v1"
ALPHABET = ("A", "B")
INITIAL = {"A": 0, "B": 1}


def canonical_encode(source, capacity):
    """Greedy LZW encoder, initial A/B literals, and a frozen table at capacity."""
    if not source:
        return [], []
    phrase_to_code = {(symbol,): code for symbol, code in INITIAL.items()}
    output = []
    events = []
    phrase = (source[0],)
    for symbol in source[1:]:
        extension = phrase + (symbol,)
        if extension in phrase_to_code:
            phrase = extension
            continue
        output.append(phrase_to_code[phrase])
        before = len(phrase_to_code)
        inserted = False
        assigned = None
        if before < capacity:
            assigned = before
            phrase_to_code[extension] = assigned
            inserted = True
        events.append({"size_before": before, "inserted": inserted, "assigned_code": assigned})
        phrase = (symbol,)
    output.append(phrase_to_code[phrase])
    events.append({"size_before": len(phrase_to_code), "inserted": False, "assigned_code": None, "final_flush": True})
    assert all(type(code) is int and 0 <= code < capacity for code in output)
    return output, events


def pair_rows(codes, events):
    rows = []
    for i in range(len(codes) - 1):
        rows.append({"pair": [codes[i], codes[i + 1]], "start_position": i + 1, "inserted_after_start_code": events[i]["inserted"], "size_before_insertion_attempt": events[i]["size_before"]})
    return rows


def audit_stream(codes, events, capacity):
    rows = pair_rows(codes, events)
    first = {}
    repeated = []
    for row in rows:
        key = tuple(row["pair"])
        if key in first:
            repeated.append({"pair": list(key), "first_position": first[key]["start_position"], "repeat_position": row["start_position"], "first_was_inserted": first[key]["inserted_after_start_code"], "first_size_before_attempt": first[key]["size_before_insertion_attempt"]})
        else:
            first[key] = row
    for item in repeated:
        assert not item["first_was_inserted"], item
        assert item["first_size_before_attempt"] == capacity, item
    return rows, repeated


def relabel_pair_positions(rows, injection):
    mapped = [(injection[p[0]], injection[p[1]]) for p in (r["pair"] for r in rows)]
    first = {}
    repeated_positions = []
    for i, pair in enumerate(mapped, 1):
        if pair in first:
            repeated_positions.append((first[pair], i))
        else:
            first[pair] = i
    return repeated_positions


def main():
    exhaustive_count = 0
    repeated_stream_count = 0
    for capacity in (2, 3, 4):
        for length in range(1, 9):
            for chars in itertools.product(ALPHABET, repeat=length):
                source = "".join(chars)
                codes, events = canonical_encode(source, capacity)
                _, repeats = audit_stream(codes, events, capacity)
                repeated_stream_count += bool(repeats)
                exhaustive_count += 1
        # h=1 synthetic context: a prior emitted A followed by body source beginning B.
        # The initial A->B boundary inserts AB before the first body code when space exists.
        for body_length in range(1, 9):
            for tail in itertools.product(ALPHABET, repeat=body_length - 1):
                body_source = "B" + "".join(tail)
                codes, events = canonical_encode("A" + body_source, capacity)
                assert codes and codes[0] == 0
                body_codes, body_events = codes[1:], events[1:]
                _, repeats = audit_stream(body_codes, body_events, capacity)
                repeated_stream_count += bool(repeats)
                exhaustive_count += 1

    # Pinned concrete h=0 and h=1 streams at m=2, C=3.
    capacity = 3
    h0_codes, h0_events = canonical_encode("ABABABABABAB", capacity)
    h0_rows, h0_repeats = audit_stream(h0_codes, h0_events, capacity)
    h1_full_codes, h1_full_events = canonical_encode("ABABABABABAB", capacity)
    assert h1_full_codes[0] == 0
    h1_codes, h1_events = h1_full_codes[1:], h1_full_events[1:]
    h1_rows, h1_repeats = audit_stream(h1_codes, h1_events, capacity)
    assert h0_repeats and h1_repeats

    # Any injective relabeling preserves equality and first/repeat positions of label pairs.
    injection = {0: 8, 1: 3, 2: 11}
    mapped_positions = relabel_pair_positions(h0_rows, injection)
    original_positions = [(x["first_position"], x["repeat_position"]) for x in h0_repeats]
    assert mapped_positions == original_positions

    result = {
        "status": "PASS",
        "scope": "synthetic canonical greedy LZW encoder with hard freeze; no actual input",
        "alphabet": list(ALPHABET),
        "initial_entries_m": 2,
        "tested_capacities_C": [2, 3, 4],
        "exhaustive_sequences": exhaustive_count,
        "streams_with_repeated_pairs_after_freeze": repeated_stream_count,
        "invariant": "Every repeated adjacent emitted code pair has its first occurrence only after the dictionary is full; an injective relabeling preserves pair equality and occurrence positions.",
        "concrete_controls": {
            "C": 3,
            "h0": {"source": "ABABABABABAB", "codes": h0_codes, "pair_rows": h0_rows, "repeats": h0_repeats},
            "h1": {"prior_source_prefix": "A", "body_source": "BABABABABAB", "full_codes": h1_full_codes, "body_codes": h1_codes, "body_pair_rows": h1_rows, "body_repeats": h1_repeats},
            "injective_relabeling": {"map": injection, "repeated_positions_preserved": mapped_positions},
        },
    }
    (OUT / "SYNTHETIC_CONTROLS.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "exhaustive_sequences": exhaustive_count, "streams_with_repeated_pairs_after_freeze": repeated_stream_count, "h0_codes": h0_codes, "h0_repeats": h0_repeats, "h1_full_codes": h1_full_codes, "h1_body_repeats": h1_repeats}, indent=2))


if __name__ == "__main__":
    main()
