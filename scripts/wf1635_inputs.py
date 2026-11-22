"""Freeze and generate paired 960-letter practice packets from local prose."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from random import Random
import sys

from cf1583_worker import prefix_packet
from fm1577_common import LENGTHS, awake, decrypt, draw_row, encrypt, read, replay, seen_entries, write
import gp1581_pack as practice
from gp1581_runtime import pin
from pf1474_select import GUARDS
from wf1635_checks import physical_encode
from wf1635_runtime import ASSETS, OUT, ROOT, WORK, checkpoint, verify
from wf1635_search import move_width

CUTS = (92, 95, 110, 94, 127, 115, 110, 111, 106)
CUTS_899 = (86, 89, 103, 88, 119, 108, 103, 104, 99)
CASES = ("EN0", "FI0", "EN1", "FI1")
PILOTS = CASES[:2]
SOURCE_SEED = "Noita practice W5 | 960 supplied letters | step 1635 | 2026-11-22"
KEY_SEEDS = {label: 1635401 + i for i, label in enumerate(CASES)}
SHUFFLE_SEEDS = {label: 1635501 + i for i, label in enumerate(CASES)}
READERS = [29*x//27 for x in range(27)]
ARCHIVE = ROOT / "results/freshgate960_1605_20261122"
ARCHIVE_LABEL = "W4-29-FI0-floor"
ARCHIVE_WORK = ROOT / "generated/fg1605"


def freeze():
    history = read(ARCHIVE / "PINS.json")
    versions = dict(python=sys.version, numpy=version("numpy"), sat=version("python-sat"))
    assert all(history["versions"][name] == value for name, value in versions.items())
    books = read(ARCHIVE / "SOURCES.json")["books"]
    assert set(books) == set(CASES)
    sources = {}
    for tag, book in books.items():
        path = verify(book["body"])
        assert path.is_relative_to(ARCHIVE_WORK / "sources")
        sources[tag] = book | {"body": pin(path)}
    assert len({book["body"]["sha256"] for book in sources.values()}) == 4
    assert Counter(book["language"] for book in sources.values()) == {"english": 2, "finnish": 2}

    assets = [ASSETS / f"{name}_{lang}.bin" for name in ("lm", "S") for lang in ("en", "fi")]
    frozen_paths = {str(path.relative_to(ROOT)) for path in (*assets, GUARDS)}
    stable = [spec for spec in history["files"]
              if spec["path"].startswith("scripts/") or spec["path"] in frozen_paths]
    for spec in [*stable, history["versions"]["native"]]:
        verify(spec)
    generator_paths = (practice.GEOMETRY, practice.CONTRACT, practice.BRANCH_PIN,
                       *(ROOT / "scripts" / name for name in
                         ("cr1413_common.py", "cr1413_prepare.py", "eg1279_common.py", "eg1279_generator.py",
                          "eg1279_priors.py", "gp1581_runtime.py", "wf1635_inputs.py", "wf1635_checks.py",
                          "wf1635_search.py", "wf1635_runtime.py", "wf1635_panel.py")))
    pinned = {row["path"]: row for row in [*stable, history["versions"]["native"],
                                          *map(pin, generator_paths), pin(OUT / "PLAN.md")]}
    return checkpoint("FREEZE", status="FROZEN", cases=CASES, pilots=PILOTS, sources=sources,
                      widths=[4, 5], cards=29, readers=READERS, known_letters=960,
                      cuts=CUTS, comparison_cuts=CUTS_899,
                      source_seed=SOURCE_SEED, key_seeds=KEY_SEEDS, shuffle_seeds=SHUFFLE_SEEDS,
                      versions=versions, files=list(pinned.values()))


def cycle_shape(row):
    unseen = {j for j, old in enumerate(row) if j != old}
    lengths = []
    while unseen:
        start = min(unseen)
        j, length = start, 0
        while j in unseen:
            unseen.remove(j)
            j, length = row[j], length + 1
        assert j == start
        lengths.append(length)
    return tuple(sorted(lengths))


def exercised_five(key, readers):
    seen = seen_entries(key, readers)
    return [dict(letter=x, shape=cycle_shape(row),
                 seen_moved_entries=sum((x, j) in seen for j, old in enumerate(row) if j != old))
            for x, row in enumerate(key["T"]) if sum(j != old for j, old in enumerate(row)) == 5
            and any((x, j) in seen and j != old for j, old in enumerate(row))]


def draw_key(text, seed, stop):
    rng = Random(seed)
    successors = [set() for _ in READERS]
    for body in text:
        for x, y in zip(body, body[1:]):
            successors[x].add(y)
    for key_draw in range(1, 33):
        q, rows = rng.sample(range(29), 29), []
        for x, following in enumerate(successors):
            for _ in range(practice.MAX_DRAWS):
                assert awake() < stop
                row = draw_row(rng, 29, "W5")
                if all((row[READERS[y]] + 1) % 29 != READERS[x] for y in following):
                    rows.append(row)
                    break
            else:
                raise RuntimeError(f"No repeat-free width-five draw for row {x}")
        key = dict(q=q, T=rows, plaintext=text)
        shapes = {item["shape"] for item in exercised_five(key, READERS)}
        if shapes == {(5,), (2, 3)}:
            return key, key_draw
    raise RuntimeError("No planted key exercised both five-site shapes")


def masked_packet(cipher, text, cuts=CUTS):
    return dict(n=29, a=27, sites=READERS, names=[], moves=[], ciphertext=cipher,
                crib=[body[:cut] + [None]*(len(body)-cut) for body, cut in zip(text, cuts, strict=True)],
                lm="-", source_model="-")


def paired_packets(label, book, geo, branches, stop):
    master = sha256(SOURCE_SEED.encode()).digest()
    text, holes, provenance = practice.root_text(label, book, geo, branches, master, stop)
    with move_width(5):
        key, key_draw = draw_key(text, KEY_SEEDS[label], stop)
        cipher = physical_encode(text, key["q"], key["T"], READERS)
        packet = masked_packet(cipher, text)
        assert replay(packet, key, "W5") == 9
        assert decrypt(cipher, key["q"], key["T"], READERS) == text
    assert tuple(map(len, cipher)) == LENGTHS
    assert practice.distinct_adjacent(cipher) and practice.openings(cipher) == geo["opening_pairs"]
    checks = practice.copy_checks(geo, holes, text, cipher, key["q"], key["T"])
    effective = [[0]*cut + [-1]*(length-cut) for length, cut in zip(LENGTHS, CUTS, strict=True)]
    protected = {tuple(pos) for edge in geo["S3"]["fixed_background"] for pos in edge}
    shuffled, changes = practice.SOURCE["matched_null"](cipher, effective, protected, SHUFFLE_SEEDS[label])
    control = masked_packet(shuffled, text)
    assert prefix_packet(packet) == prefix_packet(control)
    assert all(a[cut:] != b[cut:] and Counter(a[cut:]) == Counter(b[cut:])
               for a, b, cut in zip(cipher, shuffled, CUTS, strict=True))
    assert practice.openings(shuffled) == geo["opening_pairs"] and practice.distinct_adjacent(shuffled)
    return packet, control, key, dict(key_draw=key_draw, provenance=provenance, exact_messages=9,
                                     characters=1027, shuffle=changes, suffix_multisets_matched=9,
                                     identical_crop=True, five_site_rows=exercised_five(key, READERS), **checks)


def generate(frozen_file, output, stop):
    import ctypes

    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    frozen = read(frozen_file)
    assert frozen["status"] == "FROZEN"
    assert frozen["key_seeds"] == KEY_SEEDS and frozen["shuffle_seeds"] == SHUFFLE_SEEDS
    assert frozen["source_seed"] == SOURCE_SEED and frozen["cuts"] == list(CUTS)
    geo, branches = practice.read_geometry()
    results = {}
    for tag in CASES:
        packet, control, key, checks = paired_packets(tag, frozen["sources"][tag], geo, branches, stop)
        paths = dict(plant=WORK / f"packets/{tag}.json",
                     crop=WORK / f"packets/{tag}-prefix.json",
                     control=WORK / f"packets/{tag}-shuffle.json",
                     answer=WORK / f"answers/{tag}.json")
        for path, data in zip(paths.values(), (packet, prefix_packet(packet), control, key), strict=True):
            assert not path.exists(), path
            write(path, data)
        results[tag] = dict(**{role: pin(path) for role, path in paths.items()}, **checks)
    write(output, dict(status="PASS", cases=results, checks=dict(known_key_messages=36, known_key_letters=4108,
                                                               matched_suffix_multisets=36)))


if __name__ == "__main__":
    from pathlib import Path

    output, stop, frozen = sys.argv[1:]
    generate(Path(frozen), Path(output), float(stop))
