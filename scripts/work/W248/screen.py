"""Fixed two-versus-three-view comparison for W248. Run separately by edition."""

import argparse
import random
import time
from collections import Counter

from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, Placement, bind_replay, brute_fresh,
    coordinate, corpus, encode_copies, inventory, load, observe, overlaps, physical, tagged, write,
)
from extend import Catalog, CleanCarriers, strict_sources
from full_source import rivals_from_views


def receipt_inputs(language, inputs):
    primary = load("results/work/W099/primary.json", inputs)
    registration = load("results/work/W099/registration.json", inputs)
    names = ("census", "full_source", "extension", "stress_census")
    references = {
        name: load(f"results/work/W114/{name}_{language}.json", inputs) for name in names
    }
    for path in (
        W012.CORPORA[language],
        f"results/work/W114/census_{language}.json",
        f"results/work/W114/stress_census_{language}.json",
    ):
        assert inputs[path] == references["full_source"]["inputs"][path]
    for prior in (primary, registration, references["extension"]):
        assert inputs[W012.CORPORA[language]] == prior["inputs"][W012.CORPORA[language]]
    return references, primary["editions"][language], registration["editions"][language]


def enroll(short, long, index, sources, seed):
    references, primary, registration = sources
    known = [row for row in short if row.rune >= 26 and row.word == 0]
    primary_rows = [Placement(**row["source"]) for row in primary["cases"]]
    registry = {(row["rune"], row["line"], row["source"]) for row in registration["cases"]
                if row["cohort"] == "fresh" and row["arm"] == "copy"}
    registration_rows = [row for row in known if (row.rune, row.line, row.text) in registry]
    extension_rows = [Placement(**row["truth"]) for row in references["extension"]["fresh"]["cases"]]
    assert len(primary_rows) == len(registration_rows) == len(extension_rows) == 24
    earlier = primary_rows + registration_rows + extension_rows
    old_texts = {row.text for row in earlier}
    strict = {coordinate(row) for row in strict_sources(known)}
    contested = {(case["truth"]["rune"], case["truth"]["offset"])
                 for case in references["stress_census"]["contested"]}
    later = [row for row in long if row.rune >= 26 and row.word == 0]
    random.Random(seed).shuffle(later)
    selected = []
    counts = Counter(later_half_word0_starts=len(later))
    legal = set(index.legal)
    for row in later:
        counts["scanned"] += 1
        if coordinate(row) in strict | contested:
            counts["stress"] += 1
        elif row.text[:32] in old_texts or any(overlaps(row, old) for old in earlier):
            counts["previous_draw"] += 1
        elif any(row.text == old.text or overlaps(row, old) for old in selected):
            counts["new_draw_overlap"] += 1
        elif row.text not in legal:
            counts["unclean"] += 1
        else:
            selected.append(row)
            if len(selected) == 24:
                break
    return selected, counts


def summarize(arms, truth):
    return {arm: {setting: {
        "count": len(candidates),
        "has_truth": truth in candidates,
        "singleton": next(iter(candidates)) if len(candidates) == 1 else None,
    } for setting, candidates in result.items()} for arm, result in arms.items()}


def fresh(short, long, index, hosts, alphabet, sources, language):
    seed = {"EN": 248001, "FI": 248101}[language]
    selected, roster = enroll(short, long, index, sources, seed)
    rng = random.Random(seed + 1)
    records = []
    tally = {arm: {setting: Counter(nonempty=0, singleton=0, truth=0, correct_singleton=0)
                   for setting in ("pair", "repeat", "flank")}
             for arm in ("truth", "removed", "shifted")}
    audit_cells = Counter()
    for case, truth in enumerate(selected, 1):
        strings = (truth.text,) * 3
        carriers = hosts.assign(strings)
        bodies = encode_copies(strings, carriers, alphabet, rng)
        glyphs = tuple(entry["body_glyphs"] for entry in bodies)
        pair = observe(glyphs[0], LEFT), observe(glyphs[1], RIGHT)
        flank, repeat = (observe(glyphs[2], span) for span in (FLANK, RIGHT))
        shifted, shifted_repeat = (observe(glyphs[2], span, 1) for span in (FLANK, RIGHT))
        truth_views = index.select(pair, flank, repeat)
        assert truth_views["pair"] == truth_views["repeat"]
        arms = {
            "truth": truth_views,
            "removed": {setting: index.outside_rune(result, truth)
                        for setting, result in truth_views.items()},
            "shifted": index.select(pair, shifted, shifted_repeat),
        }
        if case in (1, 7, 13, 19):
            assert arms == brute_fresh(index, truth, pair, flank, repeat, shifted, shifted_repeat)
            audit_cells["full_menu_scans"] += 1
            audit_cells["direct_sources"] += len(index.legal)
        grades = summarize(arms, truth.text)
        for arm, settings in grades.items():
            for setting, verdict in settings.items():
                counter = tally[arm][setting]
                counter["nonempty"] += verdict["count"] > 0
                counter["singleton"] += verdict["count"] == 1
                counter["truth"] += verdict["has_truth"]
                counter["correct_singleton"] += verdict["singleton"] == truth.text
        records.append({
            "case": case, "source": truth.__dict__, "bodies": bodies, "grades": grades,
            "observations": {"pair": pair, "flank": flank, "repeat": repeat,
                             "shifted_flank": shifted, "shifted_repeat": shifted_repeat},
        })
    return {
        "cases": records, "counts": tally, "roster": roster, "audits": audit_cells,
        "seeds": {"sources": seed, "charts": seed + 1},
    }


