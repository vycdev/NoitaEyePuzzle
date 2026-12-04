"""Exhaustive map checks and 16 known-setting full-size bilingual plants."""

import hashlib
import re
from pathlib import Path

import orbit
import torus


ROOT = Path(__file__).resolve().parents[3]
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SOURCES = {
    "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt", "Ensimmäinen runo"),
    "EN": ("data/reference_texts/kalevala_english_pg5186.txt", "BIRTH OF WAINAMOINEN."),
}


def exhaustive():
    assert torus.ALPHABET == orbit.LETTERS and len(set(torus.ALPHABET)) == 83
    assert torus.EGG == (12, 20, 13, 0) and torus.BIRD == (11, 8, 13, 19, 20)
    vectors = (
        ("row", 80, 0, 3, 82, 4), ("row", 82, 0, -3, 80, 4),
        ("row", 82, 0, 5, 82, 2), ("column", 82, 2, 0, 81, 4),
        ("row", 0, -1, -1, 78, 2), ("column", 0, -1, -1, 79, 2),
    )
    for layout, start, dr, dc, finish, distance in vectors:
        assert torus.first_return(start, dr, dc, layout) == (finish, distance)
        assert orbit.forward_table(layout, dr % 9, dc % 10)[start] == finish
    depth_counts = {}
    for layout in ("row", "column"):
        counts = {}
        for dr in range(9):
            for dc in range(10):
                forward = torus.walk_table(layout, dr, dc)
                backward = torus.walk_table(layout, -dr % 9, -dc % 10)
                independent = orbit.forward_table(layout, dr, dc)
                assert tuple(rank for rank, _ in forward) == independent
                for start, (finish, distance) in enumerate(forward):
                    assert backward[finish] == (start, distance)
                    counts[distance - 1] = counts.get(distance - 1, 0) + 1
        depth_counts[layout] = counts
    return {"map_checks": 2 * 90 * 83, "hand_vectors": len(vectors), "holes_by_visit_count": depth_counts}


def source_texts():
    texts, inputs = {}, {}
    for language, (filename, heading) in SOURCES.items():
        raw = (ROOT / filename).read_bytes()
        lines = raw.decode("utf-8-sig").splitlines()
        indices = [i for i, line in enumerate(lines) if line.strip() == heading]
        assert len(indices) == 1, (language, indices)
        excerpt = " ".join(lines[indices[0] + 1:]).upper()
        texts[language] = re.sub(r"[^A-ZÅÄÖ]+", " ", excerpt).strip()
        inputs[language] = {"file": filename, "sha256": hashlib.sha256(raw).hexdigest(),
                            "heading_line": indices[0] + 1}
    return texts, inputs


def force_hole_fixture(text, name, setting):
    for cell in range(len(text) - 1, len(text) - 21, -1):
        dr, dc = setting.translation(name, cell)
        forward = torus.walk_table(setting.layout, dr % 9, dc % 10)
        for rank in range(len(torus.ALPHABET) - 1, len(torus.PALETTE) - 1, -1):
            if forward[rank][1] > 1:
                marker = torus.ALPHABET[rank]
                return text[:cell] + marker + text[cell + 1:], {"cell": cell, "marker": marker}
    raise AssertionError("no filler rank crosses a hole in the final 20 cells")


def plants(names, pack, scatter, unpack):
    sources, inputs = source_texts()
    chart = tuple(range(42, 125))
    packets = []
    for index in range(16):
        setting = torus.PRIMARY[index // 2]
        holes_by_body, truths, ciphers, locales, raw = [], [], [], [], []
        for body_index, (name, length) in enumerate(zip(names, LENGTHS)):
            language = "FI" if (index + body_index) % 2 == 0 else "EN"
            start = 211 * index + 137 * body_index
            text = sources[language][start:start + length]
            assert len(text) == length and set(text) <= set(torus.PALETTE)
            truth_ranks = [torus.ALPHABET.index(c) for c in text]
            raw.append(torus.transform(truth_ranks, name, setting, 1))
            truths.append(text)
            locales.append(language)
        fixture = None
        if not any(depth for _, holes in raw for depth in holes):
            truths[0], fixture = force_hole_fixture(truths[0], names[0], setting)
            raw[0] = torus.transform([torus.ALPHABET.index(c) for c in truths[0]], names[0], setting, 1)
            assert raw[0][1][fixture["cell"]] > 0
        for body_index, (name, text, (ranks, holes)) in enumerate(zip(names, truths, raw)):
            assert torus.decode(ranks, name, setting) == (text, holes)
            first = (17 * index + 31 * body_index) % 125
            values = [first] + [chart[rank] for rank in ranks]
            independently_encoded = [first] + orbit.encode(
                text, name.startswith("west"), setting.layout, setting.swap_west,
                setting.sign, setting.axis, chart,
            )
            assert independently_encoded == values
            rows = pack(values)
            slots = unpack(rows)
            assert [slot["value"] for slot in slots] == values
            assert scatter(independently_encoded, rows, slots) == rows
            holes_by_body.append(sum(depth > 0 for depth in holes))
            ciphers.append(ranks)
        assert sum(holes_by_body) > 0
        exact = [candidate.label for candidate in torus.PRIMARY
                 if [torus.decode(ranks, name, candidate)[0] for ranks, name in zip(ciphers, names)] == truths]
        assert exact == [setting.label], (index, exact)
        packets.append({"plant": index + 1, "setting": setting.label, "locales": locales,
                        "characters": sum(LENGTHS), "hole_crossings_by_body": holes_by_body,
                        "exact_settings": exact, "hole_fixture_in_e1": fixture})
    return {"inputs": inputs, "packets": packets}
