#!/usr/bin/env python3
"""Fixed-crib stationary homophone screen with sealed source charts."""

import json
import random
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W095.screen import ARMS, BODY_NAMES, CSV_NAMES, GAME, STARTS, load_panels, normalize

NOTE = ROOT / "notes/work/WORK_W115.md"
RESULT = ROOT / "results/work/W115/screen.json"
SEAL = ROOT / "results/work/W115/source_charts.json"
QUOTES = tuple(normalize(text) for text in GAME.values())
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
NULL_DRAWS = 399
NULL_SEED = 2026120311599
CONTROL_SEED = 2026120311501


@dataclass(frozen=True)
class Form:
    arm: str
    loon: str
    eggs: str
    novel: tuple


@dataclass(frozen=True)
class Span:
    body: str
    start: int
    glyphs: tuple

    @property
    def key(self):
        return self.body, self.start


@dataclass(frozen=True)
class Binding:
    span: Span
    chart: tuple


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def serialized(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def forms(quotes):
    loon, eggs = quotes
    joined_loon = loon.replace(" ", "")
    words = eggs.split(" ")
    for arm in ARMS:
        joiner = " " if arm == "spaced" else ""
        position = 0
        spans = []
        for word in words:
            spans.append(range(position, position + len(word)))
            position += len(word) + len(joiner)
        novel = tuple((index, left, right) for index, (left, right) in
                      enumerate(zip(spans, spans[1:]))
                      if words[index] + words[index + 1] not in joined_loon)
        yield Form(arm, loon if arm == "spaced" else joined_loon, joiner.join(words), novel)


def windows(bodies, width, starts=STARTS):
    for body, glyphs in bodies.items():
        for start in starts:
            if start + width <= len(glyphs):
                yield Span(body, start, glyphs[start:start + width])


def fit(text, glyphs, seed=(), cap=3):
    """Return the observed chart or a reason that the partial rule is illegal."""
    assert len(text) == len(glyphs)
    chart = dict(seed)
    for char, glyph in zip(text, glyphs):
        if chart.setdefault(glyph, char) != char:
            return None, "functionality"
    counts = Counter(chart.values())
    if any(count > cap for char, count in counts.items() if char != " "):
        return None, "alias_cap"
    return tuple(sorted(chart.items())), "legal"


def pairwise_fit(text, glyphs, cap=3):
    """Independent constraint check using symbol equality between positions."""
    if any(glyphs[i] == glyphs[j] and text[i] != text[j]
           for i, j in combinations(range(len(text)), 2)):
        return "functionality"
    if any(len({glyph for letter, glyph in zip(text, glyphs) if letter == char}) > cap
           for char in set(text) - {" "}):
        return "alias_cap"
    return "legal"


def local_windows(bodies, literal):
    legal = []
    reasons = Counter()
    for span in windows(bodies, len(literal)):
        chart, reason = fit(literal, span.glyphs)
        assert pairwise_fit(literal, span.glyphs) == reason
        reasons[reason] += 1
        if chart is not None:
            legal.append(Binding(span, chart))
    reasons["overhang"] = len(bodies) * len(STARTS) - sum(reasons.values())
    return tuple(legal), dict(reasons)


def prepare(bodies, quotes):
    return tuple((form, *local_windows(bodies, form.loon)) for form in forms(quotes))


def forecast(form, source, target):
    source_chart = dict(source.chart)
    predicted = [(i, source_chart[glyph]) for i, glyph in enumerate(target.glyphs)
                 if glyph in source_chart]
    correct = tuple(i for i, char in predicted if char == form.eggs[i] and char != " ")
    conflicts = tuple(i for i, char in predicted if char != form.eggs[i])
    glyph_count = len({target.glyphs[i] for i in correct})
    correct_positions = set(correct)
    novel = []
    for index, left, right in form.novel:
        n_left = len(correct_positions.intersection(left))
        n_right = len(correct_positions.intersection(right))
        if n_left + n_right >= 2:
            novel.append((index, n_left, n_right))
    return correct, conflicts, glyph_count, tuple(novel)


def replay_forecast(form, a, b):
    correct, conflicts = [], []
    for j, glyph in enumerate(b.glyphs):
        matches = [i for i, source_glyph in enumerate(a.glyphs) if source_glyph == glyph]
        if matches:
            if any(form.loon[i] != form.eggs[j] for i in matches):
                conflicts.append(j)
            elif form.eggs[j] != " ":
                correct.append(j)

    # Locate word boundaries from the spaced target vocabulary, independent of
    # the normalized form's ranges and of the source chart.
    words = QUOTES[1].split()
    target_text = "".join(form.eggs.split())
    name_words = []
    cursor = 0
    for word in words:
        name_words.append(target_text[cursor:cursor + len(word)])
        cursor += len(word)
    word_ids = [k for k, word in enumerate(name_words) for _ in word]
    if form.arm == "spaced":
        word_iter = iter(word_ids)
        word_ids = [None if char == " " else next(word_iter) for char in form.eggs]
    counts = Counter(word_ids[i] for i in correct)
    windows = tuple((i, counts[i], counts[i + 1]) for i in range(len(name_words) - 1)
                    if counts[i] + counts[i + 1] >= 2
                    and name_words[i] + name_words[i + 1] not in form.loon.replace(" ", ""))
    return tuple(correct), tuple(conflicts), len({b.glyphs[i] for i in correct}), windows


def round_trip(text, glyphs, chart):
    inverse = dict(chart)
    assert "".join(inverse[glyph] for glyph in glyphs) == text
    pools = {char: tuple(g for g, token in chart if token == char) for char in set(text)}
    alias_indices = tuple(pools[char].index(glyph) for char, glyph in zip(text, glyphs))
    assert tuple(pools[char][index] for char, index in zip(text, alias_indices)) == glyphs
    return alias_indices


def evaluate(form, source, target):
    correct, conflicts, glyph_count, novel = forecast(form, source, target)
    assert (correct, conflicts, glyph_count, novel) == replay_forecast(form, source.span, target)
    chart, reason = fit(form.eggs, target.glyphs, source.chart)
    assert reason == pairwise_fit(form.loon + form.eggs, source.span.glyphs + target.glyphs)
    if chart is None:
        return reason, None
    assert not conflicts
    if len(correct) < 8 or glyph_count < 4:
        stage = "prediction_floor"
    elif not novel:
        stage = "novelty_floor"
    else:
        stage = "qualified"
    return stage, {
        "loon": source.span.key,
        "eggs": target.key,
        "predicted_letter_positions": correct,
        "predicted_glyphs": glyph_count,
        "novel_word_pairs": novel,
        "loon_chart": source.chart,
        "union_chart": chart,
        "loon_alias_indices": round_trip(form.loon, source.span.glyphs, chart),
        "egg_alias_indices": round_trip(form.eggs, target.glyphs, chart),
    }


def matching(vertices, edges):
    """Choose a panel and recurse over leaving it unused or pairing it."""
    if len(vertices) < 2:
        return ()
    head, *rest = vertices
    best = matching(rest, edges)
    for tail in rest:
        edge = tuple(sorted((head, tail)))
        if edge in edges:
            attempt = (edge,) + matching([vertex for vertex in rest if vertex != tail], edges)
            if len(attempt) > len(best):
                best = attempt
    return best


def enumerate_edge_sets(edges, used=frozenset()):
    """Enumerate all disjoint edge sets in ascending index order."""
    yield 0
    for i, (left, right) in enumerate(edges):
        if left not in used and right not in used:
            yield from (1 + size for size in enumerate_edge_sets(edges[i + 1:], used | {left, right}))


def score(bodies, prepared, details=False):
    edges = set()
    stats = {}
    for form, sources, reasons in prepared:
        targets, target_reasons = local_windows(bodies, form.eggs)
        arm = {"loon_local": reasons, "egg_local": target_reasons}
        counts = Counter()
        witnesses = []
        for source, target in product(sources, targets):
            if source.span.body == target.span.body:
                continue
            stage, witness = evaluate(form, source, target.span)
            counts[stage] += 1
            if stage == "qualified":
                edges.add(tuple(sorted((source.span.body, target.span.body))))
            if witness is not None:
                witnesses.append({"stage": stage, **witness})
        arm.update({"compared_locally_legal_pairs": sum(counts.values()), "pair_stages": dict(counts),
                    "legal_unions": len(witnesses)})
        if details:
            arm.update(loon_spans=[binding.span.key for binding in sources],
                       egg_spans=[binding.span.key for binding in targets], witnesses=witnesses)
        stats[form.arm] = arm
    witness_edges = matching(tuple(bodies), edges)
    assert len(witness_edges) == max(enumerate_edge_sets(sorted(edges)))
    return {"score": len(witness_edges), "edges": sorted(edges), "matching": witness_edges, "arms": stats}


def source_nulls():
    rng = random.Random(NULL_SEED)
    for _ in range(NULL_DRAWS):
        draw = []
        for quote in QUOTES:
            classes = sorted(set(quote) - {" "})
            names = classes.copy()
            rng.shuffle(names)
            reassigned = quote.translate(str.maketrans(dict(zip(classes, names))))
            assert [i for i, token in enumerate(quote) if token == " "] == [
                i for i, token in enumerate(reassigned) if token == " "]
            assert all((quote[i] == quote[j]) == (reassigned[i] == reassigned[j])
                       for i, j in combinations(range(len(quote)), 2))
            draw.append(reassigned)
        yield tuple(draw)


def control_packet(index, prefer_overlap):
    seed = CONTROL_SEED + index + 16 * prefer_overlap
    rng = random.Random(seed)
    arm_index = index // 8
    form = tuple(forms(QUOTES))[arm_index]
    glyphs = list(range(83))
    rng.shuffle(glyphs)
    tokens = list(ALPHABET)
    rng.shuffle(tokens)
    pools = {}
    for i, token in enumerate(tokens):
        width = 3 if i < 23 else 2
        pools[token], glyphs = glyphs[:width], glyphs[width:]
    assert not glyphs

    def encode(literal, preferred=None):
        sequence = []
        for token in literal:
            previous = sequence[-1] if sequence else None
            available = [glyph for glyph in pools[token] if glyph != previous]
            if preferred is not None:
                available = [glyph for glyph in available if glyph in preferred] or available
            sequence.append(rng.choice(available))
        return tuple(sequence)

    placements = {}
    nominations = []
    for j in range(2):
        loon = BODY_NAMES[(index + 2 * j) % 9], STARTS[(index + j) % 7]
        eggs = BODY_NAMES[(index + 2 * j + 1) % 9], STARTS[(index + j + 3) % 7]
        loon_cipher = encode(form.loon)
        placements[loon[0]] = loon[1], loon_cipher
        placements[eggs[0]] = eggs[1], encode(form.eggs, frozenset(loon_cipher) if prefer_overlap else None)
        nominations.append((loon, eggs))

    positive = {}
    for panel in BODY_NAMES:
        start, span = placements.get(panel, (110, ()))
        body = []
        for _ in range(start):
            rejected = set(body[-1:])
            if len(body) == start - 1:
                rejected.update(span[:1])
            body.append(rng.choice([glyph for glyph in range(83) if glyph not in rejected]))
        body.extend(span)
        while len(body) < 110:
            body.append(rng.choice([glyph for glyph in range(83) if glyph != body[-1]]))
        positive[panel] = tuple(body)

    rival = dict(positive)
    for _, (panel, _) in nominations:
        permutation = list(range(83))
        rng.shuffle(permutation)
        rival[panel] = tuple(permutation[glyph] for glyph in positive[panel])
    assert all(a != b for bodies in (positive, rival) for body in bodies.values() for a, b in zip(body, body[1:]))
    return seed, form.arm, nominations, positive, rival


def controls():
    equality_fixtures = (
        ("AAAB", (0, 1, 2, 3), "legal"),
        ("AAAA", (0, 1, 2, 3), "alias_cap"),
        ("AABB", (0, 1, 2, 0), "functionality"),
        ("A A A A ", (0, 1, 0, 2, 0, 3, 0, 4), "legal"),
        ("A B", (0, 0, 1), "functionality"),
    )
    for text, glyphs, expected in equality_fixtures:
        assert fit(text, glyphs)[1] == pairwise_fit(text, glyphs) == expected
    assert fit("AA", (2, 3), ((0, "A"), (1, "A")))[1] == "alias_cap"

    vertices = tuple(range(5))
    all_edges = tuple(combinations(vertices, 2))
    for included in product((False, True), repeat=len(all_edges)):
        edges = [edge for edge, include in zip(all_edges, included) if include]
        assert len(matching(vertices, set(edges))) == max(enumerate_edge_sets(edges))

    packets = []
    for prefer_overlap, index in product((False, True), range(16)):
        seed, arm, nominated, planted, rival = control_packet(index, prefer_overlap)
        outcome = [score(bodies, prepare(bodies, QUOTES), details=True) for bodies in (planted, rival)]
        declared = []
        for loon, eggs in nominated:
            plant_witness = [row for row in outcome[0]["arms"][arm]["witnesses"]
                             if (row["loon"], row["eggs"]) == (loon, eggs)]
            assert len(plant_witness) == 1, (index, plant_witness)
            if prefer_overlap:
                assert plant_witness[0]["stage"] == "qualified", (index, plant_witness)
            assert loon in outcome[1]["arms"][arm]["loon_spans"]
            assert eggs in outcome[1]["arms"][arm]["egg_spans"]
            declared.append(plant_witness[0]["stage"])
        assert outcome[1]["score"] == 0, (index, outcome)
        if prefer_overlap:
            assert outcome[0]["score"] >= 2, (index, outcome)
        packets.append({"index": index, "seed": seed, "prefer_overlap": prefer_overlap,
                        "arm": arm, "nominations": nominated, "nominated_plant_stages": declared,
                        "plant": outcome[0], "rival": outcome[1]})
    return {"tiny_graphs": 2 ** len(all_edges), "constraint_fixtures": len(equality_fixtures) + 1,
            "packets": packets}


def audit_cells(bodies, observed):
    """Verify each survivor directly against archived physical eye orientations."""
    inputs = ROOT / "data/derived"
    archive = json.loads((inputs / "messages.json").read_bytes())["messages"]
    name_map = dict(zip(BODY_NAMES, CSV_NAMES))
    checks = {}
    for form in forms(QUOTES):
        arm = observed["arms"][form.arm]
        for role, literal in (("loon", form.loon), ("egg", form.eggs)):
            for panel, start in arm[f"{role}_spans"]:
                entry = archive[name_map[panel]]
                for pos in range(start, start + len(literal)):
                    stored_index = pos + 1
                    record = entry["trigrams"][stored_index]
                    coords = record["coordinates"]
                    digits = tuple(entry["rows"][r][c] for r, c in coords)
                    assert digits == tuple(record["digits"])
                    assert int("".join(map(str, digits)), 5) == bodies[panel][pos]
                    checks[panel, pos] = {"body": panel, "body_index": pos, "stored_index": stored_index,
                                          "coordinates": coords, "digits": digits, "glyph": bodies[panel][pos]}
    return list(checks.values())


def main():
    start, clock = utc(), perf_counter()
    control_check = controls()
    control_seconds = perf_counter() - clock
    if sys.argv[1:] == ["--controls"]:
        print(json.dumps({"packets": len(control_check["packets"]), "seconds": control_seconds,
                          "uniform_plant_scores": [packet["plant"]["score"] for packet in control_check["packets"]
                                                   if not packet["prefer_overlap"]]}))
        return
    assert not sys.argv[1:]

    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## ", 1)[0].strip()
    source_draws = (QUOTES, *source_nulls())
    bodies, eye_hashes = load_panels()
    load_seconds = perf_counter() - clock - control_seconds
    prepared = [prepare(bodies, quotes) for quotes in source_draws]
    seal = serialized({"sealed_utc": utc(), "packets": [
        {"loon": quotes[0], "arms": {form.arm: {"reasons": reasons,
            "charts": [(binding.span.key, binding.chart) for binding in sources]}
            for form, sources, reasons in packet}}
        for quotes, packet in zip(source_draws, prepared)]})
    SEAL.write_bytes(seal)
    assert SEAL.read_bytes() == seal
    sealed_seconds = perf_counter() - clock

    observed = score(bodies, prepared[0], details=True)
    nulls = [{"quotes": quotes, **score(bodies, packet)}
             for quotes, packet in zip(source_draws[1:], prepared[1:])]
    observed["physical_cells"] = audit_cells(bodies, observed)
    n_upper = sum(null["score"] >= observed["score"] for null in nulls)
    receipt = {
        "started_utc": start, "finished_utc": utc(), "wall_seconds": perf_counter() - clock,
        "control_seconds": control_seconds, "load_and_null_generation_seconds": load_seconds,
        "seal_complete_elapsed_seconds": sealed_seconds,
        "inputs": eye_hashes, "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "code_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "sealed_source_bank": {"file": str(SEAL.relative_to(ROOT)), "bytes": len(seal),
                               "sha256": sha256(seal).hexdigest()},
        "body_lengths": {key: len(value) for key, value in bodies.items()},
        "starts": STARTS, "quotes": QUOTES, "controls": control_check,
        "observed": observed, "nulls": nulls, "inclusive_tail": [1 + n_upper, 1 + len(nulls)],
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    print(json.dumps({"observed": {k: v for k, v in observed.items() if k != "physical_cells"},
                      "null_scores": Counter(null["score"] for null in nulls),
                      "inclusive_tail": receipt["inclusive_tail"], "seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    main()
