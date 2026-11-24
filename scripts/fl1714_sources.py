"""Select unused public prose editions from the prior panel receipts."""

from hashlib import sha256
import os
from pathlib import Path
import re
import sys

import gp1581_sources as catalogue
from hp1668_sources import norm
import ro1475_sources as public
import ss1691_packets as prior

from fl1714_runtime import OUT, ROOT, WORK, pin, read, write

PRIOR_1707 = ROOT / "results/jointend780_37_1707_20261123/SEALED_SOURCES.json"
REQUIRED = (
    "results/letters899_37_1696_20261123/SEALED_SOURCES.json",
    "results/letters899_37_1696_20261123/SOURCE_RETRY.json",
    "results/letters840_37_1698_20261123/SEALED_SOURCES.json",
    "results/pinfallback780_37_1703_20261123/SEALED_SOURCES.json",
    "results/sealed57_1709_20261123/FREEZE.json",
    "results/sealed57_1709_20261123/SEALED_INPUTS.json",
    "results/sealed57_1709_20261123/OPENED_PLANT_SELECTION.json",
    "results/sealed57_1709_20261123/PUBLIC_SOURCE_RETRY.json",
    "results/multipin750_37_1711_20261124/mp1711_SEALED_SOURCES.json",
)


def records(cohort):
    required = [PRIOR_1707, *(ROOT / name for name in REQUIRED)]
    if cohort == "sealed":
        required.append(OUT / "fl1714_opened_sources.json")
    allowed = {ROOT / spec["path"] for spec in read(PRIOR_1707)["source_metadata"]}
    paths = set(required) | {path for path in allowed if path.is_file()}
    return [(pin(path), path.read_text()) for path in sorted(paths)]


def candidates(rejected):
    """Check Finnish edition aliases before extracting any corpus member."""
    metadata = [
        (spec["path"], " " + norm(re.sub(r"\\u([0-9a-fA-F]{4})",
                                        lambda match: chr(int(match[1], 16)), data)) + " ",
         data.casefold())
        for spec, data in prior.prior_records()
    ]
    public.WORK = prior.WORK
    public.FI_ARCHIVE = prior.CATALOG / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = prior.CATALOG / "nlfcl-fi-vrt.zip.md5"
    rows = [row for row, size in catalogue.finnish_records()
            if row.get("lang") == "fin" and row.get("urn") and "," in row.get("author", "")
            and size >= 170_000 and re.fullmatch(r"18\d\d|19[0-3]\d", row.get("year", ""))
            and len(norm(public.national_title(row))) >= 10
            and not public.NO_TITLE.search(norm(row["title"]))
            and not re.search(r"runoelma|näytelma|näytö|komedia|ooppera|tragedia", row["title"], re.I)]
    rows.sort(key=lambda row: sha256(f"1714:{row['urn']}".encode()).digest())
    for row in rows:
        aliases = public.finnish_aliases(row, catalogue.defaultdict(set))["title"]
        title = public.national_title(row)
        titles = {norm(name) for name in (title, *aliases) if len(norm(name)) >= 10}
        identity = row["urn"].casefold()
        hits = [path for path, normalized, raw in metadata
                if identity in raw or any(f" {name} " in normalized for name in titles)]
        if hits:
            rejected.append(dict(id=row["urn"], metadata_hits=hits))
            continue
        try:
            edition = public.finnish_content(row, "1714")
        except ValueError as exc:
            print(f"Public Finnish edition {row['id']} unavailable: {exc}", flush=True)
            continue
        assert edition["id"] == row["urn"] and edition["title"] == title
        yield edition | dict(language="fi", aliases=aliases), (ROOT / edition["body"]["path"]).read_text()


def english_editions(metadata):
    """Use the retained catalogue with an independent edition order."""
    public.WORK = prior.WORK
    public.CATALOG = prior.CATALOG / "GUTINDEX.ALL"
    raw_index = "\n".join(body.casefold() for _, body in metadata)
    rows = [row for row in public.catalog().values() if 74000 <= row["id"] < 77500
            and row["language"] == "english" and len(norm(row["title"]).split()) >= 3
            and not public.NO_TITLE.search(norm(row["title"])) and not re.search(r"[0-9;]", row["title"])]
    rows.sort(key=lambda row: sha256(f"1714:{row['id']}".encode()).digest())
    for row in rows:
        number = row["id"]
        if any(f"{prefix}{number}" in raw_index for prefix in ("pg:", "pg", "pg-", "ebooks/")):
            continue
        try:
            work = public.content(row, "1714")
        except ValueError as exc:
            print(f"Public Gutenberg edition {number} unavailable: {exc}", flush=True)
            continue
        yield work | dict(language="en", aliases=[row["subtitle"]]), (ROOT / work["body"]["path"]).read_text()


def choose(cohort, destination):
    os.environ.setdefault("no_proxy", "localhost,127.0.0.1")
    previous = records(cohort)
    prior.WORK = WORK / f"fl1714_{cohort}_prose"
    (prior.WORK / "sources").mkdir(parents=True, exist_ok=True)
    prior.CATALOG = ROOT / "generated/pinfallback780_37_1703/sources/catalogue"
    for name in ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip", "nlfcl-fi-vrt.zip.md5"):
        if not (prior.CATALOG / name).is_file():
            raise FileNotFoundError(prior.CATALOG / name)
    prior.prior_records = lambda: previous
    early = []
    prior.public_finnish = lambda: candidates(early)
    prior.public_english = lambda: english_editions(previous)
    labels = ("en0", "fi0") if cohort == "opened" else ("en0", "en1", "fi0", "fi1")
    prior.select_sources(labels, destination)
    summary = read(destination)
    write(destination, summary | dict(finnish_metadata_rejections_before_extraction=early))


if __name__ == "__main__":
    cohort, destination = sys.argv[1:]
    assert cohort in {"opened", "sealed"}
    choose(cohort, Path(destination))
