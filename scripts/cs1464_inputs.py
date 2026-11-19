"""Create length-only crib masks and matched synthetic control packets."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from random import Random
import sys

from nm1399_run import physical
from sc1409_replay_io import native_input, parse, pin, read

from cs1464_common import OUT, WORK, checkpoint, setup
from cs1464_preflight import ER, old

RUNGS = {"38": Fraction(3, 8), "14": Fraction(1, 4)}
PLANTS = (*old.OPENED, *old.DEVELOPMENT)
CONTROLS = {f"control_{old.NULL}": ("opened_en0", 1438005000),
            f"control_{old.SHUFFLED}": ("opened_en1", 1453)}
STORED_CASES = ("en1", "fi0")


def positions(length, fraction):
    known = round(fraction * length)
    blocks = (known + 6) // 7
    if not blocks:
        return {"P": [], "B": []}
    base, extra = divmod(known, blocks)
    spread = []
    for i in range(blocks):
        start = round(Fraction(i * length, blocks))
        spread.extend(range(start, start + base + (i < extra)))
    assert len(spread) == len(set(spread)) == known and spread[-1] < length
    return {"P": list(range(known)), "B": spread}


def reframe(case, truth, mask):
    cribs = []
    for line, known in zip(truth["plaintext"], mask, strict=True):
        keep = set(known)
        cribs.append([letter if i in keep else None for i, letter in enumerate(line)])
    framed = replace(case, crib=cribs)
    physical(framed.packet(), truth, truth["plaintext"], framed.names, framed.moves)
    return framed


def shuffle(case, seed, reset_each_attempt):
    """Preserve known-position ciphertext and the hidden multiset in each message."""
    rng = Random(seed)
    attempts, bodies = [], []
    for line, crib in zip(case.ciphertext, case.crib, strict=True):
        unknown = [i for i, letter in enumerate(crib) if letter is None]
        original = [line[i] for i in unknown]
        shuffled = original.copy()
        for attempt in range(1, 100001):
            if reset_each_attempt:
                shuffled = original.copy()
            rng.shuffle(shuffled)
            body = line.copy()
            for i, glyph in zip(unknown, shuffled, strict=True):
                body[i] = glyph
            if body != line and all(a != b for a, b in zip(body, body[1:])):
                break
        else:
            raise RuntimeError("Synthetic control shuffle exhausted")
        assert Counter(body[i] for i in unknown) == Counter(original)
        assert all(crib[i] is None or body[i] == glyph for i, glyph in enumerate(line))
        attempts.append(attempt)
        bodies.append(body)
    return replace(case, ciphertext=bodies), attempts


def packet_path(label, rung, shape):
    return WORK / "inputs" / f"{label}_{rung}_{shape}.txt"


def save(case, label, rung, shape):
    packet = packet_path(label, rung, shape)
    native_input(case, packet, 1800, stop_first=False)
    assert parse(packet) == case
    return pin(packet)


def prepare():
    setup()
    checkpoint("STAGE1_START", status="PREPARING")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    masks, packets, controls = {}, {}, {}
    for label in PLANTS:
        old_packet = parse(WORK / "inputs" / f"{label}.original.txt")
        truth = read(WORK / "answers" / f"{label}.json")
        masks[label], packets[label] = {}, {}
        for rung, f in RUNGS.items():
            layouts = [positions(len(body), f) for body in old_packet.ciphertext]
            masks[label][rung] = {shape: [row[shape] for row in layouts] for shape in ("P", "B")}
            packets[label][rung] = {}
            for shape, mask in masks[label][rung].items():
                framed = reframe(old_packet, truth, mask)
                if rung == "38" and shape == "P":
                    assert framed == old_packet
                if shape == "B":
                    for row, body in zip(mask, framed.crib, strict=True):
                        lengths = [end - start for start, end in runs(row)]
                        # With 29 known positions, ceil(29/7) gives five blocks.
                        lower = 5 if len(body) == 117 and rung == "14" else 6
                        assert all(lower <= n <= 8 for n in lengths)
                packets[label][rung][shape] = save(framed, label, rung, shape)
    for label, (parent, seed) in CONTROLS.items():
        prefix_parent = parse(packet_path(parent, "38", "P"))
        reset = (label == f"control_{old.SHUFFLED}")
        old_null, _ = shuffle(prefix_parent, seed, reset)
        assert old_null == parse(WORK / "inputs" / f"{label}.original.txt")
        block_parent = parse(packet_path(parent, "38", "B"))
        case, attempts = shuffle(block_parent, seed, reset)
        controls[label] = dict(parent=parent, seed=seed, attempts=attempts, packet=save(case, label, "38", "B"),
                               same_prefix_recipe_replay=True,
                               recipe="Shuffle across all hidden positions in each message, reject unchanged ciphertext "
                                      "or any adjacent repeated glyph. Keep both crib and ciphertext at known positions.")
    cf = read(old.CF / "STAGE0.json")
    legacy = {}
    for tag in STORED_CASES:
        entries = {item["path"]: item for item in read(old.CF / "BULK_MANIFEST.json")["artifacts"]}
        search = entries[f"generated/cf1453/outputs/{tag}_search.json"]
        source = entries[f"generated/cf1453/outputs/{tag}.solver.json"]
        record = read(old.verified(source))
        for spec in (search, record["packet"], record["root"]["output"]):
            old.verified(spec)
        legacy[tag] = dict(packet=record["packet"], root=record["root"]["output"], historical=search)
    scripts = sorted(Path("scripts").glob("cs1464_*.py"))
    er = read(ER / "FREEZE.json")
    checkpoint("FREEZE", status="FROZEN_BEFORE_TIMED_CHECKS_AND_SEARCH",
               scope="Previously opened synthetic benchmarks only. C1 gets only new B certificates.",
               stage0=pin(OUT / "STAGE0.json"), implementation=[pin(path) for path in scripts],
               runtime=dict(python=sys.version.split()[0], pysat=version("python-sat"),
                            numpy=version("numpy"), ortools=version("ortools")),
               framing=dict(model="L1249", cards=29, names="unknown", readers="floor(29*x/27)", messages=9),
               masks=masks, masks_indexing="Zero-based. Round ties to even. Block lengths differ by at most one; "
                                           "extra letters go to earliest blocks. Use b=ceil(round(f*L)/7). "
                                           "At 1/4 and L=117 this necessarily gives one 5-letter block.",
               packets=packets, controls=controls, known_counts={r: sum(map(len, p["P"]))
                           for r, p in masks[PLANTS[0]].items()},
               c1=er["c1"], assets=er["language_assets"], root_program=cf["implementation"][-1],
               endpoint_library=er["root"], stored_prefix_checks=legacy,
               budget=dict(awake=12600, worker_limit=2, root_export=90, audit=240, compatibility=360,
                           clause=1800, repair=1200, certificate_limit=400, memory_bytes=4 << 30,
                           minimum_free_bytes=6 << 30),
               repair="Select highest frozen R2 clause witness, stable ties. Use unchanged 1459 endpoint "
                      "solver on only the longest final hidden run across the nine messages, earliest message "
                      "on ties. Freeze its exterior to the legal leader. No 32-letter fallback is needed.",
               decision=dict(pilot=["opened_en0", "opened_fi1"], pilot_gate="Any 1007/1027 exact-replay B "
                             "certificate in the pilot, or >=25% gain in fully fixed move rows on >=3/4 opened "
                             "3/8 roots and any legal pilot certificate. Count the structural row in both arms.",
                             panel=">=3/4 opened C1 returns >=1007/1027 with equivalent residuals and all controls "
                                   "abstaining. Reuse the two pilot outputs. If time fits run dev. If >=3/4 opened "
                                   "pass, run the 1/4 B rung if time fits. Handoff requires dev 4/4 and both clean "
                                   "controls. Budget drop order is extras, 1/4, dev, SHUFFLED."),
               exactness=dict(toys=24, seed=146400, comparison_cases=STORED_CASES, compared_limit=1,
                              search_volatile_fields=["seconds", "elapsed", "build_and_root_seconds",
                                                      "solver_startup_seconds", "peak_rss_bytes"]))


def runs(known):
    start = previous = known[0]
    for i in known[1:]:
        if i != previous + 1:
            yield start, previous + 1
            start = i
        previous = i
    yield start, previous + 1


if __name__ == "__main__":
    prepare()
