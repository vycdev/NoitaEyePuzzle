"""Measure altar/font morphology only. No Eye inputs, cipher trials or key fits.

python -m pip install --target results/altar_keyword_alphabet_20261023/generated/deps Pillow==12.0.0
python scripts/altar_keyword_audit.py shapes
python scripts/altar_keyword_audit.py extended-strokes
python scripts/altar_keyword_audit.py art
python scripts/altar_keyword_audit.py combine
python scripts/altar_keyword_audit.py validate
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import string
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/altar_keyword_alphabet_20261023"
GEN = OUT / "generated"
sys.path.insert(0, str(GEN / "deps"))
from PIL import Image, ImageDraw, __version__ as pillow_version

PREVIOUS = ROOT / "results/altar_partition_source_20261023/generated/october2020"
FONT = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita\data\fonts")
ABC = string.ascii_uppercase
UNKNOWN_X = tuple(range(54, 91, 6))
ORDINARY = ((44, 47, "B"), (48, 52, "D")) + tuple(
    (x, x + 4, c) for x, c in zip((96, 102, 108, 114, 120, 126, 132), "EFHJLNO")
) + ((137, 140, "P"),)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(name, value):
    options = {"separators": (",", ":")} if name == "SHAPES.json" else {"indent": 2}
    (OUT / name).write_text(json.dumps(value, ensure_ascii=True, **options) + "\n", encoding="utf8")


def stamp():
    return datetime.now(timezone.utc).isoformat()


def tight(mask):
    points = [(x, y) for y, row in enumerate(mask) for x, v in enumerate(row) if v]
    if not points:
        return ()
    left, top = min(x for x, y in points), min(y for x, y in points)
    right, bottom = max(x for x, y in points) + 1, max(y for x, y in points) + 1
    return tuple(tuple(row[left:right]) for row in mask[top:bottom])


def rotate(mask):
    return tuple(tuple(row) for row in zip(*mask[::-1]))


def variants(mask):
    for mirrored in (False, True):
        m = tuple(tuple(reversed(row)) for row in mask) if mirrored else mask
        for angle in (0, 90, 180, 270):
            yield ("mirror+" if mirrored else "") + str(angle), m
            m = rotate(m)


def square(mask):
    h, w = len(mask), len(mask[0])
    # Double-resolution centring avoids choosing a side for odd padding.
    side = 2 * max(h, w)
    result = [[0] * side for _ in range(side)]
    for y, row in enumerate(mask):
        for x, v in enumerate(row):
            for dy in (0, 1):
                for dx in (0, 1):
                    result[max(h, w) - h + 2 * y + dy][max(h, w) - w + 2 * x + dx] = v
    return tuple(tuple(row) for row in result)


@lru_cache(maxsize=100000)
def raster(mask, width, height):
    h, w = len(mask), len(mask[0])
    sx, sy = width // w, height // h
    result = []
    for row in mask:
        bits = 0
        for x, v in enumerate(row):
            if v:
                bits |= ((1 << sx) - 1) << (x * sx)
        result.extend([bits] * sy)
    return tuple(result)


def iou(a, b):
    width = math.lcm(len(a[0]), len(b[0]))
    height = math.lcm(len(a), len(b))
    aa, bb = raster(a, width, height), raster(b, width, height)
    inter = sum((x & y).bit_count() for x, y in zip(aa, bb))
    union = sum((x | y).bit_count() for x, y in zip(aa, bb))
    return inter / union


def edits(mask):
    """One wholly foreground/background straight segment, incl. single pixel.

    Fixed tight font rectangle; add inside it only, remove without deleting all
    ink; trim again after edit. No freehand curves, relocation, or two strokes.
    """
    h, w = len(mask), len(mask[0])
    seen = set()
    for y in range(h):
        for x in range(w):
            for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
                points = []
                xx, yy = x, y
                while 0 <= xx < w and 0 <= yy < h and mask[yy][xx] == mask[y][x]:
                    points.append((xx, yy))
                    changed = [list(row) for row in mask]
                    for px, py in points:
                        changed[py][px] = 1 - mask[y][x]
                    result = tight(changed)
                    if result and result not in seen:
                        seen.add(result)
                        yield result, {"operation": "remove" if mask[y][x] else "add", "pixels": len(points), "start": [x, y], "end": [xx, yy]}
                    xx, yy = xx + dx, yy + dy


def draw_mask(draw, mask, x, y, scale, colour="white"):
    for yy, row in enumerate(mask):
        for xx, bit in enumerate(row):
            if bit:
                draw.rectangle((x + scale * xx, y + scale * yy, x + scale * (xx + 1) - 1, y + scale * (yy + 1) - 1), fill=colour)


def manifest():
    files = [p for p in GEN.rglob("*") if p.is_file() and "deps" not in p.relative_to(GEN).parts]
    save("GENERATED_MANIFEST.json", {
        "python": sys.version, "pillow": pillow_version,
        "regeneration": ["python -m pip install --target results/altar_keyword_alphabet_20261023/generated/deps Pillow==12.0.0", "python scripts/altar_keyword_audit.py shapes", "python scripts/altar_keyword_audit.py extended-strokes", "python scripts/altar_keyword_audit.py art", "python scripts/altar_keyword_audit.py combine", "python scripts/altar_keyword_audit.py validate"],
        "seeds": "None; exact deterministic comparisons and combinatorics.",
        "files": [{"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in sorted(files)]})


def shapes():
    altar_path = PREVIOUS / "data/biome_impl/altar_visual.png"
    altar = Image.open(altar_path).convert("RGBA")
    texture = Image.open(FONT / "font_pixel_runes.png").convert("RGBA")
    nodes = ET.parse(FONT / "font_pixel_runes.xml").getroot().findall("QuadChar")
    font = []
    for node in nodes:
        a = {k: int(v) for k, v in node.attrib.items()}
        rect = (a["rect_x"], a["rect_y"], a["rect_x"] + a["rect_w"], a["rect_y"] + a["rect_h"])
        image = texture.crop(rect)
        m = tight(tuple(tuple(int(image.getpixel((x, y))[3] > 0 and image.getpixel((x, y))[0] >= 128) for x in range(image.width)) for y in range(image.height)))
        if m:
            font.append((chr(a["id"]), m, rect))
    targets = []
    for i, x in enumerate(UNKNOWN_X, 1):
        targets.append((f"U{i}", [x, 72, x + 4, 76], None))
    targets += [(c, [x, 72, r, 76], c) for x, r, c in ORDINARY]
    masks = []
    for name, rect, known in targets:
        x0, y0, x1, y1 = rect
        m = tight(tuple(tuple(int(altar.getpixel((x, y))[3] == 0) for x in range(x0, x1)) for y in range(y0, y1)))
        masks.append(m)
    # Store exact input copies locally, never in Git.
    for source in (altar_path, FONT / "font_pixel_runes.xml", FONT / "font_pixel_runes.png"):
        (GEN / source.name).write_bytes(source.read_bytes())
    table = [[] for _ in targets]
    all_records = []
    for char, mask, rect in font:
        base = list(variants(mask))
        # Deduplicate edited symmetries, keeping the first exact witness.
        edited = {}
        for altered, edit in edits(mask):
            for transform, transformed in variants(altered):
                edited.setdefault(transformed, (transform, edit))
        for i, target in enumerate(masks):
            native = iou(target, mask)
            d4 = max(((iou(target, b), t) for t, b in base), key=lambda x: x[0])
            padded = max(((iou(square(target), square(b)), t) for t, b in base), key=lambda x: x[0])
            changed = max(((iou(target, b), *witness) for b, witness in edited.items()), key=lambda x: x[0])
            record = {"character": char, "id": ord(char), "native_iou": round(native, 6), "d4_iou": round(d4[0], 6), "transform": d4[1], "square_iou": round(padded[0], 6), "square_transform": padded[1], "stroke_iou": round(changed[0], 6), "stroke_transform": changed[1], "stroke": changed[2]}
            table[i].append(record)
        all_records.append({"character": char, "id": ord(char), "rect_half_open": rect, "tight_dimensions": [len(mask[0]), len(mask)], "ink_pixels": sum(map(sum, mask)), "mask_sha256": sha(bytes(v for row in mask for v in row)), "distinct_edited_d4_masks": len(edited)})
    result = []
    for (name, rect, known), mask, scores in zip(targets, masks, table):
        letters = [r for r in scores if r["character"] in string.ascii_letters]
        def order(key):
            # Collapse case only after evaluating every glyph; equal scores tie.
            best = {}
            for r in sorted(letters, key=lambda r: (-r[key], r["id"])):
                best.setdefault(r["character"].upper(), r)
            values = list(best.values())
            return values
        rankings = {key: order(key) for key in ("native_iou", "d4_iou", "square_iou", "stroke_iou")}
        result.append({"position": name, "rect_half_open": rect, "known_control": known, "ink_pixels": sum(map(sum, mask)), "mask_sha256": sha(bytes(v for row in mask for v in row)), "rankings": rankings,
                       "all_glyph_top5_d4": sorted(scores, key=lambda r: (-r["d4_iou"], r["id"]))[:5]})
    receipt = {"created_utc": stamp(), "scope_sha256": sha((OUT / "SCOPE.json").read_bytes()), "script_sha256_at_morphology_stage": sha(Path(__file__).read_bytes()), "independence": "Not blind: proposed order disclosed in owner prompt and earlier report. Uniform morphology rankings saved before constrained assignment; no new community mapping opened.", "metric": "Exact area IoU after tight-box independent x/y normalization; D4 maximum over eight symmetries; square sensitivity preserves aspect, centred. Stroke variants are unpenalized permissive sensitivity only, not probabilities.", "stroke_limits": "One solid horizontal/vertical/45-degree segment, including one pixel, strictly inside original tight font box; additions cannot extend outside. Retight after edits. No stroke-removal/addition combination.", "font_xml_entries": len(nodes), "nonempty_glyphs": len(font), "input_files": [{"path": str(p), "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in (altar_path, FONT / "font_pixel_runes.xml", FONT / "font_pixel_runes.png")], "font_rectangles": all_records, "targets": result}
    if (OUT / "SHAPES.json").exists():
        expected = json.loads((OUT / "SHAPES.json").read_bytes())
        for key in ("targets", "font_rectangles", "font_xml_entries", "nonempty_glyphs", "input_files"):
            assert json.loads(json.dumps(receipt[key])) == expected[key], f"Morphology replay differs: {key}"
        (GEN / "SHAPES_REPLAY.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf8")
        print("PASS: exact morphology replay; original saved ranking unchanged")
    else:
        save("SHAPES.json", receipt)
    # Full 240-glyph scores remain local, while compact A-Z rankings are retained.
    (GEN / "ALL_GLYPH_SCORES.json").write_text(json.dumps(table), encoding="utf8")
    sheet = Image.new("RGB", (950, 90 * len(targets)), "#202028")
    d = ImageDraw.Draw(sheet)
    fontmap = {c: m for c, m, r in font}
    for i, ((name, rect, known), mask, rec) in enumerate(zip(targets, masks, result)):
        y = i * 90
        d.text((5, y + 4), name, fill="white")
        draw_mask(d, mask, 8, y + 23, 11)
        for j, r in enumerate(rec["rankings"]["d4_iou"][:7]):
            x = 80 + j * 120
            d.text((x, y + 4), f"{r['character']} {r['d4_iou']:.3f} {r['transform']}", fill="white")
            draw_mask(d, fontmap[r["character"]], x, y + 23, 7)
    sheet.save(GEN / "morphology_contact_sheet.png")
    altar.crop((40, 68, 144, 80)).resize((1248, 144), Image.Resampling.NEAREST).save(GEN / "altar_row_12x.png")
    manifest()
    for r in result:
        print(r["position"], [(v["character"], v["d4_iou"], v["transform"]) for v in r["rankings"]["d4_iou"][:5]])


def dedup(text):
    assert not any(c.isalpha() and c.upper() not in ABC for c in text), "Declare a wider inventory before using accented/non-A-Z keyword letters"
    return "".join(dict.fromkeys(c for c in text.upper() if c in ABC))


def extended_strokes():
    """Explicit sensitivity: permit addition outside the tight font rectangle."""
    altar = Image.open(GEN / "altar_visual.png").convert("RGBA")
    target_names = [(f"U{i}", x, x + 4) for i, x in enumerate(UNKNOWN_X, 1)] + [(c, x, r) for x, r, c in ORDINARY]
    targets = [tight(tuple(tuple(int(altar.getpixel((x, y))[3] == 0) for x in range(left, right)) for y in range(72, 76))) for name, left, right in target_names]
    texture = Image.open(FONT / "font_pixel_runes.png").convert("RGBA")
    table = [[] for _ in targets]
    font = []
    for node in ET.parse(FONT / "font_pixel_runes.xml").getroot().findall("QuadChar"):
        a = {k: int(v) for k, v in node.attrib.items()}
        glyph = texture.crop((a["rect_x"], a["rect_y"], a["rect_x"] + a["rect_w"], a["rect_y"] + a["rect_h"]))
        m = tight(tuple(tuple(int(glyph.getpixel((x, y))[3] > 0 and glyph.getpixel((x, y))[0] >= 128) for x in range(glyph.width)) for y in range(glyph.height)))
        if m:
            font.append((chr(a["id"]), m))
    for n, (char, mask) in enumerate(font):
        w = len(mask[0])
        padded = (tuple([0] * (w + 2)),) + tuple((0,) + row + (0,) for row in mask) + (tuple([0] * (w + 2)),)
        edited = {}
        for altered, edit in edits(padded):
            for transform, transformed in variants(altered):
                edited.setdefault(transformed, (transform, edit))
        for i, target in enumerate(targets):
            best = max(((iou(target, m), *witness) for m, witness in edited.items()), key=lambda t: t[0])
            table[i].append({"character": char, "id": ord(char), "extended_stroke_iou": round(best[0], 6), "transform": best[1], "stroke_in_padded_font": best[2]})
        if (n + 1) % 40 == 0:
            print(f"Extended-stroke comparison: {n + 1}/{len(font)} font glyphs", flush=True)
    records = []
    for (name, left, right), scores in zip(target_names, table):
        best = {}
        for r in sorted(scores, key=lambda r: (-r["extended_stroke_iou"], r["id"])):
            if r["character"] in string.ascii_letters:
                best.setdefault(r["character"].upper(), r)
        records.append({"position": name, "letter_ranking": list(best.values()), "all_glyph_top5": sorted(scores, key=lambda r: -r["extended_stroke_iou"])[:5]})
    save("EXTENDED_STROKES.json", {"created_utc": stamp(), "method": "After the initial morphology/combination, add one blank native pixel on every side of the tight font box, then apply the same one-segment add/remove enumeration and D4 area IoU. This allows external additions up to one source pixel outside the original box. No curve, two strokes, relocation, or arbitrary extension. Witness coordinates use this padded box. All 238 nonempty XML glyphs compared, including uppercase and lowercase; table retains all 26 best-case letter scores plus top five over all glyphs.", "nonempty_font_glyphs": len(font), "targets": records})
    (GEN / "ALL_EXTENDED_STROKE_SCORES.json").write_text(json.dumps(table), encoding="utf8")
    manifest()
    for r in records[:7]:
        print(r["position"], [(x["character"], x["extended_stroke_iou"]) for x in r["letter_ranking"][:5]])


def art():
    """Unlabelled ring sectors: phase selected by boundary emptiness only."""
    altar = Image.open(GEN / "altar_visual.png").convert("RGBA")
    targets = [tight(tuple(tuple(int(altar.getpixel((x, y))[3] == 0) for x in range(left, left + 4)) for y in range(72, 76))) for left in UNKNOWN_X]
    records = []
    all_masks = []
    for name, centre, inner, outer, count in (
        ("animated_emitter_large", (169.5, 171.5), 37, 55, 24),
        ("heart_effect", (40.5, 41), 26, 43, 18),
    ):
        path = PREVIOUS / f"data/particles/image_emitters/{name}.png"
        im = Image.open(path).convert("RGBA")
        span = 360 / count
        points = []
        for y in range(im.height):
            for x in range(im.width):
                dx, dy = x - centre[0], y - centre[1]
                if inner <= math.hypot(dx, dy) <= outer and im.getpixel((x, y))[0] >= 220:
                    points.append(math.degrees(math.atan2(dx, -dy)) % 360)
        phases = [(sum(min((a - phase) % span, (phase - a) % span) <= .75 for a in points), phase) for phase in (i / 4 for i in range(round(4 * span)))]
        cost, phase = min(phases)
        glyphs = []
        for i in range(count):
            start = phase + i * span
            # Angle step 0.5 degree; native integer radial samples, outer to inner.
            rows = []
            for radius in range(outer, inner - 1, -1):
                row = []
                for col in range(round(span * 2)):
                    angle = math.radians(start + (col + .5) / 2)
                    x = round(centre[0] + radius * math.sin(angle))
                    y = round(centre[1] - radius * math.cos(angle))
                    row.append(int(0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[0] >= 220))
                rows.append(tuple(row))
            mask = tight(tuple(rows))
            assert mask
            glyphs.append({"sector": i, "angle_start_degrees": start, "mask_sha256": sha(bytes(v for row in mask for v in row)), "tight_dimensions": [len(mask[0]), len(mask)]})
            all_masks.append((name, i, mask))
        records.append({"member": f"data/particles/image_emitters/{name}.png", "source_sha256": sha(path.read_bytes()), "centre_xy": centre, "radii_inclusive": [inner, outer], "out_of_image_samples": "Background (zero), never wrap or clip to an edge pixel", "sector_count_assumed_from_prior_count": count, "selected_phase_degrees": phase, "boundary_ink_pixels": cost, "sectors": glyphs})
    comparisons = []
    for index, target in enumerate(targets, 1):
        matches = []
        for name, i, mask in all_masks:
            score, transform = max(((iou(target, b), t) for t, b in variants(mask)), key=lambda pair: pair[0])
            matches.append({"art": name, "sector": i, "d4_iou": round(score, 6), "transform": transform})
        comparisons.append({"position": f"U{index}", "top5_unlabelled_sectors": sorted(matches, key=lambda r: -r["d4_iou"])[:5]})
    save("ART_COMPARISON.json", {"created_utc": stamp(), "stage": "After morphology ranks and first combination; auxiliary confirmatory shape comparison, no letter assignments supplied by art", "method": "R>=220 raw pixels; native twelve-o'clock clockwise angular sectors. Choose phase at quarter-degree resolution minimizing ink within 0.75 degrees of all sector boundaries, first phase on ties. Sample at half-degree/one-pixel radial steps, tighten, then same D4 area IoU. Fixed-sector segmentation is approximate and can split/merge strokes; scores are sensitivity, not independent labels.", "art": records, "comparisons": comparisons, "limit": "Ring glyph identities themselves require transcription. No R/T-labelled exemplar or developer mapping is supplied. No tablet extraction added: prior known tablet strings are not an independent labelled atlas for these forms."})
    sheet = Image.new("RGB", (1200, 100 * 5), "#202028")
    d = ImageDraw.Draw(sheet)
    for i, (name, sector, mask) in enumerate(all_masks):
        x, y = (i % 12) * 100, (i // 12) * 100
        d.text((x, y), f"{name[0]}{sector}", fill="white")
        draw_mask(d, mask, x, y + 14, 2)
    sheet.save(GEN / "unlabelled_ring_sectors.png")
    manifest()
    print(json.dumps(comparisons))


def combine():
    packet = (OUT / "SHAPES.json").read_bytes()
    morphology = json.loads(packet)
    targets = morphology["targets"][:7]
    by_metric = {}
    metrics = ("native_iou", "d4_iou", "square_iou", "stroke_iou")
    if (OUT / "EXTENDED_STROKES.json").exists():
        metrics += ("extended_stroke_iou",)
    for metric in metrics:
        if metric == "extended_stroke_iou":
            ext = json.loads((OUT / "EXTENDED_STROKES.json").read_bytes())
            lookup = [{r["character"].upper(): r[metric] for r in t["letter_ranking"]} for t in ext["targets"][:7]]
        else:
            lookup = [{r["character"].upper(): r[metric] for r in t["rankings"][metric]} for t in targets]
        scenarios = {}
        for edge in ("no_A_or_Q", "A_only", "A_and_Q"):
            # If A is not at the left edge, it too must have been used in U1..U7.
            forced = "CGIKM" + ("A" if edge == "no_A_or_Q" else "")
            high = "RSTUVWXYZ" if edge == "A_and_Q" else "QRSTUVWXYZ"
            choose = 7 - len(forced)
            top = []
            phrase_score = None
            phrase_rank = 0
            count = 0
            for extra in itertools.combinations(high, choose):
                for order in itertools.permutations(forced + "".join(extra)):
                    word = "".join(order)
                    score = sum(lookup[i][c] for i, c in enumerate(word)) / 7
                    count += 1
                    if word == "MGICRTK":
                        phrase_score = score
                    top.append((score, word))
            top.sort(key=lambda pair: (-pair[0], pair[1]))
            if phrase_score is not None:
                phrase_rank = 1 + sum(score > phrase_score + 1e-12 for score, word in top)
            fixed = [(s, w) for s, w in top if set(w) == set("CGIKMRT")]
            scenarios[edge] = {"forced": forced, "extra_pool": high, "choose": choose, "orders": count, "top10": [{"mean_iou": round(s, 6), "order": w} for s, w in top[:10]], "MGICRTK_mean_iou": None if phrase_score is None else round(phrase_score, 6), "MGICRTK_rank_competition": phrase_rank or None,
                               "confirmatory_fixed_CGIKMRT": {"orders": len(fixed), "top5": [{"mean_iou": round(s, 6), "order": w} for s, w in fixed[:5]], "MGICRTK_rank_competition": None if not fixed else 1 + sum(s > phrase_score + 1e-12 for s, w in fixed)},
                               "orders_tied_for_best": sum(abs(s - top[0][0]) < 1e-12 for s, w in top), "orders_within_0_01_of_best": sum(s >= top[0][0] - .01 for s, w in top)}
        by_metric[metric] = scenarios
    # These are disclosed/generated examples, not source-authenticated clues.
    phrases = [
        ("English", "a bad magic card trick", "Owner-disclosed community candidate"),
        ("English", "a bad magic trick", "Shorter phrase constructed after disclosure"),
        ("English", "a bad magic card trick: abracadabra", "Same alphabet after appending already-used letters"),
        ("English", "a bad, grim card trick", "Grammatical variant constructed after disclosure, different seven-letter order"),
        ("Finnish word list", "Abdi, magia, crack, tikka", "Artificial word list with a proper name and loanword; not an independently sourced clue or natural sentence"),
        ("Finnish word list", "Abrakadabra, magia, kortti", "Rejected: dedup does not start ABD; deliberately constructed"),
        ("Finnish", "Abrakadabra", "Finnish/English magic word alone; too short"),
    ]
    examples = [{"language": lang, "phrase": text, "deduplicated": dedup(text), "seven_after_ABD": dedup(text)[3:] if dedup(text).startswith("ABD") else None, "status": status} for lang, text, status in phrases]
    save("COMBINATION.json", {"created_utc": stamp(), "shape_receipt_sha256": sha(packet), "alphabet": ABC, "definition": "Deduplicate A-Z keyword then append all unused A-Z letters in alphabetical order. Spaces/punctuation ignored; no transliteration.", "conditional_suffix": "EFHJLNOP", "morphology_assignments": by_metric, "nulls": {
        "fixed_eight_distinct_tail_letters_any_order": {"favourable": 1, "total": math.factorial(8), "probability": 1 / math.factorial(8)},
        "ten_ordinary_letters_relative_order_among_randomly_shuffled_17_glyphs": {"favourable": 1, "total": math.factorial(10), "probability": 1 / math.factorial(10)},
        "any_consecutive_ascending_eight_in_17_distinct_visible_positions_union_bound": {"windows": 10, "probability_at_most": 10 / math.factorial(8)},
        "model_imposed_not_observed_event_uniform_AZ_permutation_full_pattern_A_B_D_7unknown_EFHJLNOP_at_fixed_start": {"favourable": math.comb(10, 2) * math.factorial(7) * math.factorial(8), "total": math.factorial(26), "probability": math.comb(10, 2) * math.factorial(7) * math.factorial(8) / math.factorial(26), "warning": "Includes forced-letter identities that have NOT been independently observed. Not a significance estimate for the measured artwork."},
        "arbitrary_keyword_nonidentifiability": "Every permutation is a keyword-mixed alphabet if its entire permutation may be the deduplicated keyword. A meaningful hypothesis needs a short prefix and a nontrivial sorted suffix. All random-row numbers condition on chosen readings/positions and are not adjusted discovery p-values."},
        "phrases": examples, "limits": "Average morphology overlap is not a likelihood and these are not posterior order probabilities. Exhaustive orders assume seven distinct A-Z letters and an alphabetical remainder beginning at E; these assumptions are unproved. No cipher implication tested."})
    manifest()
    for metric, scenarios in by_metric.items():
        print(metric, json.dumps(scenarios["A_only"]))
    print("PHRASES", examples)


def validate():
    """Independent rectangle-area oracle and checks of the retained receipts."""
    shapes_data = json.loads((OUT / "SHAPES.json").read_bytes())
    extended = json.loads((OUT / "EXTENDED_STROKES.json").read_bytes())
    altar = Image.open(GEN / "altar_visual.png").convert("RGBA")
    targets = [tight(tuple(tuple(int(altar.getpixel((x, y))[3] == 0) for x in range(left, left + 4)) for y in range(72, 76))) for left in UNKNOWN_X]
    texture = Image.open(FONT / "font_pixel_runes.png").convert("RGBA")
    fonts = {}
    font_nodes = ET.parse(FONT / "font_pixel_runes.xml").getroot().findall("QuadChar")
    atlas = Image.new("RGB", (24 * 70, 90 * math.ceil(len(font_nodes) / 24)), "#202028")
    atlas_draw = ImageDraw.Draw(atlas)
    for index, node in enumerate(font_nodes):
        a = {k: int(v) for k, v in node.attrib.items()}
        glyph = texture.crop((a["rect_x"], a["rect_y"], a["rect_x"] + a["rect_w"], a["rect_y"] + a["rect_h"]))
        x, y = (index % 24) * 70, (index // 24) * 90
        atlas_draw.text((x, y), f"U+{a['id']:04X}", fill="white")
        display = glyph.resize((glyph.width * 5, glyph.height * 5), Image.Resampling.NEAREST)
        atlas.paste(display, (x, y + 15), display)
        if chr(a["id"]) not in string.ascii_letters:
            continue
        fonts[chr(a["id"])] = tight(tuple(tuple(int(glyph.getpixel((x, y))[3] > 0 and glyph.getpixel((x, y))[0] >= 128) for x in range(glyph.width)) for y in range(glyph.height)))
    atlas.save(GEN / "all_font_entries.png")

    def rectangles(m):
        h, w = len(m), len(m[0])
        return [(Fraction(x, w), Fraction(y, h), Fraction(x + 1, w), Fraction(y + 1, h)) for y, row in enumerate(m) for x, bit in enumerate(row) if bit]

    def oracle(a, b):
        aa, bb = rectangles(a), rectangles(b)
        inter = sum(max(Fraction(0), min(ar, br) - max(al, bl)) * max(Fraction(0), min(ab, bbot) - max(at, bt)) for al, at, ar, ab in aa for bl, bt, br, bbot in bb)
        area_a = sum(map(sum, a)) / Fraction(len(a) * len(a[0]))
        area_b = sum(map(sum, b)) / Fraction(len(b) * len(b[0]))
        return inter / (area_a + area_b - inter)

    errors = []
    for a in targets:
        for b in fonts.values():
            errors.append(abs(iou(a, b) - float(oracle(a, b))))
    assert max(errors) < 1e-12
    ranks = {}
    for metric in ("native_iou", "d4_iou", "square_iou", "stroke_iou"):
        ranks[metric] = []
        for target in shapes_data["targets"][7:]:
            score = next(r[metric] for r in target["rankings"][metric] if r["character"].upper() == target["position"])
            ranks[metric].append({"letter": target["position"], "rank_competition": 1 + sum(r[metric] > score for r in target["rankings"][metric]), "score": score})
    ranks["extended_stroke_iou"] = []
    for target in extended["targets"][7:]:
        score = next(r["extended_stroke_iou"] for r in target["letter_ranking"] if r["character"].upper() == target["position"])
        ranks["extended_stroke_iou"].append({"letter": target["position"], "rank_competition": 1 + sum(r["extended_stroke_iou"] > score for r in target["letter_ranking"]), "score": score})
    for t in shapes_data["targets"]:
        for metric, ranking in t["rankings"].items():
            assert len(ranking) == 26 and len({r["character"].upper() for r in ranking}) == 26
            assert all(0 <= r[metric] <= 1 for r in ranking)
    equivalences = []
    for a, b in itertools.combinations(ABC, 2):
        if max(iou(fonts[a], m) for t, m in variants(fonts[b])) == 1:
            equivalences.append([a, b])
    # Replay the leading extended-stroke witness for each unusual glyph.
    witness_sheet = Image.new("RGB", (600, 7 * 100), "#202028")
    draw = ImageDraw.Draw(witness_sheet)
    for i, (target, rec) in enumerate(zip(targets, extended["targets"])):
        best = rec["letter_ranking"][0]
        m = fonts[best["character"]]
        w = len(m[0])
        padded = [[0] * (w + 2)] + [[0] + list(row) + [0] for row in m] + [[0] * (w + 2)]
        edit = best["stroke_in_padded_font"]
        (x0, y0), (x1, y1) = edit["start"], edit["end"]
        n = max(abs(x1 - x0), abs(y1 - y0))
        for j in range(n + 1):
            x = x0 + (0 if n == 0 else j * (x1 - x0) // n)
            y = y0 + (0 if n == 0 else j * (y1 - y0) // n)
            padded[y][x] = 1 - padded[y][x]
        edited = next(m for t, m in variants(tight(padded)) if t == best["transform"])
        assert abs(iou(target, edited) - best["extended_stroke_iou"]) < 1e-6
        y = i * 100
        draw.text((5, y), f"U{i + 1}: native target / font {best['character']} / edited {best['transform']} score {best['extended_stroke_iou']}", fill="white")
        draw_mask(draw, target, 15, y + 20, 12)
        draw_mask(draw, m, 150, y + 20, 10)
        draw_mask(draw, edited, 300, y + 20, 10)
    witness_sheet.save(GEN / "stroke_witnesses.png")
    save("VALIDATION.json", {"created_utc": stamp(), "script_sha256": sha(Path(__file__).read_bytes()), "area_oracle": {"method": "Independent exact Fraction sums of intersecting unit-normalized pixel rectangles, compared with the integer-LCM raster implementation", "comparisons": len(errors), "maximum_absolute_error": max(errors)}, "known_letter_controls": ranks, "control_top1_counts": {k: sum(r["rank_competition"] == 1 for r in v) for k, v in ranks.items()}, "uppercase_exact_d4_equivalences_after_box_normalization": equivalences, "stroke_witnesses_replayed": 7, "shape_receipt_sha256": sha((OUT / "SHAPES.json").read_bytes()), "implementation_limits_and_corrections": ["Original pretty SHAPES.json compacted without parsed-data changes; original ignored copy and hash retained in FORMATTING_RECEIPT.json.", "First auxiliary heart-ring sampler raised IndexError for samples beyond the image edge. Corrected to zero background, then completed. Primary font scores were unaffected.", "First exact replay compared in-memory font rectangle tuples to parsed JSON lists and stopped on type mismatch; canonical JSON comparison fixes the checker without changing measured data.", "Initial in-box stroke enumeration retained as-is; one-pixel external-margin comparison added as an explicitly later sensitivity. No score was selected for a better phrase rank.", "Both letter cases were measured before collapsing to their best-scoring case. Numbers are bitmap similarities, not calibrated letter probabilities. Native-control top1 is 8/10, not complete identification."]})
    manifest()
    print(json.dumps({"area_comparisons": len(errors), "max_error": max(errors), "controls": {k: sum(r["rank_competition"] == 1 for r in v) for k, v in ranks.items()}, "d4_equivalences": equivalences}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("shapes", "extended-strokes", "art", "combine", "validate"))
    args = parser.parse_args()
    GEN.mkdir(parents=True, exist_ok=True)
    {"shapes": shapes, "extended-strokes": extended_strokes, "art": art, "combine": combine, "validate": validate}[args.stage]()
