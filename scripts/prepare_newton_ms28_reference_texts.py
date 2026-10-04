"""Extract three local research texts from a pinned public MS28 XHTML snapshot.

This reads only the downloaded public reference page and its own source. It
does not read puzzle data or run a cipher screen. The page/full extracted texts
are local research material; the site's terms prohibit redistribution without
written permission. The manifest contains provenance, not the full texts.
"""

from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent
SOURCE = "data/reference_texts/newton_ms28_source.html"
SOURCE_SHA256 = "fdc371c996d3d641edaec7fadf72c8d99202463c80bdc5d04e9e5eda93b723d2"
SOURCE_SIZE = 126531
SOURCE_URL = "https://newton.dlib.indiana.edu/text/ALCH00017/normalized"
NS = "{http://www.w3.org/1999/xhtml}"
MANIFEST = "data/reference_texts/newton_ms28_manifest.json"
SECTIONS = (
    ("ENGLISH_TABLET", 1, 11, "newton_ms28_english_tablet.txt",
     "Tis true without lying, certain & most true.",
     "is accomplished & ended.", ("f2r", "f2v")),
    ("LATIN_TABLET", 3, 1, "newton_ms28_latin_tablet.txt",
     "Verum est sine mendacio, certum et verissimum.",
     "dixi de opere solari.", ("f6r",)),
    ("LATIN_COMMENTARIUM", 4, 3, "newton_ms28_latin_commentarium.txt",
     "Quae sequuntur verissima sunt.",
     "vegetabili et animali dominatur.", ("f6v", "f7r")),
)


def classes(element):
    return set(element.get("class", "").split())


def visible(element):
    """Preserve selected normalized readings, omitting only typed paratext."""
    c = classes(element)
    if c & {"tei-fw", "tei-note", "tei-ref", "citation-popup"}:
        return ""
    if "tei-seg" in c and "hand" in c:
        # The sole such span inside selected paragraphs is page number 7.
        if " ".join("".join(element.itertext()).split()) != "7":
            raise ValueError("unexpected hand-labelled content in selected prose")
        return ""
    if element.tag == NS + "br":
        return " "
    parts = [element.text or ""]
    for child in element:
        parts.append(visible(child))
        parts.append(child.tail or "")
    return "".join(parts)


def collapsed(element):
    return " ".join(visible(element).split())


