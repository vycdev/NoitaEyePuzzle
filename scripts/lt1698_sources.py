"""Apply the 1696 public-edition rules for a fresh sealed two-language panel."""

from pathlib import Path
import shutil
import subprocess

import ro1475_sources as public
import ss1691_packets as prior
from lt1698_runtime import OLD, OLD_WORK, ROOT, WORK, pin

SOURCE_NAMES = (
    "SOURCES.json", "PILOT_SOURCES.json", "*SEALED*SOURCES.json", "*SOURCE*RESERVATION.json",
    "*USED_WORK*.json", "AUXILIARY_SOURCES.json", "*SOURCE*INTAKE*.json",
)
EXCLUDE = ("prefixrepair43_1695", "rowrefute57_1697", "wholetext57_1694")


def records():
    paths = {ROOT / name for name in prior.PREVIOUS}
    paths.update((OLD / "SEALED_SOURCES.json", ROOT / "results/smoothseed43_1691_20261123/PILOT_SOURCES.json",
                  ROOT / "results/smoothseed43_1691_20261123/SEALED37_SOURCES.json",
                  ROOT / "notes/IDEAS.md", ROOT / "data/reference_texts/README.md"))
    patterns = [f":(glob)results/*/{name}" for name in SOURCE_NAMES]
    output = subprocess.check_output(["git", "ls-files", "-z", "--", *patterns], cwd=ROOT)
    for path in output.decode().split("\0"):
        if path and not any(task in path for task in EXCLUDE):
            paths.add(ROOT / path)
    return [(pin(path), path.read_text()) for path in sorted(paths) if path.is_file()]


def provision_catalogue():
    catalogue = WORK / "sources" / "catalogue"
    catalogue.mkdir(exist_ok=True)
    retained = OLD_WORK / "sources" / "catalogue"
    for name in ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip", "nlfcl-fi-vrt.zip.md5"):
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


def select(destination: Path):
    previous = records()
    prior.WORK = WORK
    prior.LOCAL_BOOKS = WORK / "sources" / "local-gutenberg"
    prior.CATALOG = provision_catalogue()
    prior.prior_records = lambda: previous
    prior.select_sources(("en0", "en1", "fi0", "fi1"), destination)
