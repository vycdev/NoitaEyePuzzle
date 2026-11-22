"""Generate and mechanically check the sealed W4 practice packets."""
from collections import Counter
import ctypes
from functools import lru_cache
import hashlib
import hmac
from itertools import combinations
import json
from pathlib import Path
import random
from random import Random
import re
import secrets
import subprocess
import sys
import unicodedata

from cr1413_common import definitions, recipe
from fm1577_common import LENGTHS, decrypt, draw_row, encrypt, legal, replay
from gp1581_runtime import OUT, ROOT, WORK, begin, checkpoint, pin, read, require_time, same_bytes, setup, write

GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
CONTRACT = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
BRANCH_PIN = ROOT / "results/tiecore_1310_20261111/EYE_S3.json"
ROSTER = ("EN0", "EN1", "FI0", "FI1")
DEVELOPMENT = ("ENdev", "FIdev")
RUNGS = (1027, 899, 770, 640, 512, 400)
FRACTIONS = {1027: (1, 1), 899: (7, 8), 770: (3, 4), 640: (640, 1027),
             512: (512, 1027), 400: (400, 1027)}
SEALED = WORK / "sealed"
PACKETS = WORK / "packets"
DEV = WORK / "development"
FRAME = {"FRACTIONS": FRACTIONS}
definitions(ROOT / "scripts/cr1413_common.py", {"prefix_lengths"}, FRAME)
SOURCE = dict(ROOT=ROOT, re=re, unicodedata=unicodedata,
              verify=lambda spec: spec, Counter=Counter, random=random)
definitions(ROOT / "scripts/cr1413_prepare.py", {"matched_null", "source_corpus"}, SOURCE)
FAMILY = {}
definitions(ROOT / "scripts/lf1458_family.py", {"family"}, FAMILY)
DETECTOR_SOURCE = ROOT / "scripts/tk1310_detect.cpp"
DETECTOR = WORK / "cache/tk1310_detect.dylib"
MAX_DRAWS = 4096


def masks():
    rows = {str(k): FRAME["prefix_lengths"](LENGTHS, k) for k in RUNGS}
    previous = LENGTHS
    for k, cuts in rows.items():
        assert sum(cuts) == int(k) and all(0 <= x <= y for x, y in zip(cuts, previous, strict=True))
        previous = cuts
    prior = read(ROOT / "results/freemove29_1577_20261122/STAGE0.json")
    assert rows["899"] == prior["crib_limits"]
    return rows


