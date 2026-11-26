"""Closeout audit, using only the frozen case list and compact witness keys."""
from itertools import combinations
from math import log2

from ca1843_inputs import OUT, certify, checkpoint, read
from ca1843_run import apply, position_sample, source_case, text_fingerprint, witness_point

freeze = read(OUT / "FREEZE.json")
source = read(OUT / "STAGE0.json")
stages = [read(OUT / f"STAGE{n}.json") for n in (2, 3)]
totals, checked_cases, earlier = 0, {}, {}
for summary in (item for progress in stages if progress for item in progress["cases"]):
    tag, rung = summary["deck"], summary["rung"]
    label = f"{rung}-{tag}"
    packet, truth = source_case(tag, rung, source, freeze["cuts"])
    case = read(OUT / f"CASE_{label}.json")
    assert all(case[k] == v for k, v in summary.items())
    keys = case["witnesses"]
    for witness in keys:
        verify_key = apply(truth, [witness])
        certify(packet, verify_key)
        delta = [(m, t, prior, after)
                 for m, (before, later) in enumerate(zip(truth["plaintext"], verify_key["plaintext"], strict=True))
                 for t, (prior, after) in enumerate(zip(before, later, strict=True)) if prior != after]
        assert delta and delta == [(e["message"], e["position"], e["from"], e["to"]) for e in witness["changes"]]
        totals += 1
    seen = {text_fingerprint(w) for w in keys}
    assert len(seen) + 1 == case["direct_distinct_texts"]
    product = case["product"]
    chosen = product["witness_indices"]
    subsets = {()}
    for k in range(1, len(chosen) + 1):
        for subset in combinations(chosen, k):
            seq = [keys[i] for i in subset]
            key = apply(truth, seq)
            certify(packet, key)
            totals += 1
            subsets.add(tuple(sorted(cell for witness in seq for cell in text_fingerprint(witness))))
    assert len(subsets) == product["distinct_hidden_texts"] == 2 ** product["bits"]
    fingerprints = seen | subsets
    assert len(fingerprints) == case["certified_distinct_texts"]
    assert log2(len(fingerprints)) == case["certified_bits_lower_bound"]
    sample = [(query["message"], query["position"]) for query in case["queries"]]
    assert sample == position_sample(packet) == list(map(tuple, freeze["samples"][label]))
    witnessed_points = set().union(*(witness_point(witness) for witness in keys))
    assert len(witnessed_points) == case["all_witnessed_positions"]
    assert {point for query, point in zip(case["queries"], sample, strict=True) if query["status"] == "SAT"} == (set(sample) & witnessed_points)
    texts = [{(m, p): x for m, p, x in fingerprint} for fingerprint in fingerprints]
    diameter = max((len(a.keys() | b.keys()) - sum(a[pos] == b[pos] for pos in a.keys() & b.keys())
                    for a, b in combinations(texts, 2)), default=0)
    inherited = set(fingerprints)
    for other_packet, other_texts in earlier.get(tag, []):
        assert {k: v for k, v in packet.items() if k != "crib"} == {
            k: v for k, v in other_packet.items() if k != "crib"}
        assert all(x is None or x == y for a, b in zip(packet["crib"], other_packet["crib"], strict=True)
                   for x, y in zip(a, b, strict=True))
        inherited |= other_texts
    earlier.setdefault(tag, []).append((packet, fingerprints))
    inherited_points = {(m, p) for text in inherited for m, p, _ in text}
    checked_cases[label] = dict(keys=len(keys), combined_keys=len(subsets) - 1,
                                distinct_texts=len(fingerprints),
                                max_distance_from_planted=max(map(len, texts)), pairwise_diameter=diameter,
                                carry_down=dict(certified_texts=len(inherited), bits=log2(len(inherited)),
                                                sampled_witnessed=len(inherited_points & set(sample)),
                                                all_witnessed=len(inherited_points)))
checkpoint("AUDIT", status="PASS", all_replays=totals, all_message_replays=totals * 9,
           all_cipher_glyphs_replayed=totals * 1027, cases=checked_cases)