def reproduce_census(short, prior, source32, early):
    """Recover every W114 extended alias and check the counts at their old boundary."""
    catalog = Catalog(short)
    support = CleanCarriers(early)
    stress = {(row["truth"]["rune"], row["truth"]["offset"]): row["survivors"]["both"]
              for row in prior["stress_census"]["contested"]}
    receipts = {coordinate(Placement(**row["truth"])): row for row in source32["cases"]}
    checks = Counter()
    held = []
    for truth in short:
        if truth.rune < 26 or truth.word or support.pair(truth.text, truth.text) is None:
            continue
        checks["old_clean_truths"] += 1
        stream = tagged(truth.text)
        views = catalog.views(tuple(stream[span] for span in (slice(2, 28), slice(6, 30), LEFT, RIGHT)))
        assert views[2] <= views[3]
        same = views[2] - {truth.text}
        different = tuple(rivals_from_views(views, truth, catalog, support))
        key = coordinate(truth)
        assert len(different) == stress.get(key, 0)
        if not (same or different):
            assert key not in receipts
            continue
        historical = receipts.pop(key)
        assert historical["truth"] == truth.__dict__
        alleles = historical["candidates"]
        recorded_same = {row["sources"][0]["text"] for row in alleles
                         if row["relation"] == "same_source_alternative"}
        recorded_different = {tuple(coordinate(Placement(**p)) for p in row["sources"])
                              for row in alleles if row["relation"] == "different_source"}
        assert same == recorded_same and len(same) + len(different) == len(alleles)
        assert {tuple(map(coordinate, pair)) for pair in different} == recorded_different
        checks["old_same_aliases"] += len(same)
        checks["old_different_aliases"] += len(different)
        checks["old_truths_with_same_aliases"] += bool(same)
        held.append(historical)
    assert not receipts
    census = prior["census"]
    assert checks["old_clean_truths"] == census["cohort_sizes"]["clean"]
    assert checks["old_truths_with_same_aliases"] == census["counts"]["clean"]["both"]["ambiguous"]
    summary = source32["summary"]
    assert checks["old_same_aliases"] == summary["same_source_alternative_before"]
    assert checks["old_different_aliases"] == summary["different_source_before"]
    return held, checks


def audit_archived(case, alternative, early_text, slots):
    """Replay the recorded 64-cell ciphertext and all its disclosed 32 source glyphs."""
    witness = alternative["witness"]
    if witness is None:
        assert alternative["carrier_assignments"] == 0
        return 0
    assert alternative["carrier_assignments"] > 0
    for offer, observed, source in zip(witness, case["observations"], alternative["sources"]):
        assert offer["source"] == source and offer["carrier"] in early_text
        assert len(slots) == len(offer["chart_in_inventory_order"])
        names = dict(zip(slots, offer["chart_in_inventory_order"]))
        packet = physical(source["text"], offer["carrier"], names)
        assert packet["body_glyphs"] == tuple(offer["body_glyphs"])
        assert observe(packet["body_glyphs"], slice(0, 32)) == tuple(observed)
    return len(witness)


