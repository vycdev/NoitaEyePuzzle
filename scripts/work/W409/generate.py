"""Draw W409 synthetic tickets and keep generator answers out of the scorer's input."""

from bisect import bisect_left
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W409"
NOTE = ROOT / "notes/work/WORK_W409.md"
sys.path.insert(0, str(HERE.parent / "W363"))
from corpus import book_bytes, sections


LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
EDITIONS = ("EN", "FI")
DOSES = (25, 50)
ARMS = ("edge", "interior", "shuffled")
COUNT = 16
SEED = "20261203409:primary"


def rng(*parts):
    return random.Random(":".join(map(str, (SEED,) + parts)))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def load_words(edition):
    blob = book_bytes(edition)
    words = {number: text.split() for number, text in sections(edition, blob).items()}
    return words, hashlib.sha256(blob).hexdigest()


def inventory(words):
    training = [word for number in range(1, 17) for word in words[number] if len(word) >= 5]
    counts = [Counter(word[:2] for word in training), Counter(word[-2:] for word in training)]
    return [sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:8] for counter in counts]


def sample_envelopes(words, draw, count, reserve=(), runos=range(17, 51), letters=2 * max(LENGTHS)):
    candidates = []
    for number in runos:
        prefix = [0]
        for word in words[number]:
            prefix.append(prefix[-1] + len(word))
        for start, offset in enumerate(prefix[:-1]):
            end = bisect_left(prefix, offset + letters, start + 1)
            if end < len(prefix):
                candidates.append((number, start, end))
    draw.shuffle(candidates)
    occupied = {number: bytearray(len(words[number])) for number in runos}
    for number, start, end in reserve:
        if number in occupied:
            occupied[number][start:end] = b"\x01" * (end - start)
    selected = []
    for number, start, end in candidates:
        mask = occupied[number]
        if not any(mask[start:end]):
            mask[start:end] = b"\x01" * (end - start)
            selected.append([number, start, end])
            if len(selected) == count:
                return selected
    raise ValueError(f"only {len(selected)} disjoint envelopes")


def make_plan(words, nominal, dose, priority):
    by_word = Counter(site[0] for site in priority)
    eligible_count = 0
    raw_count = 0
    for index, word in enumerate(words):
        raw_count += len(word)
        eligible_count += by_word[index]
        target = (dose * eligible_count + 50) // 100
        if raw_count - target > nominal:
            eligible_count -= by_word[index]
            break
    else:
        raise ValueError("exhausted entire envelope before the nominal cap")
    target = (dose * eligible_count + 50) // 100
    eligible = [site for site in priority if site[0] < index]
    assert len(eligible) == eligible_count
    return words[:index], eligible_count, sorted(eligible[:target])


def eligible_sites(words, code):
    return [
        (index, start, code[side][bigram])
        for index, word in enumerate(words)
        if len(word) >= 5
        for side, (start, bigram) in enumerate(((0, word[:2]), (len(word) - 2, word[-2:])))
        if bigram in code[side]
    ]


def compress(words, edits):
    by_word = {}
    for index, start, tag in edits:
        by_word.setdefault(index, []).append((start, tag))
    output = []
    for index, word in enumerate(words):
        cursor = 0
        encoded = []
        for start, tag in by_word.get(index, ()):
            assert start >= cursor
            encoded.extend(word[cursor:start])
            encoded.append(tag)
            cursor = start + 2
        encoded.extend(word[cursor:])
        output.append(encoded)
    return output


def interior_plan(words, edits, draw):
    tags = [tag for _, _, tag in edits]
    draw.shuffle(tags)
    destinations = draw.sample([i for i, word in enumerate(words) if len(word) >= 5], len(tags))
    return sorted((index, draw.randrange(1, len(words[index]) - 2), tag)
                  for index, tag in zip(destinations, tags))


def shuffle_positions(words, draw):
    orders = [list(range(len(word))) for word in words]
    for order in orders:
        draw.shuffle(order)
    return [[word[i] for i in order] for word, order in zip(words, orders)], orders


def transmit(words, mapping):
    tokens = []
    ends = []
    for word in words:
        tokens.extend(mapping[symbol] for symbol in word)
        ends.append(len(tokens))
    return [tokens, ends]


def codebook(inventories):
    return [{pair: f"{role}{rank}" for rank, (pair, _) in enumerate(items)}
            for role, items in zip(("P", "S"), inventories)]


def named_map(words, code, draw):
    alphabet = sorted({ch for rune in words.values() for word in rune for ch in word})
    alphabet.extend(tag for role in code for tag in role.values())
    return dict(zip(alphabet, draw.sample(range(83), len(alphabet))))


def build():
    bank, answers = [], {}
    for edition in EDITIONS:
        words, digest = load_words(edition)
        inventories = inventory(words)
        code = codebook(inventories)
        selected = sample_envelopes(words, rng("roots", edition), COUNT * len(LENGTHS))
        answers[edition] = {"sha256": digest, "inventory": inventories, "packets": []}
        for packet in range(COUNT):
            naming = named_map(words, code, rng("naming", edition, packet))
            packet_roots = selected[packet * len(LENGTHS):(packet + 1) * len(LENGTHS)]
            truth = {"roots": packet_roots, "naming": naming, "doses": {}}
            answers[edition]["packets"].append(truth)
            for dose in DOSES:
                arms = {arm: [] for arm in ARMS}
                truth["doses"][dose] = []
                for body, (nominal, (runo, lo, hi)) in enumerate(zip(LENGTHS, packet_roots)):
                    envelope = words[runo][lo:hi]
                    sites = eligible_sites(envelope, code)
                    rng("sites", edition, packet, body).shuffle(sites)
                    ranks = {cell: rank for rank, cell in enumerate(sites)}
                    passage, eligible, edge_edits = make_plan(envelope, nominal, dose, ranks)
                    interior = interior_plan(passage, edge_edits, rng("interior", edition, packet, dose, body))
                    edge = compress(passage, edge_edits)
                    shuffled, orders = shuffle_positions(edge, rng("shuffle", edition, packet, dose, body))
                    arms["edge"].append(transmit(edge, naming))
                    arms["interior"].append(transmit(compress(passage, interior), naming))
                    arms["shuffled"].append(transmit(shuffled, naming))
                    truth["doses"][dose].append({"words": len(passage), "eligible": eligible,
                        "edge": edge_edits, "interior": interior, "shuffle": orders})
                for arm in ARMS:
                    bank.append(((edition, packet, dose, arm), arms[arm]))
    rng("tickets").shuffle(bank)
    views, lookup = {}, {}
    for index, (conditions, bodies) in enumerate(bank):
        ticket = f"t{index:03d}"
        views[ticket] = bodies
        lookup[ticket] = conditions
    return views, {"editions": answers, "lookup": lookup}


def main():
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n")[1].split("\n## ")[0]
    assert "Fixed at " in protocol and "20261203409:primary" in protocol
    assert not (BULK / "primary_views.json").exists()
    views, answers = build()
    answers["protocol_sha256"] = hashlib.sha256(protocol.encode()).hexdigest()
    write(BULK / "primary_views.json", views)
    write(BULK / "primary_answers.json", answers)
    print(f"wrote {len(views)} opaque tickets")


if __name__ == "__main__":
    main()
