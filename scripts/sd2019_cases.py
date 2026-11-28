"""Prepare synthetic space-decision packets without putting answers on the wire."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from random import Random
import shutil

from cd1917_intake import encode as encode_rows
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from dr2012_model import replay as replay_named
from el1774_model import paired_moves
from fm1577_common import decrypt
from fs1883_geometry import LENGTHS, scan
from ft1578_runtime import ROOT, pin, read, verify
from ra1941_model import A
from ss1942_inputs import derive, frozen_key
from wb2008_cases import shuffle_preserving_windows
from wb2008_model import prefix_schedule
from wj1969_cases import book_tokens, physical
from wj1969_windows import equalities, project

WB_REV = "7ba7d4877"
CO_REV = "815395ed8"
MD_REV = "3403b46d2"
WB_DIRECTORY = "windowbank_2008_20261128"
CO_DIRECTORY = "deckready_2012_20261128"
MD_DIRECTORY = "movedeck_2014_20261128"
LANE_1 = ROOT.with_name("NoitaEyePuzzle")
LANE_2 = ROOT.with_name("NoitaEyePuzzle-lane2")
OUT = ROOT / "results/spacedeck_2019_20261128"
BUILD = OUT / "generated/build"
ARCHIVE = OUT / "generated/archive"
SPACE = A - 1
PILOT = {"en2": None, "fi1": None, "fi2": None, "en11": "EN1"}
FRESH = {"fresh-en1": "EN1", "fresh-fi1": "FI1", "fresh-en2": "EN2", "fresh-fi2": "FI2"}
PILOT_CONTROLS = {"wrong": "en2", "W4": "fi1", "shuffle": "en1"}
FRESH_CONTROLS = {"fresh-W4": "fresh-fi1", "fresh-shuffle": "fresh-en1"}


def seed(label):
    return int.from_bytes(sha256(f"sd2019-v1/{label}".encode()).digest()[:8], "big")


def archived(name, spec, source=LANE_2):
    origin = source / spec["path"]
    verify(spec, origin)
    local = ARCHIVE / name
    if local.exists():
        verify(spec, local)
    else:
        shutil.copyfile(origin, local)
    return pin(local)


def archive_assets(wb, co, dev, controls):
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    data = {}
    for tag in ("en1", "en2", "fi1", "fi2"):
        spec = dev["cases"][tag]
        data[f"{tag}-packet"] = archived(f"{tag}-packet.json", spec["packet"])
        data[f"{tag}-answer"] = archived(f"{tag}-answer.json", spec["answer"])
    for tag in ("W4", "shuffle"):
        data[f"{tag}-packet"] = archived(f"{tag}-packet.json", controls["cases"][tag]["packet"])
    for language, spec in co["models"].items():
        data[f"{language}-model"] = archived(f"{language}.lm", spec)
    books = {}
    for label, book in wb["input_pins"]["sources"].items():
        books[label] = book | {"raw": archived(f"pg{book['id']}.txt", book["raw"])}
    geometry = wb["input_pins"]["geometry"]
    verify(geometry)
    return dict(data=data, books=books, geometry=geometry)


def source_json(assets, label):
    spec = assets["data"][label]
    return read(ROOT / verify(spec)["path"])


def size(move):
    return sum(p != q for p, q in enumerate(move))


def key_of(answer):
    return dict(physical=answer["q"], advance=1, sites=answer["sites"], row=answer["separator_row"])


def verify_packet(glyphs, frame):
    assert tuple(map(len, glyphs)) == LENGTHS
    assert all(0 <= g < 83 for row in glyphs for g in row)
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    assert prefix_lengths(glyphs) == list(map(tuple, frame["opening_pairs"]))


def verify_plant(packet, answer, frame):
    glyphs = packet["ciphertext"]
    verify_packet(glyphs, frame)
    assert prefix_lengths(answer["plaintext"]) == list(map(tuple, frame["opening_pairs"]))
    assert replay_named(key_of(answer), answer["plaintext"], glyphs) == list(LENGTHS)


def plant(frame, book, label, move_size, check):
    corpus = book_tokens(book["raw"], book)
    opening = list(map(tuple, frame["opening_pairs"]))
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    for attempt in range(256):
        check()
        master = seed(f"draw/{label}/{attempt}")
        plain, offsets = recipe["tree_source"](corpus, derive(master, "source"), "P")
        plain = project(plain, frame["planted_windows"])
        if prefix_lengths(plain) != opening:
            continue
        key = frozen_key(f"Separator{move_size}", derive(master, "plant/bank"), derive(master, "plant/move"))
        answer = dict(q=key["reset"], sites=key["sites"], separator_row=key["rows"][-1],
                      plaintext=plain)
        if (answer["sites"][SPACE] - 1) % 83 in {answer["separator_row"][p] for p in answer["sites"]}:
            continue
        glyphs = physical(answer, frame)
        assert size(answer["separator_row"]) == move_size
        verify_plant({"ciphertext": glyphs}, answer, frame)
        return (dict(ciphertext=glyphs, windows=scan(glyphs)), answer,
                dict(master_seed=master, offset_retry=attempt, offsets=offsets, book=book["id"],
                     move_size=move_size))
    raise RuntimeError("No legal synthetic draw in 256 attempts")


def wrong_schedule(packet, answer, frame, label):
    """Swap one later space and nonspace with the opening and copied cells protected."""
    plain = answer["plaintext"]
    flags = prefix_schedule(packet, plain)
    protected = set()
    for i, j, depth in frame["opening_pairs"]:
        protected.update((body, t) for body in (i, j) for t in range(depth + 1))
    for a, b in equalities(frame["planted_windows"]):
        protected.update((a, b))
    pairs = []
    for b, (row, supplied) in enumerate(zip(plain, flags, strict=True)):
        first = row.index(SPACE) if SPACE in row else len(row)
        spaces = [t for t, flag in enumerate(supplied) if flag == 1 and t > first
                  and (b, t) not in protected]
        ordinary = [t for t, flag in enumerate(supplied) if flag == 0 and t > first
                    and (b, t) not in protected
                    and (t + 1 >= len(row) or row[t + 1] != SPACE)
                    and row[t - 1] != SPACE]
        pairs.extend((b, s, t) for s in spaces for t in ordinary)
    b, s, t = Random(seed(f"control/{label}")).choice(pairs)
    flags[b][s], flags[b][t] = flags[b][t], flags[b][s]
    assert flags != prefix_schedule(packet, plain)
    return flags, dict(body=b, removed_space_cell=s, inserted_space_cell=t,
                       first_spaces_preserved=True, opening_and_planted_windows_preserved=True,
                       per_body_supplied_space_counts_preserved=True)


def prepare(stage, assets, check):
    frame = read(ROOT / assets["geometry"]["path"])["framing"]
    packets, answers, details = {}, {}, {}

    def put(label, packet, plain, *, flags=None, **info):
        verify_packet(packet["ciphertext"], frame)
        windows = [list(w) for w in scan(packet["ciphertext"])]
        assert windows == [list(w) for w in packet["windows"]]
        schedule = flags if flags is not None else prefix_schedule(packet, plain)
        packets[label] = dict(ciphertext=packet["ciphertext"], windows=windows, flags=schedule)
        details[label] = dict(supplied_cells=sum(f >= 0 for row in schedule for f in row),
                              supplied_spaces=sum(f == 1 for row in schedule for f in row),
                              windows=len(windows), **info)

    plants = PILOT if stage == 2 else FRESH
    for label, book in plants.items():
        check()
        if book is None:
            answer = source_json(assets, f"{label}-answer")
            packet = source_json(assets, f"{label}-packet")
            assert size(answer["separator_row"]) == 16
            info = dict(archive="2008", move_size=16)
        else:
            move_size = 11 if stage == 2 else Random(seed(f"size/{label}")).randint(2, 35)
            packet, answer, info = plant(frame, assets["books"][book], label, move_size, check)
        verify_plant(packet, answer, frame)
        put(label, packet, answer["plaintext"], role="plant", **info)
        answers[label] = answer

    if stage == 2:
        for label, parent in PILOT_CONTROLS.items():
            answer = answers[parent] if parent in answers else source_json(assets, f"{parent}-answer")
            if label == "wrong":
                packet = packets[parent]
                flags, info = wrong_schedule(packet, answer, frame, label)
                put(label, packet, answer["plaintext"], flags=flags, parent=parent,
                    role=label, **info)
            else:
                packet = source_json(assets, f"{label}-packet")
                if label == "shuffle":
                    original = source_json(assets, f"{parent}-packet")
                    assert list(map(Counter, original["ciphertext"])) == list(map(Counter, packet["ciphertext"]))
                put(label, packet, answer["plaintext"], parent=parent, role=label, archive="2008")
    else:
        for label, parent in FRESH_CONTROLS.items():
            answer = answers[parent]
            plain = answer["plaintext"]
            if label.endswith("W4"):
                readers = answer["sites"]
                _, _, rows, _, rejected = paired_moves("W4", readers, readers, seed(f"control/{label}"), check)
                glyphs = encode_rows(readers, answer["q"], rows, plain)
                assert decrypt(glyphs, answer["q"], rows, readers) == plain
                info = dict(rejected_moves=rejected)
            else:
                base = packets[parent]
                protected = frame | {"planted_windows": [*frame["planted_windows"], *base["windows"]]}
                glyphs, attempts, kept = shuffle_preserving_windows(base["ciphertext"], protected, check)
                info = dict(attempts=attempts, preserved_cells=kept)
            put(label, dict(ciphertext=glyphs, windows=scan(glyphs)), plain,
                parent=parent, role=label.rsplit("-", 1)[-1], **info)
    return packets, answers, details
