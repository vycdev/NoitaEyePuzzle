"""Build continuous word-start sources from the pinned step 1875 editions."""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re
from zipfile import ZipFile

from bs4 import BeautifulSoup
import numpy as np

import ts1875_sources as prior
from ps1877_receipts import PRIOR, WORK, pin, read


@dataclass
class Source:
    edition: str
    layout: str
    chunks: list


POEMS = {
    5186: (0, r"RUNE [IVXLCDM]+\.", lambda line: line == "RUNE I."),
    7000: (2, r"[A-ZÅÄÖ][a-zåäö]+ runo[.]?", lambda line: line.strip() == "Ensimmäinen runo"),
    7078: (8, r"\d+\. [A-ZÅÄÖ].*", lambda line: line.strip() == "1. Kreivin sylissä istunut."),
    48751: (8, r"\d+\. [A-ZÅÄÖ].*", lambda line: line == "1. Loitsian perustussanoja."),
}
WIKI = {
    "emerald_tablet": "https://noita.wiki.gg/wiki/Emerald_Tablet",
    "glyph_lore": "https://noita.wiki.gg/wiki/Glyphs",
}
KJV = "https://ebible.org/Scriptures/eng-kjv_vpl.zip"


def group_units(units, group):
    groups = defaultdict(list)
    for label, text in units:
        groups[group(label)].append(text)
    return [(label, " ".join(texts)) for label, texts in groups.items()]


def poetry(number, assets):
    indentation, heading, begin = POEMS[number]
    lines = prior.after(prior.read_pg(number, assets), begin)
    heading_pattern = re.compile(heading)
    chunks = []
    for loc, poem in prior.records([(n, line.strip()) for n, line in lines],
                                    re.compile(f"({heading})")):
        if not poem:
            continue
        first, last = poem[0][0], poem[-1][0]
        chunks.append((loc, first, last))
    bodies = []
    by_number = dict(lines)
    for loc, first, last in chunks:
        text = " ".join(filtered for n in range(first, last + 1)
                        if not heading_pattern.fullmatch(by_number[n].strip())
                        if (filtered := prior.poetry_line(by_number[n], indentation, number == 48751)))
        if text:
            bodies.append((loc, text))
    assert len(bodies) >= 20, (number, len(bodies))
    return Source(f"PG{number}", "consecutive verse lines within each rune, song or spell", bodies)


def wiki_sources(assets):
    tables = {}
    for name, url in WIKI.items():
        path = Path(f"data/raw/{name}_wiki.html")
        assets[str(path)] = dict(pin(path), url=url)
        page = BeautifulSoup(path.read_bytes(), "html.parser")
        for node in page.select("sup.reference"):
            node.decompose()
        tables[name] = []
        for table in page.select("#mw-content-text table.wikitable"):
            rows = [[col.get_text(" ", strip=True) for col in tr.find_all(("td", "th"), recursive=False)]
                    for tr in table.select("tr")]
            if rows:
                tables[name].append(rows)
    tablets, forged = tables["emerald_tablet"]
    assert tablets[0][:2] == ["Name", "Text"] and forged[0][:3] == ["Tablet", "Reforgeable", "Text"]
    yield Source("Noita Wiki tablets", "individual English tablet and stone-tablet transcriptions",
                 [(row[0], row[1]) for row in tablets[1:] if len(row) >= 2] +
                 [(f"{row[0]} (stone)", row[2]) for row in forged[1:] if len(row) >= 3])
    creation, misc = tables["glyph_lore"]
    assert creation[0][-2:] == ["Finnish", "English Translation"] and misc[0][-1] == "Deciphered Text"
    for lang, col in (("Finnish", 5), ("English", 6)):
        yield Source(f"Noita Wiki creation lore {lang}", "individual orb-room glyph transcriptions",
                     [(row[0], row[col]) for row in creation[1:] if len(row) == 7])
    yield Source("Noita Wiki secret messages", "individual English glyph-message transcriptions",
                 [(row[0], row[2]) for row in misc[1:] if len(row) == 3])


