"""Descriptive follow-up of the frozen archive name candidates; no native rescan."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

import may_phase as m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=m.ROOT / "results/may_phase_v1")
    args = parser.parse_args()
    archive = json.loads((args.out / "INDEX.json").read_text("utf-8"))
    data = m.checked(m.OCT + "data/data.wak")
    index = m.wak_index(data)
    names = [x["name"] for x in archive["later_name_candidates"] if "eye" in x["name"]]
    def body(name):
        off, size = index[name]
        return data[off:off + size]
    dimensions = []
    for name in names:
        if name.endswith(".png"):
            b = body(name)
            assert b[:8] == b"\x89PNG\r\n\x1a\n"
            dimensions.append({"name": name, "width_height": struct.unpack_from(">2I", b, 16)})
    references = []
    for name in sorted(index):
        if name.endswith((".lua", ".xml")):
            b = body(name)
            matches = [n for n in names if n.encode() in b]
            if matches:
                references.append({"member": name, "references": matches})
    structures = []
    for name in ["data/biome/forest.xml", "data/biome/hills2.xml"]:
        # Noita's surrounding XML includes nonstandard comment syntax; parse
        # only the complete CaveStructure opening tags as isolated elements.
        for tag in re.findall(rb"<CaveStructure\b[^>]*>", body(name)):
            e = ET.fromstring(tag.rstrip(b">").rstrip(b"/") + b"/>")
            if e.attrib.get("image_file") == "data/biome_impl/caves/eye.png":
                structures.append({"member": name, "tag": e.tag, "attributes": e.attrib})
    totals = Counter()
    for hit in archive["literal_hits"]:
        totals.update(hit["hits"])
    result = {
        "source": m.receipt(Path(__file__)), "source_kind": "post-comparison descriptive asset identification; not a fresh hypothesis test",
        "index_receipt": m.receipt(args.out / "INDEX.json"),
        "name_candidate_count": len(archive["later_name_candidates"]),
        "name_candidate_status": dict(Counter(x["status"] for x in archive["later_name_candidates"])),
        "literal_totals": dict(totals), "png_dimensions": dimensions,
        "literal_asset_references": references, "cave_structure_references": structures,
        "identified_later_native_roles": {
            "message_storage_decoder": "October noita.exe 0x5a7c20, digit-decoder motif 0x5a8bf3; all150 packed words previously compared to current",
            "glyphs": "October noita.exe 0x5a7740 constructs five 11x7 bitmaps; no external glyph PNG on the reviewed call path",
            "row_parser": "October noita.exe 0x5a79b0",
            "renderer": "October noita.exe 0x5a7b20",
            "placement": "October noita.exe 0x5a8d40 selects message IDs0..8 and calls initializer at0x5a8fe9",
            "external_dependency": m.BACKGROUND,
        },
        "historical_role_evidence": ["results/historical_first_release_v1/COMPARISON.json",
            "results/historical_renderer_v1/REVIEW.json", "results/historical_eye_callers_v1/REVIEW.json"],
        "interpretation": [
            "Six caves/eye*.png assets are 9x5 single-eye images absent in May. eye.png is referenced by CaveStructure entries in forest/hills2; variants have no complete-path Lua/XML references in this inventory.",
            "The filename search also returns boss parts, particle effects, a logo, frog eyes and buried-eye teleport assets. They are not automatically the nine Eye Messages.",
            "No dedicated external entity, sprite, or placement/rendering script is identified on the established native message path. The background dependency is present and identical in May.",
            "The later-only eye decorations do not identify May ciphertext or prove a difference in message data. Complete-path text searches can miss generated references; no global asset nonexistence claim is made.",
        ],
    }
    m.save(args.out / "ASSET_IDENTIFICATION.json", result)


if __name__ == "__main__":
    main()
