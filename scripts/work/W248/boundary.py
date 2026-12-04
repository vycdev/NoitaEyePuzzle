"""Audit alternate continuations, mixed body lengths and complete 40-cell disclosure."""

import argparse
import time
from collections import Counter, defaultdict
from itertools import product

from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, Placement, bind_replay, body,
    compatible_hosts, corpus, direct_types, finish_chart, induced_bijection, inventory,
    load, no_double, observe, pattern, physical, representative_hosts, write,
)

WHOLE = slice(0, 40)
RANK = {letter: n for n, letter in enumerate(W012.ALPHABET)}


def verify_body(text, packet, slots):
    """Decode the saved chart, then independently check every plaintext and tag."""
    names = packet["chart_in_inventory_order"]
    assert sorted(names) == list(range(len(slots)))
    inverse = dict(zip(names, slots))
    glyphs = packet["body_glyphs"]
    expected = body(text, packet["carrier"])
    decoded = [inverse[glyph] for glyph in glyphs]
    assert len(decoded) == len(expected)
    assert "".join(letter for letter, _ in decoded) == expected
    rank_history = [0, 0] + [RANK[letter] for letter in expected]
    assert [tag for _, tag in decoded] == [
        (before + 2 * older) % 3 for older, before in zip(rank_history, rank_history[1:-1])
    ]
    assert no_double(glyphs)
    return len(glyphs)


def verify_primary(report, slots, early_text):
    counts = Counter()

    def check(packets, source_texts, observed, spans, schedule):
        assert len({packet["carrier"][14:16] for packet in packets}) == len(packets)
        assert len({packet["carrier"][16:] for packet in packets}) == len(packets)
        for packet, source, window, span in zip(packets, source_texts, observed, spans):
            assert packet["carrier"] in early_text
            assert observe(packet["body_glyphs"], span) == tuple(window)
            counts[schedule] += 1
            counts["decoded_cells"] += verify_body(source, packet, slots)

    for case in report["fresh"]["cases"]:
        observed = case["observations"]
        packets = case["bodies"]
        check(packets, (case["source"]["text"],) * 3, (*observed["pair"], observed["flank"]),
              (LEFT, RIGHT, FLANK), "fresh_bodies")
        for key, span, shift in (("repeat", RIGHT, 0), ("shifted_repeat", RIGHT, 1),
                                 ("shifted_flank", FLANK, 1)):
            assert observe(packets[2]["body_glyphs"], span, shift) == tuple(observed[key])
    for case in report["stress_cases"]:
        base = case["first_two_observations"]
        if case["third_body"]:
            check((*case["first_two_replays"], case["third_body"]), (case["extended_truth"]["text"],) * 3,
                  (*base, case["third_observations"]["flank"]), (LEFT, RIGHT, FLANK), "stress_genuine_bodies")
        for alias in case["aliases"]:
            for option in alias["assignments"]:
                text = tuple(row["text"] for row in alias["extension"])
                for setting, span in (("repeat", RIGHT), ("flank", FLANK)):
                    new = option[setting]
                    if new is not None:
                        check((*option["old_role_bodies"], new), (*text, option["third_source"]),
                              (*base, case["third_observations"][setting]),
                              (LEFT, RIGHT, span), "stress_alternate_bodies")
    return counts


def alternate_continuations(case, alias, by_prefix, hosts, slots):
    choices = by_prefix[alias["old_sources"][0]["text"]]
    report = {
        "recorded_alias": alias["old_sources"][0], "prefix_continuations": len(choices),
        "old_complete_32": alias["old_complete_32"], "legal": [], "flank": [], "repeat": [],
    }
    if case["third_body"] is None:
        return report
    base = case["first_two_observations"]
    assert alias["relation"] == "same_source_alternative"
    for text in choices:
        carriers = hosts.assign((text,) * 3)
        if carriers is None:
            continue
        fixed = tuple(bind_replay(text, host, cells, span, slots)
                      for host, cells, span in zip(carriers, base, (LEFT, RIGHT)))
        assert all(fixed)
        report["legal"].append(text)
        for label, span in (("flank", FLANK), ("repeat", RIGHT)):
            observed = case["third_observations"][label]
            witness = bind_replay(text, carriers[2], observed, span, slots)
            if witness is not None:
                report[label].append(text)
                if label == "flank" and "first_witness" not in report:
                    report["first_witness"] = [*fixed, witness]
    return report


