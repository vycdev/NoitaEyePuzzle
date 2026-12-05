"""Replay layouts, exact certificates, and unseen-cell probabilities."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations
from math import fsum, log
from statistics import mean, median
import subprocess
import sys
from time import perf_counter

from protocol import BULK, LABELS, LENGTHS, OFFSET, PACKETS, PHASES, PREFIX, PRIMARY, RESULTS, RUNES
from protocol import read, sha, store
from replay350 import audit_twin, independent_books, normalized_pairs, phase_order, rng
from replay_dose350 import literal_starts
from replay_infer350 import verify_proof, witness_value


def origins(mask, offset):
    return [int(bit) * offset for bit in f"0{mask:08b}"]


def deck_rows(shifts, glyph_order):
    deck = deque(glyph_order)
    rows = []
    previous = 0
    for rotation in shifts:
        deck.rotate(previous - rotation)
        rows.append(tuple(deck))
        previous = rotation
    return rows


def plant_wire(books, windows, shifts, glyph_order, start_phases):
    deck = deck_rows(shifts, glyph_order)
    panels = []
    for (number, lo, hi, *_), start in zip(windows, start_phases):
        body = [66]
        for i, plain in enumerate(books[number - 1][lo:hi]):
            row = deck[(start + i) % PHASES]
            body.append(row[plain])
            assert row.index(body[-1]) == plain
        panels.append(body)
    assert tuple(map(len, panels)) == LENGTHS
    assert all(all(a != b for a, b in zip(row, row[1:])) for row in panels)
    return panels


def rebuild(case, books, occupied):
    language, index = case["language"], case["index"]
    for attempt, outcome in enumerate(case["attempts"], 1):
        def stream(*parts):
            return rng(PRIMARY, language, index, attempt, *parts)

        order = phase_order(stream("phase-pairs"))
        draws = stream("shifts").sample(list(range(LABELS)), PHASES // 2)
        shifts = [next(value for pair, value in zip(order, draws) if r in pair) for r in range(PHASES)]
        glyphs = list(range(LABELS))
        stream("glyph-order").shuffle(glyphs)
        assert sorted(glyphs) == list(range(LABELS))
        assert set(Counter(shifts).values()) == {2}
        mask = stream("phase-mask").randrange(1, 256)
        deck = deck_rows(shifts, glyphs)
        rune_stream = stream("runes")
        numbers = [list(RUNES)[rune_stream.randrange(len(RUNES))] for _ in LENGTHS]
        windows, provisional = [], defaultdict(list)
        for body, (number, length, start) in enumerate(zip(numbers, LENGTHS, origins(mask, OFFSET))):
            support = literal_starts(books[number - 1], length - 1, deck[start].index(66),
                                     shifts[start:] + shifts[:start], occupied[number] + provisional[number])
            if not support:
                assert outcome == f"empty_body_{body}"
                break
            draw = stream("start", body).randrange(len(support))
            at = support[draw]
            end = at + length - 1
            windows.append([number, at, end, len(support), draw])
            provisional[number].append((at, end))
        if len(windows) != len(LENGTHS):
            continue
        panels = plant_wire(books, windows, shifts, glyphs, origins(mask, OFFSET))
        coverage = len({c for panel in panels for c in panel[1:]})
        if coverage != LABELS:
            assert outcome == f"palette_{coverage}"
            continue
        assert attempt == len(case["attempts"]) and outcome == "accepted"
        assert (mask, normalized_pairs(order), shifts, glyphs, windows, panels) == (
            case["mask"], case["pairing"], case["shifts"], case["glyph_order"], case["windows"], case["panels"])
        for n, lo, hi, *_ in windows:
            assert all(lo >= v or hi <= u for u, v in occupied[n])
            occupied[n].append((lo, hi))
        return panels
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None


def replay_matrices(train, period, alphabet, first, offset):
    payload = [f"{period} {alphabet} {first} {offset} {len(train)}\n"]
    payload += [" ".join(str(x) for x in [len(body), *body]) + "\n" for body in train]
    stream = subprocess.run([BULK / "replay_weights"], input="".join(payload), capture_output=True,
                            text=True, check=True).stdout
    result = []
    entries = list(combinations(range(period), 2))
    for line in stream.splitlines():
        values = [int(token) for token in line.split()]
        assert len(values) == len(entries)
        table = [[0] * period for _ in range(period)]
        for (r, p), value in zip(entries, values):
            table[r][p] = table[p][r] = value
        result.append(table)
    assert len(result) == 256
    return result, sha256(stream.encode()).hexdigest()


def proof_nodes(weights, pick):
    target, winner, pairs = pick["objective"], pick["start_mask"], pick["matching"]
    assert len(weights) == len(pick["roots"]) == 256 and 0 <= winner < 256
    period = len(weights[0])
    assert pairs == normalized_pairs(pairs)
    assert witness_value(weights[winner], pairs) == target
    count = 0
    for mask, (bounds, matrix) in enumerate(zip(pick["roots"], weights)):
        upper = target - int(mask < winner)
        vertices = list(range(period))
        if bounds[0] == "exact":
            _, score, witness, certificate = bounds
            assert score <= upper
            assert witness_value(matrix, witness) == score
            count += verify_proof(matrix, certificate, vertices, score)
        else:
            count += verify_proof(matrix, bounds, vertices, upper)
    matrix = weights[winner]
    assert len(pick["lex_rejections"]) == len(pairs)
    for (a, b), rejected in zip(pairs, pick["lex_rejections"]):
        assert a == vertices[0] and b in vertices
        smaller = [r for r in vertices[1:] if r < b]
        assert len(rejected) == len(smaller)
        for alt, proof in zip(smaller, rejected):
            tail = [v for v in vertices if v not in (a, alt)]
            below = target - matrix[a][alt] - 1
            if proof[0] == "row":
                count += verify_proof(matrix, proof, tail, below)
            else:
                _, bound, certificate = proof
                assert bound <= below
                induced = [[matrix[r][p] for p in tail] for r in tail]
                count += verify_proof(induced, certificate, list(range(len(tail))), bound)
        target -= matrix[a][b]
        vertices = [v for v in vertices if v not in (a, b)]
    assert target == 0 and not vertices
    return count


def phase_counts(panels, phases, positions, period):
    return [Counter(panel[j] for panel, start, pos in zip(panels, phases, positions)
                    for j in range((r + 1 - start - pos) % period, len(panel), period))
            for r in range(period)]


def symbolic(train, test, groups, labels):
    factors = Counter()
    for group in groups:
        total, unseen = Counter(), Counter()
        for phase in group:
            total.update(train[phase])
            unseen.update(test[phase])
        for glyph, count in unseen.items():
            factors[total[glyph] + 1] += count
        factors[labels + sum(total.values())] -= sum(unseen.values())
    return factors


def log_value(factors):
    return fsum(use * log(n) for n, use in factors.items() if use)


def literal_weights(panels, phases, positions, period, labels):
    all_phases = [phase_counts([panel], [phase], [pos], period)
                  for panel, phase, pos in zip(panels, phases, positions)]
    rows = [[0] * period for _ in range(period)]
    totals = [sum_counters(counts[r] for counts in all_phases) for r in range(period)]
    folds = [([all_counts - leave for all_counts, leave in zip(totals, test)], test)
             for test in all_phases]
    for a, b in combinations(range(period), 2):
        delta = Counter()
        for train, test in folds:
            delta.update(symbolic(train, test, [(a, b)], labels))
            delta.subtract(symbolic(train, test, [(a,), (b,)], labels))
        rows[a][b] = rows[b][a] = round(1_000_000 * log_value(delta))
    return rows


def sum_counters(counts):
    total = Counter()
    for count in counts:
        total.update(count)
    return total


def half_scores(training, holdout, origin, pairs):
    cut = [PREFIX + (length - PREFIX) // 2 for length in LENGTHS]
    train = phase_counts(training, origin, [PREFIX] * len(origin), PHASES)
    test = phase_counts(holdout, origin, cut, PHASES)
    assert sum(map(len, training)) == sum(sum(row.values()) for row in train)
    heldout = sum(sum(row.values()) for row in test)
    assert sum(map(len, holdout)) == heldout
    views = [[(r,) for r in range(PHASES)], pairs]
    return [log_value(symbolic(train, test, groups, LABELS)) for groups in views], heldout


def partitions(vertices):
    if not vertices:
        yield []
        return
    a, *tail = vertices
    for b in tail:
        for rest in partitions([v for v in tail if v != b]):
            yield [[a, b], *rest]


def tiny():
    from predictor import cpu, joint, matrices

    configurations = [(4, 5, 2, 1, "tie"), (6, 7, 4, 3, "sparse"), (8, 9, 3, 1, "dense")]
    output = []
    for period, labels, frame, offset, kind in configurations:
        source = rng(PRIMARY, "tiny", kind)
        if kind == "tie":
            rows = [[] for _ in range(9)]
        else:
            rows = [[source.randrange(labels) for _ in range(source.randrange(2, 21))]
                    for _ in range(9)]
        primary, digest = matrices(rows, period, labels, frame, offset, cpu() + 75)
        weights, alt_digest = replay_matrices(rows, period, labels, frame, offset)
        assert alt_digest == digest and weights == primary
        menu = list(partitions(list(range(period))))
        maxima = []
        for mask in range(256):
            literal = literal_weights(rows, origins(mask, offset), [frame] * 9, period, labels)
            assert literal == weights[mask]
            objective = [-sum(literal[a][b] for a, b in pairs) for pairs in menu]
            score, match = min(zip(objective, menu))
            maxima.append((score, mask, match))
        best, mask, match = min(maxima)
        pick = joint(primary, cpu() + 75)
        pick["matching"] = [list(pair) for pair in pick["matching"]]
        assert (-best, mask, match) == (pick["objective"], pick["start_mask"], pick["matching"])
        nodes = proof_nodes(weights, pick)
        output.append({"layout": kind, "phases": period, "masks": 256, "matches_each": len(menu),
                       "optimal_masks": sum(score == best for score, _, _ in maxima),
                       "certificate_nodes": nodes})
    return output


def graded_rows(prefix, offset):
    generation = read(RESULTS / f"{prefix}_generation.json")
    for name, digest in generation["sha256"].items():
        assert sha(BULK / name) == digest
    seal = read(RESULTS / f"{prefix}_selection_seal.json")
    held_seal = read(RESULTS / f"{prefix}_score_seal.json")
    train_path, test_path = (BULK / f"{prefix}_{name}.json" for name in ("training", "holdout"))
    pick_path, score_path = BULK / f"{prefix}_selection.json", RESULTS / f"{prefix}_scores.json"
    assert sha(pick_path) == seal["selection_sha256"] == held_seal["selection_sha256"]
    assert sha(train_path) == seal["training_sha256"]
    assert sha(test_path) == held_seal["holdout_sha256"]
    assert sha(score_path) == held_seal["scores_sha256"]
    assert offset == seal["offset"]
    train, test = [{row["id"]: row["panels"] for row in read(path)} for path in (train_path, test_path)]
    picks, scores = [{row["id"]: row for row in read(path)} for path in (pick_path, score_path)]
    assert train.keys() == test.keys() == picks.keys() == scores.keys()
    assert len(train) == generation["tickets"] == seal["tickets"] == held_seal["tickets"]
    return train, test, picks, scores


def audit_selection(train, test, pick, score, offset):
    assert pick["status"] == score["status"]
    if pick["status"] != "complete":
        return {"status": pick["status"], "cpu_seconds": pick["cpu_seconds"]}
    matrices, digest = replay_matrices(train, PHASES, LABELS, PREFIX, offset)
    assert digest == pick["weights_sha256"]
    nodes = proof_nodes(matrices, pick)
    mask = pick["start_mask"]
    phases = origins(mask, offset)
    assert literal_weights(train, phases, [PREFIX] * len(phases), PHASES, LABELS) == matrices[mask]
    observed, count = half_scores(train, test, phases, pick["matching"])
    assert count == score["heldout"]
    max_error = max(abs(a - b) for a, b in zip(observed, score["log_probabilities"]))
    assert max_error < 1e-10
    return {"status": "complete", "mask": mask, "pairs": pick["matching"],
            "train_objective": pick["objective"], "certificate_nodes": nodes,
            "exact_mask_searches": sum(root[0] == "exact" for root in pick["roots"]),
            "score_error": max_error, "cpu_seconds": pick["cpu_seconds"], "heldout": count,
            "selected_separate_nats": observed[0] / count, "selected_pooled_nats": observed[1] / count,
            "gain": (observed[1] - observed[0]) / count}


def primary():
    began = perf_counter()
    train, test, picks, scores = graded_rows("primary", OFFSET)
    books = {language: independent_books(language) for language in ("EN", "FI")}
    occupied = {language: defaultdict(list) for language in books}
    cases, used = [], set()
    for case in read(BULK / "primary_answers.json"):
        language = case["language"]
        wire = rebuild(case, books[language], occupied[language])
        out = {k: case[k] for k in ("language", "index", "status")}
        out["proposals"] = len(case["attempts"])
        cases.append(out)
        if case["status"] != "complete":
            continue
        out["true_mask"] = case["mask"]
        truth = origins(case["mask"], OFFSET)
        out["euler_motion"] = audit_twin(wire, case["euler_panels"])
        for arm, panels in (("plant", wire), ("euler", case["euler_panels"])):
            token = case["tickets"][arm]
            assert token == sha256(f"{PRIMARY}|{language}|{case['index']}|{arm}|ticket".encode()).hexdigest()[:24]
            used.add(token)
            for body, fitting, scoring in zip(panels, train[token], test[token]):
                assert body[PREFIX:] == fitting + scoring
                assert len(fitting) == (len(body) - PREFIX) // 2
            row = audit_selection(train[token], test[token], picks[token], scores[token], OFFSET)
            out[arm] = row
            if row["status"] != "complete":
                continue
            oracle, count = half_scores(train[token], test[token], truth, case["pairing"])
            shared = {tuple(pair) for pair in row["pairs"]} & {tuple(pair) for pair in case["pairing"]}
            row.update(oracle_gain=(oracle[1] - oracle[0]) / count, oracle_separate_nats=oracle[0] / count,
                       oracle_pooled_nats=oracle[1] / count, starts_correct=8 - bin(row["mask"] ^ case["mask"]).count("1"),
                       true_pairs=len(shared))
    assert used == train.keys() and len(cases) == 2 * PACKETS
    summary = {}
    for language in books:
        cohort = [case for case in cases if case["language"] == language]
        grades = {}
        for arm in ("plant", "euler"):
            rows = [case[arm] for case in cohort if arm in case and case[arm]["status"] == "complete"]
            grades[arm] = aggregate(rows)
        plant, twin = grades["plant"], grades["euler"]
        grades["qualifies"] = (plant["complete"] == twin["complete"] == PACKETS and
                               plant["at_least_12"] >= 8 and plant["mean_gain"] >= .02 and twin["mean_gain"] < .02)
        summary[language] = grades
    audit = {"summary": summary, "cases": cases, "seconds": perf_counter() - began,
             "tiny": tiny(), "matrix_edges_replayed": 256 * 561 * sum(
                 case.get(arm, {}).get("status") == "complete" for case in cases for arm in ("plant", "euler"))}
    store(RESULTS / "primary_audit.json", audit)
    print(summary)


def aggregate(rows):
    result = {"complete": len(rows)}
    if rows:
        gains = [r["gain"] for r in rows]
        result.update(mean_gain=mean(gains), gain_range=[min(gains), max(gains)],
                      oracle_mean_gain=mean(r["oracle_gain"] for r in rows),
                      starts_correct=sum(r["starts_correct"] for r in rows),
                      exact_starts=sum(r["starts_correct"] == 8 for r in rows),
                      median_pairs=median(r["true_pairs"] for r in rows),
                      at_least_12=sum(r["true_pairs"] >= 12 for r in rows),
                      exact_matching=sum(r["true_pairs"] == 17 for r in rows),
                      exact_both=sum(r["true_pairs"] == 17 and r["starts_correct"] == 8 for r in rows))
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["tiny"]:
        print(tiny())
    else:
        assert not sys.argv[1:]
        primary()
