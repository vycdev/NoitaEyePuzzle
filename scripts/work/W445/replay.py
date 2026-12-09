"""Independently verify source insertions, selector choices, and complete reversal ranks."""

from bisect import bisect_left
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import accumulate, combinations, groupby, product
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W445"
RESULTS = ROOT / "results/work/W445"
CLAIMS = {"plant", "order", "phase"}
MARKS = ("A0", "A1", "A2", "B0", "B1", "B2")
SPECIAL = MARKS + tuple("D" + tag for tag in MARKS)
BOOKS = {"EN": "kalevala_english_pg5186.txt", "FI": "kalevala_finnish_pg7000.txt"}
PREVIOUS = "20261203409:primary"


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rng(seed, *parts):
    return random.Random(":".join(str(part) for part in (seed,) + parts))


def words_from_public_book(edition):
    path = ROOT / "data/reference_texts" / BOOKS[edition]
    root_path = path.relative_to(ROOT).as_posix()
    manifest = load(ROOT / "data/reference_texts/kalevala_manifest.json")
    pin, = (entry for entry in manifest if entry["path"] == root_path)
    blob = path.read_bytes()
    assert len(blob) == pin["size_bytes"]
    assert hashlib.sha256(blob).hexdigest() == pin["sha256"]
    sections = []
    section = None
    skip_title = False
    for line in blob.decode("utf-8-sig").splitlines():
        if line == "EPILOGUE" and edition == "EN":
            break
        if line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        if edition == "EN":
            heading = re.fullmatch(r"RUNE [MDCLXVI]+\.", line)
        else:
            stripped = line.rstrip()
            heading = line.startswith(" ") and stripped.strip().endswith(" runo")
            heading = heading and stripped.strip().split()[0].isalpha()
        if heading:
            section = []
            sections.append(section)
            skip_title = edition == "EN"
        elif skip_title:
            skip_title = False
        elif section is not None:
            normalized = unicodedata.normalize("NFC", line).upper()
            section.extend("".join(part) for letters, part in groupby(normalized, str.isalpha) if letters)
    assert len(sections) == 50 and all(sections)
    return dict(enumerate(sections, 1)), pin["sha256"]


def independent_roots(words, draw, quota, occupied=(), letters=272):
    positions = []
    for rune in range(17, 51):
        offsets = [0, *accumulate(map(len, words[rune]))]
        for lo, start in enumerate(offsets[:-1]):
            hi = bisect_left(offsets, start + letters, lo + 1)
            if hi < len(offsets):
                positions.append([rune, lo, hi])
    draw.shuffle(positions)
    intervals = {rune: [] for rune in range(17, 51)}
    for rune, lo, hi in occupied:
        intervals[rune].append((lo, hi))
    for interval_list in intervals.values():
        interval_list.sort()

    result = []
    for position in positions:
        rune, lo, hi = position
        spans = intervals[rune]
        index = bisect_left(spans, (lo, hi))
        if index and spans[index - 1][1] > lo:
            continue
        if index < len(spans) and spans[index][0] < hi:
            continue
        spans.insert(index, (lo, hi))
        result.append(position)
        if len(result) == quota:
            return result
    raise AssertionError(("root quota", len(result), quota))


def check_draw(envelope, plan, cap, seed, edition, packet, body):
    draw = rng(seed, "marks", edition, packet, body)
    starts = [0, *accumulate(map(len, envelope))]
    events = []
    taken = None
    for word_index, word in enumerate(envelope):
        if starts[word_index] >= 24 and len(word) in range(5, 10):
            if draw.random() < 3 / 10:
                space = 1 + draw.randrange(3)
                a = MARKS[draw.randrange(3)]
                b = MARKS[3 + draw.randrange(3)]
                events.append([word_index, space, a, b])
        if starts[word_index + 1] + 4 * len(events) > cap:
            taken = word_index
            break
    assert taken == plan["used_words"]
    words = envelope[:taken]
    events = [event for event in events if event[0] < taken]
    assert events == plan["marks"]
    painted = {word_index: len(words[word_index]) - space for word_index, space, *_ in events}
    slots = [idx for idx in range(taken) if starts[idx] >= 24]
    gaps = [(idx, gap) for idx in slots if idx not in painted for gap in range(1, len(words[idx]))]
    assert len(gaps) == plan["initial_decoy_capacity"]
    extended = len(gaps) < 2 * len(events)
    if extended:
        gaps += [(idx, gap) for idx, stop in painted.items() for gap in range(stop)]
    decoy_draw = rng(seed, "decoys", edition, packet, body)
    sites = decoy_draw.sample(gaps, 2 * len(events))
    singles = ["D" + tag for event in events for tag in event[2:]]
    decoy_draw.shuffle(singles)
    assert sorted([i, gap, mark] for (i, gap), mark in zip(sites, singles)) == plan["decoys"]
    flip = rng(seed, "order", edition, packet, body)
    assert plan["flips"] == [flip.randrange(2) for _ in events]
    rotate = rng(seed, "phase", edition, packet, body)
    assert plan["shift"] == (rotate.randrange(1, len(slots)) if len(slots) >= 2 else 0)
    return words, slots, extended


