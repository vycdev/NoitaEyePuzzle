"""Check W127 from original physical rows and equality relations."""

import importlib.util
import json
from itertools import combinations as pairs
from pathlib import Path


SALUTATION = tuple(map(chr, (0x0627, 0x0644, 0x0633, 0x0644, 0x0627,
                            0x0645, 0x0639, 0x0644, 0x064A, 0x0643)))
TRANSITION = tuple(map(chr, (0x0623, 0x0645, 0x0627, 0x0628, 0x0639, 0x062F)))


def physical_bodies(path, names):
    root = Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("w127_corpus", root / "scripts/corpus.py")
    corpus = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(corpus)
    messages = json.loads(path.read_text(encoding="utf-8"))["messages"]
    assert tuple(corpus.NAMES) == tuple(names)
    bodies = []
    for name in names:
        message = messages[name]
        triangles = corpus.triangles(message["rows"])
        assert triangles == message["trigrams"]
        values = tuple(triangle["value"] for triangle in triangles)
        assert values == tuple(message["values"])
        bodies.append(values[1:])
    return tuple(bodies)


def equality_shape(letters, glyphs):
    return all(
        (letters[i] == letters[j]) == (glyphs[i] == glyphs[j])
        for i, j in pairs(range(len(letters)), 2)
    )


def evaluate(bodies, salutation, transition, menu):
    """Use equality of cell pairs and literal-position agreement across bodies."""
    stages = {}
    witness_groups = []
    transition_reuse = [
        (index, salutation.index(letter))
        for index, letter in enumerate(transition)
        if letter in salutation
    ]
    for body_index, body in enumerate(bodies):
        for s, t in menu:
            head = tuple(body[s + i] for i in range(len(salutation)))
            tail = tuple(body[t + i] for i in range(len(transition)))
            sal_ok = equality_shape(salutation, head)
            trans_ok = equality_shape(transition, tail)
            correct = None
            joint = False
            if sal_ok:
                correct = sum(head[j] == tail[i] for i, j in transition_reuse)
                joint = correct == len(transition_reuse) and correct >= 2 and equality_shape(
                    salutation + transition, head + tail
                )
            site = (body_index, s, t)
            stages[site] = (sal_ok, trans_ok, correct, joint)
            if joint:
                for signature, group in witness_groups:
                    if all(a == b for a, b in zip(signature, head + tail)):
                        group.append(site)
                        break
                else:
                    witness_groups.append((head + tail, [site]))
    return stages, sorted(tuple(group) for _, group in witness_groups)


def check_known_fields(body, chart, s, t):
    inverse = {glyph: letter for letter, glyph in chart.items()}
    assert len(inverse) == len(chart)
    assert tuple(inverse[body[s + i]] for i in range(10)) == SALUTATION
    assert tuple(inverse[body[t + i]] for i in range(6)) == TRANSITION


def salutation_conflicts(bodies, starts):
    """Return one pair of physical body cells that falsifies each failed head."""
    conflicts = []
    for body_index, body in enumerate(bodies):
        for start in starts:
            all_pairs = pairs(range(10), 2)
            for i, j in all_pairs:
                a, b = body[start + i], body[start + j]
                if (SALUTATION[i] == SALUTATION[j]) != (a == b):
                    conflicts.append([body_index, start, start + i, start + j, a, b])
                    break
    return conflicts
