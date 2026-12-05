"""One fixed run-collapse convention, with full opening-tree control packets."""

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from random import Random
from time import perf_counter

import alternatives as alt
import screen

SEED = 3853854
SHUFFLE_SEED = 38522534
COLLAPSED = tuple("".join(a for a, _ in groupby(text)) for text in screen.SOURCE)
STEM = "".join(a for a, _ in groupby(screen.STEM))


def no_doubles(text):
    return all(a != b for a, b in zip(text, text[1:]))


def null_forms():
    rng = Random(SHUFFLE_SEED)
    draws = [COLLAPSED]
    attempts = [0, 0]
    for _ in range(999):
        pair = []
        for i, text in enumerate(COLLAPSED):
            tail = list(text[len(STEM):])
            while True:
                rng.shuffle(tail)
                attempts[i] += 1
                form = STEM + "".join(tail)
                if no_doubles(form):
                    pair.append(form)
                    break
        draws.append(tuple(pair))
    return draws, attempts


def common_tree():
    schedule = alt.trie_schedule()
    nodes = {(p, t): (members, parent) for t, groups in enumerate(schedule) for members, parent in groups for p in members}
    return schedule, nodes


def forced_labels(site, nodes):
    sources = defaultdict(set)
    for (p, start), text in zip(site, COLLAPSED):
        for t, a in enumerate(text, start):
            members, parent = nodes[p, t]
            sources[t, members, parent].add(a)
    if any(len(letters) > 1 for letters in sources.values()):
        return None, "prefix_collision"
    forced = {(t, members): next(iter(letters)) for (t, members, _), letters in sources.items()}
    siblings = defaultdict(set)
    for (t, members, parent), letters in sources.items():
        a = forced[t, members]
        if forced.get((t - 1, parent)) == a:
            return None, "adjacent_copy"
        if a in siblings[t, parent]:
            return None, "fork_split"
        siblings[t, parent].add(a)
    return forced, "feasible"


def carriers(site, seed, schedule, nodes):
    forced, diagnostic = forced_labels(site, nodes)
    assert diagnostic == "feasible"
    rng = Random(seed)
    alphabet = sorted(set("".join(COLLAPSED)))
    initial = forced.get((0, alt.ORDER))
    names = {initial: 66} if initial is not None else {}
    free = [a for a in alphabet if a != initial]
    names.update(zip(free, rng.sample([rank for rank in range(83) if rank != 66], len(free))))
    priorities = [[rng.sample(range(83), 83) for _ in groups] for groups in schedule]

    def build(assigned):
        bodies = {p: [] for p in alt.ORDER}
        for t, groups in enumerate(schedule):
            used = defaultdict(set)
            slots = [(assigned.get((t, members)), members, parent, options)
                     for (members, parent), options in zip(groups, priorities[t])]
            for a, members, parent, options in sorted(slots, key=lambda group: group[0] is None):
                previous = bodies[members[0]][-1] if t else None
                forbidden = used[parent] | {previous}
                if t + 1 < len(schedule):
                    for panel in members:
                        child = nodes.get((panel, t + 1))
                        if child and (t + 1, child[0]) in assigned:
                            forbidden.add(names[assigned[t + 1, child[0]]])
                if t == 0:
                    value = 66
                else:
                    value = names[a] if a is not None else next(g for g in options if g not in forbidden)
                assert value not in forbidden
                used[parent].add(value)
                for panel in members:
                    bodies[panel].append(value)
        screen.validate_bodies(bodies)
        assert all(body[0] == 66 and no_doubles(body) for body in bodies.values())
        return bodies

    positive = build(forced)
    for (p, start), text in zip(site, COLLAPSED):
        assert positive[p][start:start + len(text)] == [names[a] for a in text]
    return positive, build({})


def grade_packet(bodies, sites, forms):
    result = screen.grade(bodies, sites, COLLAPSED, STEM, details=False)
    null_scores = screen.fast_counts(bodies, sites, forms, STEM)
    assert null_scores[0] == result["score"]
    return dict(result, p=alt.rounded_tail(null_scores[0], null_scores[1:]),
                null_histogram=sorted(Counter(null_scores[1:]).items()))


def controls(menu, forms):
    rng = Random(SEED)
    schedule, nodes = common_tree()
    feasible = defaultdict(list)
    counts = {group: Counter() for group in alt.MENU_GROUPS}
    for site, _, group in menu:
        _, reason = forced_labels(site, nodes)
        counts[group][reason] += 1
        if reason == "feasible":
            feasible[group].append(site)
    tickets = []
    for group in alt.MENU_GROUPS:
        options = feasible[group]
        tickets.extend((group, site) for site in rng.sample(options, min(4, len(options))))
    chosen = set(tickets)
    remaining = [(group, site) for group in alt.MENU_GROUPS for site in feasible[group] if (group, site) not in chosen]
    tickets.extend(rng.sample(remaining, 12 - len(tickets)))
    sites = [site for site, _, _ in menu]
    result = []
    for group, site in tickets:
        seed = rng.getrandbits(64)
        planted, background = carriers(site, seed, schedule, nodes)
        positive, negative = [grade_packet(bodies, sites, forms) for bodies in (planted, background)]
        detected = any(row["site"] == site and row["qualified"] for row in positive["rows"]) and positive["p"] <= .01
        false_flag = negative["score"] > 0 and negative["p"] <= .01
        result.append({"group": group, "site": site, "seed": seed, "detected": detected,
                       "false_flag": false_flag, "positive": positive, "background": negative})
    return {"counts": counts, "tickets": result, "detected": sum(t["detected"] for t in result),
            "false_flags": sum(t["false_flag"] for t in result)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    assert all(text.startswith(STEM) and no_doubles(text) for text in COLLAPSED)
    menu = alt.all_sites()
    forms, attempts = null_forms()
    if stage == "controls":
        report = controls(menu, forms)
    else:
        hashes = {}
        screen.validate_documents(hashes)
        bodies = screen.framing.eye_bodies(hashes)
        screen.validate_bodies(bodies)
        report = grade_packet(bodies, [site for site, _, _ in menu], forms)
        report["inputs"] = hashes
    report.update(source=COLLAPSED, stem=STEM, null_seed=SHUFFLE_SEED, draws=999, shuffle_attempts=attempts,
                  unique_null_pairs=len(set(forms[1:])), seconds=perf_counter() - start)
    screen.write(f"collapse_{stage}.json", report)
    print(stage, report["seconds"])


if __name__ == "__main__":
    main()
