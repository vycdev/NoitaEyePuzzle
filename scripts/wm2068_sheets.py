"""Make bilingual copy-window practice sheets and their geometry controls."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from random import Random

from wm2068_build import OUT, ROOT, WORK, awake, check, checkpoint, environment, pin, read, verify, write

from dr2012_model import IDENTITY, LENGTHS, N, SPACE, encrypt, make_key, replay, trace
from el1774_model import universal_no_double
from nj1775_model import bank
from ra1941_model import derangement
from wc2048_sheets import Lexicon, audit_sheet, draw_source, shuffled, wide4, wrong_windows
from wj1969_windows import agrees, equalities
from wl2011_cases import source_parts

DEV_LABELS = ("P-EN1", "P-EN2", "G-EN1", "G-EN2", "P-FI1", "P-FI2", "G-FI1", "G-FI2")
DEV_SIZES = (10, 11, 12, 14, 14, 13, 12, 10)
FRESH_LABELS = ("P12-EN1", "P12-EN2", "P12-FI1", "P12-FI2")
DEV_ROOT = "step-2068/2026-11-29/wm2068-v1/dev"


def seed(root, *parts):
    key = "/".join(map(str, (root, *parts)))
    return int.from_bytes(sha256(key.encode()).digest()[:8], "little")


def layout():
    data = read(OUT / "GEOMETRY.json")
    assert data["n"] == N and data["lengths"] == LENGTHS
    pairs = sorted(set(equalities(data["windows"])))
    assert pairs == [(tuple(a), tuple(b)) for a, b in data["cell_pairs"]]
    forks = {(i, j): d for i, j, d in data["opening_pairs"]}
    assert len(pairs) == 246 and all(i < j and s != t and min(s, t) > forks[i, j]
                                    for (i, s), (j, t) in pairs)
    return data


def packet(glyphs, deck, space, ties, tag_seed):
    return dict(glyphs=glyphs, deck=deck, space=space, ties=ties, seed=tag_seed)


def random_move(rng, size, site):
    while True:
        row = derangement(rng, rng.sample(range(N), size))
        if row[site] != (site - 1) % N:
            return row


def draw(geometry, parts, book, root, tag, size):
    check()
    path = ROOT / verify(book["file"])["path"]
    lexicon = Lexicon(path, book["lex_limit"])
    plain, source = draw_source(geometry, lexicon, parts, root, tag, book["lex_limit"], check)
    rng = Random(seed(root, tag, "space-move"))
    sites = list(bank("no-adjacent", seed(root, tag, "bank")))
    deck = Random(seed(root, tag, "deck")).sample(range(N), N)
    for attempt in range(1, 1001):
        check()
        row = random_move(rng, size, sites[SPACE])
        if universal_no_double(row, SPACE, sites):
            break
    else:
        raise RuntimeError("No universally safe space move on this draw")
    key = make_key(deck, 1, sites, row)
    glyphs = encrypt(key, plain)
    audit_sheet(geometry, plain, glyphs)
    assert trace(key, glyphs) == plain and agrees(plain, equalities(geometry["windows"]))
    assert replay(key, plain, glyphs) == LENGTHS
    return dict(key=key, plain=plain, glyphs=glyphs, size=size,
                source=dict(book=book["id"], move_draws=attempt, **source))


def scramble(deck, root, tag, errors):
    rng = Random(seed(root, tag, "scrambled", errors))
    wrong = rng.sample(range(N), errors)
    order = derangement(rng, wrong)
    result = [deck[order[p]] for p in IDENTITY]
    assert sum(a != b for a, b in zip(deck, result, strict=True)) == errors
    return result


def shifted_ties(geometry, plain):
    windows = wrong_windows(geometry, plain, 0)
    if windows is not None:
        return sorted(set(equalities(windows))), "whole diagonal groups"
    # Keep the body pair, change only one clock by the nearest feasible shift,
    # and require a different planted symbol. Reserve all original edges.
    forks = {(i, j): d for i, j, d in geometry["opening_pairs"]}
    used = {(tuple(a), tuple(b)) for a, b in geometry["cell_pairs"]}
    pairs = []
    for (i, s), (j, t) in geometry["cell_pairs"]:
        floor = forks[i, j] + 1
        for delta in range(1, max(LENGTHS)):
            choices = [((i, s), (j, t+d)) for d in (delta, -delta)
                       if floor <= t+d < len(plain[j]) and s != t+d]
            choices += [((i, s+d), (j, t)) for d in (delta, -delta)
                        if floor <= s+d < len(plain[i]) and s+d != t]
            found = next((e for e in choices if e not in used and not agrees(plain, [e])), None)
            if found:
                used.add(found)
                pairs.append(found)
                break
        else:
            raise RuntimeError("Could not match a distinct shifted edge")
    assert len(pairs) == 246 and not any(agrees(plain, [e]) for e in pairs)
    return sorted(pairs), "nearest distinct shifted clocks"


def w4(geometry, donor, root, tag):
    key = donor["key"]
    glyphs, info = wide4(geometry, dict(sites=key["sites"], q=key["physical"], plaintext=donor["plain"]),
                         root, tag, check)
    audit_sheet(geometry, donor["plain"], glyphs)
    return glyphs, info


def paths(stage):
    panel = WORK / stage
    solver = panel / "solver"
    evaluator = panel / "evaluator"
    for directory in (solver, evaluator):
        directory.mkdir(parents=True, exist_ok=True)
    return solver, evaluator


def save_panel(stage, cases, answers, metadata):
    solver, evaluator = paths(stage)
    index = {}
    assert set(cases) == set(metadata)
    for tag, value in cases.items():
        assert set(value) == {"glyphs", "deck", "space", "ties", "seed"}
        incoming = solver / f"{tag}.in.json"
        write(incoming, value)
        index[tag] = dict(input=pin(incoming), **metadata[tag])
    # The fresh runner keeps answers in evaluator memory until after output
    # sealing. Development answers are retained for the opened pilot.
    if answers is not None:
        for tag, value in answers.items():
            target = evaluator / f"{tag}.json"
            write(target, value)
            index[tag]["answer"] = pin(target)
    return index


def dev():
    check()
    checkpoint("STAGE0_SHEETS_START", status="RUNNING")
    geometry = layout()
    books = read(OUT / "INTAKE_BUILD.json")["inputs"]["books"]
    parts = source_parts(geometry)
    cases, answers, metadata = {}, {}, {}
    for label, size in zip(DEV_LABELS, DEV_SIZES, strict=True):
        answer = draw(geometry, parts, books[label], DEV_ROOT, label, size)
        assert all(answer["plain"] != old["plain"] for old in answers.values())
        deck = answer["key"]["physical"]
        site = answer["key"]["sites"][SPACE]
        for rung, supplied in (("A", deck), ("B", scramble(deck, DEV_ROOT, label, 16))):
            tag = f"{rung}-{label}"
            cases[tag] = packet(answer["glyphs"], supplied, site, geometry["cell_pairs"],
                                seed(DEV_ROOT, tag, "solver"))
            answers[tag] = answer
            metadata[tag] = dict(role=rung, size=size, book=books[label]["id"], source=answer["source"])
        if label in ("P-EN1", "P-FI1"):
            tag = f"shift-{label}"
            ties, mode = shifted_ties(geometry, answer["plain"])
            cases[tag] = cases[f"B-{label}"] | dict(ties=ties, seed=seed(DEV_ROOT, tag, "solver"))
            answers[tag] = answer
            metadata[tag] = dict(role="shift", size=size, mode=mode)
        if label == "P-EN1":
            tag = "W4"
            glyphs, info = w4(geometry, answer, DEV_ROOT, tag)
            cases[tag] = cases[f"B-{label}"] | dict(glyphs=glyphs, seed=seed(DEV_ROOT, tag, "solver"))
            answers[tag] = answer
            metadata[tag] = dict(role="W4", size=size, reference="matched Separator donor", **info)
        print(label, "generation passed", round(awake(), 3), flush=True)
    index = save_panel("dev", cases, answers, metadata)
    checkpoint("STAGE0", status="PASS", unique_pairs=246, bodies=72, characters=8216,
               schedule="18 retained (trimmed) spans, unequal clocks and post-fork",
               dev_sheets=8, no_adjacent_doubles=True, independent_replay="physical and coordinates",
               layout=pin(OUT / "GEOMETRY.json"), dev_inputs=index)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("dev",))
    parser.parse_args()
    dev()
