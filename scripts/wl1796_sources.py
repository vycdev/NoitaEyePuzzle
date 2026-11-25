"""Fetch and check public book editions for the W4 practice decks."""

import re
from unittest.mock import patch

from ft1578_runtime import ROOT
from se1731_panel import git
import sw1791_floor as archived
from wl1796_run import OUT, WORK

OPENED_BOOKS = {
    "opened-en0": (29219, "The First Violin", "Jessie Fothergill", "English"),
    "opened-fi0": (79174, "Historiallisia kertomuksia", "Santeri Ivalo", "Finnish"),
}
SEALED_BOOKS = {
    "sealed-en0": (22807, "A Difficult Problem", "Anna Katharine Green", "English"),
    "sealed-en1": (2885, "The House of the Wolfings", "William Morris", "English"),
    "sealed-fi0": (77491, "Uponnut maailma", "L. Onerva", "Finnish"),
    "sealed-fi1": (50784, "Novellivalikoima suomalaisten kirjailijain teoksista",
                   "Aukusti Valdemar Koskimies", "Finnish"),
}
REQUIRED = (
    "results/bracket83_1749_20261125/SESSION2_STAGE2.json",
    "results/sealw4na2_1791_20261125/FLOOR_PROTOCOL.json",
    "results/sealw4na2_1791_20261125/FLOOR_SOURCES.json",
    "results/portsym_1792_20261125/STAGE2.json",
    "results/portsym_1792_20261125/STAGE3_INPUTS.json",
    "notes/SEALW4NA2_20261125.md",
    "notes/PORTSYM_20261125.md",
    "notes/ANONRARE_20261125.md",
    "notes/FINNISH_NATURAL_CRIBS_20261104.md",
    "notes/WIDTH83_20261125.md",
)


def load(panel):
    books = OPENED_BOOKS if panel == "opened" else SEALED_BOOKS
    required = archived.REQUIRED_RECORDS + REQUIRED
    if panel == "sealed":
        required += (str((OUT / "OPENED_PROTOCOL.json").relative_to(ROOT)),)
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    terms = [fr"(pg|/(ebooks|files|epub)/){number}([^0-9]|$)|{re.escape(title)}"
             for number, title, _, _ in books.values()]
    notes = git("grep", "-liE", "|".join(terms), revision, "--", "notes/", check=False)
    if notes.returncode != 1:
        raise ValueError(f"Prior notes search did not clear these sources: {notes.stdout.decode()}"
                         f"{notes.stderr.decode()}")
    with patch.multiple(archived, WORK=WORK, OUT=OUT, REQUIRED_RECORDS=required):
        sources = {tag: archived.fetch_book(book) for tag, book in books.items()}
        assert len({source["normalized_sha256"] for source in sources.values()}) == len(sources)
        audit = archived.source_audit(sources)
    audit["notes_check"] = dict(revision=revision, matches=[], fields=["edition ID", "title"])
    return sources, audit
