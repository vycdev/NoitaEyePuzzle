"""Test lexical association within and across chapters on fresh windows."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import math
import statistics
import time

from enroll import catalog, free, sections
from protocol import (
    BULK, EPS, METHODS, NOTE, OUT, PHASES, QUOTA, ROOT, SOURCE_PATHS, digest,
    phase_path, pins, read, stream, utc, verify, verify_freeze, write,
)
from replay import flipped_tail, make_models, maxima, parse, rng, shape, value
from score import PALETTES, RANK, counts_for, describe, load_w372, local_mean, score_menus, tables_for

COHORTS = ("within", "cross")
TAIL_SCORE = "w403_tail_terms"
TOPIC_METHODS = (*METHODS, TAIL_SCORE)
MENUS = BULK / "topic_menus.json.gz"
TRUTH = BULK / "topic_truth.json.gz"
SCORES = BULK / "topic_scores.json.gz"


def primary_spans(source):
    for phase in PHASES:
        for row in read(phase_path(phase, "truth")):
            if row["id"].split("/")[1] == source:
                for section, start in row["roots"]:
                    yield section, start, start + 32
                for section, start in row["donors"] or ():
                    yield section, start, start + 20


def topic_key(window):
    state, head_shape, (_, tail_shape) = window.signature
    return state, head_shape, tail_shape


def valid_pair(left, right, cohort):
    if left.opening_letters == right.opening_letters or left.tail_letters == right.tail_letters:
        return False
    if cohort == "within":
        return left.section == right.section and 32 <= abs(left.start - right.start) <= 256
    return left.section != right.section


def enroll_source(source, book):
    used = defaultdict(list)
    for section, lo, hi in primary_spans(source):
        used[section].append((lo, hi))
    all_roots, _ = catalog(book, range(17, 51))
    population = [w for w in all_roots if free(w.start, 32, used[w.section])]
    groups = defaultdict(list)
    for window in population:
        groups[topic_key(window)].append(window)
    geometry = Counter()
    for group in groups.values():
        for a, b in combinations(group, 2):
            for cohort in COHORTS:
                geometry[cohort] += valid_pair(a, b, cohort)
    sample = {}
    for cohort in COHORTS:
        roots = population[:]
        stream("topic", source, cohort).shuffle(roots)
        priority = defaultdict(list)
        for i, window in enumerate(roots):
            priority[topic_key(window)].append(i)
        sample[cohort] = []
        for i, left in enumerate(roots):
            if not free(left.start, 32, used[left.section]):
                continue
            for j in priority[topic_key(left)]:
                right = roots[j]
                if j <= i or not valid_pair(left, right, cohort) or not free(right.start, 32, used[right.section]):
                    continue
                sample[cohort].append((left, right))
                for window in (left, right):
                    used[window.section].append((window.start, window.start + 32))
                break
            if len(sample[cohort]) == QUOTA:
                break
    return sample, {"unused_root_windows": len(population), "raw_pair_counts": dict(geometry)}


def stage_enroll():
    wall = time.perf_counter()
    verify_freeze()
    primary = read(OUT / "input_seal.json")
    verify(primary["bulk"])
    section = NOTE.read_text().split("### Follow-up 2", 1)[1]
    section = section.split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0].strip()
    write(OUT / "topic_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(section.encode()),
        "prerequisites": pins(OUT / name for name in ("input_seal.json", "score_seal.json", "replay.json")),
        "code": pins([ROOT / "scripts/work/W421/topic.py"]),
    })
    menus, truth, geometry = [], [], {}
    for source, relative in SOURCE_PATHS.items():
        book = sections(source, relative)
        sample, geometry[source] = enroll_source(source, book)
        for cohort, pairs in sample.items():
            for slot, roots in enumerate(pairs):
                locations = [[w.section, w.start] for w in roots]
                text = [book[section][start:start + 32] for section, start in locations]
                order = [0, 1]
                stream("topic_order", source, cohort, slot).shuffle(order)
                uid = f"topic/{source}/{cohort}/{slot:02d}"
                menus.append({"id": uid, "source": source, "openers": [r[:12] for r in text],
                              "offers": {"natural": [text[i][12:] for i in order]}})
                truth.append({"id": uid, "cohort": cohort, "column_order": order, "locations": locations})
    write(MENUS, menus)
    write(TRUTH, truth)
    write(OUT / "topic_inputs.json", {
        "utc": utc(), "freeze": pins([OUT / "topic_freeze.json"]), "bulk": pins([MENUS, TRUTH]),
        "geometry": geometry, "pairs": len(menus), "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/topic.py enroll",
    })


def append_score(head, tail, source, table):
    lang = "EN" if source == "epic_en" else "FI"
    first, body = [
        tuple(RANK[c] for token in part for c in token if c in RANK and RANK[c] < PALETTES[lang])
        for part in (head, tail)
    ]
    return local_mean(first[-3:] + body, table[lang])


def stage_score():
    wall = time.perf_counter()
    lock = read(OUT / "topic_inputs.json")
    verify(lock["freeze"])
    path = str(MENUS.relative_to(ROOT))
    verify({path: lock["bulk"][path]})
    documents = BULK / "document_frequencies.json.gz"
    relative = str(documents.relative_to(ROOT))
    verify({relative: read(OUT / "score_seal.json")["bulk"][relative]})
    menus = read(MENUS)
    tables = tables_for(counts_for(load_w372()))
    base = list(score_menus(menus, read(documents), tables))
    for menu, scored in zip(menus, base):
        method = describe([[append_score(h, t, menu["source"], tables) for t in menu["offers"]["natural"]]
                           for h in menu["openers"]])
        scored["arms"]["natural"][TAIL_SCORE] = method
    write(SCORES, base)
    write(OUT / "topic_score_seal.json", {
        "utc": utc(), "inputs": pins([OUT / "topic_inputs.json", OUT / "score_seal.json"]),
        "bulk": pins([SCORES]), "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/topic.py score",
    })


def rebuild_topic(source, book):
    taken = defaultdict(set)
    for section, lo, hi in primary_spans(source):
        taken[section].update(range(lo, hi))
    windows = {}
    for n in range(17, 51):
        tokens = book[n]
        for cut in range(12, len(tokens) - 19):
            a = cut - 12
            if not taken[n].isdisjoint(range(a, a + 32)):
                continue
            head, tail = tokens[a:cut], tokens[cut:cut + 20]
            head_text, tail_text = "".join(head), "".join(tail)
            windows[n, a] = ((head_text[-3:], shape(head), shape(tail)), head_text, tail_text)
    seen = defaultdict(list)
    for coordinate, (key, _, _) in windows.items():
        seen[key].append(coordinate)

    def eligible(a, b, cohort):
        _, head_a, tail_a = windows[a]
        _, head_b, tail_b = windows[b]
        if head_a == head_b or tail_a == tail_b:
            return False
        if a[0] != b[0]:
            return cohort == "cross"
        return cohort == "within" and 32 <= abs(a[1] - b[1]) <= 256

    counts = {cohort: sum(eligible(a, b, cohort) for group in seen.values() for a, b in combinations(group, 2))
              for cohort in COHORTS}
    complete = {}
    for cohort in COHORTS:
        ordered = list(windows)
        rng("topic", source, cohort).shuffle(ordered)
        rank = {address: i for i, address in enumerate(ordered)}
        complete[cohort] = []
        for a in ordered:
            if not taken[a[0]].isdisjoint(range(a[1], a[1] + 32)):
                continue
            options = [b for b in seen[windows[a][0]]
                       if rank[b] > rank[a] and eligible(a, b, cohort)
                       and taken[b[0]].isdisjoint(range(b[1], b[1] + 32))]
            if options:
                b = min(options, key=rank.get)
                complete[cohort].append([list(a), list(b)])
                for n, begin in (a, b):
                    taken[n].update(range(begin, begin + 32))
            if len(complete[cohort]) == 24:
                break
    return complete, {"unused_root_windows": len(windows), "raw_pair_counts": counts}


def appended_value(head, tail, tetra):
    alphabet, grams, contexts = tetra
    a, b = ["".join(c for token in tokens for c in token if c in alphabet) for tokens in (head, tail)]
    local = a[-3:] + b
    scores = [math.log((1 + grams[local[i:i + 4]]) / (len(alphabet) + contexts[local[i:i + 3]]))
              for i in range(len(b))]
    assert len(a) >= 3 and b
    return math.fsum(scores) / len(b)


def assert_equal_rows(menu, tetra):
    a, b = menu["openers"]
    group = "epic_en" if menu["source"] == "epic_en" else "epic_fi"
    table = tetra[group]
    compared = 0
    gap = 0.0
    for tails in menu["offers"].values():
        if tails is not None:
            first = [appended_value(a, suffix, table) for suffix in tails]
            second = [appended_value(b, suffix, table) for suffix in tails]
            assert first == second
            lengths = [tuple(sum(c in table[0] for token in h for c in token) for h in (a, b)),
                       tuple(sum(c in table[0] for token in t for c in token) for t in tails)]
            terms = [[value(h, t, table, "w403") * (lengths[0][i] + lengths[1][j] - 3)
                      for j, t in enumerate(tails)] for i, h in enumerate((a, b))]
            difference = abs(math.fsum((terms[0][0], terms[1][1], -terms[0][1], -terms[1][0])))
            assert difference < EPS
            gap = max(gap, difference)
            compared += 1
    return compared, gap


def stage_replay():
    wall = time.perf_counter()
    verify_freeze()
    score_seal = read(OUT / "topic_score_seal.json")
    verify(score_seal["inputs"])
    verify(score_seal["bulk"])
    old_inputs = read(OUT / "input_seal.json")
    verify(old_inputs["bulk"])
    input_seal = read(OUT / "topic_inputs.json")
    verify(input_seal["bulk"])
    books = parse()
    docs, tetra = make_models(books)
    inputs = {source: rebuild_topic(source, book) for source, book in books.items()}
    assert {source: metadata for source, (_, metadata) in inputs.items()} == input_seal["geometry"]
    menus, truths, scores = map(read, (MENUS, TRUTH, SCORES))
    assert len(menus) == len(truths) == len(scores) == sum(
        len(pairs) for source in inputs.values() for pairs in source[0].values()
    )
    ranks = defaultdict(Counter)
    locations = defaultdict(list)
    controls, max_raw_gap = Counter(), 0.0
    for phase in PHASES:
        for menu in read(phase_path(phase, "menus")):
            n, gap = assert_equal_rows(menu, tetra)
            controls["primary_menu_rows_equal"] += n
            max_raw_gap = max(max_raw_gap, gap)
    for menu, truth, score in zip(menus, truths, scores):
        uid, source = menu["id"], menu["source"]
        cohort, slot = uid.split("/")[2:]
        assert uid == truth["id"] == score["id"] and cohort == truth["cohort"]
        loc = inputs[source][0][cohort][int(slot)]
        assert loc == truth["locations"]
        blocks = [books[source][n][a:a + 32] for n, a in loc]
        col = 0 if rng("topic_order", source, cohort, int(slot)).randrange(2) == 1 else 1
        heads, tails = [p[:12] for p in blocks], [blocks[col][12:], blocks[1 - col][12:]]
        assert truth["column_order"] == [col, 1 - col]
        assert heads == menu["openers"] and tails == menu["offers"]["natural"]
        n, gap = assert_equal_rows(menu, tetra)
        controls["fresh_menu_rows_equal"] += n
        max_raw_gap = max(max_raw_gap, gap)
        locations[source, cohort].append(loc)
        for method in TOPIC_METHODS:
            group = "epic_en" if source == "epic_en" else "epic_fi"
            if method == TAIL_SCORE:
                matrix = [[appended_value(h, t, tetra[group]) for t in tails] for h in heads]
            else:
                model = tetra[group] if method == "w403" else docs[source][method]
                matrix = [[value(h, t, model, method) for t in tails] for h in heads]
            old = score["arms"]["natural"][method]
            assert all(abs(a - b) < 1e-14 for x, y in zip(matrix, old["matrix"]) for a, b in zip(x, y))
            a, b = map(maxima, matrix)
            joint = maxima([math.fsum((matrix[0][j], matrix[1][1 - j])) / 2 for j in range(2)])
            assert old["row_picks"] == [a, b] and old["assignments"] == joint
            if method == TAIL_SCORE:
                assert a == b and len(joint) == 2
            stat = ranks[source, cohort, method]
            stat["both_true"] += a == [col] and b == [1 - col]
            stat["both_crossed"] += a == [1 - col] and b == [col]
            stat["tied_rows"] += (len(a) == 2) + (len(b) == 2)
            stat["joint_true"] += joint == [col]
            stat["joint_crossed"] += joint == [1 - col]
            stat["joint_tie"] += len(joint) == 2
            controls["fresh_score_cells"] += 4
    results = {}
    for source in SOURCE_PATHS:
        results[source] = {}
        for cohort in COHORTS:
            starts = locations[source, cohort]
            entry = {"pairs": len(starts), "sections_used": len({n for pair in starts for n, _ in pair}),
                     "pairs_by_section_band": dict(Counter(
                         f"{1 + int(a[0] > 33)}/{1 + int(b[0] > 33)}" for a, b in starts
                     )), "scores": {}}
            if cohort == "within" and starts:
                distances = [abs(a[1] - b[1]) for a, b in starts]
                entry["word_gap"] = [min(distances), statistics.median(distances), max(distances)]
            for method in TOPIC_METHODS:
                stat = ranks[source, cohort, method]
                entry["scores"][method] = dict(
                    stat,
                    row_flip=flipped_tail(stat["both_true"], stat["both_true"] + stat["both_crossed"]),
                    joint_flip=flipped_tail(stat["joint_true"], stat["joint_true"] + stat["joint_crossed"]),
                )
            results[source][cohort] = entry
    write(OUT / "topic_replay.json", {
        "utc": utc(), "score_seal": pins([OUT / "topic_score_seal.json"]), "controls": dict(controls),
        "max_pooled_unnormalized_gap": max_raw_gap, "results": results,
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/topic.py replay",
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("enroll", "score", "replay"))
    stage = parser.parse_args().stage
    {"enroll": stage_enroll, "score": stage_score, "replay": stage_replay}[stage]()
