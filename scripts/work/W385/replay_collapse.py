"""Independent source, placement geometry and rank-history check for run collapse."""

import argparse
from collections import Counter
import re
from random import Random
from time import perf_counter

import alternatives as alt
import collapse
import replay
import replay_alternatives
import screen


def forms_for(reduced, stem):
    rng = Random(38522534)
    forms = [reduced]
    attempts = [0, 0]
    for _ in range(999):
        pair = []
        for i, text in enumerate(reduced):
            tail = list(text[stem:])
            while True:
                rng.shuffle(tail)
                attempts[i] += 1
                shuffled = text[:stem] + "".join(tail)
                if not re.search(r"(.)\1", shuffled):
                    assert Counter(shuffled[stem:]) == Counter(text[stem:])
                    pair.append(shuffled)
                    break
        forms.append(tuple(pair))
    return forms, attempts


def verify_geometry(menu, reduced, saved):
    counts = Counter()
    _, nodes = collapse.common_tree()
    for site, fork, group in menu:
        h, c = [dict(enumerate(text, start)) for (_, start), text in zip(site, reduced)]
        shared = h.keys() & c.keys()
        conflict = any(t < fork and h[t] != c[t] or t == fork and h[t] == c[t] for t in shared)
        adjacent = any(t < fork and a == c.get(t + 1) for t, a in h.items()) or any(
            t < fork and a == h.get(t + 1) for t, a in c.items())
        assert (collapse.forced_labels(site, nodes)[0] is not None) == (not conflict and not adjacent)
        counts[group] += not conflict and not adjacent
    assert all(counts[g] == stats.get("feasible", 0) for g, stats in saved.items())


def grade(bodies, menu, forms, stem, saved):
    lengths = tuple(map(len, forms[0]))
    source_signature = replay.relative_history("".join(forms[0]))
    signatures = Counter()
    exacts = set()
    for site, _, _ in menu:
        spans = [tuple(bodies[p][t:t + width]) for (p, t), width in zip(site, lengths)]
        signature = replay.relative_history(spans[0] + spans[1])
        signatures[signature] += 1
        if signature == source_signature:
            exacts.add(site)
    certified = {tuple(tuple(leg) for leg in row["site"]) for row in saved["rows"]}
    assert certified == exacts
    forecast_counts = [sum(a in text[:stem] for a in text[stem:]) for text in forms[0]]
    assert min(forecast_counts) >= 8
    assert len(exacts) == saved["score"] == saved["exact"]
    for row in saved["rows"]:
        for (panel, left), text in zip(row["site"], forms[0]):
            assert tuple(row["chart"][a] for a in text) == tuple(bodies[panel][left:left + len(text)])
    scores = [signatures[replay.relative_history("".join(form))] for form in forms[1:]]
    assert saved["null_histogram"] == [list(pair) for pair in sorted(Counter(scores).items())]
    assert saved["p"] == (1 + sum(score >= len(exacts) for score in scores)) / 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    saved = replay.load(f"collapse_{stage}.json")
    _, texts, _ = replay.sources()
    reduced = tuple(re.sub(r"(.)\1+", r"\1", text) for text in texts)
    stem = sum(1 for _ in replay.prefix_pairs(reduced))
    assert saved["source"] == list(reduced) and saved["stem"] == reduced[0][:stem]
    forms, attempts = forms_for(reduced, stem)
    assert attempts == saved["shuffle_attempts"] and len(set(forms[1:])) == saved["unique_null_pairs"]
    menu = alt.all_sites()
    context = replay.physical_csv()
    if stage == "controls":
        verify_geometry(menu, reduced, saved["counts"])
        forks = replay_alternatives.pair_forks(context)
        schedule, nodes = collapse.common_tree()
        for ticket in saved["tickets"]:
            site = tuple(tuple(leg) for leg in ticket["site"])
            packets = collapse.carriers(site, ticket["seed"], schedule, nodes)
            for bodies, kind in zip(packets, ("positive", "background")):
                replay_alternatives.audit_corpus_packet(bodies, forks)
                grade(bodies, menu, forms, stem, ticket[kind])
        count = 2 * len(saved["tickets"])
    else:
        grade(context, menu, forms, stem, saved)
        count = 1
    receipt = {"packets": count, "placements": count * len(menu), "null_scores": count * 999,
               "seconds": perf_counter() - start}
    screen.write(f"replay_collapse_{stage}.json", receipt)
    print(stage, receipt["seconds"])


if __name__ == "__main__":
    main()
