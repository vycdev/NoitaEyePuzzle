"""Use public practice corpora to verify a recovered 1738 development text."""

from collections import defaultdict
from pathlib import Path
import re
import unicodedata

from jp1746_checks import geometry, record
from jp1746_model import Components, infer, physical
from jp1746_solver import BASE, RUN, digest, read
from cl1466_engine import load_case


INTAKE = Path("results/top8_57_1734_20261124/SEALED_800_INPUTS.json")


def corpus_symbols(path):
    body = unicodedata.normalize("NFKD", path.read_text().lower())
    body = "".join(c for c in body if not unicodedata.combining(c))
    return re.sub("[^a-z]+", " ", body).strip()


def symbol(text):
    return "abcdefghijklmnopqrstuvwxyz "[text]


def regenerate(case, geo, branch, corpus):
    """Overapproximate all source draws consistent with the 800 supplied letters.

    The frozen generator makes one independent corpus draw per opening-tree
    child. Ignore RNG coupling and permit any edited fork-head symbol. A letter
    agreed by every remaining draw then agrees with the original draw.
    """
    n, lengths = len(case.crib), list(map(len, case.crib))
    connected = Components()
    for b, length in enumerate(lengths):
        for t in range(length):
            connected.root((b, t))
    for left, right in geo["S3"]["fixed_background"]:
        connected.join(tuple(left), tuple(right))
    for win in geo["S3"]["windows"]:
        for k in range(win["n"]):
            connected.join((win["i"], win["s"] + k), (win["j"], win["t"] + k))

    ownership = [[(-1, -1)] * size for size in lengths]
    for group, (depth, children) in enumerate(geo["opening_tree"]):
        for child, members in enumerate(children):
            for body in members:
                ownership[body][depth:] = [(group, child)] * (lengths[body] - depth)

    required, cells = defaultdict(dict), defaultdict(list)
    edits = set(map(tuple, branch["edits"]))
    answer = [[None] * length for length in lengths]
    for group in connected.groups():
        b, t = min(group)
        shift = ownership[b][t]
        active = [(i, j) for i, j in group if (i, j) not in edits]
        known = {case.crib[i][j] for i, j in active if case.crib[i][j] is not None}
        assert len(known) <= 1
        if known:
            value, = known
            for i, j in active:
                answer[i][j] = value
        elif active:
            if shift[0] == -1 or t != geo["opening_tree"][shift[0]][0]:
                cells[shift].append((t, active))
        if known and shift[0] >= 0 and t != geo["opening_tree"][shift[0]][0]:
            previous = required[shift].setdefault(t, symbol(value))
            assert previous == symbol(value)
    for i, j in edits:
        answer[i][j] = case.crib[i][j]

    candidate_counts = {}
    for shift, unresolved in cells.items():
        constraints = sorted(required[shift].items())
        offsets = [p for p in range(len(corpus) - max(lengths))
                   if all(corpus[p + t] == letter for t, letter in constraints)]
        assert offsets, (shift, constraints)
        candidate_counts[str(shift)] = len(offsets)
        for t, group in unresolved:
            possible = {corpus[p + t] for p in offsets}
            if len(possible) == 1:
                value = "abcdefghijklmnopqrstuvwxyz ".index(possible.pop())
                for i, j in group:
                    answer[i][j] = value
    return answer, candidate_counts


def grade(label):
    source = next(x for x in read(RUN / "pilot.json")["cases"] if x["label"] == label)
    case = load_case(source["packet"])
    g = geometry()
    branches, _ = infer(case, g["windows"], g["edits"])
    assert len(branches) == 1
    geo = read("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
    spec = read(INTAKE)["sources"][label]["body"]
    path = Path(spec["path"])
    assert digest(path) == spec["sha256"] and path.stat().st_size == spec["bytes"]
    expected, draws = regenerate(case, geo, branches[0], corpus_symbols(path))
    witness = BASE / label / "witness_0.json"
    if not witness.exists():
        return dict(recovered=None, resolved=sum(v is not None for line in expected for v in line),
                    compatible_draw_counts=draws, source_hash=spec["sha256"])
    key = read(witness)["key"]
    packet = read(source["packet"])
    replay = physical(packet, key, branches)
    assert replay is not None and replay["messages"] == 9
    pairs = [(a, b) for line, planted in zip(key["plaintext"], expected, strict=True)
             for a, b in zip(line, planted, strict=True)]
    known = sum(b is not None for _, b in pairs)
    correct = sum(a == b for a, b in pairs)
    proposal = read(source["proposal"])
    omitted = [i for i, row in enumerate(key["T"]) if row not in proposal["rankings"][i]]
    return dict(recovered=correct, resolved=known, total=len(pairs),
                equivalent=True, pass_98=correct >= 1007, unknown=len(pairs)-known,
                compatible_draw_counts=draws, source_hash=spec["sha256"],
                recovered_rows_outside_v6=omitted, replay=replay, witness_sha256=digest(witness))


if __name__ == "__main__":
    record("PILOT_GRADES", cases={label: grade(label) for label in ("en0", "en1")})
