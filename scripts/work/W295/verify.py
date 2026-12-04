"""Independent polynomial inverse, source, full frame, score, and null checks."""

import itertools
import math
from collections import Counter, defaultdict

from protocol import INDICATOR, KEYS, LENGTHS, MOD, MUTABLE, PALETTES, PAYLOAD, TERMS, hamming
from work.W273.audit import convolution, forward, head_weights, impulse


def emit(plaintext, key, modulus=MOD, indicator=INDICATOR):
    return [indicator, *forward(plaintext, key, modulus)]


def no_double(body):
    return len(body) == 1 + sum(body[t - 1] != body[t] for t in range(1, len(body)))


def independent_census(packet, shared_head_counts=None):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(body[0] == INDICATOR and no_double(body) for body in packet)
    assert all(all(0 <= rank < MOD for rank in body) for body in packet)
    heads = packet[0][1:25]
    result = {language: {} for language in PALETTES}
    for key in KEYS:
        weights = head_weights(key)
        for t in range(len(heads)):
            value = sum(weight * rank for weight, rank in zip(weights, heads[t::-1])) % MOD
            if value not in PALETTES["FI"]:
                break
        else:
            weights = impulse(key, max(PAYLOAD))
            if shared_head_counts is not None:
                prefix_ranks = set(convolution(packet[0][1:48], weights))
                for language, palette in PALETTES.items():
                    shared_head_counts[language] += prefix_ranks <= palette
            decoded = []
            for body in packet:
                plain = convolution(body[1:], weights)
                if any(rank not in PALETTES["FI"] for rank in plain):
                    break
                decoded.append(plain)
            else:
                ranks = {rank for body in decoded for rank in body}
                for language, palette in PALETTES.items():
                    if ranks <= palette:
                        result[language][key] = decoded
    return result


def check_solution(packet, actual, counts, cutoffs, shared_head_counts=None):
    assert actual["status"] == "complete"
    verified = independent_census(packet, shared_head_counts)
    accepted = []
    for language, expected in verified.items():
        rows = [row for row in actual["census"] if row["language"] == language]
        key_text = {tuple(row["key"]): row["text"] for row in rows}
        assert key_text == expected and len(rows) == len(expected)
        triples = Counter({(a, b, c): n for a, b, c, n in counts[language]})
        contexts = Counter()
        for (a, b, _), n in triples.items():
            contexts[a, b] += n
        for row in rows:
            assert [emit(body, row["key"]) for body in row["text"]] == packet
            values = [
                math.log((1 + triples[body[t - 2], body[t - 1], body[t]])
                         / (len(PALETTES[language]) + contexts[body[t - 2], body[t - 1]]))
                for body in row["text"] for t in range(2, len(body))
            ]
            assert len(values) == TERMS and math.fsum(values) / len(values) == row["score"]
            if cutoffs[language] is None or cutoffs[language] <= row["score"]:
                accepted.append(row)
    accepted.sort(key=lambda row: (-row["score"], *row["key"], row["language"]))
    assert actual["offer"] == (accepted[0] if accepted else None)
    return verified


def check_source(plant, books, used):
    language = plant["language"]
    assert tuple(plant["key"]) in KEYS
    assert tuple(map(len, plant["text"])) == PAYLOAD
    assert len(plant["windows"]) == len(PAYLOAD) == len(plant["source_proposals"])
    assert all(1 <= attempts <= 256 for attempts in plant["source_proposals"])
    for (rune, start, end), plain, cipher in zip(plant["windows"], plant["text"], plant["cipher"]):
        assert rune in plant["runes"] and 0 <= start < end <= len(books[language][rune])
        assert all(rune != r or end <= lo or start >= hi for r, lo, hi in used[language])
        used[language].append((rune, start, end))
        assert list(books[language][rune][start:end]) == plain
        assert set(plain) <= PALETTES[language]
        assert cipher == emit(plain, plant["key"]) and no_double(cipher)


def alternate_by_root(trail):
    """Independent eligibility test using directed reachability to the end vertex."""
    terminal = trail[-1]
    for offset, start in enumerate(trail[:-1]):
        remaining = Counter(zip(trail[offset:], trail[offset + 1:]))
        for edge in remaining:
            source, successor = edge
            if source != start or successor == trail[offset + 1]:
                continue
            reverse = defaultdict(set)
            vertices = {successor, terminal}
            for (left, right), weight in remaining.items():
                if weight > ((left, right) == edge):
                    reverse[right].add(left)
                    vertices.update((left, right))
            frontier, seen = [terminal], {terminal}
            while frontier:
                for rank in reverse[frontier.pop()] - seen:
                    seen.add(rank)
                    frontier.append(rank)
            if seen == vertices:
                return True
    return False