def pair_sites(tape, a, b, opening=24):
    """Literal index scan for cross-role hits, including coincidental neighbors."""
    forward = []
    reverse = []
    for i, label in enumerate(tape):
        if i < opening:
            continue
        if label in a:
            for j in range(i + 2, min(len(tape), i + 5)):
                if tape[j] in b:
                    forward.append([i, j, label, tape[j]])
        elif label in b:
            for j in range(i + 2, min(len(tape), i + 5)):
                if tape[j] in a:
                    reverse.append([i, j, label, tape[j]])
    return forward, reverse


def build_word_insertions(words, plan, slots, arm):
    """Build raw letter events plus separate absolute-gap mark events, then sort."""
    starts = [0, *accumulate(map(len, words))]
    letters = "".join(words)
    merged = [(pos, 2, ("letter", pos), char) for pos, char in enumerate(letters)]
    for index, (word, gap, char) in enumerate(plan["decoys"]):
        merged.append((starts[word] + gap, 1, ("decoy", index), char))
    end_words = []
    for index, (word, gap, a, b) in enumerate(plan["marks"]):
        destination = word
        if arm == "phase":
            destination = slots[(slots.index(word) + plan["shift"]) % len(slots)]
        if arm == "order" and plan["flips"][index]:
            a, b = b, a
        merged.append((starts[word + 1] - gap, 1, ("first", index), a))
        merged.append((starts[destination + 1], 0, ("last", index), b))
        end_words.append(destination)
    return sorted(merged), end_words


def verify_body(words, plan, slots, naming, frames, extended):
    ar = set(naming[tag] for tag in MARKS[:3])
    br = set(naming[tag] for tag in MARKS[3:])
    known = ar | br | {naming[tag] for tag in SPECIAL[6:]}
    all_counts = {}
    moves = {}
    intended = {}
    original_b = {}
    total_tokens = sum(map(len, words)) + 4 * len(plan["marks"])
    for arm in ("plant", "order", "phase"):
        merged, b_words = build_word_insertions(words, plan, slots, arm)
        sites = {identity: pos for pos, (_, _, identity, _) in enumerate(merged)}
        rebuilt = [naming[char] for _, _, _, char in merged]
        assert rebuilt == frames[arm]
        assert len(rebuilt) == total_tokens and not set(rebuilt[:24]) & known
        assert [x for x in rebuilt if x not in known] == [naming[ch] for word in words for ch in word]
        counts = Counter(rebuilt)
        assert all(counts[naming[tag]] == counts[naming["D" + tag]] for tag in MARKS)
        forward, reverse = pair_sites(rebuilt, ar, br)
        intended[arm] = []
        moves[arm] = []
        for index, (word, gap, a, b) in enumerate(plan["marks"]):
            first = sites["first", index]
            last = sites["last", index]
            expected = (naming[b], naming[a]) if arm == "order" and plan["flips"][index] else (naming[a], naming[b])
            assert (rebuilt[first], rebuilt[last]) == expected
            if arm != "phase":
                assert last - first == gap + 1
            if arm == "plant":
                original_b[index] = last
            intended[arm].append([first, last, gap + 1])
            moves[arm].append([b_words[index] - word, last - original_b[index], last - first])
        all_counts[arm] = {
            "length": len(rebuilt),
            "histogram": dict(sorted(Counter(j - i if direction == 1 else i - j
                                             for direction, hits in ((1, forward), (-1, reverse))
                                             for i, j, *_ in hits).items())),
            "partner": intended[arm],
            "moves": moves[arm],
        }
    assert Counter(frames["plant"]) == Counter(frames["order"]) == Counter(frames["phase"])
    return {"extension": extended, "raw": sum(map(len, words)), "slots": len(slots), "arms": all_counts}


