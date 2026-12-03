"""Reconstruct trigrams from the drawing and check literal equations by relations."""

import csv
import itertools
import json
from collections import Counter, defaultdict


def physical_packet(json_path, csv_path):
    panels = json.loads(json_path.read_text())["messages"]
    csv_rows = defaultdict(list)
    with csv_path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            csv_rows[row["message"]].append(row)

    packet = {}
    frame = {"trigrams": 0, "eyes": 0, "frame_values": {}}
    for name in ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"):
        panel = panels[name]
        rows = panel["rows"]
        assert panel["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
        groups = []
        used = set()
        for row in range(0, len(rows), 2):
            upper, lower = rows[row:row + 2]
            # Alternating triangles in each horizontal strip. Read from the inward
            # two-eye edge first, in opposite directions for successive triangles.
            for left in range(0, max(len(upper), len(lower)), 3):
                candidates = (
                    ((row, left), (row, left + 1), (row + 1, left)),
                    ((row + 1, left + 2), (row + 1, left + 1), (row, left + 2)),
                )
                for kind, triplet in zip(("up", "down"), candidates):
                    available = [point for point in triplet if point[1] < len(rows[point[0]])]
                    if not available:
                        continue
                    assert len(available) == 3 and not used.intersection(available)
                    used.update(available)
                    groups.append((row // 2, kind, triplet))
        assert len(used) == sum(map(len, rows))
        assert len(groups) == len(panel["trigrams"]) == len(csv_rows[name])

        values = []
        for i, (row_pair, kind, triplet) in enumerate(groups):
            digits = "".join(str(rows[r][c]) for r, c in triplet)
            value = int(digits, 5)
            raw = csv_rows[name][i]
            assert (int(raw["index"]), int(raw["row_pair"]), raw["type"]) == (i, row_pair, kind)
            assert (raw["digits_base5"], int(raw["value"])) == (digits, value)
            record = panel["trigrams"][i]
            assert (record["index"], record["row_pair"], record["type"]) == (i, row_pair, kind)
            assert record["coordinates"] == [list(point) for point in triplet]
            assert record["digits"] == list(map(int, digits))
            assert record["value"] == value
            values.append(value)
        assert values == panel["values"] and values[1] == 66
        packet[name] = tuple(values[1:])
        frame["trigrams"] += len(values)
        frame["eyes"] += len(used)
        frame["frame_values"][name] = values[0]
    return packet, frame


def injective(equations):
    return len(equations) == len({letter for letter, _ in equations}) == len({glyph for _, glyph in equations})


def first_conflict(letters, glyphs):
    for j in range(len(letters)):
        for i in range(j):
            if (letters[i] == letters[j]) != (glyphs[i] == glyphs[j]):
                return {"offsets": [i, j], "letters": letters[i] + letters[j], "glyphs": [glyphs[i], glyphs[j]]}
    return None


def verify(packet, source, reports):
    certificates = {}
    for expected in reports:
        start = expected["start"]
        counted = Counter()
        widths_by_body = defaultdict(Counter)
        first_failures = {}
        first_ok = []
        fits = []
        for name, cells in packet.items():
            glyphs = cells[start:start + len(source[0])]
            conflict = first_conflict(source[0], glyphs) if len(glyphs) == len(source[0]) else None
            if len(glyphs) < len(source[0]):
                first_failures[name] = {"runs_past_end": True}
            elif conflict is None:
                first_ok.append(name)
            else:
                conflict["body_cells"] = [start + offset for offset in conflict["offsets"]]
                conflict["raw_cells"] = [cell + 1 for cell in conflict["body_cells"]]
                first_failures[name] = conflict

            a, b, c, d = map(len, source)
            for first in range(3, 9):
                for wide in range(6, 17):
                    gap2 = start + a + first + b
                    greeting_at = gap2 + wide + c
                    if greeting_at + d > len(cells):
                        continue
                    counted["layouts"] += 1
                    widths_by_body[name][first + wide] += 1
                    greeting = set(zip(source[3], cells[greeting_at:greeting_at + d]))
                    counted["greeting_shape"] += injective(greeting)
                    if name not in first_ok:
                        continue
                    training = set(zip(source[0], cells[start:start + a]))
                    training.update(zip(source[1], cells[gap2 - b:gap2]))
                    training.update(zip(source[2], cells[greeting_at - c:greeting_at]))
                    if injective(training):
                        counted["training_layouts"] += 1
                        fits.append((name, (first, wide), training, cells[greeting_at:greeting_at + d]))

        for i, left in enumerate(packet):
            for right in list(packet)[i + 1:]:
                for t1, n1 in widths_by_body[left].items():
                    for t2, n2 in widths_by_body[right].items():
                        if t1 != t2:
                            counted["eligible_pairs"] += n1 * n2

        hits = []
        for (n1, w1, a, g1), (n2, w2, b, g2) in itertools.combinations(fits, 2):
            if n1 == n2 or sum(w1) == sum(w2):
                continue
            opening = a | b
            if not injective(opening):
                continue
            counted["joint_training"] += 1
            known = {x for x, _ in opening}
            forced = sum(letter in known for letter in source[3])
            if forced < 8:
                continue
            counted["enough_forced"] += 1
            all_ending = {(letter, glyph) for glyphs in (g1, g2) for letter, glyph in zip(source[3], glyphs)}
            if not {(letter, glyph) for letter, glyph in all_ending if letter in known} <= opening:
                continue
            counted["forced_match"] += 1
            if injective(opening | all_ending):
                hits.append(((n1, w1), (n2, w2)))

        assert first_ok == expected["starts_with_first_span"]
        assert sorted(hits) == expected["hits"]
        for key in ("layouts", "greeting_shape", "training_layouts", "eligible_pairs",
                    "joint_training", "enough_forced", "forced_match"):
            assert counted[key] == expected[key], (start, key, counted[key], expected[key])
        certificates[start] = first_failures
    return certificates


def relation_degree(relation):
    """Minimum alias cap for an exact inverse chart, or none if it is inconsistent."""
    if len(relation) != len({glyph for _, glyph in relation}):
        return None
    return max(Counter(letter for letter, _ in relation).values(), default=0)


def sections(cells, start, recipient, sender_see, source):
    """Split the body independently from the total width and work backwards."""
    a, b, c, d = map(len, source)
    right = start + a + recipient + b + sender_see + c + d
    if right > len(cells):
        return None
    greeting_at = right - d
    suffix_at = greeting_at - c
    title_end = suffix_at - sender_see
    training = set(zip(source[0], cells[start:start + a]))
    training.update(zip(source[1], cells[title_end - b:title_end]))
    training.update(zip(source[2], cells[suffix_at:greeting_at]))
    greeting = tuple(zip(source[3], cells[greeting_at:right]))
    return training, greeting


def verify_variants(packet, source, reported):
    a, _, _, d = map(len, source)
    head_coverage, greeting_coverage, training_coverage, complete_coverage = (Counter() for _ in range(4))
    all_widths = defaultdict(lambda: defaultdict(Counter))
    legal = defaultdict(list)
    n_layouts = 0
    for name, body in packet.items():
        firsts = {}
        for start in range(len(body) - a + 1):
            pairs = set(zip(source[0], body[start:start + a]))
            limit = relation_degree(pairs)
            if limit is not None:
                firsts[start] = pairs
                head_coverage[limit] += 1
        for start in range(len(body) - d + 1):
            pairs = set(zip(source[-1], body[start:start + d]))
            limit = relation_degree(pairs)
            if limit is not None:
                greeting_coverage[limit] += 1
        for recipient in range(3, 9):
            for sender_see in range(6, 17):
                n = len(body) - sum(map(len, source)) - recipient - sender_see + 1
                n_layouts += max(n, 0)
                for start in range(n):
                    all_widths[start][name][recipient + sender_see] += 1
                    if start not in firsts:
                        continue
                    training, greeting = sections(body, start, recipient, sender_see, source)
                    limit = relation_degree(training)
                    if limit is None:
                        continue
                    training_coverage[limit] += 1
                    full_limit = relation_degree(training.union(greeting))
                    if full_limit is not None:
                        complete_coverage[full_limit] += 1
                        legal[start].append((name, (recipient, sender_see), training, greeting))
    pairs_per_start = []
    for _, by_body in sorted(all_widths.items()):
        pairs = 0
        for left, right in itertools.combinations(by_body.values(), 2):
            pairs += sum(n * m for (g1, n), (g2, m) in itertools.product(left.items(), right.items()) if g1 != g2)
        pairs_per_start.append(pairs)
    assert reported["menu"] == (n_layouts, sum(pairs_per_start), pairs_per_start)

    counts = {cap: Counter() for cap in reported["counts"]}
    hits = {cap: [] for cap in reported["counts"]}
    order = {name: i for i, name in enumerate(packet)}
    for start, entries in legal.items():
        entries.sort(key=lambda row: (order[row[0]], row[1]))
        for (a, u, learn1, test1), (b, v, learn2, test2) in itertools.combinations(entries, 2):
            if a == b or sum(u) == sum(v):
                continue
            opening = learn1 | learn2
            limit = relation_degree(opening)
            if limit is None:
                continue
            whole = relation_degree(opening.union(test1, test2))
            known_glyphs = {glyph for _, glyph in opening}
            known_letters = {letter for letter, _ in opening}
            for cap in counts:
                if limit > cap:
                    continue
                counts[cap]["joint_training_among_full_local"] += 1
                if cap == 1:
                    n_forced = min(sum(letter in known_letters for letter, _ in test) for test in (test1, test2))
                else:
                    n_forced = min(sum(glyph in known_glyphs for _, glyph in test) for test in (test1, test2))
                if n_forced < 8:
                    continue
                counts[cap]["enough_forced_among_full_local"] += 1
                if whole is not None and whole <= cap:
                    hits[cap].append((start, (a, u), (b, v)))
                    counts[cap][start] += 1

    assert reported["counts"] == counts
    assert reported["hits"] == {cap: sorted(options) for cap, options in hits.items()}
    for key, counts in (("head_degrees", head_coverage), ("greeting_degrees", greeting_coverage),
                        ("training_degrees", training_coverage), ("complete_degrees", complete_coverage)):
        assert reported[key] == counts, key
