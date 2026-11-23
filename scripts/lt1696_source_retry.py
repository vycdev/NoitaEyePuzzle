"""Resume public edition selection after the repeated Finnish extraction cap."""

from hashlib import sha256
from pathlib import Path
import re
import sys

import gp1581_sources as catalogue
import ro1475_sources as public
import ss1691_packets as prior
from hp1668_sources import norm
from lt1696_runtime import OUT, ROOT, TMP, checkpoint, pin, read, setup, write
from lt1696_sources import select
from ss1686_run import seal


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
    early = []
    prior.public_finnish = lambda: candidates(early)
    select(destination)
    summary = read(destination)
    write(destination, summary | dict(finnish_metadata_rejections_before_extraction=early))


def resume():
    import lt1696_run as original

    setup()
    first = sorted(TMP.glob("fresh-sources-*.timing.json"))[0]
    assert read(first)["watchdog"] == "time"
    receipt = checkpoint("SOURCE_RETRY", status="FROZEN_BEFORE_SEALED_PACKETS",
                         initial_timing=pin(first), initial_boundary=read(OUT / "STAGE3_START.json"),
                         implementation=pin(Path(__file__).resolve()),
                         reason="The first source worker capped while repeatedly extracting already-used "
                                "Finnish editions. Apply the same prior-ID and title tests before extraction. "
                                "Preserve order, checksum, edition and body checks on eligible candidates.")
    seal([Path(__file__).resolve(), OUT / "STAGE3_FAILURE.json", receipt],
         "Record the public source extraction retry before sealing puzzle inputs")
    supervised = original.child

    def dispatch(entry, args, label, cap, *kwargs):
        if label == "fresh-sources":
            return supervised("lt1696_source_retry.py", ("select", args[1]), "fresh-sources-retry", cap, *kwargs)
        return supervised(entry, args, label, cap, *kwargs)

    original.child = dispatch
    original.stage3()


if __name__ == "__main__":
    if sys.argv[1] == "select":
        choose(Path(sys.argv[2]))
    else:
        resume()
