"""Exhaustive forward stationary placements within the two specified triples."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from random import Random
from time import perf_counter

import alternatives as alt
import collapse
import replay
import replay_alternatives
import replay_collapse
import screen

SEED = 3853857
ARMS = ("homophones", "collapsed")
LENGTH = dict(zip(screen.framing.ORDER, screen.LENGTHS))


def all_menu(texts):
    longer, shorter = map(len, texts)
    rows = []
    for panels, offsets in zip(screen.TRIPLES, screen.OFFSETS):
        fork = offsets[-1]
        for p, q in permutations(panels, 2):
            for h, c in product(range(LENGTH[p] - longer + 1), range(LENGTH[q] - shorter + 1)):
                group = alt.MENU_GROUPS[int(h > fork) + int(c > fork)]
                rows.append((((p, h), (q, c)), fork, group))
    return rows


def direct_single(bodies, texts, arm):
    answer = []
    for text in texts:
        canonical = screen.equality_signature(text)
        fits = []
        for panel in set().union(*screen.TRIPLES):
            body = bodies[panel]
            for start in range(len(body) - len(text) + 1):
                observed = body[start:start + len(text)]
                if arm == "homophones":
                    meanings = {}
                    consistent = all(meanings.setdefault(glyph, letter) == letter for letter, glyph in zip(text, observed))
                else:
                    consistent = screen.equality_signature(observed) == canonical
                if consistent:
                    fits.append((panel, start))
        answer.append(sorted(fits))
    return answer


def collapsed_grade(bodies, menu, forms):
    stem = collapse.STEM
    target = screen.equality_signature(stem)
    charts = {}
    for panel in set().union(*screen.TRIPLES):
        body = bodies[panel]
        for start in range(len(body) - len(stem) + 1):
            span = tuple(body[start:start + len(stem)])
            if screen.equality_signature(span) == target:
                charts[panel, start] = span
    sites = [site for site, _, _ in menu if site[0] in charts and charts[site[0]] == charts.get(site[1])]
    result = screen.grade(bodies, sites, collapse.COLLAPSED, stem, details=False)
    scores = screen.fast_counts(bodies, sites, forms, stem)
    assert scores[0] == result["score"]
    return dict(result, settings=len(menu), sites_with_joint_stem=len(sites), p=alt.rounded_tail(scores[0], scores[1:]),
                null_histogram=sorted(Counter(scores[1:]).items()))


def packet(arm, site, seeds):
    if arm == "homophones":
        return alt.carrier_pair(site, *seeds)
    return collapse.carriers(site, seeds[0], *collapse.common_tree())


def grade(bodies, menu, forms, arm):
    if arm == "homophones":
        strings = ["".join(text[len(screen.STEM):] for text in pair) for pair in forms]
        result = alt.stationary(bodies, menu, strings)
        result.pop("null_scores")
    else:
        result = collapsed_grade(bodies, menu, forms)
    result["single_legs"] = direct_single(bodies, forms[0], arm)
    return result


def sites_that_qualify(result, arm):
    if arm == "homophones":
        return {site for site, support in result["exact_sites"] if min(support) >= 8}
    return {row["site"] for row in result["rows"] if row["qualified"]}


def verify_single(bodies, forms, arm, saved):
    for text, rows in zip(forms[0], saved["single_legs"]):
        direct = set()
        for panel in set().union(*screen.TRIPLES):
            body = bodies[panel]
            for start in range(len(body) - len(text) + 1):
                observed = body[start:start + len(text)]
                if arm == "homophones":
                    buckets = defaultdict(set)
                    for glyph, letter in zip(observed, text):
                        buckets[glyph].add(letter)
                    good = all(len(names) <= 1 for names in buckets.values())
                else:
                    good = replay.relative_history(observed) == replay.relative_history(text)
                if good:
                    direct.add((panel, start))
        assert direct == {tuple(row) for row in rows}


def audit_menu(menu, texts):
    known = set()
    for fork, triple in replay.FORKS:
        for p, q in combinations(triple, 2):
            for left, right in ((p, q), (q, p)):
                for start in range(LENGTH[left] - len(texts[0]) + 1):
                    for second in range(LENGTH[right] - len(texts[1]) + 1):
                        known.add((((left, start), (right, second)), fork))
    assert known == {(site, depth) for site, depth, _ in menu}
    assert len(known) == len(menu) and sum(max(s for _, s in site) <= fork for site, fork in known) == 6396


def verify_packet(bodies, menu, forms, arm, result):
    verify_single(bodies, forms, arm, result)
    stem = sum(1 for _ in replay.prefix_pairs(forms[0]))
    if arm == "homophones":
        replay_alternatives.packet_audit(bodies, menu, forms[0], stem, forms, result)
    else:
        replay_collapse.grade(bodies, menu, forms, stem, result)


def make_controls(menus, by_arm):
    rng = Random(SEED)
    summary = {}
    for arm in ARMS:
        menu, forms = menus[arm], by_arm[arm]
        rows = []
        for fork, _ in replay.FORKS:
            late = [site for site, depth, _ in menu if depth == fork and min(s for _, s in site) > fork]
            for site in rng.sample(late, 6):
                seeds = [rng.getrandbits(64), rng.getrandbits(64)]
                bodies = packet(arm, site, seeds)
                plant, blank = [grade(control, menu, forms, arm) for control in bodies]
                passed = site in sites_that_qualify(plant, arm) and plant["p"] <= .005
                flag = blank["score"] > 0 and blank["p"] <= .005
                rows.append({"site": site, "seeds": seeds, "passed": passed, "false_flag": flag,
                             "plant": plant, "background": blank})
        summary[arm] = {"tickets": rows, "passed": sum(t["passed"] for t in rows),
                        "background_flags": sum(t["false_flag"] for t in rows)}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "verify-controls", "eyes", "verify-eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    _, texts, stem = replay.sources()
    reference = {"homophones": [screen.SOURCE] + list(screen.generate_nulls()), "collapsed": collapse.null_forms()[0]}
    menus = {arm: all_menu(reference[arm][0]) for arm in ARMS}
    for arm in ARMS:
        audit_menu(menus[arm], reference[arm][0])
    if stage == "controls":
        result = {"seed": SEED, "arms": make_controls(menus, reference)}
    elif stage == "eyes":
        hashes = {}
        screen.validate_documents(hashes)
        eyes = screen.framing.eye_bodies(hashes)
        result = {"inputs": hashes, "arms": {arm: grade(eyes, menus[arm], reference[arm], arm) for arm in ARMS}}
    else:
        eyes = replay.physical_csv()
        forks = replay_alternatives.pair_forks(eyes)
        original = replay.load(f"later_{stage.removeprefix('verify-')}.json")
        reduced = tuple("".join(a for i, a in enumerate(text) if i == 0 or text[i - 1] != a) for text in texts)
        reduced_stem = sum(1 for _ in replay.prefix_pairs(reduced))
        independent = {"homophones": replay_alternatives.shuffled_forms(texts, stem),
                       "collapsed": replay_collapse.forms_for(reduced, reduced_stem)[0]}
        assert reference == independent
        packet_count = 0
        for arm in ARMS:
            if stage == "verify-eyes":
                verify_packet(eyes, menus[arm], independent[arm], arm, original["arms"][arm])
                packet_count += 1
            else:
                for ticket in original["arms"][arm]["tickets"]:
                    site = tuple(tuple(leg) for leg in ticket["site"])
                    bodies = packet(arm, site, ticket["seeds"])
                    for data, arm_kind in zip(bodies, ("plant", "background")):
                        replay_alternatives.audit_corpus_packet(data, forks)
                        verify_packet(data, menus[arm], independent[arm], arm, ticket[arm_kind])
                        packet_count += 1
        result = {"independent_packet_grades": packet_count}
    result["menu_sizes"] = {arm: len(rows) for arm, rows in menus.items()}
    result["seconds"] = perf_counter() - start
    screen.write(f"later_{stage}.json", result, compact=True)
    print(stage, result["seconds"])


if __name__ == "__main__":
    main()
