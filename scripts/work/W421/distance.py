"""Screen a fixed, position-sensitive recurrence score and its locked null."""

import argparse
from collections import Counter, defaultdict
from itertools import chain
import math
import statistics
import time

from enroll import catalog, free, sections
from protocol import (
    BULK, EPS, NOTE, OUT, PHASES, QUOTA, ROOT, SOURCE_PATHS, digest, pins, read,
    stream, utc, verify, verify_freeze, write,
)
from replay import lexical_sets, make_models, maxima, parse, rng, shape
from score import describe
from topic import primary_spans, topic_key, valid_pair

METHODS = ("word", "prefix4")
ARMS = ("natural", "ordinary", "locked")


def path(phase, content):
    return BULK / f"distance_{phase}_{content}.json.gz"


def exclusion_spans(source):
    yield from primary_spans(source)
    for row in read(BULK / "topic_truth.json.gz"):
        if row["id"].split("/")[1] == source:
            for section, start in row["locations"]:
                yield section, start, start + 32


def place_windows(book, source, phase):
    used = defaultdict(list)
    for n, lo, hi in exclusion_spans(source):
        used[n].append((lo, hi))
    roots, _ = catalog(book, PHASES[phase])
    roots = [r for r in roots if free(r.start, 32, used[r.section])]
    stream("distance_enroll", phase, source).shuffle(roots)
    groups = defaultdict(list)
    for i, root in enumerate(roots):
        groups[topic_key(root)].append(i)
    placed = []
    for i, a in enumerate(roots):
        if not free(a.start, 32, used[a.section]):
            continue
        for j in groups[topic_key(a)]:
            b = roots[j]
            if j <= i or not valid_pair(a, b, "cross") or not free(b.start, 32, used[b.section]):
                continue
            placed.append([[r.section, r.start] for r in (a, b)])
            for r in (a, b):
                used[r.section].append((r.start, r.start + 32))
            break
        if len(placed) == QUOTA:
            break
    return placed


def movable_slots(heads, tail, arm):
    protected = next(i for i in range(1, 4) if sum(map(len, tail[:i])) >= 3)
    if arm == "ordinary":
        return list(range(protected, len(tail)))
    head_words = set(chain.from_iterable(heads))
    head_prefixes = {word[:4] for word in head_words if len(word) >= 4}
    return [i for i in range(protected, len(tail))
            if tail[i] not in head_words and tail[i][:4] not in head_prefixes]


def shuffled(heads, tails, phase, source, slot, arm):
    alts, support = [], []
    banned = set(map("".join, tails))
    for side, tail in enumerate(tails):
        moves = movable_slots(heads, tail, arm)
        variable = [tail[i] for i in moves]
        support.append(math.factorial(len(variable)) // math.prod(
            math.factorial(n) for n in Counter(variable).values()
        ) - 1)
        randomizer = stream("distance_shuffle", phase, source, slot, arm, side)
        for _ in range(128):
            arr = variable[:]
            randomizer.shuffle(arr)
            made = list(tail)
            for i, word in zip(moves, arr):
                made[i] = word
            joined = "".join(made)
            if joined not in banned:
                alts.append(made)
                banned.add(joined)
                break
    return alts if len(alts) == 2 else None, support


def enroll():
    wall = time.perf_counter()
    verify_freeze()
    prereqs = ("input_seal.json", "score_seal.json", "topic_inputs.json", "topic_replay.json")
    for name in prereqs:
        verify(read(OUT / name).get("bulk", {}))
    protocol = NOTE.read_text().split("### Follow-up 4", 1)[1]
    protocol = protocol.split("\n### Follow-up ", 1)[0].split("\n## Results\n", 1)[0].strip()
    write(OUT / "distance_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(protocol.encode()),
        "prerequisites": pins(OUT / name for name in prereqs),
        "code": pins([ROOT / "scripts/work/W421/distance.py", ROOT / "scripts/work/W421/topic.py"]),
    })
    books = {source: sections(source, relative) for source, relative in SOURCE_PATHS.items()}
    files = []
    for phase in PHASES:
        menus, truths = [], []
        for source, book in books.items():
            for slot, places in enumerate(place_windows(book, source, phase)):
                text = [book[n][a:a + 32] for n, a in places]
                heads = [r[:12] for r in text]
                tails = [r[12:] for r in text]
                choices = {"natural": tails}
                support = {}
                for arm in ARMS[1:]:
                    choices[arm], support[arm] = shuffled(heads, tails, phase, source, slot, arm)
                order = {}
                for arm, pair in choices.items():
                    if pair is not None:
                        flipped = [0, 1]
                        stream("distance_order", phase, source, slot, arm).shuffle(flipped)
                        choices[arm] = [pair[i] for i in flipped]
                        order[arm] = flipped
                uid = f"distance/{phase}/{source}/{slot:02d}"
                menus.append({"id": uid, "source": source, "openers": heads, "offers": choices})
                truths.append({"id": uid, "places": places, "order": order, "support": support})
        paths = (path(phase, "menus"), path(phase, "truth"))
        for p, payload in zip(paths, (menus, truths)):
            write(p, payload)
        files.extend(paths)
    write(OUT / "distance_inputs.json", {
        "utc": utc(), "freeze": pins([OUT / "distance_freeze.json"]), "bulk": pins(files),
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/distance.py enroll",
    })


