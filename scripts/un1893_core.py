"""Move counts, physical controls, and letter-free geometry for step 1893."""

from collections import Counter, defaultdict
from csv import DictReader
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, permutations
from math import comb, factorial
import json
from pathlib import Path
import re
from time import CLOCK_UPTIME_RAW, clock_gettime
from typing import NamedTuple

from fm1577_common import decrypt as independent_decrypt
from fm1577_common import encrypt as independent_encrypt
from fm1577_common import legal as independent_legal

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/unicity_1893_20261127"
WORK = OUT / "generated"
BUNDLE = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
RECIPES = ROOT / "results/chartcheck_1886_20261127/RECIPE_R.json"
IDFLOOR = ROOT.parent / "NoitaEyePuzzle/results/idfloor_1878_20261126/if1878_stage2_1027.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
WIDTH = {"W4": 4, "W6": 6, "W8": 8}
UNVEIL = (
    "notes/EYE_SIZE_UNICITY_K0_WF11_20261030.md",
    "notes/K0_UNICITY_DISTANCE_20261030.md",
    "notes/K0_UNICITY_V2_A3_20261030.md",
    "notes/ZEROREAD_20261125.md",
)


def read(path):
    return json.loads(path.read_text())


def receipt(stage, **payload):
    path = OUT / f"un1893_{stage}.json"
    tmp = WORK / f"un1893_{stage}.tmp"
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)
    return path


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                sha256=sha256(raw).hexdigest(), bytes=len(raw))


def verify(spec):
    actual = pin(ROOT / spec["path"])
    assert actual == spec, (actual, spec)


def clock():
    start = read(OUT / "un1893_START.json")
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start["start_uptime_raw"]
    left = start["awake_cap_seconds"] - elapsed
    if left <= 0:
        raise TimeoutError("Step 1893 reached the three-hour awake cap")
    return dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                awake_seconds=round(elapsed, 3), remaining_awake_seconds=round(left, 3))


def start_stage(stage):
    return receipt(stage + "_START", **clock())


