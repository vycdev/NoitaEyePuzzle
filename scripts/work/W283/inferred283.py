"""Determine whether the independent local role menus already force the anchors."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import combinations, product

from census283 import Catalog, packed
from primary283 import (
    CPU_CAP, OUT, READS, RESULTS, SEEDS, Capped, Menu, Placement, budget, chart, clock,
    encode, fingerprint, observation, overlaps_roster, pattern, read, used_truths, write,
)
from replay283 import Literal, binding, clean, direct_mask, distinct_homes, whole

CLASSES = ("different_sources", "different_aligned_letters", "all_three_different_and_aligned")
JOINS = tuple((a, b, slice(max(READS[a].start, READS[b].start),
                           min(READS[a].stop, READS[b].stop)))
              for a, b in combinations(range(len(READS)), 2))


def classes(texts):
    different = len(set(texts))
    aligned = any(texts[a][span] != texts[b][span] for a, b, span in JOINS)
    if different == 1:
        assert not aligned
        return ()
    return CLASSES[:3 if aligned and different == 3 else 2 if aligned else 1]


def possibilities(catalog, views):
    pools = []
    for role, seen in enumerate(views):
        primary = catalog.menu.index.indexes[role].get(pattern(seen), set())
        independent = catalog.window_index[role].get(packed(seen), set())
        assert primary == independent
        for text in primary:
            assert binding(catalog.literal.windows[text][role], seen) is not None
        pools.append(sorted(primary))
    return pools


def render(literal, sources, carriers, views, actual):
    charts = []
    for source, host, span, seen in zip(sources, carriers, READS, views):
        text = whole(source, host)
        bindings = binding(text[16 + span.start:16 + span.stop], seen)
        assert bindings is not None
        loose_types = [slot for slot in literal.slot_codes if slot not in bindings]
        loose_labels = sorted(set(range(len(literal.slot_codes))) - set(bindings.values()))
        bindings.update(zip(loose_types, loose_labels))
        charts.append({
            "carrier": host, "body_glyphs": [bindings[code] for code in text],
            "chart_in_inventory_order": [bindings[code] for code in literal.slot_codes],
        })
    assert literal.audit(sources, charts, views) == actual
    return charts


def verify_carriers_for_candidate(menu, literal, sources, home):
    if home is not None:
        carriers = tuple(item.text for item in home)
        assert distinct_homes(carriers)
        assert all(clean(whole(text, carrier)) for text, carrier in zip(sources, carriers))
        return carriers
    exhaustive = [[host for host in sorted(literal.early) if clean(whole(text, host))]
                  for text in sources]
    assert not any(distinct_homes(triple) for triple in product(*exhaustive))
    return None


def evaluate(catalog, views, actual, hidden, generating_views):
    before, after = Counter(), Counter()
    distinct_signatures = Counter()
    owners = catalog.menu.legal
    code = catalog.literal.codes
    menus = possibilities(catalog, views)
    old_shared = set(menus[0]).intersection(*menus[1:])
    shared = [text for text in old_shared if owners[text] not in hidden]
    first_witness = {}
    summary = Counter(panel_queries=1, baseline_shared_sole=len(shared) == 1)
    for sources in product(*menus):
        summary["three_role_products"] += 1
        homes = catalog.menu.hosts.assign(sources)
        legal = verify_carriers_for_candidate(catalog.menu, catalog.literal, sources, homes)
        if legal is None:
            continue
        bits = direct_mask(code[sources[0]], code[sources[2]])
        distinct_signatures[bits] += 1
        labels = classes(sources)
        for category in labels:
            before[category] += 1
            if bits == actual:
                after[category] += 1
                first_witness.setdefault(category, (sources, legal))
    assert actual in distinct_signatures
    summary["exactly_one_possible_signature"] += len(distinct_signatures) == 1
    summary["several_possible_signatures"] += len(distinct_signatures) > 1
    summary["compatible_legal_triples"] += sum(distinct_signatures.values())
    summary["compatible_legal_triples_with_real_bits"] += distinct_signatures[actual]
    if len(shared) == 1:
        for label in CLASSES:
            summary[f"{label}_exists_before"] += before[label] > 0
            summary[f"{label}_exists_after"] += after[label] > 0
    answers = {}
    if first_witness:
        for label, (sources, homes) in first_witness.items():
            answers[label] = {"sources": sources, "tapes": render(
                catalog.literal, sources, homes, generating_views(), actual,
            )}
    return summary, len(distinct_signatures), before, after, answers


def do_packets(language, cat, receipt, file):
    pktfile = OUT / f"packets_{language}.json"
    assert fingerprint(pktfile) == read(RESULTS / f"seal_{language}.json")["packets"]
    packets = read(pktfile)
    totals, widths, capped = {}, {}, []
    for name, result in receipt["cases"].items():
        packet = packets[name]
        arm = result["arm"]
        counts = totals.setdefault(arm, Counter())
        try:
            with budget(CPU_CAP):
                stats, n, before, after, answers = evaluate(
                    cat, packet["views"], packet["actual"], set(packet["excluded"]), lambda: packet["views"],
                )
        except Capped:
            capped.append(name)
            continue
        assert stats["baseline_shared_sole"] == (len(result["candidate_sets"]["zero"]) == 1)
        counts.update(stats)
        widths.setdefault(arm, Counter())[n] += 1
        if answers:
            file.write(json.dumps({"packet": name, "arm": arm, "before": before, "after": after,
                                   "witnesses": answers}, ensure_ascii=False, sort_keys=True) + "\n")
    return totals, widths, capped


def do_heldout(language, catalog, prior, reserved, file):
    rng = random.Random(SEEDS[language] + 10)
    menu = catalog.menu
    starts = [row for row in menu.long if row.rune >= 26 and row.word == 0 and row.text in menu.legal
              and not overlaps_roster(row, (*prior, *reserved))]
    assert len(starts) == read(RESULTS / f"census_{language}.json")["candidates"]
    totals, widths = Counter(), Counter()
    capped = []
    for truth in starts:
        local = catalog.literal.windows[truth.text]
        bits = catalog.reference[truth.text][0]
        selected = []

        def actual_panel():
            if not selected:
                sources = (truth.text,) * 3
                hosts = menu.hosts.assign(sources)
                roles = encode(sources, hosts, tuple(chart(menu.alphabet, rng) for _ in READS))
                selected.extend(observation(roles))
                assert catalog.literal.audit(sources, roles, selected) == bits
            return selected

        try:
            with budget(CPU_CAP):
                stats, n, before, after, answers = evaluate(catalog, local, bits, set(), actual_panel)
        except Capped:
            capped.append((truth.rune, truth.offset))
            continue
        totals.update(stats)
        widths[n] += 1
        if answers:
            file.write(json.dumps({"truth": vars(truth), "before": before, "after": after,
                                   "witnesses": answers}, ensure_ascii=False, sort_keys=True) + "\n")
    return totals, widths, capped


def run(language):
    begun, cpu = clock(), time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    catalog = Catalog(menu, Literal(language, menu), prior)
    grading = read(RESULTS / f"primary_{language}.json")
    answers = OUT / f"answers_{language}.json"
    assert fingerprint(answers) == grading["answers_digest"]
    reserved = tuple(Placement(**row["truth"]) for row in read(answers)["answers"].values())
    evidence = OUT / f"inferred_witnesses_{language}.jsonl"
    with evidence.open("w", encoding="utf-8") as file:
        primary, by_arm, primary_caps = do_packets(language, catalog, grading, file)
        heldout, signatures, heldout_caps = do_heldout(language, catalog, prior, reserved, file)
    report = {
        "language": language, "start": begun, "end": clock(), "process_cpu_seconds": time.process_time() - cpu,
        "inputs": inputs, "witnesses": fingerprint(evidence), "heldout": heldout,
        "heldout_signature_counts": signatures, "heldout_capped": heldout_caps,
        "primary": primary, "primary_signature_counts": by_arm, "primary_capped": primary_caps,
        "seed_for_heldout_witness_charts": SEEDS[language] + 10,
        "protocol": fingerprint(OUT / "protocol_followup_10.md"),
    }
    write(RESULTS / f"inferred_{language}.json", report)
    print(language, report["heldout"], report["heldout_signature_counts"], report["process_cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)