def alternate_sources(case, alias, index, hosts, slots):
    first_two = tuple(Placement(**row) for row in alias["old_sources"])
    readings = case["first_two_observations"]
    result = {"old_sources": alias["old_sources"], "new_third_observation": False,
              "named_legal": [], "named_flank": [], "named_repeat": [], "free_count": 0}
    if case["third_body"] is None or not alias["in_rune"]:
        return result
    old = case["truth"]["text"]
    genuine = case["extended_truth"]["text"]
    truth = hosts.assign((old, old, genuine))
    assert truth is not None
    own = [bind_replay(old, host, observed, span, slots)
           for host, observed, span in zip(truth, readings, (LEFT, RIGHT))]
    assert all(own)
    result["new_third_observation"] = True
    new = case["third_observations"]
    two_texts = tuple(row.text for row in first_two)
    extensions = {row["text"] for row in alias["extension"]}
    for text in sorted(extensions):
        carriers = hosts.assign((*two_texts, text))
        if carriers is None:
            continue
        result["named_legal"].append(text)
        views = tuple(bind_replay(item, host, observed, span, slots)
                      for item, host, observed, span in zip(two_texts, carriers, readings, (LEFT, RIGHT)))
        assert all(views)
        for label, span in (("flank", FLANK), ("repeat", RIGHT)):
            third = bind_replay(text, carriers[2], new[label], span, slots)
            if third is not None:
                result[f"named_{label}"].append(text)
                result.setdefault(f"named_{label}_witness", [*views, third])
    third_matches = index.indexes[2].get(pattern(new["flank"]), set())
    typed_donors = tuple(text for text in index.legal
                         if induced_bijection(direct_types(text)[FLANK], new["flank"]) is not None)
    assert third_matches == set(typed_donors)
    for donor in typed_donors:
        if donor == genuine or donor in extensions:
            continue
        location = next((p for p in index.occurrences[donor]
                         if all(p.rune != q.rune or p.offset >= q.offset + 32
                                or p.offset + 40 <= q.offset for q in first_two)), None)
        if location is None:
            continue
        carriers = hosts.assign((*two_texts, donor))
        if carriers is None:
            continue
        replay = tuple(bind_replay(text, host, observed, span, slots) for text, host, observed, span in
                       zip((*two_texts, donor), carriers, (*readings, new["flank"]), (LEFT, RIGHT, FLANK)))
        assert all(replay)
        result["free_count"] += 1
        result.setdefault("free_witness", {"source": location.__dict__, "bodies": replay})
    return result


def whole_prediction(text, history):
    older, before = history
    return ((text[0], (before + 2 * older) % 3),
            (text[1], (RANK[text[0]] + 2 * before) % 3), *direct_types(text)[2:])


def whole_role(text, observed, hosts, carrier_texts):
    allowed = {history for history in product(range(3), repeat=2)
               if induced_bijection(whole_prediction(text, history), observed) is not None}
    fast = [host for host in hosts.candidates(text)
            if tuple(RANK[c] % 3 for c in host.final_two) in allowed]
    actual = []
    for host in carrier_texts:
        types = direct_types(body(text, host))
        if no_double(types) and induced_bijection(types[16:56], observed) is not None:
            actual.append(host)
    assert [host.text for host in fast] == actual
    postwarm = direct_types(text)[2:]
    actual_warm_independent = tuple(observed[2:])
    postwarm_discrepancy = next(
        ((i + 2, j + 2) for j in range(len(postwarm)) for i in range(j)
         if (postwarm[i] == postwarm[j]) != (actual_warm_independent[i] == actual_warm_independent[j])),
        None,
    )
    return representative_hosts(fast)[0], {"eligible_histories": sorted(allowed), "carriers": len(fast),
                                           "postwarm_equality_conflict": postwarm_discrepancy}


