"""Compile and qualify the shared early rejection checks before any fresh plants."""

from collections import Counter
from ctypes import CDLL, POINTER, c_char_p, c_int, c_int16
from functools import lru_cache
from random import Random
import subprocess
import sys

from ctr2129_precheck import ALT, BASE, PREVIOUS, practice, verify_frozen
from ctr2129_protocol import LANE1, OUT, ROOT, WORK, begin, check, checkpoint, measure, pin, read, verified
from ctr2129_tree import DEPTH

LIBRARY = WORK / "ctr2129_closure.dylib"
REASONS = (None, "Shared ciphertext prefix has incompatible named reads",
           "Incompatible cyclic reader offsets", "Two labelled readers forced to the same site",
           "A crib board requires two glyphs at one slot", "A crib board requires a glyph at two slots")


class Closure:
    def __init__(self):
        self.library = CDLL(str(LIBRARY))
        self.check = self.library.ctr2129_closure
        self.check.argtypes = (c_char_p, POINTER(c_int16), c_int, POINTER(c_int16), c_char_p)
        self.check.restype = c_int

    @lru_cache(maxsize=12)
    def geometry(self, openings):
        from mf1956_model import opening_tree

        cells, paths, _ = opening_tree(openings)
        indexes = [i for path in paths for i in path]
        return ((c_int16 * len(indexes))(*indexes), (c_int16 * len(cells))(*(p for p, _ in cells)),
                bytes(g for _, g in cells))

    def reason(self, glyphs, rows):
        if isinstance(rows, bytes):
            if len(rows) != 9*DEPTH:
                return None
            pattern = rows
        else:
            if len(rows) != 9 or any(len(row) != DEPTH for row in rows):
                return None
            pattern = b"".join(map(bytes, rows))
        openings = tuple(bytes(row[:DEPTH]) for row in glyphs)
        if len(openings) != 9 or any(len(row) != DEPTH or max(row) >= 83 for row in openings):
            return None
        if max(pattern) >= 27:
            return None
        indices, parents, labels = self.geometry(openings)
        return REASONS[self.check(pattern, indices, len(labels), parents, labels)]


def independent_reason(glyphs, rows):
    from cm1959_model import Contradiction, trie_crib
    from jc1962_model import crib_geometry, crib_sites
    from mf1956_model import opening_tree

    cells, paths, _ = opening_tree(glyphs)
    try:
        labels = trie_crib(dict(sites=range(27), prefixes=rows), paths)
        boards, _ = crib_geometry(cells, labels, 26)
        crib_sites(dict(n=83, reader_count=27, space_site=0), boards)
    except Contradiction as exc:
        return str(exc)
    return None


def qualify():
    stop = begin("RANGE_ACCELERATOR")
    started = measure()
    archive, _ = verify_frozen()
    command = ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
               str(ROOT / "scripts/ctr2129_closure.cpp"), "-o", str(LIBRARY)]
    check(stop)
    subprocess.run(command, check=True, cwd=WORK, timeout=120)
    sys.path.insert(0, str(LANE1 / "scripts"))
    try:
        native = Closure()
        counts = Counter()
        sample = read(PREVIOUS / "SAMPLER.json")["archive_arrays"]
        cribs = read(verified(sample, LANE1))
        rng = Random("ctr2129/range-closure-oracle/v1")
        sheets = [(practice(BASE, lang), "pattern") for lang in ("EN", "FI")]
        sheets.extend((practice(ALT, name), "exact_clock_zero_crib")
                      for name in ("V1-low", "V1-high", "base-8", "base-12"))
        for sheet, field in sheets:
            glyphs = sheet["ciphertext"]
            truth = sheet[field]
            cases = [truth] + [r["pattern"] for r in rng.sample(cribs, 400)]
            for _ in range(120):
                rows = [r[:] for r in truth]
                body, clock = rng.randrange(9), rng.randrange(30)
                keep = rng.randrange(27)
                rows[body][clock] = keep
                cases.append(rows)
            for rows in cases:
                check(stop)
                reference = independent_reason(glyphs, rows)
                actual = native.reason(glyphs, rows)
                assert actual == reference, (actual, reference)
                counts[actual or "NO_EARLY_CONTRADICTION"] += 1
    finally:
        sys.path.remove(str(LANE1 / "scripts"))
    checkpoint("RANGE_ACCELERATOR", status="PASS", comparisons=sum(counts.values()),
               counts=dict(counts), compiled=pin(LIBRARY), command=command,
               controller_cpu_s=measure()-started, archive_sources=len(archive["source"]))


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    qualify()
