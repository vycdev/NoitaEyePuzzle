"""Reproduce the inspected public-paper figure; no Eye corpus access.

Install pypdf==6.1.1 in the generated/_deps directory recorded in SOURCE_REVIEW.json.
The source PDF is a local research copy and is deliberately not committed.
"""
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/museum_design_source_v1/generated"
PDF_SHA256 = "59b2745bf8c681434bdda8682bfe1a3e103da30a949e49735ef4634a88451ab1"
FIGURE_SHA256 = "3266aebc47313a5ef8ecfd9f8ff782559951410d585df11009653885341ee5f9"


def main():
    from io import BytesIO
    sys.path.insert(0, str(BASE / "_deps"))
    from pypdf import PdfReader

    source = (BASE / "noita-design-paper.pdf").read_bytes()
    if hashlib.sha256(source).hexdigest() != PDF_SHA256:
        raise SystemExit("Source PDF differs from the inspected snapshot")
    reader = PdfReader(BytesIO(source))
    obj = reader.pages[12]["/Resources"]["/XObject"]["/Im29"].get_object()
    if obj.get("/Subtype") != "/Image" or obj.get("/Filter") != "/DCTDecode":
        raise SystemExit("Expected JPEG image object missing")
    data = obj.get_data()
    if hashlib.sha256(data).hexdigest() != FIGURE_SHA256:
        raise SystemExit("Extracted image differs from the inspected snapshot")
    target = BASE / "figure3_Im29.jpg"
    if target.exists():
        if target.read_bytes() != data:
            raise SystemExit("Existing figure differs; refusing to overwrite")
    else:
        with target.open("xb") as handle:
            handle.write(data)
    print(f"Verified Figure 3: {len(data)} bytes, SHA256 {FIGURE_SHA256}")


if __name__ == "__main__":
    main()
