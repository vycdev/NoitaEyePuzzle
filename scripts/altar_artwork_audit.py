"""Bounded original-artwork extraction/measurement; no cipher inputs or fitting.

Run with Pillow==12.0.0 in the ignored task dependency directory. WAK reads
use the existing bounded reader. Only the named artwork members and the
two named loose rune-font files are extracted, always under ignored generated/.
"""
from __future__ import annotations

from collections import Counter
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

from historical_wak_source import read_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/altar_partition_source_20261023"
GEN = OUT / "generated"
sys.path.insert(0, str(GEN / "deps"))
from PIL import Image, ImageDraw, __version__ as pillow_version

GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita")
ARCHIVES = {
    "october2020": ROOT / "results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak",
    "installed": GAME / "data/data.wak",
}
MEMBERS = (
    "data/biome_impl/altar_visual.png",
    "data/biome_impl/altar.png",
    "data/buildings_gfx/runes.png",
    "data/biome_impl/temple/altar_background.png",
    "data/biome_impl/temple/altar_visual.png",
    "data/biome_impl/boss_victoryroom_visual.png",
    "data/particles/image_emitters/magic_effect_1.png",
    "data/particles/image_emitters/heart_effect.png",
    "data/particles/image_emitters/mana.png",
    "data/particles/image_emitters/image_emitter_x.png",
    "data/particles/image_emitters/image_emitter_x_colors.png",
    "data/particles/image_emitters/circle_128.png",
    "data/particles/image_emitters/circle_256.png",
    "data/particles/image_emitters/animated_emitter.png",
    "data/particles/image_emitters/animated_emitter_large.png",
    "data/weather_gfx/background_cave_02.png",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf8")


def extract():
    scope = (OUT / "SCOPE.json").read_bytes()
    records = {}
    generated = []
    histograms = {}
    for label, path in ARCHIVES.items():
        with path.open("rb") as f:
            count = struct.unpack("<4I", f.read(16))[1]
            f.seek(0)
            first, entries = read_index(f, path.stat().st_size, count)
            selected = []
            for name in MEMBERS:
                entry = entries[name]
                f.seek(entry["offset"])
                data = f.read(entry["bytes"])
                assert len(data) == entry["bytes"]
                target = GEN / label / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                generated.append(target)
                image = Image.open(io.BytesIO(data)).convert("RGBA")
                colors = Counter(image.getdata())
                palette = [{"rgba": c, "pixels": n} for c, n in colors.most_common() if c[3]]
                histograms[label + ":" + name] = palette
                box = image.getbbox()
                rec = {**entry, "sha256": sha(data), "dimensions": list(image.size),
                       "visible_bbox_half_open": box,
                       "visible_color_count": len(palette),
                       "visible_colors_rgba_top8_or_complete_small_palette": palette if len(palette) <= 16 else palette[:8],
                       "rgba_channel_ranges": [[min(c[i] for c in colors), max(c[i] for c in colors)] for i in range(4)],
                       "decoded_rgba_sha256": sha(image.tobytes())}
                selected.append(rec)
                # Nearest-neighbour inspection images are local derivatives only.
                display = GEN / f"{label}__{name.replace('/', '__')}_4x.png"
                image.resize((image.width * 4, image.height * 4), Image.Resampling.NEAREST).save(display)
                generated.append(display)
        with path.open("rb") as f:
            archive_sha = hashlib.file_digest(f, "sha256").hexdigest()
        records[label] = {"path": str(path), "bytes": path.stat().st_size,
                          "sha256": archive_sha, "entry_count": count,
                          "index_bytes": first, "members": selected}
    font = []
    for name in ("font_pixel_runes.xml", "font_pixel_runes.png"):
        source = GAME / "data/fonts" / name
        data = source.read_bytes()
        (GEN / name).write_bytes(data)
        generated.append(GEN / name)
        font.append({"path": str(source), "bytes": len(data), "sha256": sha(data)})
    font_image = Image.open(GEN / "font_pixel_runes.png").convert("RGBA")
    font_xml = ET.parse(GEN / "font_pixel_runes.xml").getroot()
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcdefghijklmnopqrstuvwxyz"
    sheet = Image.new("RGB", (12 * 72, 6 * 104), "#202020")
    draw = ImageDraw.Draw(sheet)
    glyphs = []
    for i, char in enumerate(chars):
        node = next(e for e in font_xml.findall("QuadChar") if int(e.attrib["id"]) == ord(char))
        a = {k: int(v) for k, v in node.attrib.items()}
        box = (a["rect_x"], a["rect_y"], a["rect_x"] + a["rect_w"], a["rect_y"] + a["rect_h"])
        glyph = font_image.crop(box)
        x, y = (i % 12) * 72, (i // 12) * 104
        draw.text((x + 5, y + 2), char, fill="white")
        sheet.paste(glyph.resize((glyph.width * 6, glyph.height * 6), Image.Resampling.NEAREST), (x + 5, y + 20), glyph.resize((glyph.width * 6, glyph.height * 6), Image.Resampling.NEAREST))
        glyphs.append({"character": char, "id": ord(char), "rect": box,
                       "rgba_sha256": sha(glyph.tobytes())})
    sheet.save(GEN / "font_key.png")
    generated.append(GEN / "font_key.png")
    write_json(GEN / "COLOR_HISTOGRAMS.json", histograms)
    generated.append(GEN / "COLOR_HISTOGRAMS.json")
    comparison = []
    for old, new in zip(records["october2020"]["members"], records["installed"]["members"]):
        delta = {"name": old["name"], "bytes_identical": old["sha256"] == new["sha256"],
                 "pixels_identical": old["decoded_rgba_sha256"] == new["decoded_rgba_sha256"]}
        if not delta["pixels_identical"]:
            a = Image.open(GEN / "october2020" / old["name"]).convert("RGBA")
            b = Image.open(GEN / "installed" / new["name"]).convert("RGBA")
            assert a.size == b.size
            xy = [(x, y) for y in range(a.height) for x in range(a.width) if a.getpixel((x, y)) != b.getpixel((x, y))]
            delta.update(changed_pixels=len(xy), changed_bbox_half_open=[min(x for x, y in xy), min(y for x, y in xy), max(x for x, y in xy) + 1, max(y for x, y in xy) + 1])
        comparison.append(delta)
    result = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "scope_sha256": sha(scope), "scope_file_creation_utc": datetime.fromtimestamp((OUT / "SCOPE.json").stat().st_ctime, timezone.utc).isoformat(),
              "script_sha256": sha(Path(__file__).read_bytes()), "python": sys.version,
              "pillow": pillow_version, "archives": records, "loose_font": font,
              "font_glyphs": glyphs, "build_comparison": comparison,
              "installed_version_hash": (GAME / "_version_hash.txt").read_text().strip(),
              "limits": "Local installation metadata is not stock-build authentication. Historical loose font absent from cached payload; current font used as a decoding key, with visual ambiguity recorded separately."}
    write_json(OUT / "ASSET_MEASUREMENTS.json", result)
    measure(generated)
    write_json(OUT / "GENERATED_MANIFEST.json", {
        "regeneration": ["python -m pip install --target results/altar_partition_source_20261023/generated/deps Pillow==12.0.0", "python scripts/altar_artwork_audit.py"],
        "seeds": "None; deterministic pixel measurements, no cipher inputs.",
        "files": [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in generated],
        "limits": "Dependencies and incidental exploratory views are not redistributed. Public source downloads have their own SOURCE_MANIFEST.json."})
    print(json.dumps({"named_png_members_per_build": len(MEMBERS), "target_artwork_changed": any(not r["bytes_identical"] for r in comparison if r["name"] in (MEMBERS[0], "data/particles/image_emitters/animated_emitter_large.png", "data/particles/image_emitters/heart_effect.png", "data/particles/image_emitters/mana.png")), "changed_other_members": [r["name"] for r in comparison if not r["bytes_identical"]]}))


def angular_runs(image, centre, radii, join_gap_degrees=0, projection_bins=1440):
    """Occupied angular projection of R>=220 pixels, with one-bin dilation.

    Projection bins are a quarter degree (half degree for small mana). Narrow parts
    are retained unless the explicitly recorded small gap closing is requested.
    This counts geometry; symbol labels are manual oval/stroke readings.
    """
    size = projection_bins
    bins_per_degree = size / 360
    occupied = [False] * size
    points = []
    for y in range(image.height):
        for x in range(image.width):
            if image.getpixel((x, y))[0] < 220:
                continue
            dx, dy = x - centre[0], y - centre[1]
            if radii[0] <= math.hypot(dx, dy) <= radii[1]:
                b = round((math.atan2(dx, -dy) % math.tau) / math.tau * size) % size
                points.append([x, y])
                for delta in (-1, 0, 1):
                    occupied[(b + delta) % size] = True
    if join_gap_degrees:
        # Close only bounded false runs, including across the anchor.
        for i in range(size):
            if occupied[i] or not occupied[(i - 1) % size]:
                continue
            n = 1
            while not occupied[(i + n) % size]:
                n += 1
            if n / bins_per_degree <= join_gap_degrees:
                for j in range(n):
                    occupied[(i + j) % size] = True
    runs = []
    for i in range(size):
        if occupied[i] and not occupied[(i - 1) % size]:
            n = 1
            while occupied[(i + n) % size]:
                n += 1
            runs.append({"start_deg": i / bins_per_degree, "centre_deg": ((i + n / 2) % size) / bins_per_degree, "width_deg": n / bins_per_degree})
    runs.sort(key=lambda r: r["centre_deg"])
    return {"centre_xy": centre, "radius_inclusive": radii, "red_threshold": 220,
            "projection_bins": size, "dilation_bins_each_side": 1,
            "close_empty_arcs_at_most_degrees": join_gap_degrees,
            "selected_pixel_count": len(points), "xy_list_sha256": sha(json.dumps(points, separators=(",", ":")).encode()),
            "count": len(runs), "runs": runs}


def measure(generated):
    def source(name):
        return Image.open(GEN / "october2020" / "data/particles/image_emitters" / (name + ".png")).convert("RGBA")
    large = source("animated_emitter_large")
    bands = {}
    for key, image, centre, radii, threshold in (
        ("mana", source("mana"), [53.5, 53.5], [37, 55], 7),
        ("large_inner_binary", large, [169.5, 171.5], [67, 86], 5),
        ("large_middle_binary", large, [169.5, 171.5], [91, 113], 4),
        ("large_outer_binary", large, [169.5, 171.5], [117, 138], 4),
    ):
        record = angular_runs(image, centre, radii, projection_bins=720 if key == "mana" else 1440)
        for r in record["runs"]:
            r["manual_shape_label_supported_by_width"] = "0" if r["width_deg"] > threshold else "1"
        record["from_twelve_clockwise"] = "".join(r["manual_shape_label_supported_by_width"] for r in record["runs"])
        bands[key] = record
    assert [bands[k]["count"] for k in bands] == [24, 17, 20, 24]
    frame = angular_runs(large, [169.5, 171.5], [147, 154], 1.25)
    assert frame["count"] == 32
    centres = [r["centre_deg"] for r in frame["runs"]]
    gaps = [(centres[(i + 1) % 32] - centres[i]) % 360 for i in range(32)]
    import statistics
    frame.update(largest_centre_spacing_deg=max(gaps), median_centre_spacing_deg=statistics.median(gaps),
                 spacing_ratio=max(gaps) / statistics.median(gaps),
                 reading_from_three_oclock="m[gap]k" + "mgick" * 6,
                 reading_status="Post-comparison visual reading; ordinary lowercase rune variants from the installed font, not an independent blind transcription.")
    # Fixed native trailer-altar positions; transparency forms the dark strokes.
    altar = Image.open(GEN / "october2020/data/biome_impl/altar_visual.png").convert("RGBA")
    positions = [(42, 43, "partial, uncertain; community A"), (44, 47, "B"), (48, 52, "D")]
    positions += [(x, x + 4, "nonstandard " + str(i) + "; community " + "MGICRTK"[i]) for i, x in enumerate(range(54, 91, 6))]
    positions += [(x, x + 4, c) for x, c in zip((96, 102, 108, 114, 120, 126, 132), "EFHJLNO")]
    positions += [(137, 140, "P"), (141, 142, "partial, uncertain; community Q")]
    glyphs = []
    for left, right, label in positions:
        bits = bytes(int(altar.getpixel((x, y))[3] == 0) for y in range(72, 76) for x in range(left, right))
        glyphs.append({"bbox_half_open": [left, 72, right, 76], "transparent_stroke_pixels": sum(bits),
                       "mask_sha256": sha(bits), "reading": label})
    assert len(glyphs) == 19
    heart = source("heart_effect")
    heart_projection = angular_runs(heart, [40.5, 41], [26, 43], 1.25, 720)
    heart_projection["limit"] = "Angular projection is not glyph segmentation: its17 runs merge neighbouring strokes near270/290 degrees. The18-character count is a manual tracing, not inferred from this run count."
    heart_sectors = []
    for i in range(18):
        xy = []
        for y in range(heart.height):
            for x in range(heart.width):
                dx, dy = x - 40.5, y - 41
                angle = math.degrees(math.atan2(dx, -dy)) % 360
                if 26 <= math.hypot(dx, dy) <= 43 and 20 * i <= angle < 20 * (i + 1) and heart.getpixel((x, y))[0] >= 220:
                    xy.append([x, y])
        heart_sectors.append({"sector_index": i, "angles_half_open_degrees": [20 * i, 20 * (i + 1)],
                              "red_pixel_count": len(xy), "xy_list_sha256": sha(json.dumps(xy, separators=(",", ":")).encode())})
    receipt = {"stage": "Geometric replay and comparison after the independent record was sealed",
               "bands": bands, "outer_frame": frame,
               "trailer_altar": {"native_png_dimensions": list(altar.size), "glyph_band": [42, 72, 142, 76],
                                  "reading_order": "native left to right", "full_glyphs": 17, "edge_fragments": 2,
                                  "ordinary_complete_glyphs": "BDEFHJLNOP", "nonstandard_complete_glyphs": 7,
                                  "glyphs": glyphs,
                                  "limit": "MGICRTK is the community's proposed label assignment to the seven nonstandard shapes, not a decoding supplied by a game descriptor. Edge A/Q and unseen continuation are conjectural."},
               "correction_to_independent_record": "Its 17-mark inner-band count was correct, but the prose accidentally listed four strokes in two quarters. Pixel replay gives 01110111101110111 from twelve o'clock, or 01111011101110111 from three o'clock: one four-stroke group, three three-stroke groups. Preserve the initial record unchanged. The tentative heart R/T labels are withdrawn; these were ambiguous C/K-like variants, not independently identified R/T letters.",
               "heart_comparison": {"letter_count": 18, "count_method": "manual glyph tracing in native clockwise order", "manual_sectors": heart_sectors,
                                    "angular_projection_diagnostic": heart_projection,
                                    "three_oclock_clockwise_case_folded": "MCKMGICKMGICKMGICK", "uncertain_font_variants_at_original_slots": [5, 6, 7, 10, 11, 12], "status": "Compatible with this reading after C/K/M shape-variant comparison; initial uncertainty retained, not claimed as a wholly blind exact transcription."}}
    write_json(OUT / "PIXEL_RECEIPT.json", receipt)
    # Reproducible polar views keep the original fixed twelve-o'clock anchor.
    for stem, centre, inner, outer in (("heart_effect", [40.5, 41], 25, 42), ("mana", [53.5, 53.5], 35, 54),
                                       ("animated_emitter_large", [169.5, 171.5], 35, 59),
                                       ("animated_emitter_large", [169.5, 171.5], 64, 140),
                                       ("animated_emitter_large", [169.5, 171.5], 140, 162)):
        im = source(stem)
        w, h = 1440, (outer - inner) * 6
        polar = Image.new("RGB", (w, h))
        for x in range(w):
            angle = x / w * math.tau
            for y in range(h):
                radius = outer - y / 6
                xx, yy = round(centre[0] + radius * math.sin(angle)), round(centre[1] - radius * math.cos(angle))
                if 0 <= xx < im.width and 0 <= yy < im.height:
                    red = im.getpixel((xx, yy))[0]
                    polar.putpixel((x, y), (red, 0, 0))
        target = GEN / f"polar_{stem}_{inner}_{outer}.png"
        polar.save(target)
        generated.append(target)


def fetch_public_sources():
    """Download inert, commit-pinned public evidence, never execute its code."""
    from urllib.request import urlopen
    frob = "https://raw.githubusercontent.com/FrobtheBuilder/eye-cipher-field-notes/1b6da7c70d7e3d960c65451413366d4cc53e1a27/"
    lamia = "https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/"
    black = "https://raw.githubusercontent.com/TheBlackTemple/NoMoreEyes/eb1c4f9c787454e03d2d29e6a97e164f6ab4de47/"
    sources = [
        (frob + "index.html", "frob_index.html", "831256fc06092743b163c223c60cd8656081995e"),
        (lamia + "docs/Research%20audit%20%E2%80%94%202026-10-02.md", "lamia_audit.md", "7e7c610854002a82221fea4b875bc4ef06ee1464"),
        (lamia + "corpus/attachments.tsv", "lamia_attachments.tsv", "06c111eb70766a8865ec77b0180a751475ff52fa"),
        (lamia + "corpus/threads/silm%C3%A4-cryptography-817530812454010910.md", "silma_cryptography.md", "d480116eadab1995c796df2e04fbd31316c8d21c"),
        (lamia + "docs/Discord%20export%20%E2%80%94%20corpus.md", "lamia_corpus_documentation.md", None),
        (black + "README.md", "nomoreeyes_readme.md", "424d47330ce1387f4187c02dc0e9a6c1ca339286"),
    ]
    sources += [(black + "assets/" + stem + ".png", "community_" + stem + ".png", None)
                for stem in ("animated_emitter_large", "heart_effect", "mana")]
    records = []
    GEN.mkdir(parents=True, exist_ok=True)
    for url, name, expected in sources:
        with urlopen(url, timeout=30) as response:
            data = response.read()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if expected:
            assert blob == expected, name + ": pinned Git blob differs"
        target = GEN / name
        target.write_bytes(data)
        rec = {"url": url, "local_ignored_path": str(target.relative_to(ROOT)).replace("\\", "/"),
               "bytes": len(data), "sha256": sha(data), "git_blob_sha1": blob}
        if name.startswith("community_"):
            original = GEN / "october2020/data/particles/image_emitters" / name.removeprefix("community_")
            rec["matches_original_game_member_bytes"] = data == original.read_bytes()
            assert rec["matches_original_game_member_bytes"]
        records.append(rec)
    write_json(OUT / "SOURCE_MANIFEST.json", {"created_utc": datetime.now(timezone.utc).isoformat(),
        "regeneration": "python scripts/altar_artwork_audit.py --fetch-public-sources (after local extraction)",
        "sources": records,
        "illustration_limit": "The cited 1503888153012998377_altar_alphabet_letter_categories.png is referenced in the pinned audit and attachments table but absent from the public Git tree; direct pinned raw URL returned404. Its signed Discord URL is documented as expired by the corpus README. No illustration pixels were viewed or reconstructed as if original.",
        "independent_record": {"path": "results/altar_partition_source_20261023/INDEPENDENT_TRANSCRIPTION.json", "sha256": sha((OUT / "INDEPENDENT_TRANSCRIPTION.json").read_bytes()), "sealed_utc_from_local_file_creation": "2026-10-23T08:44:03Z"},
        "frob_artwork_check": {"altar_token_present": "altar" in (GEN / "frob_index.html").read_text().lower(), "partition_string_present": "MGICRTK" in (GEN / "frob_index.html").read_text(), "scope": "Whole pinned HTML inspected; no altar asset or partition color attribution appears."}})
    print(json.dumps({"pinned_public_sources": len(records), "community_pngs_identical_to_game": 3}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch-public-sources", action="store_true")
    args = parser.parse_args()
    if args.fetch_public_sources:
        fetch_public_sources()
    else:
        extract()