def offsets(text, method):
    closest = {}
    for i, word in enumerate(text):
        if method == "word":
            closest.setdefault(word, i)
        elif len(word) >= 4:
            closest.setdefault(word[:4], i)
    return closest


def distance_value(head, tail, method, df):
    a, b = offsets(reversed(head), method), offsets(tail, method)
    idf = {k: 1 + math.log(17 / (1 + df.get(k, 0))) for k in a.keys() | b.keys()}
    total = math.fsum(idf.values())
    return math.fsum(idf[k] * 2 ** (-(a[k] + b[k]) / 4) for k in a.keys() & b.keys()) / total if total else 0


def blind():
    wall = time.perf_counter()
    receipt = read(OUT / "distance_inputs.json")
    verify(receipt["freeze"])
    accepted_paths = {str(path(phase, "menus").relative_to(ROOT)) for phase in PHASES}
    verify({p: pin for p, pin in receipt["bulk"].items() if p in accepted_paths})
    doc_path = BULK / "document_frequencies.json.gz"
    key = str(doc_path.relative_to(ROOT))
    verify({key: read(OUT / "score_seal.json")["bulk"][key]})
    docs = read(doc_path)
    files = []
    for phase in PHASES:
        scored = []
        for menu in read(path(phase, "menus")):
            scores = {}
            for arm, tails in menu["offers"].items():
                scores[arm] = None if tails is None else {
                    method: describe([[distance_value(a, b, method, docs[menu["source"]][method])
                                       for b in tails] for a in menu["openers"]])
                    for method in METHODS
                }
            scored.append({"id": menu["id"], "source": menu["source"], "arms": scores})
        output = path(phase, "scores")
        write(output, scored)
        files.append(output)
    write(OUT / "distance_scores.json", {
        "utc": utc(), "inputs": pins([OUT / "distance_inputs.json", OUT / "score_seal.json"]),
        "bulk": pins(files), "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/distance.py score",
    })


def lock():
    wall = time.perf_counter()
    seal = read(OUT / "distance_scores.json")
    verify(seal["inputs"])
    verify(seal["bulk"])
    p = path("development", "truth")
    relative = str(p.relative_to(ROOT))
    verify({relative: read(OUT / "distance_inputs.json")["bulk"][relative]})
    dev_cut = defaultdict(list)
    for truth, scored in zip(read(p), read(path("development", "scores"))):
        assert truth["id"] == scored["id"]
        col = truth["order"]["natural"].index(0)
        for method in METHODS:
            dev_cut[scored["source"], method].append(scored["arms"]["natural"][method]["assignment_means"][col])
    cuts = {source: {method: sorted(dev_cut[source, method])[5] if len(dev_cut[source, method]) == QUOTA else None
                     for method in METHODS} for source in SOURCE_PATHS}
    data = read(path("validation", "scores"))
    decisions = []
    for row in data:
        decisions.append({
            "id": row["id"],
            "arms": {arm: None if values is None else {
                method: {
                    "row_picks": scored["row_picks"], "assignments": scored["assignments"],
                    "accept": (scored["best"] >= cuts[row["source"]][method] - EPS
                               if cuts[row["source"]][method] is not None else None),
                } for method, scored in values.items()
            } for arm, values in row["arms"].items()},
        })
    output = path("validation", "decisions")
    write(output, decisions)
    write(OUT / "distance_lock.json", {
        "utc": utc(), "scores": pins([OUT / "distance_scores.json"]), "bulk": pins([output]),
        "cutoffs": cuts, "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/distance.py lock",
    })


