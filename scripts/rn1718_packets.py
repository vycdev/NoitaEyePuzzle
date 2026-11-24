"""Generate fresh 1712-style packets from local public prose."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, pin, read, verify, write
from hp1668_sources import norm
import hl1712_packets as frozen
import px1695_packets as packet_law
import rn1718_run as control

LABELS = ("en0", "fi0", "en1", "fi1")
CATALOGUE = ROOT.with_name("NoitaEyePuzzle") / "generated/fg1605/sources"
BOOKS = ROOT / "generated/eg1279/books"
EN_BOOKS = (74781, 74785, 74788, 74789, 74790, 74783, 74786, 74791, 74792, 74793)
EN_FALLBACKS = (
    ("near_class_replication_20261025", 1400),
    ("near_class_recovery_gate_20261025", 1342),
    ("near_class_recovery_gate_20261025", 13691),
    ("near_class_recovery_gate_20261025", 13920),
    ("near_class_recovery_gate_20261025", 36190),
    ("near_class_crib_feasibility_20261025", 18060),
    ("near_class_crib_feasibility_20261025", 50946),
    ("near_class_crib_feasibility_20261025", 73040),
    ("near_class_crib_feasibility_20261025", 73871),
    ("freshgate716c_1412_20261118", 74503),
    ("freshgate716c_1412_20261118", 76529),
    ("freshgate716c_1412_20261118", 77959),
    ("freshgate716c_1412_20261118", 78045),
)


def english():
    local_books = [(number, BOOKS / f"PG{number}.txt") for number in EN_BOOKS]
    public_corpora = [(number, ROOT / "results" / folder / "generated/sources" / f"pg{number}.txt")
                      for folder, number in EN_FALLBACKS]
    for number, path in (*local_books, *public_corpora):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8-sig")
        start, stop = (re.search(rf"^\*\*\*\s*{mark} OF [^\n]+", text, re.I | re.M)
                       for mark in ("START", "END"))
        if not start or not stop or start.end() >= stop.start():
            continue
        fields = {}
        for name in ("Title", "Author", "Language"):
            field = re.search(rf"^{name}:[ \t]*([^\n]+)", text[:start.start()], re.M | re.I)
            fields[name.lower()] = field[1].strip() if field else ""
        if fields["language"].lower() == "english" and fields["title"]:
            aliases = re.findall(r"^(?:Alternate title|Alternative title|Other title|Subtitle):[ \t]*(.+)$",
                                 text[:start.start()], re.M | re.I)
            yield fields | dict(id=f"PG:{number}", language="en", aliases=aliases, raw=pin(path)), text[start.end():stop.start()]


def finnish():
    from collections import defaultdict

    import gp1581_sources as catalog
    import ro1475_sources as public

    public.WORK = control.WORK
    public.FI_ARCHIVE = CATALOGUE / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = CATALOGUE / "nlfcl-fi-vrt.zip.md5"
    rows = (row for row, size in catalog.finnish_records()
            if row.get("lang") == "fin" and row.get("urn") and "," in row.get("author", "")
            and size >= 170_000 and re.fullmatch(r"18\d\d|19[0-3]\d", row.get("year", ""))
            and len(norm(public.national_title(row))) >= 10
            and not public.NO_TITLE.search(norm(row["title"]))
            and not re.search(r"runoelma|näytelmä|näytö|komedia|ooppera|tragedia", row["title"], re.I))
    for row in sorted(rows, key=lambda row: sha256(f"1718:{row['urn']}".encode()).digest()):
        try:
            work = public.finnish_content(row, "1718")
        except ValueError:
            continue
        aliases = public.finnish_aliases(row, defaultdict(set))["title"]
        yield work | dict(language="fi", aliases=aliases), (ROOT / work["body"]["path"]).read_text()


def local_selection(mode):
    assert mode == "sealed"
    prior = read(frozen.ARCHIVED / "FREEZE.json")
    archive_pin = next(row for row in prior["source_catalogue"]
                       if Path(row["path"]).name == "nlfcl-fi-vrt.zip")
    verify(archive_pin, CATALOGUE / "nlfcl-fi-vrt.zip")
    sources = [control.file_of(read(control.BASE / f"{label}_INPUTS.json")["source_commitment"])
               for label in ("OPENED", "SEALED")]
    sources.append(control.file_of(read(frozen.ARCHIVED / "SEALED_INPUTS.json")["source_commitment"]))
    history = {ROOT / row["path"] for row in prior["source_inputs"]}
    history.update(ROOT / "results" / name for name in frozen.SOURCE_RECEIPTS)
    history.update(sources)
    records = [(pin(path), path.read_text()) for path in sorted(history)]
    out = control.WORK / "sealed-evaluator/sources.json"
    with patch.multiple(packet_law, WORK=control.WORK, prior_records=lambda: records,
                        public_english=english, public_finnish=finnish):
        packet_law.select_sources(LABELS, out)
    out.chmod(0o600)
    return out


def draw(intake):
    from sc1409_replay_io import text_hash

    def deny_network(event, _args):
        if event in {"socket.connect", "socket.getaddrinfo"}:
            raise PermissionError("Packet generation uses local public corpus files")

    sys.addaudithook(deny_network)
    with patch.multiple(frozen, WORK=control.WORK, source_selection=local_selection):
        frozen.draw("sealed", intake)
    seal = read(intake)
    older = set()
    for label in ("OPENED", "SEALED"):
        inputs = read(control.BASE / f"{label}_INPUTS.json")
        older.update(text_hash(read(control.file_of(row))["plaintext"])
                     for row in inputs["commitments"].values())
    current = [text_hash(read(control.file_of(row))["plaintext"])
               for row in seal["commitments"].values()]
    assert len(set(current)) == len(current) == 4 and not set(current) & older
    write(intake, seal | dict(fresh_text_checked=True, distinct_public_editions=True))
