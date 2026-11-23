"""Apply the 1698 public-edition rules for a fresh sealed two-language panel."""

from hashlib import sha256
import os
import re
import shutil
import subprocess

import gp1581_sources as catalogue
from hp1668_sources import norm
import ro1475_sources as public
import ss1691_packets as prior
from je1707_runtime import OLD, OLD_WORK, ROOT, WORK, pin, read, write

SOURCE_NAMES = (
    "SOURCES.json", "PILOT_SOURCES.json", "*SEALED*SOURCES.json", "*SOURCE*RESERVATION.json",
    "*USED_WORK*.json", "AUXILIARY_SOURCES.json", "*SOURCE*INTAKE*.json",
)


def records():
    paths = {ROOT / name for name in prior.PREVIOUS}
    paths.update((OLD / "SEALED_SOURCES.json", ROOT / "results/smoothseed43_1691_20261123/PILOT_SOURCES.json",
                  ROOT / "results/smoothseed43_1691_20261123/SEALED37_SOURCES.json",
                  ROOT / "data/reference_texts/README.md"))
    patterns = [f":(glob)results/*/{name}" for name in SOURCE_NAMES]
    output = subprocess.check_output(["git", "ls-files", "-z", "--", *patterns], cwd=ROOT)
    for path in output.decode().split("\0"):
        if path and "_1705_" not in path:
            paths.add(ROOT / path)
    return [(pin(path), path.read_text()) for path in sorted(paths) if path.is_file()]


def provision_catalogue():
    catalogue = WORK / "sources" / "catalogue"
    catalogue.mkdir(exist_ok=True)
    retained = OLD_WORK / "sources" / "catalogue"
    names = ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip", "nlfcl-fi-vrt.zip.md5")
    if all((retained / name).is_file() for name in names):
        return retained
    for name in names:
        old, current = retained / name, catalogue / name
        if old.is_file() and not current.exists():
            shutil.copy2(old, current)
    archive = catalogue / "nlfcl-fi-vrt.zip"
    marker = catalogue / "nlfcl-fi-vrt.zip.md5"
    for destination, url in (
        (marker, public.FI_URL + ".md5"),
        (archive, public.FI_URL),
    ):
        if destination.exists():
            continue
        partial = destination.with_suffix(destination.suffix + ".partial")
        from urllib.request import urlopen
        from shutil import copyfileobj

        with urlopen(url, timeout=60) as response, partial.open("wb") as stream:
            copyfileobj(response, stream, length=1024 * 1024)
        partial.replace(destination)
    return catalogue


def candidates(rejected):
    """Screen known edition aliases before reading the matching archive members."""
    metadata = [
        (spec["path"], " " + norm(re.sub(r"\\u([0-9a-fA-F]{4})",
                                       lambda m: chr(int(m[1], 16)), data)) + " ", data.casefold())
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
    rows.sort(key=lambda row: sha256(f"1691:{row['urn']}".encode()).digest())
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
            edition = public.finnish_content(row, "1691")
        except ValueError as exc:
            print(f"Public Finnish edition {row['id']} unavailable: {exc}", flush=True)
            continue
        assert edition["id"] == row["urn"] and edition["title"] == title
        yield edition | dict(language="fi", aliases=aliases), (ROOT / edition["body"]["path"]).read_text()


def choose(destination):
    os.environ.setdefault("no_proxy", "localhost,127.0.0.1")
    previous = records()
    prior.WORK = WORK
    prior.LOCAL_BOOKS = WORK / "sources" / "local-gutenberg"
    prior.CATALOG = provision_catalogue()
    prior.prior_records = lambda: previous
    early = []
    prior.public_finnish = lambda: candidates(early)
    prior.select_sources(("en0", "en1", "fi0", "fi1"), destination)
    summary = read(destination)
    snapshot = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    write(destination, summary | dict(finnish_metadata_rejections_before_extraction=early,
                                      prior_receipts_commit=snapshot))


if __name__ == "__main__":
    from pathlib import Path
    import sys

    choose(Path(sys.argv[1]))