def replay_places(source, phase, book):
    bound = defaultdict(set)
    for s, lo, hi in exclusion_spans(source):
        bound[s].update(range(lo, hi))
    signatures, groups = {}, defaultdict(list)
    for s in PHASES[phase]:
        for i in range(len(book[s]) - 31):
            if bound[s].isdisjoint(range(i, i + 32)):
                h, t = book[s][i:i + 12], book[s][i + 12:i + 32]
                letters = "".join(h)
                shape_key = (letters[-3:], shape(h), shape(t))
                signatures[s, i] = (shape_key, letters, "".join(t))
                groups[shape_key].append((s, i))
    order = list(signatures)
    rng("distance_enroll", phase, source).shuffle(order)
    ranks = {w: i for i, w in enumerate(order)}
    by_rank = {key: sorted(pieces, key=ranks.get) for key, pieces in groups.items()}
    items = []
    for a in order:
        if not bound[a[0]].isdisjoint(range(a[1], a[1] + 32)):
            continue
        key, h, t = signatures[a]
        for b in by_rank[key]:
            if (ranks[a] >= ranks[b] or a[0] == b[0] or h == signatures[b][1] or t == signatures[b][2]
                    or not bound[b[0]].isdisjoint(range(b[1], b[1] + 32))):
                continue
            items.append([list(a), list(b)])
            for s, i in (a, b):
                bound[s].update(range(i, i + 32))
            break
        if len(items) == QUOTA:
            break
    return items


def replay_shuffle(heads, tails, phase, source, slot, arm):
    all_words = set(heads[0]) | set(heads[1])
    all_prefixes = lexical_sets(heads[0], "prefix4") | lexical_sets(heads[1], "prefix4")
    offered, counts = [], []
    forbidden = {"".join(tail) for tail in tails}
    for side, tail in enumerate(tails):
        movable, offset = [], 0
        for i, word in enumerate(tail):
            if offset >= 3 and (arm == "ordinary" or (word not in all_words and word[:4] not in all_prefixes)):
                movable.append(i)
            offset += len(word)
        remaining, ways = len(movable), 1
        for count in Counter(tail[j] for j in movable).values():
            ways *= math.comb(remaining, count)
            remaining -= count
        counts.append(ways - 1)
        generator = rng("distance_shuffle", phase, source, slot, arm, side)
        for _ in range(128):
            permuted = movable[:]
            generator.shuffle(permuted)
            choice = dict(zip(movable, permuted))
            text = [tail[choice.get(i, i)] for i in range(len(tail))]
            raw = "".join(text)
            if raw in forbidden:
                continue
            assert Counter(text) == Counter(tail) and raw[:3] == "".join(tail)[:3]
            if arm == "locked":
                assert all(a == b for a, b in zip(text, tail)
                           if b in all_words or b[:4] in all_prefixes)
            offered.append(text)
            forbidden.add(raw)
            break
    return offered if len(offered) == 2 else None, counts


def separate_distance(h, t, method, frequency):
    head_types, tail_types = lexical_sets(h, method), lexical_sets(t, method)
    head_index = defaultdict(list)
    tail_index = defaultdict(list)
    for seq, target in ((h, head_index), (t, tail_index)):
        for i, word in enumerate(seq):
            if method == "word" or len(word) >= 4:
                target[word if method == "word" else word[:4]].append(i)
    unscaled, scaled = [], []
    for kind in sorted(head_types | tail_types):
        idf = 1 + math.log(17 / (1 + frequency.get(kind, 0)))
        unscaled.append(idf)
        if kind in head_types and kind in tail_types:
            gap = len(h) - 1 - max(head_index[kind]) + min(tail_index[kind])
            scaled.append(idf * math.exp(-math.log(2) * gap / 4))
    return math.fsum(scaled) / math.fsum(unscaled) if unscaled else 0