def edge_counts(body):
    return Counter(zip(body, body[1:]))


def check_null(parent, null, kind):
    distance = hamming(parent, null)
    assert distance and 4 * distance >= MUTABLE[kind]
    moved, eligible = 0, 0
    for source, trial in zip(parent, null):
        assert len(source) == len(trial) and trial[0] == INDICATOR
        assert no_double(trial) and Counter(source) == Counter(trial)
        moved += source != trial
        if kind == "histogram":
            assert source[:24] == trial[:24]
        elif kind == "euler24":
            assert source[:25] == trial[:25] and source[-1] == trial[-1]
            assert edge_counts(source) == edge_counts(trial)
        else:
            assert kind == "euler48tail12"
            assert source[:48] == trial[:48] and source[-12:] == trial[-12:]
            assert edge_counts(source) == edge_counts(trial)
            has_alternative = alternate_by_root(source[47:-11])
            assert has_alternative == (source != trial)
            eligible += has_alternative
    return {"changed": distance, "moved_bodies": moved,
            "eligible_bodies": eligible if kind == "euler48tail12" else None}


def tiny_euler():
    from cases import alternative_exists

    records = []
    for length in range(1, 9):
        words = [path for path in itertools.product(range(3), repeat=length)
                 if all(a != b for a, b in zip(path, path[1:]))]
        memberships = Counter((path[0], path[-1], tuple(sorted(edge_counts(path).items())))
                              for path in words)
        ambiguous = 0
        for path in words:
            signature = path[0], path[-1], tuple(sorted(edge_counts(path).items()))
            alternatives = memberships[signature] > 1
            assert alternate_by_root(path) == alternative_exists(path) == alternatives
            ambiguous += alternatives
        records.append({"length": length, "trails": len(words), "ambiguous_trails": ambiguous})
    return records


def tiny_fields():
    from cases import encrypt
    from protocol import frame, unframe
    from work.W273.selector import decode, legal

    receipts = []
    for q in (3, 5):
        indicator = q - 1
        keys = tuple(itertools.product(range(1, q), repeat=2))
        words = [word for n in range(6) for word in itertools.product(range(q), repeat=n)]
        for key in keys:
            weights = impulse(key, 5, q)
            for word in words:
                cipher = frame(encrypt(word, key, q), indicator)
                assert cipher == emit(word, key, q, indicator)
                for sentinel in (indicator, 0):
                    framed = [sentinel, *cipher[1:]]
                    assert decode(unframe(framed, sentinel), key, modulus=q) == list(word)
                inverse = convolution(word, weights, q)
                assert emit(inverse, key, q, indicator) == [indicator, *word]
                assert decode(word, key, modulus=q) == inverse
        palette = set(range(q - 1))
        expected = {}
        for plaintext in itertools.product(palette, repeat=5):
            first, second = plaintext[:3], plaintext[3:]
            for key in keys:
                bodies = (tuple(emit(first, key, q, indicator)), tuple(emit(second, key, q, indicator)))
                expected.setdefault(bodies, {})[key] = [list(first), list(second)]
        eligible_packets, ambiguous = 0, 0
        for ciphertext in itertools.product(range(q), repeat=5):
            bodies = ((indicator, *ciphertext[:3]), (indicator, *ciphertext[3:]))
            plain_bodies = [unframe(body, indicator) for body in bodies]
            truth = expected.get(bodies, {})
            assert legal(plain_bodies, palette, keys, q) == truth
            assert not legal(bodies, palette, keys, q)
            if all(no_double(body) for body in bodies):
                distinct = {tuple(tuple(body) for body in row) for row in truth.values()}
                eligible_packets += 1
                ambiguous += len(distinct) > 1
        receipts.append({"field": q, "words_times_keys_each_direction": len(words) * len(keys),
                         "all_censuses": q ** 5, "no_double_censuses": eligible_packets,
                         "ambiguous_no_double_censuses": ambiguous})
    return receipts
