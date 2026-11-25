"""Generate and independently replay copy-preserving practice packets."""

import ctypes
from hashlib import sha256
from random import Random

from cr1413_common import definitions, recipe
from fm1577_common import decrypt, encrypt, legal
from ft1578_runtime import ROOT, pin, read, write
from jp1746_model import Components
from ls1748_data import LENGTHS, alphabet, encode, readers
from zr1750_data import catalogues

from cz1759_model import physical_windows, prefix_lengths, signature_hits
from cz1759_sources import read_body

WORK = ROOT / "generated/copyzero_1759"
OUT = ROOT / "results/copyzero_1759_20261125"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"


def seed(label):
    return int.from_bytes(sha256(f"COPYZERO1759/{label}".encode()).digest()[:8], "big")


class Hit(ctypes.Structure):
    _fields_ = [(name, ctypes.c_int) for name in
                ("i", "j", "s", "t", "u", "v", "d", "n", "rich", "literal")] + [
                    ("mapping", ctypes.c_int * 83)]


def detector(cipher):
    assert tuple(map(len, cipher)) == LENGTHS
    lib = ctypes.CDLL(str(WORK / "bin/detect.dylib"))
    discover = lib.discover
    discover.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int]
    discover.restype = ctypes.c_int
    flat = [g for body in cipher for g in body]
    values = (ctypes.c_int * len(flat))(*flat)
    hits = (Hit * 4096)()
    count = discover(values, hits, len(hits))
    assert 0 <= count <= len(hits)
    result = sorted((h.i, h.s, h.j, h.u, h.n) for h in hits[:count])
    assert result == signature_hits(cipher), "Detector disagrees with independent scan"
    return result


def window_counts(planted, detected):
    def match(plant, hit):
        i, s, j, t, width = plant
        a, u, b, v, count = hit
        return ((i, j, t - s) == (a, b, v - u)
                and min(s + width, u + count) - max(s, u) >= 24)

    misses = [k for k, parent in enumerate(planted) if not any(match(parent, h) for h in detected)]
    extras = [k for k, hit in enumerate(detected) if not any(match(p, hit) for p in planted)]
    return dict(detections=len(detected), missed=len(misses), spurious=len(extras),
                missed_indices=misses, spurious_indices=extras)


def replay(packet, key, kind):
    cipher, sites, n = (packet[k] for k in ("ciphertext", "sites", "n"))
    text, reset, rows = (key[k] for k in ("plaintext", "q", "T"))
    assert sorted(reset) == list(range(n))
    assert rows[0] == list(range(n))
    for letter, row in enumerate(rows):
        assert sorted(row) == list(range(n))
        assert all((row[dest] + 1) % n != sites[letter] for dest in sites)
    outside = [x for x, row in enumerate(rows) if not legal(row, x, sites, "L1249", n)]
    if kind == "plant":
        assert not outside
    else:
        assert set(outside) & {x for body in text for x in body}
    assert decrypt(cipher, reset, rows, sites) == text
    assert encrypt(text, reset, rows, sites) == cipher
    for letters, glyphs in zip(text, cipher, strict=True):
        deck = reset
        for x in letters:
            deck = [deck[(src + 1) % n] for src in rows[x]]
        for x, glyph in zip(reversed(letters), reversed(glyphs), strict=True):
            old = [None] * n
            for dst, src in enumerate(rows[x]):
                old[(src + 1) % n] = deck[dst]
            assert old[sites[x]] == glyph
            deck = old
        assert deck == reset
    return dict(forward=True, backward=True, decoded=True, cells=sum(map(len, cipher)),
                messages=len(cipher), outside_L1249_rows=outside)


def source(n, label, book, windows):
    setup = recipe()
    setup["A"] = alphabet(n)
    corpus = list(encode(read_body(book), setup["A"]))
    # Sample from the middle half to stay away from front and back matter.
    corpus = corpus[len(corpus) // 4:3 * len(corpus) // 4]
    plain, offsets = setup["tree_source"](corpus, seed(label + "/text"), "P")
    groups = Components()
    for i, s, j, t, width in windows:
        for k in range(width):
            groups.join((i, s + k), (j, t + k))
    for group in groups.groups():
        a, b = min(group)
        token = plain[a][b]
        for i, t in group:
            plain[i][t] = token
    assert prefix_lengths(plain) == list(map(tuple, setup["PAIRS"]))
    return plain, offsets


def make_case(n, label, book, windows, kind="plant", inherited=None):
    sites = readers(n)
    rng = Random(seed(label + "/key"))
    reset = rng.sample(range(n), n)
    if kind == "plant":
        text, offsets = source(n, label, book, windows)
        rows = [list(rng.choice(bank)) for bank in catalogues(n, tuple(sites))]
        draw = dict(book=book["id"], source_seed=seed(label + "/text"), offsets=offsets)
    else:
        text = inherited["plaintext"]
        namespace = {}
        definitions(ROOT / "scripts/c83_1754_packets.py", {"cycle_sizes", "draw_rows"}, namespace)
        rows, rejected = namespace["draw_rows"](rng, n, sites, kind)
        draw = dict(rejected_rows=rejected, cycle_shapes=[namespace["cycle_sizes"](row) for row in rows])
    cipher = encrypt(text, reset, rows, sites)
    geometry = read(GEOMETRY)
    assert prefix_lengths(cipher) == list(map(tuple, geometry["opening_pairs"]))
    assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
    assert tuple(map(len, cipher)) == LENGTHS
    packet = dict(n=n, sites=sites, ciphertext=cipher)
    key = dict(q=reset, T=rows, plaintext=text)
    check = replay(packet, key, kind)
    assert not physical_windows(packet, key, windows), "Generating key violates planted copies"
    found = detector(cipher)
    files = {}
    for name, obj in (("packet", packet), ("key", key),
                      ("windows", dict(detected=found, planted=windows))):
        path = WORK / "packets" / f"{label}.{name}.json"
        write(path, obj)
        files[name] = pin(path)
    # The worker receives a separate file with detections only.
    solver_path = WORK / "packets" / f"{label}.detected.json"
    write(solver_path, found)
    files["detected"] = pin(solver_path)
    return dict(label=label, cards=n, language=book["language"], kind=kind,
                **files, key_seed=seed(label + "/key"), **draw, replay=check,
                window_audit=window_counts(windows, found),
                detector_key_conflicts=physical_windows(packet, key, found))


def load(pin_record):
    return read(ROOT / pin_record["path"])


def cohort(n, books):
    windows = [tuple(w[field] for field in ("i", "s", "j", "t", "n"))
               for w in read(GEOMETRY)["S3"]["windows"]]
    assert len(windows) == 18
    records = []
    for label, work in sorted(books.items()):
        plant = make_case(n, f"{n}-{label}", work, windows)
        law = "near" if label.endswith("0") else "far"
        control = make_case(n, f"{n}-{label}-{law}", work, windows, law,
                            inherited=load(plant["key"]))
        control["paired_with"] = plant["label"]
        assert load(control["packet"]) != load(plant["packet"])
        records.extend((plant, control))
    return records, make_case(7, "7-known", books["en0"], windows)
