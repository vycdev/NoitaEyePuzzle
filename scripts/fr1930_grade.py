"""Grade an opened synthetic Finnish read using its public source recipe and crib."""
from collections import defaultdict
from hashlib import sha256

from cd1917_intake import audit
from cz1759_model import prefix_lengths
from ft1578_runtime import ROOT, read, verify
from jp1746_model import Components
from ls1748_data import alphabet, encode
from nj1775_run import parse_body

FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
SOURCES = ROOT / "results/sealjm_1902_20261127/SOURCES.json"


def planted_letter_sets(packet, source):
    """Enclose all plaintexts consistent with the source recipe and supplied letters.

    At a tree split the generator can replace the first new letter. Allow the
    whole alphabet there, which yields conservative grades if the crib leaves
    any of those positions unresolved.
    """
    frame = read(FRAME)["framing"]
    raw = (ROOT / verify(source["raw"])["path"]).read_text(encoding="utf-8-sig")
    _, text = parse_body(raw)
    assert sha256(text.encode()).hexdigest() == source["normalized_sha256"]
    assert len(text) == source["normalized_chars"]
    corpus = encode(text, alphabet(packet["n"]))
    corpus = corpus[len(corpus) // 4:3 * len(corpus) // 4]
    sizes, width = frame["lengths"], max(frame["lengths"])
    assert sizes == list(map(len, packet["crib"]))
    offsets = [[(0, t) for t in range(width)] for _ in sizes]
    split_variables = set()
    branch = 0
    for depth, children in frame["opening_tree"]:
        parent = offsets[children[0][0]][:depth]
        for group in children:
            branch += 1
            row = parent + [(branch, t) for t in range(depth, width)]
            split_variables.add((branch, depth))
            for message in group:
                offsets[message] = row

    copies = Components()
    for i, s, j, t, n in frame["planted_windows"]:
        for k in range(n):
            copies.join((i, s + k), (j, t + k))
    coordinates = {(m, t): offsets[m][t] for m, size in enumerate(sizes) for t in range(size)}
    for group in copies.groups():
        origin = coordinates[min(group)]
        for point in group:
            coordinates[point] = origin

    supplied = {}
    variables = defaultdict(set)
    for (m, t), (branch, offset) in coordinates.items():
        variables[branch].add(offset)
        letter = packet["crib"][m][t]
        if letter is not None:
            assert supplied.setdefault((branch, offset), letter) == letter

    domain = {}
    data = {}
    for branch, positions in sorted(variables.items()):
        required = sorted((t, supplied[branch, t]) for t in positions
                          if (branch, t) in supplied and (branch, t) not in split_variables)
        if required:
            first, letter = required[0]
            token = bytes([letter])
            index = corpus.find(token, first)
            allowed = []
            while 0 <= index < first + len(corpus) - width:
                start = index - first
                if all(corpus[start + offset] == x for offset, x in required[1:]):
                    allowed.append(start)
                index = corpus.find(token, index + 1)
        else:
            allowed = range(len(corpus) - width)
        assert allowed, (source["id"], branch)
        data[branch] = dict(offsets=len(allowed), exact_constraints=len(required))
        for t in positions:
            key = branch, t
            if key in supplied:
                domain[key] = frozenset({supplied[key]})
            elif key in split_variables:
                domain[key] = frozenset(range(packet["a"]))
            else:
                domain[key] = frozenset(corpus[start + t] for start in allowed)
    cards = [[domain[coordinates[m, t]] for t in range(size)] for m, size in enumerate(sizes)]
    ambiguous = sum(len(options) > 1 for body in cards for options in body)
    if not ambiguous:
        reconstructed = [[next(iter(xs)) for xs in body] for body in cards]
        assert prefix_lengths(reconstructed) == list(map(tuple, frame["opening_pairs"]))
    return cards, dict(ambiguous_cells=ambiguous, branches=data)


def grade_opened(tag, packet, key):
    replay = audit(packet, key)
    source = read(SOURCES)["selected"][tag]
    options, details = planted_letter_sets(packet, source)
    mismatches = []
    uncertain = []
    for m, body in enumerate(key["plaintext"]):
        for t, letter in enumerate(body):
            possible = options[m][t]
            if letter not in possible:
                mismatches.append([m, t])
            elif len(possible) > 1:
                uncertain.append([m, t])
    upper = replay["letters"] - len(mismatches)
    lower = upper - len(uncertain)
    return dict(read=lower >= 1007, readable_grade="PASS" if lower >= 1007 else
                "BELOW_98" if upper < 1007 else "INDETERMINATE",
                correct_letters=lower if lower == upper else None,
                correct_letters_bounds=[lower, upper], replay=replay,
                definite_replay_equivalent_differences=mismatches,
                potentially_differing_cells=uncertain,
                grading_reference="Pinned public synthetic source recipe and packet crib",
                source=source["raw"], reconstruction=details)
