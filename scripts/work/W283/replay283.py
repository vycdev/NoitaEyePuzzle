"""Rebuild the two-way menus and independently replay sealed W283 calls."""

import argparse
import time
from collections import Counter

from primary283 import (
    ANCHORS, ARMS, CASES, CONDITION, CPU_CAP, OUT, READS, RESULTS, ROOT, SEEDS,
    SETTINGS, W012, Capped, Menu, budget, clock, fingerprint, limits, read, write,
)
from audit import audit_menu

RANK = {letter: n for n, letter in enumerate(W012.ALPHABET)}


def codes(text):
    """Direct integer tags from the two actual preceding characters."""
    ranks = [0, 0, *(RANK[letter] for letter in text)]
    return tuple(3 * item + (recent + 2 * older) % 3
                 for older, recent, item in zip(ranks, ranks[1:], ranks[2:]))


def clean(types):
    return all(a != b for a, b in zip(types, types[1:]))


def whole(source, host):
    return codes(host[:16] + source + host[16:])


def binding(wanted, observed):
    forward, reverse = {}, {}
    for symbol, label in zip(wanted, observed):
        if forward.setdefault(symbol, label) != label:
            return None
        if reverse.setdefault(label, symbol) != symbol:
            return None
    return forward


def chart_slot_codes(slots):
    return tuple(3 * RANK[letter] + history for letter, history in slots)


def chart_inverse(packet, slot_codes):
    chart = packet["chart_in_inventory_order"]
    assert sorted(chart) == list(range(len(slot_codes)))
    return dict(zip(chart, slot_codes))


def direct_mask(left, third, pairs=ANCHORS):
    flags = 0
    for n, (i, j) in enumerate(pairs):
        if left[i] == third[j]:
            flags |= 1 << n
    return flags


def distinct_homes(homes):
    return len(set(x[14:16] for x in homes)) == len(set(x[16:] for x in homes)) == len(homes)


def matching_three(legal):
    """Return three edges of a bipartite matching or certify that none exist."""
    graph = {}
    for host in legal:
        graph.setdefault(host[14:16], {}).setdefault(host[16:], host)
    chosen = {}

    def augment(prefix, seen):
        for suffix, host in graph[prefix].items():
            if suffix in seen:
                continue
            seen.add(suffix)
            if suffix not in chosen or augment(chosen[suffix][14:16], seen):
                chosen[suffix] = host
                return True
        return False

    for prefix in graph:
        augment(prefix, set())
        if len(chosen) == 3:
            return tuple(chosen.values())
    return ()


class Literal:
    def __init__(self, language, menu):
        short, alphabet = audit_menu(language, ROOT / W012.CORPORA[language])
        assert short == menu.short and alphabet == set(menu.alphabet)
        self.early = {host for host in dict.fromkeys(row.text for row in short if row.rune <= 25)}
        ordered_hosts = tuple(dict.fromkeys(row.text for row in short if row.rune <= 25))
        use = [host for host in ordered_hosts
               if clean(codes(host[:16])) and clean(codes(host[16:])[2:])]
        self.codes, self.homes = {}, {}
        self.slot_codes = chart_slot_codes(menu.slots)
        self.counts = Counter(short_starts=len(short), long_starts=len(menu.long))
        for text in menu.index.occurrences:
            typed = codes(text)
            if not clean(typed[2:]):
                self.counts["intrinsic_doubles"] += 1
                continue
            legal, greedy = [], []
            for host in use:
                self.counts["whole_carrier_trials"] += 1
                if clean(whole(text, host)):
                    legal.append(host)
                    if distinct_homes((*greedy, host)):
                        greedy.append(host)
                        if len(greedy) == 3:
                            break
            if len(greedy) < 3:
                self.counts["all_carriers_exhausted"] += 1
                greedy = matching_three(legal)
            if greedy:
                self.codes[text] = typed
                self.homes[text] = greedy
        assert tuple(self.codes) == tuple(menu.legal)
        self.windows = {text: tuple(seq[span] for span in READS) for text, seq in self.codes.items()}

    def query(self, packet, menu):
        excluded = set(packet["excluded"])
        baseline = []
        for text, candidate in self.windows.items():
            if all(binding(typed, seen) is not None
                   for typed, seen in zip(candidate, packet["views"])):
                if menu.legal[text] not in excluded:
                    codes_for_text = self.codes[text]
                    baseline.append((text, direct_mask(codes_for_text, codes_for_text)))
        return {key: sorted(text for text, bits in baseline if bits & subset == value)
                for key, (subset, value) in zip(SETTINGS, limits(packet))}

    def audit(self, texts, bodies, views, pairs=ANCHORS):
        assert distinct_homes([body["carrier"] for body in bodies])
        decoded = []
        for text, packet, seen, span in zip(texts, bodies, views, READS):
            host = packet["carrier"]
            inverse = chart_inverse(packet, self.slot_codes)
            glyphs = packet["body_glyphs"]
            assert host in self.early and len(glyphs) == 72 and clean(glyphs)
            actual = tuple(inverse[label] for label in glyphs)
            assert tuple(glyphs[16 + span.start:16 + span.stop]) == tuple(seen)
            assert actual == whole(text, host)
            decoded.append(actual[16:56])
        return direct_mask(decoded[0], decoded[2], pairs)

    def render(self, text, views):
        """Complete each partial label map and encrypt all 72 cells independently."""
        bodies = []
        for span, host, seen in zip(READS, self.homes[text], views):
            typed = whole(text, host)
            names = binding(typed[16 + span.start:16 + span.stop], seen)
            assert names is not None
            open_types = [code for code in self.slot_codes if code not in names]
            free_labels = sorted(set(range(len(self.slot_codes))) - set(names.values()))
            names.update(zip(open_types, free_labels))
            bodies.append({
                "carrier": host, "chart_in_inventory_order": [names[code] for code in self.slot_codes],
                "body_glyphs": [names[code] for code in typed],
            })
        return bodies


