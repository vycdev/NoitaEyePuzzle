"""Check chart-free alphabet capacity over every start mask and matching."""

import argparse
from collections import Counter
from functools import reduce
from itertools import combinations
from operator import or_
from pathlib import Path
from random import Random
from time import perf_counter, process_time

import starts395
import wire395


DRIVER = starts395.DRIVER
BULK, RESULTS, NOTE = starts395.BULK, starts395.RESULTS, starts395.NOTE
CAP = 5.0
NAMESPACE = "W395|capacity"
DOSES = (0, 1, 2, 3)
CELL_COUNTS = (745, 1357, 1969, 2581)


def fast_supports(panels, period):
    support = [[0] * period for _ in panels]
    for bank, panel in zip(support, panels):
        for first, glyphs in panel:
            for j, glyph in enumerate(glyphs, first - 1):
                bank[j % period] |= 1 << glyph
    return support


def phase_supports(support, starts, period):
    return [reduce(or_, (bank[(phase - start) % period] for bank, start in zip(support, starts)))
            for phase in range(period)]


def independent_supports(panels, period):
    return [[{cells[j] for first, cells in panel for j in range((r - first + 1) % period, len(cells), period)}
             for r in range(period)] for panel in panels]


def shift_supports(support, starts, period):
    return [set.union(*(bank[(phase - shift) % period] for bank, shift in zip(support, starts)))
            for phase in range(period)]


def weights_for(sets, size):
    period = len(sets)
    weights = [[0] * period for _ in range(period)]
    for a, b in combinations(range(period), 2):
        weights[a][b] = weights[b][a] = int(len(sets[a] | sets[b]) <= size)
    return weights


def odd_component(weights):
    vertices = set(range(len(weights)))
    while vertices:
        root = min(vertices)
        reached, pending = {root}, [root]
        while pending:
            a = pending.pop()
            neighbors = {b for b, edge in enumerate(weights[a]) if edge and b not in reached}
            reached.update(neighbors)
            pending.extend(sorted(neighbors))
        if len(reached) % 2:
            return sorted(reached)
        vertices -= reached
    return None


def fast_witness(weights):
    free = set(range(len(weights)))
    matching = []
    while free:
        count, a = min((sum(weights[i][j] for j in free), i) for i in free)
        if count == 0:
            return None
        b = min(j for j in free if weights[a][j])
        matching.append(sorted((a, b)))
        free.difference_update((a, b))
    return sorted(matching)


def check_mask(support, alphabet, remaining, popcount, solve):
    over = next((r for r, labels in enumerate(support) if popcount(labels) > alphabet), None)
    if over is not None:
        return {"decision": "excluded", "overfull": over}
    period = len(support)
    weights = [[0] * period for _ in range(period)]
    for a, b in combinations(range(period), 2):
        weights[a][b] = weights[b][a] = int(popcount(support[a] | support[b]) <= alphabet)
    component = odd_component(weights)
    if component is not None:
        return {"decision": "excluded", "odd_component": component}
    direct = fast_witness(weights)
    if direct is not None:
        return {"decision": "survives", "pairs": direct}
    left = remaining()
    if left <= 0.02:
        return {"decision": "cap"}
    answer = solve(weights, cpu_cap=left - 0.01, node_cap=100_000)
    if answer["objective"] == period // 2:
        return {"decision": "survives", "pairs": answer["pairs"]}
    if answer["proof"] is None:
        return {"decision": "cap", "nodes": answer["nodes"]}
    return {"decision": "excluded", "upper": answer["objective"], "proof": answer["proof"]}


def assert_mask(outcome, literal, alphabet, prove):
    if outcome["decision"] == "cap":
        return 0
    if "overfull" in outcome:
        assert outcome["decision"] == "excluded"
        assert len(literal[outcome["overfull"]]) > alphabet
        return 1
    if "odd_component" in outcome:
        comp = outcome["odd_component"]
        outside = set(range(len(literal))).difference(comp)
        assert outcome["decision"] == "excluded" and len(set(comp)) == len(comp) and len(comp) % 2
        assert all(len(literal[i] | literal[j]) > alphabet for i in comp for j in outside)
        return 1
    if "pairs" in outcome:
        assert outcome["decision"] == "survives"
        assert sorted(v for pair in outcome["pairs"] for v in pair) == list(range(len(literal)))
        assert all(len(literal[a] | literal[b]) <= alphabet for a, b in outcome["pairs"])
        return 1
    assert outcome["decision"] == "excluded" and outcome["upper"] < len(literal) // 2
    weights = weights_for(literal, alphabet)
    return prove(weights, outcome["proof"], list(range(len(literal))), outcome["upper"])