def complete_disclosure(case, alias, hosts, carrier_texts, slots):
    actual = (*case["first_two_replays"], case["third_body"])
    observed = tuple(observe(packet["body_glyphs"], WHOLE) for packet in actual)
    competitor = alias["extension"][0]["text"]
    assert alias["relation"] == "same_source_alternative"
    roles = tuple(whole_role(competitor, view, hosts, carrier_texts) for view in observed)
    legal = tuple(pool for pool, _ in roles)
    retrieved = next((group for group in product(*legal) if compatible_hosts(group)), None)
    witnesses = []
    if retrieved is not None:
        for host, view in zip(retrieved, observed):
            partial = induced_bijection(direct_types(body(competitor, host.text))[16:56], view)
            assert partial is not None
            packet = physical(competitor, host.text, finish_chart(slots, partial))
            assert observe(packet["body_glyphs"], WHOLE) == view
            verify_body(competitor, packet, slots)
            witnesses.append(packet)
    first_role_conflicts = []
    for i, types in enumerate(direct_types(body(competitor, host["carrier"]))[16:56]
                              for host in actual):
        # This is explanatory only for the actual fixed carriers.
        conflict = next(((a, b) for b in range(40) for a in range(b)
                         if (types[a] == types[b]) != (observed[i][a] == observed[i][b])), None)
        first_role_conflicts.append(conflict)
    return {"rival": competitor, "full_observations": observed,
            "accepted": bool(witnesses), "roles": [profile for _, profile in roles],
            "same_carrier_first_conflicts": first_role_conflicts, "witnesses": witnesses}


def count_continuation(cases):
    stats = Counter()
    for trial in cases:
        for name in ("legal", "repeat", "flank"):
            stats[f"has_{name}"] += bool(trial[name])
            if trial["old_complete_32"]:
                stats[f"complete32_has_{name}"] += bool(trial[name])
        stats["multiple_continuations"] += trial["prefix_continuations"] > 1
    return stats


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    early = [row for row in short if row.rune <= 25]
    hosts = Carriers(early)
    index = Index(long, hosts)
    slots = inventory(alphabet)
    original_carriers = tuple(dict.fromkeys(row.text for row in early))
    audits = verify_primary(old, slots, set(original_carriers))
    by_prefix = defaultdict(dict)
    for row in long:
        by_prefix[row.text[:32]].setdefault(row.text, row)
    results, counters = [], Counter()
    for case in old["stress_cases"]:
        continuation = []
        mixed = []
        whole = []
        for alias in case["aliases"]:
            if alias["relation"] == "same_source_alternative":
                continuation.append(alternate_continuations(case, alias, by_prefix, hosts, slots))
            else:
                mixed.append(alternate_sources(case, alias, index, hosts, slots))
            if alias["flank"]:
                exposed = complete_disclosure(case, alias, hosts, original_carriers, slots)
                whole.append(exposed)
                counters["full_sets"] += 1
                counters["full_kept"] += exposed["accepted"]
                counters["whole_direct_body_trials"] += 3 * len(original_carriers)
        counters.update(count_continuation(continuation))
        for test in mixed:
            for field in ("new_third_observation", "named_legal", "named_flank", "named_repeat", "free_count"):
                counters[f"different_{field}"] += bool(test[field])
        results.append({"truth": case["extended_truth"], "continuations": continuation,
                        "mixed": mixed, "all40": whole})
    assert counters["full_sets"] == old["stress_counts"]["all"]["flank_retained"]
    report = {"language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
              "seconds": time.perf_counter() - clock, "counts": counters, "audits": audits, "cases": results}
    write(f"boundary_{language}.json", report)
    print(language, counters, audits, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