def replay():
    wall = time.perf_counter()
    verify_freeze()
    for name in ("distance_inputs.json", "distance_scores.json", "distance_lock.json"):
        verify(read(OUT / name)["bulk"])
    lock_receipt = read(OUT / "distance_lock.json")
    cuts = lock_receipt["cutoffs"]
    decisions = {r["id"]: r["arms"] for r in read(path("validation", "decisions"))}
    books, docs = parse(), read(BULK / "document_frequencies.json.gz")
    assert make_models(books)[0] == docs
    authentic_calibration = defaultdict(list)
    rows = {}
    audited = Counter()
    max_error = 0.0
    for phase in PHASES:
        menus, truths, scores = (read(path(phase, content)) for content in ("menus", "truth", "scores"))
        rebuilt = {source: replay_places(source, phase, book) for source, book in books.items()}
        assert len(menus) == len(truths) == len(scores) == sum(map(len, rebuilt.values()))
        gathered, support = defaultdict(Counter), defaultdict(list)
        for menu, truth, score in zip(menus, truths, scores):
            uid, source = menu["id"], menu["source"]
            assert uid == truth["id"] == score["id"]
            slot = int(uid.rsplit("/", 1)[1])
            coordinates = rebuilt[source][slot]
            assert coordinates == truth["places"]
            originals = [books[source][n][i:i + 32] for n, i in coordinates]
            heads, tails = [t[:12] for t in originals], [t[12:] for t in originals]
            assert menu["openers"] == heads
            assert "".join(heads[0])[-3:] == "".join(heads[1])[-3:]
            assert shape(heads[0]) == shape(heads[1]) and shape(tails[0]) == shape(tails[1])
            natural = {}
            for arm in ARMS:
                if arm == "natural":
                    options = tails
                else:
                    options, counts = replay_shuffle(heads, tails, phase, source, slot, arm)
                    assert counts == truth["support"][arm]
                    support[source, arm].extend(counts)
                if options is None:
                    assert menu["offers"][arm] is None and score["arms"][arm] is None
                    continue
                c = int(rng("distance_order", phase, source, slot, arm).randrange(2) == 0)
                assert truth["order"][arm] == [c, 1 - c]
                alternatives = [options[c], options[1 - c]]
                assert alternatives == menu["offers"][arm]
                for method in METHODS:
                    model = docs[source][method]
                    matrix = [[separate_distance(h, t, method, model) for t in alternatives]
                              for h in heads]
                    picked = list(map(maxima, matrix))
                    averages = [(matrix[0][i] + matrix[1][1 - i]) / 2 for i in range(2)]
                    maxima_ids = maxima(averages)
                    old = score["arms"][arm][method]
                    error = max(abs(a - b) for x, y in zip(matrix, old["matrix"]) for a, b in zip(x, y))
                    max_error = max(max_error, error)
                    assert error < 1e-14 and old["row_picks"] == picked and old["assignments"] == maxima_ids
                    assert abs(old["best"] - max(averages)) < 1e-14
                    audited["menu_scores"] += 4
                    totals = gathered[source, method]
                    cutoff = cuts[source][method]
                    aligned = [[row[c], row[1 - c]] for row in matrix]
                    if arm == "natural":
                        natural[method] = aligned
                        totals["pairs"] += 1
                        totals["both_true"] += picked == [[c], [1 - c]]
                        totals["joint_true"] += maxima_ids == [c]
                        totals["authentic_overlap_on_both_rows"] += aligned[0][0] > 0 and aligned[1][1] > 0
                        if phase == "development":
                            authentic_calibration[source, method].append(averages[c])
                        if cutoff is not None:
                            totals["authentic_accepted"] += averages[c] >= cutoff - EPS
                    else:
                        totals[arm + "_pairs"] += 1
                        same = all(abs(a - b) < 1e-14 for x, y in zip(aligned, natural[method])
                                   for a, b in zip(x, y))
                        if arm == "locked":
                            assert same
                        totals[arm + "_matrix_same"] += same
                        if cutoff is not None:
                            totals[arm + "_accepted"] += max(averages) >= cutoff - EPS
                    if phase == "validation":
                        d = decisions[uid][arm][method]
                        accept = max(averages) >= cutoff - EPS if cutoff is not None else None
                        assert (d["row_picks"], d["assignments"], d["accept"]) == (picked, maxima_ids, accept)
        rows[phase] = {source: {
            "scores": {method: dict(gathered[source, method]) for method in METHODS},
            "token_tail_support": {arm: [min(support[source, arm], default=0),
                                         statistics.median(support[source, arm]) if support[source, arm] else 0,
                                         max(support[source, arm], default=0)] for arm in ARMS[1:]},
        } for source in SOURCE_PATHS}
    for source in SOURCE_PATHS:
        for method in METHODS:
            values = authentic_calibration[source, method]
            cutoff = cuts[source][method]
            if len(values) == QUOTA:
                assert abs(sorted(values)[5] - cutoff) < 1e-14
            else:
                assert cutoff is None
    write(OUT / "distance_replay.json", {
        "utc": utc(), "lock": pins([OUT / "distance_lock.json"]), "checked": dict(audited),
        "max_cell_error": max_error, "cutoffs": cuts, "results": rows,
        "wall_seconds": time.perf_counter() - wall,
        "regenerate": "python3 -B scripts/work/W421/distance.py replay",
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("enroll", "score", "lock", "replay"))
    stage = parser.parse_args().stage
    {"enroll": enroll, "score": blind, "lock": lock, "replay": replay}[stage]()