def run_menu(packet, period, offset, helpers):
    popcount, solve, _ = helpers
    began = process_time()
    panels = packet["panels"]
    basis = fast_supports(panels, period)
    left = lambda: CAP - (process_time() - began)
    out = []
    for mask in range(1 << (len(panels) - 1)):
        if left() <= 0.005:
            out.append({"decision": "cap"})
            continue
        starts = starts395.binary_starts(mask, len(panels), offset)
        observed = phase_supports(basis, starts, period)
        out.append(check_mask(observed, packet["alphabet"], left, popcount, solve))
    return {"masks": out, "cpu_seconds": process_time() - began}


def replay_menu(packet, outcomes, period, offset, helpers):
    _, _, prove = helpers
    literal = independent_supports(packet["panels"], period)
    rechecked = 0
    for mask, result in enumerate(outcomes):
        starts = [int(bit) * offset for bit in f"{mask:0{len(literal)}b}"]
        support = shift_supports(literal, starts, period)
        rechecked += assert_mask(result, support, packet["alphabet"], prove)
    return rechecked


def status(masks):
    found = any(x["decision"] == "survives" for x in masks)
    capped = any(x["decision"] == "cap" for x in masks)
    return "survives" if found else "unresolved" if capped else "excluded"


def tiny(helpers, matchings):
    seed = Random("W395|capacity|tiny")
    coverage = Counter()
    for period in (4, 6, 8):
        for _ in range(36):
            alphabet = seed.randrange(2, 6)
            body = [[(seed.randrange(1, 5), [seed.randrange(8) for _ in range(seed.randrange(8, 24))])]
                    for _ in range(3)]
            packet = {"panels": body, "alphabet": alphabet}
            fitted = run_menu(packet, period, period // 2, helpers)
            have = fitted["masks"]
            replay_menu(packet, have, period, period // 2, helpers)
            literal = independent_supports(body, period)
            for mask, outcome in enumerate(have):
                columns = shift_supports(literal, starts395.binary_starts(mask, 3, period // 2), period)
                expected = any(all(len(columns[a] | columns[b]) <= alphabet for a, b in pairs)
                               for pairs in matchings(list(range(period))))
                assert outcome["decision"] == ("survives" if expected else "excluded")
                coverage[outcome["decision"]] += 1
    _, solve, prove = helpers
    # Each triangle needs its own match to the same hub.
    n = 10
    weights = [[0] * n for _ in range(n)]
    for group in ((0, 1, 2), (3, 4, 5), (6, 7, 8)):
        for a, b in combinations(group + (9,), 2):
            weights[a][b] = weights[b][a] = 1
    certificate = solve(weights)
    nodes = prove(weights, certificate["proof"], list(range(n)), certificate["objective"])
    assert odd_component(weights) is None and fast_witness(weights) is None and certificate["objective"] == 4
    return {"literal_mask_oracles": dict(coverage), "nontrivial_certificate_nodes": nodes}


def points(panels, token, lengths):
    a, b, c = (panels[stage][token] for stage in ("training", "registration", "holdout"))
    return [[[24, cells]] for cells in a] + [
        [[24, guide[:24]], [24 + (length - 24) // 2, test]]
        for guide, test, length in zip(b, c, lengths[6:])]


def fit_ticket(rules, primary_case, dose, arm):
    if dose == 0:
        return primary_case["tickets"][arm]
    return rules.ticket(f"W395|exposure|dose{dose}", primary_case["language"], primary_case["index"], arm)


def prepare(drivers):
    began = perf_counter()
    rules, replay, packets = (drivers[name] for name in ("protocol", "replay395", "packets395"))
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up E", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    upstream = {name: rules.sha(RESULTS / name) for name in ("freeze.json", "exposure_freeze.json", "exposure_generation.json")}
    receipt = {"utc": DRIVER["stamp"](), "protocol": "### Follow-up E" + content,
               "code_sha256": rules.sha(Path(__file__)), "upstream": upstream, "cap_cpu_seconds_per_rung": CAP}
    rules.store(RESULTS / "capacity_freeze.json", receipt)
    truths = BULK / "quartets.json"
    assert rules.sha(truths) == rules.read(RESULTS / "generation.json")["sha256"][truths.name]
    cases = rules.read(truths)["cases"]
    checksums = {}
    for dose in DOSES:
        folder = lambda root: (root / f"exposure{dose}") if dose else root
        panels, _ = replay.read_sealed(folder(BULK), folder(RESULTS))
        opaque = []
        for case in cases:
            if case["status"] != "complete":
                continue
            lang, index = case["language"], case["index"]
            for arm in packets.ARMS:
                token = fit_ticket(rules, case, dose, arm)
                if token not in panels["training"]:
                    continue
                strips = points(panels, token, rules.LENGTHS)
                assert sum(len(cells) for panel in strips for _, cells in panel) == CELL_COUNTS[dose]
                opaque.append({"id": rules.ticket(NAMESPACE, lang, index, arm), "alphabet": wire395.ALPHABETS[lang],
                               "panels": strips})
        rules.seeded(NAMESPACE, dose, "order").shuffle(opaque)
        path = BULK / f"capacity{dose}_inputs.json"
        rules.store(path, opaque)
        checksums[path.name] = rules.sha(path)
    rules.store(RESULTS / "capacity_input_seal.json", {"sha256": checksums, "seconds": perf_counter() - began})


def verify_freeze(rules):
    frozen = rules.read(RESULTS / "capacity_freeze.json")
    assert rules.sha(Path(__file__)) == frozen["code_sha256"]
    for name, digest in frozen["upstream"].items():
        assert rules.sha(RESULTS / name) == digest


def solve(drivers, helpers):
    rules, replay = drivers["protocol"], drivers["replay"]
    verify_freeze(rules)
    receipt = rules.read(RESULTS / "capacity_input_seal.json")["sha256"]
    small = tiny(helpers, replay.partitions)
    began = perf_counter()
    seals = {}
    for dose in DOSES:
        path = BULK / f"capacity{dose}_inputs.json"
        assert rules.sha(path) == receipt[path.name]
        measured = {case["id"]: run_menu(case, rules.PHASES, rules.OFFSET, helpers) for case in rules.read(path)}
        out = BULK / f"capacity{dose}_outputs.json"
        rules.store(out, measured)
        seals[out.name] = rules.sha(out)
        print({"dose": dose, "tickets": len(measured), "seconds": perf_counter() - began}, flush=True)
    rules.store(RESULTS / "capacity_output_seal.json", {"sha256": seals, "tiny": small, "seconds": perf_counter() - began})


def audit(drivers, helpers):
    began = perf_counter()
    rules, packets = drivers["protocol"], drivers["packets395"]
    verify_freeze(rules)
    source_seal = rules.read(RESULTS / "capacity_input_seal.json")["sha256"]
    output_seal = rules.read(RESULTS / "capacity_output_seal.json")["sha256"]
    primary = rules.read(BULK / "quartets.json")["cases"]
    exposures, cases, certificates = {}, [], Counter()
    last = {}
    for dose in DOSES:
        path = BULK / f"capacity{dose}_inputs.json"
        out = BULK / f"capacity{dose}_outputs.json"
        assert rules.sha(path) == source_seal[path.name] and rules.sha(out) == output_seal[out.name]
        measured = rules.read(out)
        compact = {}
        for packet in rules.read(path):
            token = packet["id"]
            fit = measured[token]
            masks = fit["masks"]
            assert len(masks) == 256
            certificates["verified_nodes"] += replay_menu(packet, masks, rules.PHASES, rules.OFFSET, helpers)
            survivors = [i for i, decision in enumerate(masks) if decision["decision"] == "survives"]
            unresolved = [i for i, decision in enumerate(masks) if decision["decision"] == "cap"]
            if token in last:
                assert all(i in last[token] for i in survivors)
            last[token] = set(survivors) | set(unresolved)
            for decision in masks:
                certificate_type = next((name for name in ("overfull", "odd_component", "pairs", "proof")
                                         if name in decision), "cap")
                certificates[certificate_type] += 1
            compact[token] = {"status": status(masks), "surviving_masks": len(survivors), "capped_masks": len(unresolved),
                              "first_witness": survivors[0] if survivors else None, "cpu_seconds": fit["cpu_seconds"]}
        assert compact.keys() == measured.keys()
        exposures[dose] = compact
    for case in primary:
        lang, index = case["language"], case["index"]
        row = {"language": lang, "index": index}
        cases.append(row)
        for arm in packets.ARMS:
            token = rules.ticket(NAMESPACE, lang, index, arm)
            row[arm] = {dose: group[token] for dose, group in exposures.items() if token in group}
    summary = {}
    for lang in packets.EDITIONS:
        selected = [case for case in cases if case["language"] == lang]
        scores = {dose: {arm: dict(Counter(case[arm].get(dose, {}).get("status", "unresolved") for case in selected))
                         for arm in packets.ARMS} for dose in DOSES}
        score = scores[DOSES[-1]]
        plat = score["paired"].get("survives", 0)
        denies = [score[arm].get("excluded", 0) for arm in packets.ARMS[1:]]
        summary[lang] = {"doses": scores, "capacity_separates": plat >= 6 and all(n >= 7 for n in denies)}
    rules.store(RESULTS / "capacity_audit.json", {"summary": summary, "cases": cases,
                "certificates": dict(certificates), "seconds": perf_counter() - began})
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "audit"))
    choice = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    from matching350 import matching
    from replay_infer350 import verify_proof
    helpers = (drivers["protocol"].popcount, matching, verify_proof)
    if choice == "prepare":
        prepare(drivers)
    elif choice == "solve":
        solve(drivers, helpers)
    else:
        audit(drivers, helpers)


if __name__ == "__main__":
    main()