def derangements(n):
    return sum((-1)**i * factorial(n) // factorial(i) for i in range(n + 1))


def shapes(n, family):
    if family == "L1249":
        return {0: 1, 3: 2 * comb(n, 3), 4: 3 * comb(n, 4)}
    cap = n if family == "free" else min(n, WIDTH[family])
    return {s: comb(n, s) * derangements(s) for s in range(cap + 1) if s != 1}


def menu(n, family):
    identity = tuple(range(n))
    for support, count in shapes(n, family).items():
        if not count:
            continue
        for moved in combinations(range(n), support):
            for image in permutations(moved):
                if any(x == y for x, y in zip(moved, image)):
                    continue
                row = list(identity)
                for x, y in zip(moved, image):
                    row[x] = y
                if family == "L1249" and support == 4 and any(row[row[x]] != x for x in moved):
                    continue
                yield tuple(row)


def guard_counts(n, a, family):
    """Counts per letter with its predecessor (outside, inside) the reader bank."""
    counts = shapes(n, family)
    moved, rem = divmod(sum(s * c for s, c in counts.items()), n)
    other, rem2 = divmod(moved, n - 1)
    assert rem == rem2 == 0
    fixed = sum(counts.values()) - moved
    return fixed + max(0, n - a - 1) * other if a < n else 0, (n - a) * other


def legal_guard(row, r, readers):
    return all((row[site] + 1) % len(row) != r for site in readers)


def emit(text, reset, rows, readers):
    """Independent physical simulation, using direct rotor advance then pull."""
    result = []
    for body in text:
        state = list(reset)
        cipher = []
        for x in body:
            cipher.append(state[readers[x]])
            advanced = state[1:] + state[:1]
            state = [advanced[i] for i in rows[x]]
        result.append(cipher)
    return result


class Geometry(NamedTuple):
    lengths: tuple
    forks: tuple
    hard: dict
    windows: tuple


def partition(lengths, links):
    cells = [(m, p) for m, n in enumerate(lengths) for p in range(n)]
    adjacent = defaultdict(list)
    for x, y in links:
        adjacent[x].append(y)
        adjacent[y].append(x)
    labels = {}
    for cell in cells:
        if cell in labels:
            continue
        stack = [cell]
        while stack:
            other = stack.pop()
            if other not in labels:
                labels[other] = cell
                stack.extend(adjacent[other])
    return labels


def eye_geometry():
    verify(read(RECIPES)["repaired_bundle"])
    bundle = read(BUNDLE)
    header = bundle["header"]
    glyphs = header["receipts"]["glyphs"]
    verify(glyphs)
    with (ROOT / glyphs["path"]).open() as stream:
        glyph_rows = defaultdict(dict)
        for record in DictReader(stream):
            name, p, glyph = record["message"], int(record["index"]), int(record["value"])
            assert p not in glyph_rows[name] and glyph == int(record["digits_base5"], 5)
            assert name in NAMES and 0 <= glyph < 83
            glyph_rows[name][p] = glyph
    lengths = tuple(header["lengths"])
    assert tuple(header["message_order"]) == NAMES
    assert all(set(glyph_rows[name]) == set(range(n + 1)) for name, n in zip(NAMES, lengths))
    glyph_bodies = [tuple(glyph_rows[name][p] for p in range(1, n + 1))
                    for name, n in zip(NAMES, lengths)]
    forks = tuple((i, j, next(p for p, (a, b) in enumerate(zip(x, y)) if a != b))
                  for (i, x), (j, y) in combinations(enumerate(glyph_bodies), 2))
    assert forks == tuple(map(tuple, header["opening_pairs"]))
    eq, neq, windows = set(), set(), []
    for record in bundle["constraints"]:
        relation = record["relation"]
        if relation not in ("letter_equal", "letter_different"):
            continue
        pair = tuple(map(tuple, record["cells"]))
        if record["treatment"] == "hard":
            (eq if relation == "letter_equal" else neq).add(pair)
        elif record["class"] == "window" and relation == "letter_equal":
            windows.append(pair)
    assert eq == {((i, p), (j, p)) for i, j, first in forks for p in range(first)}
    assert neq == {((i, p), (j, p)) for i, j, p in forks}
    hard = partition(lengths, eq)
    assert all(hard[x] != hard[y] for x, y in neq)
    assert len(set(hard.values())) == header["hard_letter_partition"]["classes"] == 918
    assert header["known_letters"] == 0 and len(windows) == 148 and sum(lengths) == 1027
    return Geometry(lengths, forks, hard, tuple(windows)), glyphs


def brute_menus():
    results = []
    for n in (6, 8):
        readers = tuple(range(0, n, 2))
        for family in ("L1249", "W4"):
            independent = set()
            for row in permutations(range(n)):
                # Independent cycle traversal, without using an endpoint/support constructor.
                unseen = set(range(n))
                cycles = []
                while unseen:
                    at = next(iter(unseen))
                    size = 0
                    while at in unseen:
                        unseen.remove(at)
                        size += 1
                        at = row[at]
                    cycles.append(size)
                nontrivial = sorted(c for c in cycles if c > 1)
                if ((family == "L1249" and nontrivial in ([], [3], [2, 2]))
                        or (family == "W4" and sum(nontrivial) <= 4)):
                    independent.add(row)
            explicit = set(menu(n, family))
            assert explicit == independent
            assert sum(shapes(n, family).values()) == len(independent)
            guarded = {}
            guarded_inside = {}
            for label, bank in (("spaced", readers), ("dense", tuple(range(n - 1)))):
                observed = [sum(legal_guard(row, r, bank) for row in independent) for r in bank]
                outside, inside = guard_counts(n, len(bank), family)
                assert observed == [inside if (r - 1) % n in bank else outside for r in bank]
                guarded[label] = observed[0]
                guarded_inside[label] = observed[1]
            results.append(dict(n=n, family=family, raw=len(independent),
                                guarded_first=guarded, guarded_second=guarded_inside))
    return results


def practice_replay(geo):
    from random import Random
    rng = Random(189300)
    n, a = 83, 27
    readers = tuple(range(0, a * 3, 3))
    reset = rng.sample(range(n), n)
    text = [rng.choices(range(a), k=length) for length in geo.lengths]
    results = {}
    for family in ("L1249", "W4"):
        rows = [list(range(n))]
        for _ in range(1, a):
            row = list(range(n))
            u, v, w, z = rng.sample(range(n), 4)
            row[u], row[v], row[w], row[z] = v, u, z, w
            rows.append(row)
        if family == "L1249":
            # Spaced bank, changed destinations only outside the emitting slot's predecessor.
            for x, row in enumerate(rows):
                if not legal_guard(row, readers[x], readers):
                    rows[x] = list(range(n))
        assert sum(row != list(range(n)) for row in rows) > 10
        assert all(independent_legal(row, x, readers, family, n) for x, row in enumerate(rows))
        cipher = emit(text, reset, rows, readers)
        assert independent_encrypt(text, reset, rows, readers) == cipher
        assert independent_decrypt(cipher, reset, rows, readers) == text
        results[family] = dict(cards=n, letters=a, texts=len(text), cells=sum(geo.lengths),
                               cipher_sha256=sha256(bytes(x for row in cipher for x in row)).hexdigest())
    return results


def ledger():
    paths = ["notes/IDEAS.md", "data/research-map.json", "research-map.html", *UNVEIL]
    pattern = re.compile(r"unicity|equivocation|equivocating|equivocal", re.I)
    hits = {}
    for path in paths:
        lines = (ROOT / path).read_text().splitlines()
        matches = [(i, line) for i, line in enumerate(lines, 1) if pattern.search(line)]
        hits[path] = dict(matches=len(matches), family_co_mentions=[
            dict(line=i, excerpt=line[:500]) for i, line in matches
            if re.search(r"\bL1249\b|\bW4\b", line, flags=re.I)])
    return hits


def intake():
    from shutil import disk_usage
    from time import process_time
    start = process_time()
    free = disk_usage(ROOT).free
    assert free >= 6 << 30
    geo, glyphs = eye_geometry()
    details = ledger()
    return receipt("STAGE0", **clock(), status="PASS", free_bytes=free, ledger=details,
                   existing_calibrated_margin=False, prior_notes=UNVEIL, revised_bundle=pin(BUNDLE),
                   closest="1750 gives a fixed-bank L1249 legality budget for nine full-length "
                           "messages, with 7-card alternative texts; no W4 or calibration on 918 classes.",
                   precheck_harness="Used the bundle's full public message IDs after the initial abbreviation assertion.",
                   glyph_input=glyphs, classes=len(set(geo.hard.values())),
                   conditional_classes=len(set(partition(geo.lengths, [*geo.hard.items(), *geo.windows]).values())),
                   forks=len(geo.forks), window_edges=len(geo.windows), practice=practice_replay(geo),
                   move_menus=brute_menus(), cpu_seconds=round(process_time() - start, 3))


if __name__ == "__main__":
    print(intake())