def bit_columns(count, value):
    for i, pair in enumerate(ANCHORS):
        count[f"{pair[0]}:{pair[1]}:{(value >> i) & 1}"] += 1
    count["true"] += value.bit_count() if hasattr(value, "bit_count") else bin(value).count("1")
    count["false"] += len(ANCHORS) - bin(value).count("1")


def tally(count, arm, answers, truth):
    base = answers["zero"]
    for setting, found in answers.items():
        target = count[arm][setting]
        target["complete"] += 1
        target["truth_in_list"] += truth in found
        target["correct_sole_truth"] += arm == "copy" and found == [truth]
        target["empty"] += len(found) == 0
        target["multiple"] += len(found) > 1
        target["singletons"] += len(found) == 1
        target["false_singletons"] += len(found) == 1 and (arm != "copy" or found != [truth])
        target["different_list_from_zero"] += found != base
        target["removed_baseline_singletons"] += len(base) == 1 and not found
        target["new_singletons"] += len(base) > 1 and len(found) == 1


def grade(language):
    start = clock()
    t0 = time.process_time()
    for edition in SEEDS:
        edition_seal = read(RESULTS / f"seal_{edition}.json")
        for key, prefix in (("packets", "packets"), ("candidate_sets", "candidate_sets")):
            assert fingerprint(OUT / f"{prefix}_{edition}.json") == edition_seal[key]
    seal = read(RESULTS / f"seal_{language}.json")
    assert seal["protocol"] == fingerprint(OUT / "protocol_primary.md")
    file_manifest = OUT / f"answers_{language}.json"
    manifest = read(file_manifest)
    cases = read(OUT / f"packets_{language}.json")
    results = read(OUT / f"candidate_sets_{language}.json")
    menu = Menu(language)
    literal = Literal(language, menu)
    locations = {(row.rune, row.offset): vars(row) for row in menu.long}
    aggregate = {arm: {setting: Counter() for setting in SETTINGS} for arm in ARMS}
    bits = {arm: Counter() for arm in ARMS}
    permuted = {arm: Counter() for arm in ARMS}
    counts = Counter()
    witnesses, decisions, timing = {}, {}, {}
    setup = time.process_time() - t0
    for number, answer in manifest["answers"].items():
        started = time.process_time()
        truth, donor = answer["truth"], answer["donor"]
        truth_text, donor_text = truth["text"], donor["text"]
        for row in (truth, donor):
            assert row == locations[row["rune"], row["offset"]]
        original, substitution = literal.codes[truth_text], literal.codes[donor_text]
        assert donor["rune"] != truth["rune"] and truth_text[CONDITION] != donor_text[CONDITION]
        assert binding(original[CONDITION], substitution[CONDITION]) is not None
        output = [(arm, key, cases[key], results[key]) for arm, key in answer["ids"].items()]
        if any(result is None for _, _, _, result in output):
            counts["score_unknown"] += 1
            continue
        prior_cpu = manifest["trials"][number]["seconds"] + seal["ticket_cpu_seconds"][number]
        ticket_witnesses, ticket_decisions = {}, {}
        try:
            with budget(CPU_CAP - prior_cpu):
                for arm, key, packet, result in output:
                    selected = literal.query(packet, menu)
                    assert selected == result, (key, selected, result)
                    if arm == "removed":
                        hidden = {menu.legal[text] for text in literal.codes
                                  if text == truth_text or all(row.rune == truth["rune"]
                                                              for row in menu.index.occurrences[text])}
                        assert set(packet["excluded"]) == hidden
                    else:
                        assert not packet["excluded"]
                    generating = answer["replaced" if arm == "donor" else "intact"]
                    third = donor_text if arm == "donor" else truth_text
                    genuine_bits = literal.audit((truth_text, truth_text, third), generating, packet["views"])
                    assert genuine_bits == packet["actual"]
                    models = {item for chosen in result.values() if len(chosen) == 1 for item in chosen}
                    if arm == "copy" and any(truth_text in chosen for chosen in result.values()):
                        models.add(truth_text)
                    bindings = {}
                    for text in sorted(models):
                        made = literal.render(text, packet["views"])
                        elected_bits = literal.audit((text,) * 3, made, packet["views"])
                        for setting, (subset, value) in zip(SETTINGS, limits(packet)):
                            if text in result[setting]:
                                assert elected_bits & subset == value
                        bindings[text] = made
                    ticket_witnesses[key] = {"generating": generating, "selected": bindings}
                    ticket_decisions[key] = {
                        "ticket": int(number), "arm": arm, "candidate_sets": result,
                        "actual": genuine_bits, "permuted": packet["permuted"],
                        "truth": truth_text, "third": third,
                    }
        except Capped:
            counts["audit_unknown"] += 1
            continue
        counts["literal_queries"] += len(output)
        counts["independent_source_tests"] += len(output) * len(literal.codes)
        counts["generating_body_replays"] += 3 * len(output)
        counts["selected_body_replays"] += 3 * sum(len(item["selected"]) for item in ticket_witnesses.values())
        for row in ticket_decisions.values():
            arm = row["arm"]
            tally(aggregate, arm, row["candidate_sets"], truth_text)
            bit_columns(bits[arm], row["actual"])
            bit_columns(permuted[arm], row["permuted"])
        decisions.update(ticket_decisions)
        witnesses.update(ticket_witnesses)
        timing[number] = prior_cpu + time.process_time() - started
    assert counts["audit_unknown"] or counts["score_unknown"] or bits == permuted
    write(OUT / f"witnesses_{language}.json", witnesses)
    enough = (len(decisions) == CASES * len(ARMS)
              and aggregate["copy"]["six"]["correct_sole_truth"] >= 18
              and aggregate["copy"]["six"]["truth_in_list"] == CASES
              and all(aggregate[arm]["six"]["false_singletons"] <= 2 for arm in ARMS[1:]))
    report = {
        "language": language, "start": start, "end": clock(), "local_thresholds_met": enough,
        "selected_start_count": len(manifest["answers"]), "source_queue": manifest["source_queue"],
        "trials": manifest["trials"], "actual_bits": bits, "permuted_bits": permuted,
        "aggregate": aggregate, "cases": decisions, "audit_counts": counts,
        "literal_menu_counts": literal.counts, "answers_digest": fingerprint(file_manifest),
        "full_certificates": fingerprint(OUT / f"witnesses_{language}.json"),
        "setup_cpu_seconds": setup, "paired_ticket_cpu_seconds": timing,
    }
    write(RESULTS / f"primary_{language}.json", report)
    print(language, aggregate, bits, counts, flush=True)


def combine():
    reports = [read(RESULTS / f"primary_{lang}.json") for lang in SEEDS]
    baseline = sum(report["aggregate"][arm]["zero"]["false_singletons"]
                   for arm in ARMS[1:] for report in reports)
    removed = sum(report["aggregate"][arm]["six"]["removed_baseline_singletons"]
                  for arm in ARMS[1:] for report in reports)
    report = {
        "completed": clock(), "qualified_baseline_false_singletons": baseline,
        "eliminated_at_six": removed,
        "passed": all(item["local_thresholds_met"] for item in reports)
        and baseline >= 8 and 4 * removed >= 3 * baseline,
    }
    write(RESULTS / "decision.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=(*SEEDS, "combine"))
    key = parser.parse_args().language
    combine() if key == "combine" else grade(key)
