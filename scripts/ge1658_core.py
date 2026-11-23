"""Committed Noita practice laws and glyph-count measurements for step 1658."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from math import comb
import random

from cr1413_common import definitions, opening, recipe
from cr1413_prepare import source_corpus
from cr1558_rules import direct_supports
from fm1577_common import LAWS, awake, decrypt, draw_row, encrypt, read, seen_entries
from gp1581_pack import MAX_DRAWS, read_geometry, root_key

CARDS = 83
READERS = [CARDS * x // 27 for x in range(27)]
FAMILIES = ("L1249", "W4", "W5", "free")
EYE_PATH = Path("data/derived/messages.json")
EYE_KEYS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
METRICS = ("overall", "deduplicated", "early_minus_late_collision", "early_excess")
DIRECTIONS = dict(zip(METRICS, ("lower", "lower", "upper", "upper"), strict=True))
BANDS = ("opening", "copy_window", "remainder")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def glyph_digest(cipher):
    return sha256(bytes(glyph for row in cipher for glyph in row)).hexdigest()


class Practice:
    def __init__(self):
        self.geometry, self.branches = read_geometry()
        self.source = recipe()
        self.copy_edges = direct_supports(self.geometry["S3"]["windows"])
        historical_path = Path("scripts/tq1283_common.py")
        vote = read("results/readvote_1454_20261119/PROTOCOL.json")
        pinned, = (p for p in vote["pins"] if p["path"] == str(historical_path))
        assert digest(historical_path) == pinned["sha256"]
        self.ring = dict(random=random, readers=lambda n, a: READERS)
        definitions(historical_path, {"inverse", "defect", "legal", "keygen", "encrypt", "decrypt"},
                    self.ring)
        # Use the original weighted uniform <=W sampler with W5 enabled locally.
        self.w5 = dict(LAWS=LAWS | {"W5": 5}, comb=comb, seen_entries=seen_entries)
        definitions(Path("scripts/fm1577_common.py"), {"draw_row"}, self.w5)
        definitions(Path("scripts/wf1635_inputs.py"), {"cycle_shape", "exercised_five"}, self.w5)

    def text(self, corpus, seed, branch):
        layout = self.geometry["S3"]
        edits = self.branches[branch]
        holes = set(map(tuple, edits))
        retained = [pair for pair in self.copy_edges if not holes.intersection(pair)]
        self.source["geometry"] = lambda: dict(
            self.geometry, S3=dict(layout, edit_cells=edits, retained_copy_equalities=retained))
        return self.source["source"](corpus, seed, "P")

    def key_and_cipher(self, family, text, seed, deadline):
        if family == "L1249":
            key, attempts = self.ring["keygen"](seed, CARDS)
            cipher = self.ring["encrypt"](text, key, CARDS)
            assert cipher == encrypt(text, key["q"], key["T"], READERS)
            return cipher, key, dict(row_attempts=attempts)
        if family == "W4":
            # Step 1605's generator already accepts either deck size.
            cipher, q, rows, readers, attempts = root_key(
                str(seed), "floor", CARDS, text, self.geometry, seed.to_bytes(32, "big"), deadline)
            assert readers == READERS
            return cipher, dict(q=q, T=rows), dict(row_attempts=attempts)

        rng = random.Random(seed)
        if family == "free":
            # Step 1577's free arm: independent uniform rows, with the common advance.
            q = rng.sample(range(CARDS), CARDS)
            rows = [draw_row(rng, CARDS, "free") for _ in READERS]
            return encrypt(text, q, rows, READERS), dict(q=q, T=rows), {}

        assert family == "W5"
        # Step 1635's draw_key (reused by 1641/1655), with only the card count generalized.
        following = [set() for _ in READERS]
        for body in text:
            for x, y in zip(body, body[1:]):
                following[x].add(y)
        for key_attempt in range(1, 33):
            q, rows, attempts = rng.sample(range(CARDS), CARDS), [], []
            for x, successors in enumerate(following):
                for attempt in range(1, MAX_DRAWS + 1):
                    assert awake() < deadline
                    row = self.w5["draw_row"](rng, CARDS, "W5")
                    if all((row[READERS[y]] + 1) % CARDS != READERS[x] for y in successors):
                        rows.append(row)
                        attempts.append(attempt)
                        break
                else:
                    raise RuntimeError(f"No repeat-free W5 draw for letter {x}")
            key = dict(q=q, T=rows, plaintext=text)
            shapes = {row["shape"] for row in self.w5["exercised_five"](key, READERS)}
            if shapes == {(5,), (2, 3)}:
                return encrypt(text, q, rows, READERS), key, dict(
                    key_attempt=key_attempt, row_attempts=attempts, exercised_shapes=sorted(shapes))
        raise RuntimeError("No planted W5 key exercised both five-site shapes")

    def replay(self, family, text, cipher, key):
        q, rows = key["q"], key["T"]
        assert sorted(q) == list(range(CARDS)) and len(rows) == len(READERS)
        assert all(sorted(row) == list(range(CARDS)) for row in rows)
        if family == "L1249":
            assert self.ring["legal"](key, CARDS)
        if family in ("W4", "W5"):
            cap = int(family[1:])
            assert all(sum(i != v for i, v in enumerate(row)) <= cap for row in rows)
        assert list(map(len, cipher)) == self.geometry["lengths"]
        assert opening(cipher, self.geometry["opening_pairs"], self.source["lcp"])
        if family != "free":
            assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
        recovered = decrypt(cipher, q, rows, READERS)
        assert recovered == text and encrypt(recovered, q, rows, READERS) == cipher


class Measurements:
    def __init__(self, geometry):
        self.positions = [(b, t) for b, n in enumerate(geometry["lengths"]) for t in range(n)]
        pairs = geometry["opening_pairs"]
        self.opening = {(b, t) for i, j, n in pairs for b in (i, j) for t in range(n)}
        dup_opening = {(j, t) for i, j, n in pairs for t in range(n)}
        pairs = direct_supports(geometry["S3"]["windows"])
        dup_copy = {second for _, second in pairs}
        self.copy = {cell for edge in pairs for cell in edge} - self.opening
        self.dedup = set(self.positions) - dup_opening - dup_copy
        self.early = {(b, t) for b, t in self.positions if t < 30}
        self.late = set(self.positions) - self.early
        self.band_cells = dict(zip(BANDS, (self.opening, self.copy,
                                   set(self.positions) - self.opening - self.copy), strict=True))
        assert sum(map(len, self.band_cells.values())) == 1027
        assert len(self.early) == 270
        self.sizes = dict(all=len(self.positions), deduplicated=len(self.dedup),
                          early=len(self.early), late=len(self.late),
                          removed_opening=len(dup_opening), removed_copy=len(dup_copy),
                          removed_overlap=len(dup_opening & dup_copy),
                          **{k: len(v) for k, v in self.band_cells.items()})

    def measure(self, cipher):
        assert all(0 <= glyph < CARDS for row in cipher for glyph in row)
        first = [1 << 16] * CARDS
        for b, t in self.positions:
            glyph = cipher[b][t]
            first[glyph] = min(t, first[glyph])
        counts = self.count(cipher, self.positions)
        dedup = self.count(cipher, self.dedup)
        early = self.count(cipher, self.early)
        late = self.count(cipher, self.late)
        by_band = {band: self.count(cipher, cells) for band, cells in self.band_cells.items()}
        numerators = {band: sum(x * (y - 1) for x, y in zip(part, counts, strict=True))
                      for band, part in by_band.items()}
        n = sum(counts)
        assert sum(numerators.values()) == sum(x * (x - 1) for x in counts)
        concentration = {band: numerators[band] / (sum(part) * (n - 1)) - 1 / CARDS
                         for band, part in by_band.items()}
        early_glyphs = [glyph for glyph, offset in enumerate(first) if offset < 30]
        values = dict(
            overall=flatness(counts), deduplicated=flatness(dedup),
            early_minus_late_collision=collision(early) - collision(late),
            early_excess=excess_for(counts, early_glyphs))
        details = dict(early_flatness=flatness(early), late_flatness=flatness(late),
                       band_anchor_collision_excess=concentration, band_pair_counts=numerators,
                       band_local_flatness={band: flatness(part) for band, part in by_band.items()})
        glyphs = [dict(glyph=g, count=counts[g], first=first[g],
                       early_count=early[g], late_count=late[g],
                       **{f"{band}_count": part[g] for band, part in by_band.items()})
                  for g in range(CARDS)]
        return dict(values=values, details=details, glyphs=glyphs)

    @staticmethod
    def count(cipher, positions):
        counted = Counter(cipher[b][t] for b, t in positions)
        return [counted[glyph] for glyph in range(CARDS)]


def flatness(counts):
    total = sum(counts)
    return (1 - sum(n * n for n in counts) / total**2) / (1 - 1 / CARDS)


def collision(counts):
    total = sum(counts)
    return sum(n * (n - 1) for n in counts) / (total * (total - 1))


def excess_for(counts, subset):
    total = sum(counts)
    excess = [max(0, n * CARDS - total) for n in counts]
    return sum(excess[glyph] for glyph in subset) / sum(excess) - len(subset) / CARDS


def eye_cipher():
    messages = read(EYE_PATH)["messages"]
    return [messages[key]["values"][1:] for key in EYE_KEYS]