def replay_sources(tapes, truth, extra=None, root_sampler=independent_roots):
    outputs = {}
    ticket_for = {tuple(key): ticket for ticket, key in truth["lookup"].items()}
    assert len(ticket_for) == len(tapes)
    for edition, packets in truth["editions"].items():
        words, digest = words_from_public_book(edition)
        assert digest == truth["books"][edition]
        prior = independent_roots(words, rng(PREVIOUS, "roots", edition), 144)
        if extra:
            prior += extra[edition]
        caps = truth["caps"]
        roots = root_sampler(words, rng(truth["seed"], "roots", edition), len(packets) * len(caps),
                             prior, truth.get("letters", 272))
        assert roots == [root for packet in packets for root in packet["roots"]]
        inventory = sorted(set("".join(word for rune in words.values() for word in rune))) + list(SPECIAL)
        outputs[edition] = []
        for packet_index, packet in enumerate(packets):
            values = rng(truth["seed"], "naming", edition, packet_index).sample(range(83), len(inventory))
            naming = dict(zip(inventory, values))
            assert packet["naming"] == naming
            body_outputs = []
            for body, ((rune, lo, hi), cap, plan) in enumerate(zip(packet["roots"], caps, packet["bodies"])):
                source, slots, extended = check_draw(words[rune][lo:hi], plan, cap, truth["seed"],
                                                     edition, packet_index, body)
                frames = {arm: tapes[ticket_for[edition, packet_index, arm]][body] for arm in CLAIMS}
                body_outputs.append(verify_body(source, plan, slots, naming, frames, extended))
            outputs[edition].append(body_outputs)
    ticket_sequence = [(edition, packet, arm) for edition in ("EN", "FI")
                       for packet in range(len(truth["editions"][edition]))
                       for arm in ("plant", "order", "phase")]
    rng(truth["seed"], "tickets").shuffle(ticket_sequence)
    assert ticket_sequence == [tuple(key) for _, key in sorted(truth["lookup"].items())]
    return outputs


def directed_counts(tape, opening=24):
    events = ((a, b) for i, a in enumerate(tape) if i >= opening
              for b in tape[i + 2:i + 5])
    return Counter(events)


def shortlist(tapes):
    ordered_counts = Counter(a for tape in tapes for a in tape)
    small = set(sorted(ordered_counts, key=ordered_counts.get)[:12])
    return [label for label in ordered_counts if label in small]


@lru_cache(maxsize=13)
def six_sets(size):
    return tuple(combinations(range(size), 6))


def partition_fit(matrix):
    """For each six-label union, pick its three largest skew row totals."""
    size = len(matrix)
    if size < 6:
        return 0, (-1, -1, -1), (-1, -1, -1)
    best_score = -1
    best_roles = None
    for union in six_sets(size):
        a, b, c, d, e, f = union
        ma, mb, mc, md, me, mf = [matrix[i] for i in union]
        totals = (
            ma[b] + ma[c] + ma[d] + ma[e] + ma[f],
            mb[a] + mb[c] + mb[d] + mb[e] + mb[f],
            mc[a] + mc[b] + mc[d] + mc[e] + mc[f],
            md[a] + md[b] + md[c] + md[e] + md[f],
            me[a] + me[b] + me[c] + me[d] + me[f],
            mf[a] + mf[b] + mf[c] + mf[d] + mf[e],
        )
        order = sorted(range(6), key=totals.__getitem__, reverse=True)
        score = sum(totals[i] for i in order[:3])
        if score < best_score:
            continue
        roles = tuple(sorted(union[i] for i in order[:3])), tuple(sorted(union[i] for i in order[3:]))
        if score > best_score or roles < best_roles:
            best_score, best_roles = score, roles
    return best_score, *best_roles


def exact_signed_tail(values):
    observed = sum(values)
    possibilities = [0]
    for value in values:
        possibilities = [x + sign * value for x in possibilities for sign in (-1, 1)]
    return [sum(score >= observed for score in possibilities), len(possibilities)]


def tiny_reversal():
    checked = 0
    for length in range(8):
        for tape in product(range(3), repeat=length):
            for opening in range(3):
                prefix, suffix = tape[:opening], tape[opening:]
                direct = directed_counts(tape, opening)
                backward = directed_counts(prefix + suffix[::-1], opening)
                assert backward == Counter({(b, a): n for (a, b), n in direct.items()})
                for a, b in combinations(range(3), 2):
                    first, last = pair_sites(tape, {a}, {b}, opening)
                    assert (len(first), len(last)) == (direct[a, b], direct[b, a])
                checked += 1
    return checked