def candidate_layouts(n, a, condition):
    floor = [n*x//a for x in range(a)]
    if condition == "floor":
        return [floor]
    if condition != "family-F":
        raise ValueError(f"Unknown reader condition {condition}")
    return [list(row["readers"]) for row in FAMILY["family"](n, a)
            if list(row["readers"]) != floor]


def pairs_of(windows):
    for w in windows:
        for k in range(w["n"]):
            yield ((w["i"], w["s"] + k), (w["j"], w["t"] + k))


def read_geometry():
    geo, contract = read(GEOMETRY), read(CONTRACT)["selections"]["S3"]
    branch_digest = hashlib.sha256(
        json.dumps(sorted(map(sorted, contract["optimal_edit_sets"])),
                                 sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert branch_digest == read(BRANCH_PIN)["branch_list_canonical_sha256"]
    assert contract["minimum_physical_edits"] == 2 and contract["enumeration_status"] == "COMPLETE"
    assert list(LENGTHS) == geo["lengths"] and len(geo["opening_pairs"]) == 36
    windows = geo["S3"]["windows"]
    assert len(windows) == 18 and [(w["i"], w["s"], w["j"], w["t"], w["n"]) for w in windows] == [
        (w["i"], w["s"], w["j"], w["t"], w["n"]) for w in contract["original_windows"]]
    assert geo["S3"]["fixed_background"] == contract["background"]
    assert len(contract["optimal_edit_sets"]) == 940
    return geo, contract["optimal_edit_sets"]


def seed(master, label, purpose):
    return int.from_bytes(hmac.digest(master, f"{label}/{purpose}".encode(), "sha256"))


def deck_trace(text, q, rows):
    # Independent position pushes, retaining the deck before each emission.
    n = len(q)
    pushes = [[row.index((old-1) % n) for old in range(n)] for row in rows]
    reset = [q.index(glyph) for glyph in range(n)]
    trajectories = []
    for body in text:
        positions = reset[:]
        trajectory = [positions]
        for x in body:
            positions = [pushes[x][slot] for slot in positions]
            trajectory.append(positions)
        trajectories.append(trajectory)
    return trajectories


def copy_checks(geo, holes, plaintext, ciphertext, q, rows):
    """Check all exact source edges and their physical ciphertext relabellings."""
    traces = deck_trace(plaintext, q, rows)
    checked_edges, checked_runs, edited_edges = 0, 0, 0
    for w in geo["S3"]["windows"]:
        i, s, j, t, length = (w[k] for k in ("i", "s", "j", "t", "n"))
        mapping = None
        for k in range(length):
            a, b = (i, s + k), (j, t + k)
            if a in holes or b in holes:
                assert plaintext[i][s+k] != plaintext[j][t+k]
                mapping = None
                edited_edges += 1
                continue
            assert plaintext[i][s+k] == plaintext[j][t+k]
            left, right = traces[i][s+k], traces[j][t+k]
            if mapping is None:
                deck = [right.index(slot) for slot in range(len(right))]
                mapping = [deck[pos] for pos in left]
                checked_runs += 1
            assert all(left[glyph] == right[other] for glyph, other in enumerate(mapping))
            assert mapping[ciphertext[i][s+k]] == ciphertext[j][t+k]
            checked_edges += 1
    fixed = geo["S3"]["fixed_background"]
    assert all(plaintext[i][s] == plaintext[j][t] for (i, s), (j, t) in fixed)
    assert checked_edges + edited_edges == sum(w["n"] for w in geo["S3"]["windows"])
    return dict(nominal_windows=18, copied_cells=checked_edges, edited_comparisons=edited_edges,
                relabelled_runs=checked_runs, fixed_background_edges=len(fixed))


def openings(cipher):
    return [[i, j, next((k for k, (a, b) in enumerate(zip(cipher[i], cipher[j])) if a != b),
                        min(len(cipher[i]), len(cipher[j])))]
            for i, j in combinations(range(len(cipher)), 2)]


class WindowHit(ctypes.Structure):
    _fields_ = [(key, ctypes.c_int) for key in
                ("i", "j", "s", "t", "u", "v", "d", "n", "rich", "literal")]
    _fields_.append(("mapping", ctypes.c_int * 83))


@lru_cache(maxsize=1)
def window_detector():
    lib = ctypes.CDLL(str(DETECTOR))
    search = lib.discover
    search.argtypes = (ctypes.POINTER(ctypes.c_int), ctypes.POINTER(WindowHit), ctypes.c_int)
    search.restype = ctypes.c_int
    return search


def detected_windows(cipher):
    """Apply the committed ciphertext-only detector used by the geometry recipe."""
    flat = (ctypes.c_int * sum(LENGTHS))(*(x for body in cipher for x in body))
    hits = (WindowHit * 10_000)()
    count = window_detector()(flat, hits, len(hits))
    assert 0 <= count <= len(hits)
    return [dict(i=h.i, j=h.j, s=h.s, t=h.u, n=h.n, offset=h.d,
                 rich=h.rich, literal=h.literal) for h in hits[:count]]


def distinct_adjacent(cipher):
    return all(x != y for line in cipher for x, y in zip(line, line[1:]))


def materialize(packet, text, readers):
    return dict(n=packet["n"], a=packet["a"], sites=readers, names=[], moves=[],
                ciphertext=packet["ciphertext"], crib=text, lm="-", source_model="-")


def root_text(label, book, geo, branches, master, deadline):
    assert same_bytes(pin(ROOT / book["body"]["path"]), book["body"])
    env = recipe()
    corpus = SOURCE["source_corpus"](book)
    branch_index = Random(seed(master, label, "branch")).randrange(len(branches))
    branch = branches[branch_index]
    holes = set(map(tuple, branch))
    retained = [edge for edge in pairs_of(geo["S3"]["windows"]) if not holes.intersection(edge)]
    env["geometry"] = lambda: dict(geo, S3=dict(geo["S3"], edit_cells=branch,
                                               retained_copy_equalities=retained))
    for attempt in range(MAX_DRAWS):
        require_time(deadline)
        text_seed = seed(master, label, f"text/{attempt}")
        try:
            plaintext, provenance = env["source"](corpus, text_seed, "P")
        except AssertionError:
            # Legacy projection can join a proposed edit to a fixed class.
            # Reject that text draw before generating any W4 key.
            continue
        assert openings(plaintext) == geo["opening_pairs"]
        return plaintext, holes, dict(text_draw=attempt, branch_index=branch_index, provenance=provenance)
    raise RuntimeError(f"{label}: no valid source draw within frozen bound")


def root_key(label, condition, n, plaintext, geo, master, deadline):
    case = f"{n}/{label}/{condition}"
    layouts = candidate_layouts(n, 27, condition)
    readers = Random(seed(master, case, "readers")).choice(layouts)
    rng = Random(seed(master, case, "key"))
    successors = [set() for _ in readers]
    for body in plaintext:
        for x, y in zip(body, body[1:]):
            successors[x].add(y)
    q = rng.sample(range(n), n)
    rows, attempts = [], []
    for x, following in enumerate(successors):
        for attempt in range(1, MAX_DRAWS + 1):
            require_time(deadline)
            row = draw_row(rng, n, "W4")
            # The preceding glyph has old position readers[x]. It can repeat
            # only if this row pulls it into the next letter's reader.
            if all((row[readers[y]] + 1) % n != readers[x] for y in following):
                assert legal(row, x, readers, "W4", n)
                rows.append(row)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"{case}: no repeat-free W4 draw for row {x}")
    ct = encrypt(plaintext, q, rows, readers)
    assert distinct_adjacent(ct) and openings(ct) == geo["opening_pairs"]
    return ct, q, rows, readers, attempts


def packet_payload(tag, kind, ciphertext, geo, n, condition, ladder):
    return dict(id=tag, kind=kind, n=n, a=27, law="W4", body_order=geo["body_order"],
                reader_condition=condition, ciphertext=ciphertext, openings=openings(ciphertext),
                computable_windows=detected_windows(ciphertext), copy_ties=[],
                known_letter_masks=ladder, **({"sites": [n*x//27 for x in range(27)]}
                                              if condition == "floor" else {}))


def store(path, data):
    if path.exists():
        raise FileExistsError(path)
    write(path, data)
    return pin(path)


def generate(n, stage, deadline):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    source_receipt = read(OUT / "SOURCE_RESERVATION.json")
    frozen = read(OUT / "GENERATOR.json")
    assert same_bytes(pin(SEALED / "entropy.bin"), frozen["entropy"])
    for spec in frozen["inputs"]:
        assert same_bytes(pin(ROOT / spec["path"]), spec), spec["path"]
    freeze_path = OUT / "GENERATOR.json"
    committed = subprocess.check_output(["git", "show", f"HEAD:{freeze_path.relative_to(ROOT)}"], cwd=ROOT)
    assert committed == freeze_path.read_bytes()
    assert same_bytes(pin(DETECTOR), frozen["detector"]["build"])
    master = (SEALED / "entropy.bin").read_bytes()
    geo, branches = read_geometry()
    protected = {tuple(c) for edge in geo["S3"]["fixed_background"] for c in edge}
    ladder = masks()
    checks, packets, answers = {}, {}, {}
    for root in (*ROSTER, *DEVELOPMENT) if n == 29 else ROSTER:
        require_time(deadline)
        development = root in DEVELOPMENT
        plain, holes, trace = root_text(root, source_receipt["books"][root], geo, branches, master, deadline)
        conditions = ("floor",) if development or n == 83 else ("floor", "family-F")
        for condition in conditions:
            tag = f"W4-{n}-{root}-{condition}"
            ciphertext, q, rows, readers, draw = root_key(root, condition, n, plain, geo, master, deadline)
            payload = packet_payload(tag, "plant", ciphertext, geo, n, condition, ladder)
            key = dict(q=q, T=rows, plaintext=plain, sites=readers)
            assert replay(materialize(payload, plain, readers), key, "W4") == len(LENGTHS)
            assert decrypt(ciphertext, q, rows, readers) == plain
            assert payload["openings"] == geo["opening_pairs"]
            copies = copy_checks(geo, holes, plain, ciphertext, q, rows)
            effective = [[0 if t < cut else -1 for t in range(length)]
                         for length, cut in zip(LENGTHS, ladder["899"], strict=True)]
            null_ct, shuffle = SOURCE["matched_null"](ciphertext, effective, protected,
                                                      seed(master, tag, "suffix-shuffle"))
            null_tag = tag + "-shuffle"
            null_payload = packet_payload(null_tag, "shuffle", null_ct, geo, n, condition, ladder)
            assert null_payload["openings"] == payload["openings"] and distinct_adjacent(null_ct)
            for b, (old, new) in enumerate(zip(ciphertext, null_ct, strict=True)):
                assert Counter(old) == Counter(new) and old != new
                assert all(old[t] == new[t] for t, letter in enumerate(effective[b])
                           if letter >= 0 or (b, t) in protected)
            answer_data = dict(key, root=root, law="W4", reader_condition=condition, source_draw=trace,
                               key_draw=draw)
            outbox = DEV if development else PACKETS
            vault = DEV if development else SEALED
            packets[tag] = store(outbox / f"{tag}.json", payload)
            packets[null_tag] = store(outbox / f"{null_tag}.json", null_payload)
            answers[tag] = store(vault / f"{tag}.answer.json", answer_data)
            checks[tag] = dict(root=root, reader_condition=condition, messages=9, characters=1027,
                               ciphertext_roundtrip=True, no_adjacent_repeats=True, opening_pairs=36,
                               legal_rows=len(rows), **copies,
                               measured_windows=len(payload["computable_windows"]),
                               null_measured_windows=len(null_payload["computable_windows"]),
                               null_changed_glyphs=sum(x["changed"] for x in shuffle),
                               null_shuffle=shuffle, development=development)
            print("Verified", tag, flush=True)
    require_time(deadline)
    checkpoint(f"STAGE{stage}", status="PASS", cards=n, masks=ladder, checks=checks,
               packets=packets, answers=answers)


def freeze_generator():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin(1)
    for path in (SEALED, PACKETS, DEV):
        path.mkdir(exist_ok=True, mode=0o700)
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib",
                    str(DETECTOR_SOURCE), "-o", str(DETECTOR)], cwd=ROOT, check=True, timeout=60)
    entropy = SEALED / "entropy.bin"
    if not entropy.exists():
        with entropy.open("xb") as stream:
            stream.write(secrets.token_bytes(32))
    names = ("gp1581_pack.py", "gp1581_runtime.py", "gp1581_grade.py", "gp1581_pilot.py", "gp1581_sources.py",
             "fm1577_common.py", "fm1577_encoding.py", "fm1577_worker.py", "cr1413_common.py",
             "cr1413_prepare.py", "eg1279_common.py", "eg1279_generator.py", "eg1279_priors.py",
             "lf1458_family.py")
    inputs = [ROOT / "scripts" / name for name in names] + [
        GEOMETRY, CONTRACT, BRANCH_PIN, OUT / "SOURCE_RESERVATION.json", OUT / "PLAN.md",
        OUT / "START.json", DETECTOR_SOURCE,
        ROOT / "results/freemove29_1577_20261122/STAGE1.json"]
    spec = dict(roots=ROSTER, development=DEVELOPMENT, sizes=[29, 83], entropy=pin(entropy),
                branch_count=940, max_draws=MAX_DRAWS, masks=masks(),
                family_layouts_29=len(candidate_layouts(29, 27, "family-F")),
                corpus_model="1279 P, full-class projection and two edits from 940 S3 branches",
                key_model="1577 uniform W4 row draws, each conditioned on no repeat for its observed successors",
                seed_model="HMAC-SHA256 of UTF-8 label/purpose, big-endian integer, local 32-byte master",
                null_model="1567 matched floor-prefix 899 plus fixed-background protection",
                detector=dict(source=pin(DETECTOR_SOURCE), build=pin(DETECTOR),
                              flags=["-O3", "-std=c++17", "-dynamiclib"]),
                inputs=[pin(path) for path in inputs])
    write(OUT / "GENERATOR.json", spec)


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    if action == "freeze":
        freeze_generator()
    else:
        stage = int(action)
        deadline = begin(stage)
        if deadline is not None:
            generate(29 if stage == 1 else 83, stage, deadline)
