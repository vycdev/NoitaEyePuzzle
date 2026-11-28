"""Frozen synthetic source, detector inputs and matched controls for step 2008."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
import shutil

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from dc2006_model import coordinate_key, legal_unit, physical_replay, reverse_replay
from el1774_model import paired_moves
from ft1578_runtime import ROOT, pin, read, verify, write
from fm1577_common import decrypt
from fs1883_geometry import scan
from sz1996_practice import digest
from wd2007_model import N, SPACE, affine_distance, check_windows
from wj1969_cases import book_tokens, copied_draw, physical
from wj1969_windows import agrees, equalities

BOOK_RECIPE = {
    "oracle": {f"{lang.lower()}{i}": f"{lang}{(i + 1) % 2 + 1}"
               for lang in ("EN", "FI") for i in range(1, 5)},
    "dev": {f"{lang.lower()}{i}": f"{lang}{i}" for lang in ("EN", "FI") for i in (1, 2)},
}
CONTROLS = {"shuffle": "en1", "W4": "fi1"}


def seed(label):
    return int.from_bytes(sha256(f"wb2008-v1/{label}".encode()).digest()[:8], "big")


def load_sources(work):
    frozen = read(ROOT / "results/joinlow_1966_20261128/FREEZE.json")
    frame_pin = verify(frozen["frame"])
    frame = read(ROOT / frame_pin["path"])["framing"]
    window_receipt = read(ROOT / "results/windowjoin_1969_20261128/INTAKE_GEOMETRY.json")
    assert frame["planted_windows"] == window_receipt["copied_planted_windows"]
    plan_pin = verify(frozen["source_plan"])
    plan = read(ROOT / plan_pin["path"])["book_pins"]
    origin = ROOT.with_name("NoitaEyePuzzle")
    sources, corpus = {}, {}
    work.mkdir(parents=True, exist_ok=True)
    for label, spec in frozen["fresh_books"].items():
        local = work / Path(spec["path"]).name
        if not local.exists():
            options = [base / spec["path"] for base in (ROOT, origin)]
            available = next(path for path in options if path.is_file())
            verify(spec, available)
            shutil.copyfile(available, local)
        local_pin = verify(spec, local)
        corpus[label] = book_tokens(local_pin, plan[label])
        sources[label] = dict(id=plan[label]["id"], raw=local_pin, upstream=spec,
                              normalized_sha256=plan[label]["normalized_sha256"])
    return frame, corpus, dict(geometry=frame_pin, source_plan=plan_pin, sources=sources)


def draw(frame, corpus, label, check):
    for retry in range(256):
        check()
        master = seed(f"source/{label}/{retry}")
        answer, offsets = copied_draw(frame, corpus, master)
        deck, move, readers = (answer[k] for k in ("q", "separator_row", "sites"))
        if legal_unit(deck, readers, move):
            break
    else:
        raise RuntimeError("Synthetic draw exceeded 256 legal-key retries")
    cipher = physical(answer, frame)
    advance = Random(seed(f"advance/{label}")).randrange(1, N)
    representation = coordinate_key(deck, 1, readers, move, advance, seed(f"shift/{label}") % N)
    assert representation[1] == advance
    assert physical_replay(answer["plaintext"], *representation, SPACE) == cipher
    assert reverse_replay(cipher, deck, readers, move) == answer["plaintext"]
    assert affine_distance(representation[0], deck)["transpositions"] == 0
    assert all(a != b for body in cipher for a, b in pairwise(body))
    check_result = check_windows(answer, cipher, frame["planted_windows"])
    return cipher, answer, dict(seed=master, retry=retry, source_offsets=offsets,
                                nonunit_advance=advance, glyph_sha256=digest(cipher), **check_result)


def make_packet(cipher, detector):
    windows = detector(cipher)
    assert windows == scan(cipher)
    return dict(ciphertext=cipher, windows=windows)


def save_cases(work, stage, frame, corpus, detector, check):
    folder = work / stage
    (folder / "packets").mkdir(parents=True, exist_ok=True)
    (folder / "evaluator").mkdir(parents=True, exist_ok=True)
    rows = {}
    for label, book in BOOK_RECIPE[stage].items():
        cipher, answer, detail = draw(frame, corpus[book], f"{stage}/{label}", check)
        packet, truth = folder / "packets" / f"{label}.json", folder / "evaluator" / f"{label}.json"
        item = make_packet(cipher, detector)
        write(packet, item)
        write(truth, answer)
        rows[label] = dict(**detail, book=book, detected_windows=len(item["windows"]),
                           detector_sha256=digest(item["windows"]), packet=pin(packet), answer=pin(truth))
    return rows


def shuffle_preserving_windows(cipher, frame, check):
    rng = Random(seed("control/shuffle"))
    kept = [set() for _ in cipher]
    for i, j, depth in frame["opening_pairs"]:
        for b in (i, j):
            kept[b].update(range(depth + 1))
    for i, s, j, t, width in frame["planted_windows"]:
        kept[i].update(range(s, s + width))
        kept[j].update(range(t, t + width))
    result, retries = [], []
    for glyphs, fixed in zip(cipher, kept, strict=True):
        movable = [p for p in range(len(glyphs)) if p not in fixed]
        pool = [glyphs[p] for p in movable]
        trial = glyphs.copy()
        for count in range(1, 20001):
            check()
            rng.shuffle(pool)
            for p, g in zip(movable, pool, strict=True):
                trial[p] = g
            if all(a != b for a, b in pairwise(trial)) and (len(set(pool)) < 2 or trial != glyphs):
                break
        else:
            raise RuntimeError("Window-preserving shuffle exhausted 20,000 shuffles in one body")
        assert Counter(trial) == Counter(glyphs)
        assert all(glyphs[p] == trial[p] for p in fixed)
        result.append(trial)
        retries.append(count)
    assert result != cipher
    assert prefix_lengths(result) == prefix_lengths(cipher)
    return result, retries, sum(map(len, kept))


def make_controls(work, frame, detector, check):
    dev = work / "dev"
    result = {}
    for law, parent in CONTROLS.items():
        parent_packet = read(dev / "packets" / f"{parent}.json")
        parent_cipher = parent_packet["ciphertext"]
        if law == "shuffle":
            protected = frame | {"planted_windows": [*frame["planted_windows"], *parent_packet["windows"]]}
            cipher, retries, kept = shuffle_preserving_windows(parent_cipher, protected, check)
            detail = dict(retries_by_body=retries, preserved_cells=kept,
                          protected_detector_spans=len(parent_packet["windows"]))
        else:
            answer = read(dev / "evaluator" / f"{parent}.json")
            plain, deck, sites = (answer[k] for k in ("plaintext", "q", "sites"))
            _, _, rows, _, rejected = paired_moves("W4", sites, sites, seed("control/W4"), check)
            assert agrees(plain, equalities(frame["planted_windows"]))
            cipher = encode(sites, deck, rows, plain)
            assert decrypt(cipher, deck, rows, sites) == plain
            detail = dict(rejected_moves=rejected, copied_windows=len(frame["planted_windows"]))
        assert prefix_lengths(cipher) == prefix_lengths(parent_cipher)
        assert all(a != b for body in cipher for a, b in pairwise(body))
        item = make_packet(cipher, detector)
        path = dev / "packets" / f"{law}.json"
        write(path, item)
        result[law] = dict(parent=parent, packet=pin(path), windows=len(item["windows"]), **detail)
    return result