def main():
    data = (ROOT / SOURCE).read_bytes()
    if len(data) != SOURCE_SIZE or hashlib.sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError("public XHTML snapshot differs from inspected source")
    document = ET.fromstring(data)
    bodies = [e for e in document.iter() if classes(e) == {"tei-body"}]
    if len(bodies) != 1:
        raise ValueError("expected exactly one TEI body")
    divisions = list(bodies[0])
    if len(divisions) != 6 or any(classes(e) != {"tei-div"} for e in divisions):
        raise ValueError("unexpected source division structure")
    plans = []
    receipts = []
    for name, index, count, filename, beginning, ending, folios in SECTIONS:
        division = divisions[index]
        paragraphs = [e for e in division if classes(e) == {"tei-p"}]
        expected_count = count + (1 if name == "ENGLISH_TABLET" else 0)
        if len(paragraphs) != expected_count:
            raise ValueError("unexpected direct paragraph count: " + name)
        if name == "ENGLISH_TABLET" and not collapsed(paragraphs[-1]).startswith("See the French Bibliotheque."):
            raise ValueError("English bibliographic aftermatter boundary changed")
        if name == "LATIN_COMMENTARIUM":
            catchwords = [collapsed(e) for e in division.iter() if "tei-fw" in classes(e)]
            if catchwords != ["", ""]:
                raise ValueError("catchword omission failed")
            literal_catchwords = [" ".join("".join(e.itertext()).split()) for e in division.iter() if "tei-fw" in classes(e)]
            if literal_catchwords != ["vivum", "adumbratus."]:
                raise ValueError("unexpected catchword framing")
        texts = [collapsed(e) for e in paragraphs[:count]]
        if name == "LATIN_COMMENTARIUM":
            prefix = "\u2021 <in left mg:> \u2021 "
            if not texts[0].startswith(prefix + beginning):
                raise ValueError("commentary margin-note indicator changed")
            texts[0] = texts[0][len(prefix):]
        if not texts[0].startswith(beginning) or not texts[-1].endswith(ending):
            raise ValueError("section literal boundary changed: " + name)
        blob = ("\n\n".join(texts) + "\n").encode("utf-8")
        relative = "data/reference_texts/" + filename
        plans.append((ROOT / relative, blob))
        receipts.append({
            "name": name, "path": relative, "source_url": SOURCE_URL,
            "sha256": hashlib.sha256(blob).hexdigest(), "size_bytes": len(blob),
            "paragraph_count": count, "direct_body_division_index_zero_based": index,
            "folio_anchors_in_division": list(folios),
            "manuscript_folios": {"ENGLISH_TABLET": ["2r", "2v"],
                                  "LATIN_TABLET": ["6r"],
                                  "LATIN_COMMENTARIUM": ["6r", "6v", "7r"]}[name],
            "beginning": beginning, "ending": ending,
        })
    source_bytes = Path(__file__).read_bytes()
    manifest = {
        "schema": "newton-ms28-public-reference-texts-v1",
        "source": {"url": SOURCE_URL, "path": SOURCE,
                   "sha256": SOURCE_SHA256, "size_bytes": SOURCE_SIZE,
                   "access_date": "2026-10-04"},
        "extractor": {"path": "scripts/prepare_newton_ms28_reference_texts.py",
                      "sha256": hashlib.sha256(source_bytes).hexdigest(),
                      "size_bytes": len(source_bytes)},
        "attribution": "Isaac Newton, Keynes MS.28; The Chymistry of Isaac Newton, June 2010; John A. Johnson, transcriber; William R. Newman, general editor.",
        "editorial_policy_url": "https://newton.dlib.indiana.edu/page/editorial-practices",
        "rights_url": "https://newton.dlib.indiana.edu/page/copyright",
        "rights_scope": "Local personal/research use; no redistribution of snapshot or full transcriptions without written permission.",
        "edition_scope": "Editor's normalized transcription: expanded known abbreviations, incorporated author insertions, omitted deletions and supplied corrections; spelling is not modernized. No additional manual expansion or correction.",
        "extraction_policy": {
            "container": "div.tei-body > div.tei-div (six direct divisions)",
            "selection": "Direct div.tei-p paragraphs in divisions 1,3,4; first 11,1,3 respectively; fixed literal boundaries",
            "omitted": ["headings", "figure milestones and page-break elements",
                        "English bibliographic aftermatter", "Annotationes division",
                        "tei-fw catchwords", "tei-ref note marker",
                        "literal commentary margin-note indicator", "hand-labelled page number 7",
                        "editorial notes and citation popups"],
            "preserved": ["selected tei-reg and tei-expan text", "tei-unclear and tei-damage readings", "all other reading-bearing inline characters"],
            "whitespace": "br becomes a space; Unicode whitespace collapsed within each paragraph; paragraphs separated by two LF; final LF",
            "character_changes": "XHTML entities decoded; no case, punctuation, diacritic or Unicode normalization applied",
            "subtexts_concatenated": False,
        },
        "sections": receipts,
        "puzzle_data_read_or_screen_executed": False,
    }
    manifest_blob = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    plans.append((ROOT / MANIFEST, manifest_blob))
    if any(path.exists() for path, _ in plans):
        raise FileExistsError("refusing to overwrite any existing reference output")
    for path, blob in plans:
        with path.open("xb") as stream:
            stream.write(blob)
    print(json.dumps({"sections": receipts, "manifest_sha256": hashlib.sha256(manifest_blob).hexdigest(), "manifest_size_bytes": len(manifest_blob)}))


if __name__ == "__main__":
    main()