def sources():
    assets = {}
    frozen = read(PRIOR / "ts1875_sources_v2.json")
    for row in frozen["assets"]:
        assert pin(row["path"])["sha256"] == row["sha256"], row["path"]
    pools = list(prior.main_pools(assets))
    assert prior.audit(pools) == frozen["scan"]
    output = []
    for pool in pools:
        if pool.edition.startswith("PG") and int(pool.edition[2:]) in POEMS:
            continue
        chunks = pool.units
        if pool.kind == "scripture":
            chunks = group_units(chunks, lambda label: label.split()[0])
        elif pool.edition == "PG13341" and pool.segmentation != "whole hymn":
            continue
        elif pool.edition in ("PG18269", "PG65851", "US Constitution, Archives"):
            chunks = [("ordered source body", " ".join(text for _, text in chunks))]
        elif pool.kind == "liturgy":
            chunks = group_units(chunks, lambda label: label.rsplit("/", 1)[0])
        output.append(Source(pool.edition, pool.segmentation, chunks))
    output.extend(poetry(number, assets) for number in POEMS)
    output.extend(wiki_sources(assets))

    provenance = Path("data/reference_texts/newton_ms28_manifest.json")
    manifest = read(provenance)
    for section in manifest["sections"]:
        path = Path(section["path"])
        found = pin(path)
        assert found["sha256"] == section["sha256"]
        assets[str(path)] = dict(found, url=section["source_url"])
        output.append(Source(f'Newton {section["name"]}', "single pinned Newton transcription",
                             [(section["name"], path.read_text())]))

    path = WORK / "ps1877_kjv.zip"
    assets[str(path)] = dict(pin(path), url=KJV)
    with ZipFile(path) as zipped:
        lines = zipped.read("eng-kjv_vpl.txt").decode("utf-8-sig").splitlines()
    psalms = []
    for line in lines:
        match = re.fullmatch(r"PSA (\d+):\d+ (.+)", line)
        if match:
            psalms.append(match.groups())
    assert len(psalms) > 2400
    output.append(Source("King James 1769 Psalms", "consecutive verses within each psalm",
                         group_units(psalms, int)))

    heldout = list(prior.heldout_pools(assets))
    assert prior.audit(heldout) == frozen["heldout"]
    practice = []
    for pool in heldout:
        number = int(pool.edition[2:])
        lines = prior.read_pg(number, assets)
        if number == 19:
            lines = prior.after(lines, lambda line: line.strip().startswith("Should you ask me"))
        # Preserve natural continuity, including the shorter omitted blank-delimited blocks.
        practice.append(Source(pool.edition, "held-out continuous Gutenberg body",
                               [(f"L{lines[0][0]}", prior.joined(lines))]))
    return output, practice, list(assets.values())


@dataclass
class Text:
    text: str
    starts: np.ndarray
    remaining: np.ndarray
    chunks: list

    def ref(self, ordinal):
        point = int(self.starts[ordinal])
        for label, lo, hi in self.chunks:
            if lo <= point < hi:
                return dict(chunk=label, offset=point - lo)
        raise AssertionError(point)

    def passage(self, ordinal, length):
        point = self.starts[ordinal]
        assert length <= self.remaining[ordinal]
        return self.text[point:point + length]


def text_cell(chunks, mode):
    """Keep word boundaries when the selected normalization removes spaces."""
    starts, remaining, locations, texts = [], [], [], []
    cursor = 0
    for label, raw in chunks:
        spaced = prior.normalize(raw, "folded_spaces" if mode.startswith("folded") else "spaces")
        if not spaced:
            continue
        words = spaced.split(" ")
        sep = "" if mode.endswith("letters") else " "
        text = sep.join(words)
        local = np.cumsum([0] + [len(word) + len(sep) for word in words[:-1]], dtype=np.int32)
        starts.append(cursor + local)
        remaining.append(len(text) - local)
        locations.append((label, cursor, cursor + len(text)))
        texts.append(text)
        cursor += len(text) + 1
    return Text("\0".join(texts), np.concatenate(starts) if starts else np.empty(0, dtype=np.int32),
                np.concatenate(remaining) if remaining else np.empty(0, dtype=np.int32), locations)


def cells(source):
    seen = set()
    for mode in prior.NORMALIZATIONS:
        cell = text_cell(source.chunks, mode)
        signature = prior.digest([cell.text, cell.starts.tobytes().hex()])
        if signature not in seen:
            seen.add(signature)
            yield mode, cell, signature
