"""Fetch public evidence without a GUI; preserve bytes and a provenance manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
NGRAHAM = "901123781c8af9a164bd71bda082391933611162"
GIST = "ce0bde0e455a91c1f441800ab98fcfe25bdacb92"
MVELZEL = "0ba8ca9ed4660d74f68abafa3e4743935222e885"
SOURCES = [
    ("ngraham_eyes.json", f"https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/{NGRAHAM}/eye/eyes.json", NGRAHAM, "community transcription"),
    ("ngraham_trigrams.csv", f"https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/{NGRAHAM}/eye/reference/noita_eye_data_trigrams.csv", NGRAHAM, "community numeric transcription"),
    ("ngraham_constants.py", f"https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/{NGRAHAM}/eye/python/constants.py", NGRAHAM, "community orientation transcription"),
    ("ngraham_message.lua", f"https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/{NGRAHAM}/lua/message.lua", NGRAHAM, "community code; retained as evidence, never executed"),
    ("ngraham_readme.md", f"https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/{NGRAHAM}/README.md", NGRAHAM, "first-party research notes"),
    ("xkeeper_noita_eyes.php", f"https://gist.githubusercontent.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8/raw/{GIST}/noita-eyes.php", GIST, "researcher's extracted game integers and decoder; not an authenticated game binary"),
    ("eye_messages_wiki.html", "https://noita.wiki.gg/wiki/Eye_Messages", None, "community overview; may reject automated access"),
    ("eye_messages_intro.txt", "https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/export?format=txt", None, "original community investigation document"),
    ("capybar_research.txt", "https://docs.google.com/document/d/1CT4VW_A20peJBt49F93sQEbnrYogcnO_igvjAtzYpyo/export?format=txt", None, "first-party record of cipher attempts"),
    ("eye_messages_intro.html", "https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/export?format=html", None, "original document hyperlinks to reverse-engineering evidence"),
    ("toboter_progress.txt", "https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/export?format=txt", None, "first-party accumulated community experiment notes"),
    ("codewarrior_analytical.txt", "https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/export?format=txt", None, "first-party cipher analysis"),
    ("isomorphism_classical.txt", "https://docs.google.com/document/d/1a4uOf7SkXEPCROEi1iHzU5Lbr3zMbtOqSq_J5c4kyOw/export?format=txt", None, "first-party discussion of equality patterns"),
    ("lymm_alignments.txt", "https://docs.google.com/document/d/12sCi3OrTuy4PPcu3zUykue7suHvAPyK-uFKcm8Rp4Go/export?format=txt", None, "first-party alignment and gap observations"),
    ("ninji_render_function.html", "https://paste.wuffs.org/210324.183539.aez2chwf", None, "original decompiled eye-rendering function linked by Xkeeper"),
    ("reverse_engineering.txt", "https://docs.google.com/document/d/1kbAj0zoD8Q9MXuCsqIKCf_G6E4mpA7y8s13creelBUY/export?format=txt", None, "first-party reverse-engineering notes"),
    ("toboter_progress.html", "https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/export?format=html", None, "hyperlinks supporting accumulated community claims"),
    ("mvelzel_readme.md", "https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/README.md", "0ba8ca9ed4660d74f68abafa3e4743935222e885", "first-party source of independently tested checksum and CRC leads"),
    ("crc_catalogue.html", "https://reveng.sourceforge.io/crc-catalogue/17plus.htm", None, "CRC parameter catalogue; source for standard check vector"),
    ("glyph_lore_wiki.html", "https://noita.wiki.gg/wiki/Glyphs", None, "community transcription of game lore; not authenticated game assets"),
    ("emerald_tablet_wiki.html", "https://noita.wiki.gg/wiki/Emerald_Tablet", None, "community transcription of related lore and candidate phrases"),
    ("mvelzel_current_state.md", f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{MVELZEL}/docs/working-set/current-state.md", MVELZEL, "first-party research state; claims to audit, not a verified decoder"),
    ("mvelzel_next_actions.md", f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{MVELZEL}/docs/working-set/next-actions.md", MVELZEL, "first-party unsolved model inventory"),
    ("mvelzel_factoradic_headers.md", f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{MVELZEL}/docs/discord-factoradic-audit-2026-07-22.md", MVELZEL, "first-party finite header-group claim for independent reproduction"),
    ("mvelzel_marker_bwt.md", f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{MVELZEL}/docs/twenty-seventh-three-plane-locale-results-2026-07-24.md", MVELZEL, "first-party locale-header hypothesis; retrospective selection"),
    ("mvelzel_final_row_record.md", f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{MVELZEL}/docs/twenty-fourth-row-record-transfer-results-2026-07-24.md", MVELZEL, "first-party body-landmark record claim; not a plaintext"),
    ("gutenberg_45046_finnish.txt", "https://www.gutenberg.org/cache/epub/45046/pg45046.txt", None, "Primary public-domain Finnish Grimm anthology; literal Lumikki source proof under declared character framing"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="explicitly replace existing source snapshots")
    args = parser.parse_args()
    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = raw / "manifest.json"
    old = {s["file"]: s for s in json.loads(manifest_path.read_text("utf-8"))["sources"]} if manifest_path.exists() else {}
    entries = []
    for name, url, revision, kind in SOURCES:
        target = raw / name
        if target.exists() and not args.refresh:
            entry = old.get(name, {"file": name, "url": url, "revision": revision, "kind": kind})
            entry["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
            entry["bytes"] = target.stat().st_size
            entries.append(entry)
            print(f"kept {name}", flush=True)
            continue
        entry = {"file": name, "url": url, "revision": revision, "kind": kind,
                 "retrieved_at_utc": datetime.now(timezone.utc).isoformat()}
        try:
            req = Request(url, headers={"User-Agent": "NoitaEyePuzzle-research/1.0 (source archival)"})
            with urlopen(req, timeout=25) as response:
                body = response.read()
                entry.update(final_url=response.url, content_type=response.headers.get("Content-Type"), status=response.status)
            target.write_bytes(body)
            entry.update(sha256=hashlib.sha256(body).hexdigest(), bytes=len(body))
            print(f"saved {name}: {len(body)} bytes", flush=True)
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            entry["error"] = str(error)
            print(f"unavailable {name}: {error}", flush=True)
        entries.append(entry)
        manifest_path.write_text(json.dumps({"sources": entries}, indent=2) + "\n", "utf-8", newline="\n")
    manifest_path.write_text(json.dumps({"sources": entries}, indent=2) + "\n", "utf-8", newline="\n")


if __name__ == "__main__":
    main()
