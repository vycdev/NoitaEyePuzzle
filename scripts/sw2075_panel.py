"""Draw synthetic Separator sheets and construct matched, solver-only packets."""

from hashlib import sha256
from itertools import pairwise
from random import Random

from dr2012_model import LENGTHS, N, SPACE, legal, make_key, replay, shuffle_control, support, w4_control
from pl1988_model import Sheets
from pr2058_frames import generate
from sw2075_setup import BR, HD, PR, ROOT, check, dev_cases, pin, read, site_set, verify
from ws1993_cases import separator_key

SEEDS = "step-2075/2026-11-29/sw2075-v1"
TAGS = ("en1", "en2", "fi1", "fi2")
SIZES = (10, 12, 14, 13)
W4_FAILURE = "W4 exact-count control generator ran out of its fixed completion attempts"


def seed(*parts):
    label = "/".join(map(str, (SEEDS, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def scramble(deck, label, errors):
    rng = Random(seed(label, errors, "scramble"))
    wrong = rng.sample(range(N), errors)
    donor = wrong[:]
    while any(a == b for a, b in zip(wrong, donor, strict=True)):
        rng.shuffle(donor)
    damaged = deck[:]
    for a, b in zip(wrong, donor, strict=True):
        damaged[a] = deck[b]
    assert sum(a != b for a, b in zip(damaged, deck, strict=True)) == errors
    return damaged


def inputs():
    protocol = read(PR / "PROTOCOL.json")
    frozen = read(BR / "FREEZE.json")
    framing, = (p for p in frozen["inputs"] if p["path"].endswith("/framing.json"))
    fragments = [p for p in frozen["inputs"] if p["path"].endswith("/fragments.json")]
    for base, stages in (
        (BR, ("stage2", "stage3", "stage3_scrambled_32", "stage3_scrambled_48",
              "stage3_paired_64", "stage3_random_83", "stage3_site_en1", "stage3_site_fi1")),
        (HD, ("stage3",)),
    ):
        for stage in stages:
            path = base / "generated" / stage / "fragments.json"
            if path.is_file():
                fragments.append(pin(path))
    for spec in (framing, *fragments, *(b["raw"] for b in protocol["books"].values())):
        verify(spec)
    return dict(framing=framing, fragments=fragments, books=protocol["books"])


def source_pool(plan, additional=()):
    frame = read(ROOT / verify(plan["framing"])["path"])
    known = set(frame["known_fragments"])
    for spec in plan["fragments"]:
        known.update(read(ROOT / verify(spec)["path"]))
    known.update(additional)
    return Sheets(frame["frame"], known)


def draw(pool, plan, tag, size, label, end):
    book = plan["books"][tag]
    case = generate(pool, book, ROOT, f"{SEEDS}/{label}/{tag}", size, lambda: check(end))
    assert support(case["key"]) == size
    assert all(a != b for body in case["glyphs"] for a, b in pairwise(body))
    assert replay(case["key"], case["plain"], case["glyphs"]) == LENGTHS
    return case


def row(case, label, errors=24, *, control=False, site=None, move=None, deck=None):
    key = case["key"]
    deck = scramble(key["physical"], label, errors) if deck is None else deck
    move = key["row"] if move is None else move
    packet = dict(glyphs=case["glyphs"], move=move, deck=deck)
    if site is not None:
        assert site in site_set(move)
        packet["site"] = site
    return dict(case=case, packet=packet, role=label, control=control, errors=errors)


def pilot():
    return {label: row(case, f"pilot/{label}") for label, case, _ in dev_cases()}


def independent_key(key, label, end):
    for attempt in range(128):
        check(end)
        deck, rows, bank = separator_key(seed(label, attempt, "bank"), seed(label, attempt, "move"), support(key))
        candidate = make_key(deck, 1, bank, rows[SPACE])
        if legal(candidate) and candidate["row"] != key["row"]:
            return candidate, attempt
    raise RuntimeError("Independent Separator control key generation exhausted")


def gate(plan, end):
    pool = source_pool(plan)
    plants = {tag: draw(pool, plan, tag, size, "gate", end) for tag, size in zip(TAGS, SIZES, strict=True)}
    tasks = {tag: row(case, f"gate/{tag}") for tag, case in plants.items()}
    w4 = None
    for tag, parent in plants.items():
        for attempt in range(4):
            try:
                w4 = w4_control(parent, seed("gate", "W4", tag, attempt), lambda: check(end))
            except RuntimeError as exc:
                if str(exc) != W4_FAILURE:
                    raise
            else:
                break
        if w4 is not None:
            break
    if w4 is None:
        raise RuntimeError("The frozen W4 attempts exhausted across all four parents")
    key = parent["key"]
    start = tasks[tag]["packet"]["deck"]
    w4["matching"].update(parent=tag, w4_label_attempt=attempt)
    shuffled = shuffle_control(parent, seed("gate", "shuffle", tag))
    shuffled["matching"]["parent"] = tag
    random_key, attempt = independent_key(key, "gate/random-key", end)
    from dr2012_model import encrypt
    cipher = encrypt(random_key, parent["plain"])
    assert replay(random_key, parent["plain"], cipher) == LENGTHS
    assert cipher != parent["glyphs"] and all(a != b for body in cipher for a, b in pairwise(body))
    independent = dict(glyphs=cipher, key=key, generation_key=random_key, generation_attempt=attempt,
                       parent=tag)
    for label, case in (("W4", w4), ("shuffle", shuffled), ("random-key", independent)):
        tasks[label] = row(case, f"gate/{label}", control=True, deck=start, move=key["row"])
    wrong = draw(pool, plan, "fi2", 12, "gate/wrong-move", end)
    candidate, attempt = independent_key(wrong["key"], "gate/wrong-move-supplied", end)
    wrong["supplied_move_draw_attempt"] = attempt
    tasks["wrong-move"] = row(wrong, "gate/wrong-move", control=True, move=candidate["row"])
    return tasks, sorted(pool.known_fragments)


def edit_move(key, count, label, end):
    """Use disjoint transpositions within moved entries, preserving width and legal readers."""
    move = key["row"]
    active = [p for p, source in enumerate(move) if p != source]
    rng = Random(seed(label, "near-move"))
    for attempt in range(128):
        check(end)
        picks = rng.sample(active, 2 * count)
        pairs = list(zip(picks[::2], picks[1::2], strict=True))
        edited = move[:]
        for a, b in pairs:
            edited[a], edited[b] = edited[b], edited[a]
        if support(dict(row=edited)) == len(active) and legal(dict(key, row=edited)):
            return edited, pairs, attempt
    raise RuntimeError("Fixed near-move edit menu exhausted")


def extension(plan, fragments, end):
    pool = source_pool(plan, fragments)
    tasks = {}
    for errors, tag, size in ((32, "en1", 11), (48, "fi1", 14)):
        label = f"site-{errors}"
        case = draw(pool, plan, tag, size, f"extension/{label}", end)
        tasks[label] = row(case, f"extension/{label}", errors)
    for edits, tag, size in ((1, "en2", 12), (2, "fi1", 13), (4, "fi2", 14)):
        label = f"edits-{edits}"
        case = draw(pool, plan, tag, size, f"extension/{label}", end)
        key = case["key"]
        move, pairs, attempt = edit_move(key, edits, label, end)
        case.update(move_edits=pairs, move_edit_attempt=attempt)
        tasks[label] = row(case, f"extension/{label}", 16, site=key["sites"][SPACE], move=move)
    return tasks, sorted(pool.known_fragments)