def stress_case(history, by_location, hosts, alphabet, rng, early_text):
    truth = Placement(**history["truth"])
    old_by_role = tuple(tuple(glyphs[span]) for glyphs, span in zip(history["observations"], (LEFT, RIGHT)))
    extended_truth = by_location.get(coordinate(truth))
    truth_triple = None if extended_truth is None else hosts.assign((extended_truth.text,) * 3)
    slots = inventory(alphabet)
    if truth_triple is not None:
        # Keep the actual old disclosures. The third chart is drawn independently.
        copies = encode_copies((extended_truth.text,) * 3, truth_triple, alphabet, rng)
        old_replays = tuple(bind_replay(extended_truth.text, host, observed, span, slots)
                            for host, observed, span in zip(truth_triple, old_by_role, (LEFT, RIGHT)))
        assert all(old_replays)
        third = copies[2]
        new_by_span = {span_name: observe(third["body_glyphs"], span)
                       for span_name, span in (("repeat", RIGHT), ("flank", FLANK))}
    else:
        old_replays, third, new_by_span = None, None, {}
    cases = []
    for alternative in history["candidates"]:
        archived = audit_archived(history, alternative, early_text, slots)
        old_sources = tuple(Placement(**row) for row in alternative["sources"])
        extended = tuple(by_location.get(coordinate(row)) for row in old_sources)
        record = {"relation": alternative["relation"], "old_sources": alternative["sources"],
                  "old_complete_32": bool(archived), "archived_bodies_replayed": archived,
                  "extension": tuple(None if row is None else row.__dict__ for row in extended),
                  "in_rune": extended_truth is not None and all(row is not None for row in extended),
                  "replayable": False, "repeat": False, "flank": False, "assignments": []}
        if record["in_rune"]:
            sources = tuple(row.text for row in extended)
            blocked_overlap = record["relation"] == "different_source" and overlaps(*extended)
            record["different_source_40_overlap"] = blocked_overlap
            if truth_triple is not None and not blocked_overlap:
                for third_source in dict.fromkeys(sources):
                    terms = (*sources, third_source)
                    feasible = hosts.assign(terms)
                    if feasible is None:
                        continue
                    record["replayable"] = True
                    copies = tuple(bind_replay(text, host, observed, span, slots)
                                   for text, host, observed, span in
                                   zip(sources, feasible[:2], old_by_role, (LEFT, RIGHT)))
                    assert all(copies)
                    assignment = {
                        "third_source": third_source, "old_role_bodies": copies,
                        "third_carrier": feasible[2].text,
                    }
                    for setting, span in (("repeat", RIGHT), ("flank", FLANK)):
                        packet = bind_replay(third_source, feasible[2], new_by_span[setting], span, slots)
                        assignment[setting] = packet
                        record[setting] |= packet is not None
                    record["assignments"].append(assignment)
        cases.append(record)
    return {
        "truth": truth.__dict__, "extended_truth": None if extended_truth is None else extended_truth.__dict__,
        "first_two_observations": old_by_role, "first_two_replays": old_replays,
        "third_body": third, "third_observations": new_by_span, "aliases": cases,
    }


def summarize_stress(rows):
    by_kind = {}
    for kind in ("all", "different_source", "same_source_alternative", "complete_32"):
        stats = Counter(total=0, in_rune=0, new_overlap=0, replayable=0, repeat_retained=0, flank_retained=0)
        truth_starts, distinct = set(), set()
        for case in rows:
            for alias in case["aliases"]:
                if not (kind == "all" or kind == alias["relation"]
                        or kind == "complete_32" and alias["old_complete_32"]):
                    continue
                stats["total"] += 1
                stats["in_rune"] += alias["in_rune"]
                stats["new_overlap"] += alias.get("different_source_40_overlap", False)
                stats["replayable"] += alias["replayable"]
                stats["repeat_retained"] += alias["repeat"]
                stats["flank_retained"] += alias["flank"]
                if alias["replayable"]:
                    truth_starts.add((case["truth"]["rune"], case["truth"]["offset"]))
                    distinct.add(tuple(row["text"] for row in alias["extension"]))
        stats["replayable_truth_starts"] = len(truth_starts)
        stats["replayable_distinct_alternatives"] = len(distinct)
        by_kind[kind] = stats
    return by_kind


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    sources = receipt_inputs(language, inputs)
    references = sources[0]
    early = [row for row in short if row.rune <= 25]
    hosts = Carriers(early)
    index = Index(long, hosts)
    new = fresh(short, long, index, hosts, alphabet, sources, language)
    history, checks = reproduce_census(short, references, references["full_source"], early)
    starts = {coordinate(row): row for row in long}
    early_text = {host.text for host in hosts.early}
    seed = new["seeds"]["charts"] + 1
    rng = random.Random(seed)
    stress = [stress_case(case, starts, hosts, alphabet, rng, early_text) for case in history]
    aliases = summarize_stress(stress)
    tally = new["counts"]
    assert aliases["complete_32"]["total"] == (
        references["full_source"]["summary"]["same_source_alternative_after"]
        + references["full_source"]["summary"]["different_source_after"]
    )
    qualified = (len(new["cases"]) == 24 and new["audits"]["full_menu_scans"] == 4
                 and tally["truth"]["flank"]["truth"] >= 18
                 and tally["truth"]["flank"]["correct_singleton"] >= 12
                 and all(tally[arm]["flank"]["singleton"] <= 2 for arm in ("removed", "shifted"))
                 and aliases["all"]["replayable"] >= 8
                 and 4 * aliases["all"]["flank_retained"] <= aliases["all"]["replayable"])
    report = {
        "language": language, "start": begin, "finish": W012.utc(), "seconds": time.perf_counter() - clock,
        "inputs": inputs, "menus": {"starts": len(long), "strings": len(index.occurrences),
                                   "legal_strings": len(index.legal), **index.counts},
        "carrier_audits": hosts.counts, "fresh": new, "census_rebuild": checks,
        "stress_seed": seed, "stress_counts": aliases, "stress_cases": stress, "qualified": qualified,
    }
    write(f"screen_{language}.json", report)
    print(language, report["menus"], tally, aliases, qualified, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