def verify_trace(tapes, trace, train):
    suffixes = [tape[24:] for tape in tapes]
    training_pairs = [(directed_counts(tape, 0), directed_counts(tape[::-1], 0)) for tape in suffixes[:train]]
    for mask, (record_score, record_a, record_b, record_pool, record_pairs) in enumerate(trace):
        flags = [(mask >> i) & 1 for i in range(train)]
        oriented = [tape[::-1] if flip else tape for tape, flip in zip(suffixes, flags)]
        pool = shortlist(oriented)
        assert pool == record_pool
        combined = Counter()
        for pair, flip in zip(training_pairs, flags):
            combined.update(pair[flip])
        table = [[combined[a, b] - combined[b, a] for b in pool] for a in pool]
        score, a, b = partition_fit(table)
        a = [pool[x] if x >= 0 else -1 for x in a]
        b = [pool[x] if x >= 0 else -1 for x in b]
        assert (score, a, b) == (record_score, record_a, record_b)
        local_hits = []
        for tape in suffixes[train:]:
            forward, reverse = pair_sites(tape, a, b, 0)
            backward_forward, backward_reverse = pair_sites(tape[::-1], a, b, 0)
            local_hits.append(((len(forward), len(reverse)), (len(backward_forward), len(backward_reverse))))
        for mask2, recorded in enumerate(record_pairs):
            totals = [0, 0]
            for i, possible in enumerate(local_hits):
                forward, reverse = possible[(mask2 >> i) & 1]
                totals[0] += forward
                totals[1] += reverse
            assert totals == recorded
    f, r = trace[0][4][0]
    difference = f - r
    histogram = Counter(f - r for row in trace for f, r in row[4])
    tail = [sum(count for score, count in histogram.items() if score >= difference),
            sum(histogram.values())]
    return tail


def summary_row(tape, trace, train, truth_roles, tail):
    _, a, b, pool, _ = trace[0]
    observed_pairs = [pair_sites(body, a, b) for body in tape[train:]]
    f = sum(len(forward) for forward, _ in observed_pairs)
    r = sum(len(reverse) for _, reverse in observed_pairs)
    assert [f, r] == trace[0][4][0]
    oracle = [(len(forward), len(reverse))
              for forward, reverse in (pair_sites(body, *truth_roles) for body in tape[train:])]
    return {
        "train": trace[0][0], "chosen": [a, b], "pool": pool, "f": f, "r": r, "tail": tail,
        "call": f + r >= 12 and 20 * tail[0] <= tail[1],
        "truth": set(a) == set(truth_roles[0]) and set(b) == set(truth_roles[1]),
        "swap": set(b) == set(truth_roles[0]) and set(a) == set(truth_roles[1]),
        "role_in_pool": [len(set(pool) & set(role)) for role in truth_roles],
        "oracle": oracle, "oracle_tail": exact_signed_tail([i - j for i, j in oracle]),
        "selected_hits": observed_pairs,
    }


def sealed_inputs(stage):
    tape_path = BULK / f"{stage}_tapes.json"
    score_path = BULK / f"{stage}_scores.json"
    seal = (BULK / f"{stage}_scores.sha256").read_text().strip()
    assert sha(score_path) == seal
    scores = load(score_path)
    assert sha(tape_path) == scores["input_sha256"]
    return load(tape_path), scores, seal


def main():
    start = time.monotonic()
    stage = sys.argv[1]
    tapes, scores, seal = sealed_inputs(stage)
    truth = load(BULK / f"{stage}_truth.json")
    sources = replay_sources(tapes, truth)
    tiny = tiny_reversal()
    rows = {}
    for ticket, tape in tapes.items():
        edition, packet, arm = truth["lookup"][ticket]
        chart = truth["editions"][edition][packet]["naming"]
        roles = [tuple(chart[tag] for tag in MARKS[:3]), tuple(chart[tag] for tag in MARKS[3:])]
        trace = scores["traces"][ticket]
        tail = verify_trace(tape, trace, scores["train"])
        row = summary_row(tape, trace, scores["train"], roles, tail)
        row.update(edition=edition, packet=packet, arm=arm)
        rows[ticket] = row
    with (RESULTS / f"{stage}_replay.json").open("x", encoding="utf-8") as file:
        json.dump({"scores_sha256": seal, "tiny_cases": tiny, "rows": rows,
                   "source_audit": sources}, file, separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(rows)} exact traces and {tiny} tiny reversal checks in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
