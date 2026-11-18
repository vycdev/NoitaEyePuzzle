"""Read documented rune styles in the two static Noita builds."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import ctypes as ct
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import reduce
import json
import math
import os
import random
from statistics import median
import string
import subprocess
import time

from ra1433_assets import GEN, OUT, ROOT, archive, member, sha, sources
import numpy as np
from PIL import Image

START = ROOT / 'results/fgsubmit_1433_20261118/START.json'
TABLES = ROOT / 'results/altar_glyph_identification_20261023'
FONTS = GEN / 'sources'
BACKGROUND = 'data/biome_impl/orbroom_background.png'
SHORT_A_SOURCE = 'data/biome_impl/hidden/mountain_text.png'
SHORT_A_BOX = (75, 0, 80, 7)
CAP = 14400


def load(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n')


def clock():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - load(START)['awake_clock']


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(), awake_seconds=clock())


def check_clock():
    if clock() >= CAP:
        raise TimeoutError('Step 1433 reached its measured awake cap')


def binary(path):
    with path.open('rb') as f:
        import hashlib
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(f, 'sha256').hexdigest(),
                    path=str(path.relative_to(ROOT)))


@dataclass
class Glyph:
    style: str
    char: str
    mask: np.ndarray
    source: str
    rect: tuple
    units: int
    scale: int = 1

    @property
    def width(self):
        return self.mask.shape[1]

    @property
    def height(self):
        return self.mask.shape[0]


def trim(mask):
    rows, cols = np.nonzero(mask)
    if not len(rows):
        return None
    return mask[rows.min():rows.max()+1, cols.min():cols.max()+1]


def runs_of_pixels(mask):
    for row in (*mask, *mask.T):
        switches = np.flatnonzero(row[1:] != row[:-1]) + 1
        yield from np.diff(np.r_[0, switches, len(row)]).tolist()


def table_cells():
    """Recover the labelled wiki cells using the earlier fixed rectangles."""
    wiki = load(TABLES / 'WIKI_COMPARISON.json')
    cites = load(TABLES / 'WIKI_SOURCES.json')
    images = {}
    for spec in cites['images']:
        if spec['name'] not in {'Glyphs_translation_orb_runes.png', 'Glyphs_translation_regular.png'}:
            continue
        path = FONTS / spec['name']
        assert binary(path)['sha256'] == spec['sha256']
        images[spec['name']] = np.array(Image.open(path).convert('RGB'))
    table_ink = {'tall': (248, 202, 95), 'short': (255, 139, 94),
                 'alternate': (248, 109, 106), 'lower': (248, 202, 95),
                 'symbols': (248, 202, 95), 'orb': (255, 0, 0)}
    cells = defaultdict(list)
    for row in wiki['targets'][0]['scores']:
        table, char, rect = (row[k] for k in ('table', 'character', 'rect'))
        x0, y0, x1, y1 = rect
        style = 'orb' if table == 'orb_finnish' else table.split('_')[-1]
        if style == 'symbols':
            style = 'tall'
        source = ('Glyphs_translation_orb_runes.png' if style == 'orb'
                  else 'Glyphs_translation_regular.png')
        crop = images[source][y0:y1, x0:x1]
        mask = trim(np.all(crop == table_ink[style], axis=2))
        if mask is not None:
            cells[style].append((char, mask, source, rect))
    for style, values in cells.items():
        units = reduce(math.gcd, (run for _, mask, _, _ in values for run in runs_of_pixels(mask)))
        for char, mask, source, rect in values:
            native = np.ascontiguousarray(mask[::units, ::units], dtype=np.uint8)
            assert np.array_equal(mask, native.repeat(units, 0).repeat(units, 1))
            yield Glyph(style, char, native, source, tuple(rect), units)


def calibrated_cells():
    """A visibly different short A in the documented mountain inscription."""
    from io import BytesIO

    raw, idx, _ = archive('current')
    src = member(raw, idx, SHORT_A_SOURCE)
    im = Image.open(BytesIO(src)).convert('RGBA')
    a = trim(np.array(im.crop(SHORT_A_BOX))[:, :, 3] > 0)
    yield Glyph('short', 'A', np.ascontiguousarray(a, dtype=np.uint8),
                SHORT_A_SOURCE, SHORT_A_BOX, 1)


def variants(glyphs, shuffled=False):
    rng = random.Random(143319)
    seen = set()
    for glyph in glyphs:
        mask = glyph.mask
        if shuffled:
            flat = mask.ravel().tolist()
            # Keep the same extent and foreground count. Unrestricted cropping
            # can turn a shuffled digit into a one-pixel decorative rule.
            for _ in range(2048):
                rng.shuffle(flat)
                control = trim(np.array(flat, dtype=np.uint8).reshape(mask.shape))
                if control.shape == mask.shape:
                    mask = control
                    break
            else:
                raise ValueError(f'Could not make extent-preserving shuffle of {glyph.char}')
        for scale in (1, 2):
            enlarged = np.ascontiguousarray(mask.repeat(scale, 0).repeat(scale, 1))
            style = 'short' if glyph.style == 'alternate' else glyph.style
            key = (style, glyph.char.upper(), scale, enlarged.shape, enlarged.tobytes())
            if key in seen:
                continue
            seen.add(key)
            yield Glyph(style, glyph.char.upper(), enlarged, glyph.source, glyph.rect,
                        glyph.units, scale)


class Hit(ct.Structure):
    _fields_ = [('glyph', ct.c_int), ('x', ct.c_int), ('y', ct.c_int),
                ('mode', ct.c_int), ('ink', ct.c_uint32)]


REPORT = ct.CFUNCTYPE(None, ct.POINTER(Hit), ct.c_int, ct.c_void_p)


class Matcher:
    def __init__(self, glyphs):
        self.glyphs = list(glyphs)
        lib = ct.CDLL(str(GEN / 'matcher.dylib'))
        lib.new_matcher.restype = ct.c_void_p
        lib.delete_matcher.argtypes = (ct.c_void_p,)
        lib.add_glyph.argtypes = (ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int)
        lib.find_glyphs.argtypes = (ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int,
                                   ct.c_bool, REPORT, ct.c_void_p)
        self.lib, self.handle = lib, lib.new_matcher()
        for g in self.glyphs:
            lib.add_glyph(self.handle, g.mask.ctypes.data, g.width, g.height)

    def close(self):
        self.lib.delete_matcher(self.handle)

    def read(self, image):
        pixels = np.array(image, dtype=np.uint8)
        alpha = pixels[:, :, 3]
        pixels[alpha == 0] = 0  # Canonical transparent RGBA.
        height, width = alpha.shape
        has_alpha = alpha.min() == 0 and alpha.max() > 0
        hits = []

        @REPORT
        def report(rows, count, _):
            for i in range(count):
                hit = rows[i]
                glyph = self.glyphs[hit.glyph]
                x, y = hit.x, hit.y
                hits.append((glyph, x, y, hit.mode, hit.ink))

        self.lib.find_glyphs(self.handle, pixels.ctypes.data, width, height, has_alpha, report, None)
        return hits


def read_runs(hits):
    buckets = defaultdict(list)
    for glyph, x, y, mode, ink in hits:
        if glyph.char not in string.ascii_uppercase + 'ÅÄÖ0123456789':
            continue
        key = (glyph.style, glyph.scale, mode, ink)
        buckets[key].append((x, y, x + glyph.width, y + glyph.height, glyph.char))

    results = []
    for (style, scale, mode, ink), items in buckets.items():
        by_y = defaultdict(list)
        aliases = defaultdict(set)
        for x0, y0, x1, y1, char in items:
            aliases[x0, y0, x1, y1].add(char)
        for box, labels in aliases.items():
            by_y[box[3]].append((*box, ''.join(sorted(labels))))
        for row in by_y.values():
            run = []
            for cell in sorted(row):
                if run and not 0 <= cell[0] - run[-1][2] <= scale * 8:
                    add_run(results, run, style, scale, mode, ink)
                    run = []
                run.append(cell)
            add_run(results, run, style, scale, mode, ink)
    return results


def add_run(output, run, style, scale, mode, ink):
    # The published tall 0 and 5 have the same tight horizontal-rule mask.
    # Three undecipherable rules carry no letter run.
    alpha = [cell[-1] for cell in run if any(c.isalpha() for c in cell[-1])]
    # A bank of vertical rules also matches the orb E, whose one-column
    # mask is invariant under pixel shuffling.
    if len(alpha) < 3 or len(set(alpha)) < 2:
        return
    gaps = [b[0] - a[2] for a, b in zip(run, run[1:])]
    space = max(3 * scale, int(median(gaps)) + 2 * scale)
    labels = [char if len(char) == 1 else '[' + char + ']' for *_, char in run]
    text = labels[0] + ''.join((' ' if gap >= space else '') + char
                              for gap, char in zip(gaps, labels[1:]))
    output.append(dict(style=style, scale=scale, mode='alpha' if mode else 'rgba',
                       ink=ink, text=text, n=len(run), gaps=gaps,
                       box=[run[0][0], min(r[1] for r in run), run[-1][2], run[0][3]],
                       glyphs=[list(row) for row in run]))


def compile_libraries():
    mask_cpp = ROOT / 'scripts/ra1433_match.cpp'
    for command in (
        ['clang++', '-std=c++17', '-O3', '-Wall', '-Wextra', '-dynamiclib',
         str(mask_cpp), '-o', str(GEN / 'matcher.dylib')],
        ['clang', '-O3', '-dynamiclib', str(FONTS / 'fastlz.c'), '-o', str(GEN / 'fastlz.dylib')],
    ):
        subprocess.run(command, check=True, env=dict(os.environ, TMPDIR=str(GEN / 'tmp')))


def controls(exact, null):
    from io import BytesIO
    data, index, _ = archive('current')
    original = member(data, index, BACKGROUND)
    background = Image.open(BytesIO(original)).convert('RGBA')
    results = []
    for style, phrase in (('tall', 'FIND THE RUNE'), ('orb', 'KUU JA TULI')):
        for scale in (1, 2):
            read = {g.char: g for g in exact.glyphs if g.style == style and g.scale == scale}
            pixels = np.array(background)
            x, y = (10, 12)
            pad = max(g.height for g in read.values()) + 3
            ink = (9, 223, 117, 255)
            pixels[y:y + pad + 3, x-2:] = (8, 26, 55, 255)
            for char in phrase:
                if char == ' ':
                    x += 4 * scale
                    continue
                g = read[char]
                top = y + pad - g.height
                pixels[top:top+g.height, x:x+g.width][g.mask.astype(bool)] = ink
                x += g.width + scale
            assert x < background.width
            img = Image.fromarray(pixels)
            path = GEN / f'plant_{style}_{scale}x.png'
            img.save(path)
            hits = read_runs(exact.read(img))
            shuffled = read_runs(null.read(img))
            matches = [r for r in hits if r['text'] == phrase and r['style'] == style and r['scale'] == scale]
            results.append(dict(style=style, scale=scale, expected=phrase, matched=bool(matches),
                                matching_runs=matches, shuffled_runs=shuffled, image=binary(path)))
    row = dict(**stamp(), source=BACKGROUND, source_sha256=sha(original),
               plants=results, shuffled_seed=143319,
               positive_passes=sum(r['matched'] for r in results),
               null_runs=sum(len(r['shuffled_runs']) for r in results))
    write(OUT / 'CONTROLS.json', row)
    return row


def scan(exact, null):
    stats, errors, cache = [], [], {}
    file_counts, frame_counts, unique_counts = defaultdict(set), Counter(), defaultdict(set)
    pixel_count, hits_count, null_count = 0, 0, 0
    seen_decoded = 0
    with ((GEN / 'RASTERS.jsonl').open('w') as frames, (GEN / 'RUNS.jsonl').open('w') as output,
          (GEN / 'SHUFFLED_RUNS.jsonl').open('w') as null_output):
        for meta, image in sources(stats, errors):
            seen_decoded += 1
            if seen_decoded % 1000 == 0:
                check_clock()
                print(f'{seen_decoded} rasters, {len(cache)} unique, {hits_count} exact runs, '
                      f'{null_count} shuffled runs', flush=True)
            build, container, source = (meta[k] for k in ('build', 'container', 'source'))
            file_counts[build].add((container, source))
            frame_counts[build] += 1
            size = image.size
            key = sha(f'{size[0]}x{size[1]}:'.encode() + image.tobytes())
            unique_counts[build].add(key)
            if key not in cache:
                true_hits = exact.read(image)
                shuffled_hits = null.read(image)
                cache[key] = read_runs(true_hits), read_runs(shuffled_hits), len(true_hits), len(shuffled_hits)
                pixel_count += size[0] * size[1]
            runs, shuffled_runs, mask_hits, null_mask_hits = cache[key]
            hits_count += len(runs)
            null_count += len(shuffled_runs)
            row = dict(meta, raster_sha256=key, dimensions=size, mask_hits=mask_hits,
                       shuffled_mask_hits=null_mask_hits)
            frames.write(json.dumps(row) + '\n')
            for found, stream in ((runs, output), (shuffled_runs, null_output)):
                for r in found:
                    stream.write(json.dumps(dict(row, **r), ensure_ascii=False) + '\n')
    receipt = dict(**stamp(), inputs=stats, file_counts={k: len(v) for k,v in file_counts.items()},
                   frame_counts=dict(frame_counts), decoded_unique=len(cache),
                   unique_by_build={k: len(v) for k,v in unique_counts.items()}, unique_pixels=pixel_count,
                   raw_glyph_runs=hits_count, shuffled_raw_runs=null_count, decode_errors=errors,
                   files=[binary(GEN / name) for name in ('RASTERS.jsonl','RUNS.jsonl','SHUFFLED_RUNS.jsonl')])
    write(OUT / 'SCAN.json', receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['controls', 'scan'])
    args = parser.parse_args()
    check_clock()
    compile_libraries()
    glyphs = [*table_cells(), *calibrated_cells()]
    rows = [dict(style=g.style, char=g.char, source=g.source, rect=g.rect, atlas_to_native=g.units,
                 shape=[g.width, g.height], bits=g.mask.tolist()) for g in glyphs]
    write(GEN / 'TEMPLATES.json', rows)
    exact, null = (Matcher(variants(glyphs, shuffled=shuffled)) for shuffled in (False, True))
    try:
        if args.stage == 'controls':
            result = controls(exact, null)
            print({k:result[k] for k in ('positive_passes','null_runs')})
        else:
            result = scan(exact, null)
            print({k:result[k] for k in ('file_counts','frame_counts','decoded_unique',
                                          'raw_glyph_runs','shuffled_raw_runs')})
    finally:
        exact.close()
        null.close()


if __name__ == '__main__':
    main()
