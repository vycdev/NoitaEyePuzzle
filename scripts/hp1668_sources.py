"""Choose local public works and compare their identities and hashes with prior packet metadata."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess

from fg1389_sources import norm, normalized_body
from ft1578_runtime import ROOT, pin

WORK = ROOT / "generated/sealed37_1668"
BOOKS = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/eg1279/books"
NATIONAL = ROOT / "generated/fg1605/sources"
LABELS = ("pilot-en", "en0", "en1", "fi0", "fi1")
RECEIPTS = (
    "PACKETS*", "FRESH_PACKETS*", "OPENED_PACKETS*", "INPUTS", "INPUT_SEAL*",
    "SOURCE_RESERVATION*", "SOURCE_USAGE*", "SOURCES*", "STAGE0_INVENTORY",
)
EXACT_PRIOR = (
    "results/decktext83_1568_20261121/STAGE0.json",
    "results/hidden43fi_1607_20261122/FROZEN_1606.json",
    "results/split43_1665_20261123/FREEZE.json",
)
SHA_PATTERN = re.compile(r"\b[0-9a-f]{64}\b")


def prior_metadata(ref):
    """Read only tracked, allowlisted top-level packet and source receipts."""
    pathspecs = [f":(glob)results/*_20*/{name}.json" for name in RECEIPTS]
    listed = subprocess.check_output(
        ["git", "ls-files", f"--with-tree={ref}", "-z", "--", *pathspecs, *EXACT_PRIOR],
        cwd=ROOT, timeout=45,
    ).decode().split("\0")
    paths = []
    for name in filter(None, listed):
        path = Path(name)
        if len(path.parts) != 3 or any(x in name.lower() for x in
                ("private", "historical", "answer", "truth", "longjob", "fulltextlong", "sealed37_1668")):
            continue
        # L1249 and the alternate deck-size packets start in November.
        if path.parts[1].rsplit("_", 1)[-1] < "20261101":
            continue
        paths.append(name)
    request = "\n".join(f"{ref}:{path}" for path in paths) + "\n"
    archive = subprocess.check_output(
        ["git", "cat-file", "--batch"], input=request.encode(), cwd=ROOT, timeout=60,
    )
    from io import BytesIO
    stream = BytesIO(archive)
    metadata = {}
    for name in paths:
        digest, kind, count = stream.readline().split()
        assert kind == b"blob"
        data = stream.read(int(count)).decode("utf-8")
        assert stream.read(1) == b"\n"
        metadata[name] = (data, digest.decode())
    return metadata


def english_candidates():
    choices = [BOOKS / f"PG{i}.txt" for i in (74783, 74786, 74792, 74791, 74793)]
    choices.append(ROOT / "results/near_class_replication_20261025/generated/sources/pg1400.txt")
    for raw in choices:
        data = raw.read_text(encoding="utf-8-sig")
        start, end = [re.search(rf"^\*\*\*\s*{mark} OF [^\n]+", data, re.I | re.M)
                      for mark in ("START", "END")]
        if not start or not end:
            continue
        header, body = data[:start.start()], data[start.end():end.start()]
        properties = {}
        for field in ("Title", "Author", "Language"):
            matched = re.search(rf"^{field}:[ \t]*(.+)$", header, re.M | re.I)
            properties[field.lower()] = matched[1].strip() if matched else ""
        if properties.pop("language").lower() != "english":
            continue
        identity = int(raw.stem[2:])
        aliases = re.findall(r"^(?:Alternate title|Alternative title|Other title|Subtitle):[ \t]*(.+)$",
                             header, re.M | re.I)
        yield dict(id=f"PG:{identity}", **properties, language="en", source=pin(raw),
                   aliases=aliases, body_text=body)


    import ro1475_sources as public

    public.WORK = WORK
    public.CATALOG = NATIONAL / "GUTINDEX.ALL"
    entries = public.catalog()
    rows = sorted((entry for entry in entries.values()
                   if 74000 <= entry["id"] < 77500 and entry["language"] == "english"
                   and len(norm(entry["title"]).split()) >= 3
                   and not public.NO_TITLE.search(norm(entry["title"]))
                   and not re.search(r"[0-9;]", entry["title"])),
                  key=lambda row: sha256(f"1668:{row['id']}".encode()).digest())
    for row in rows[:24]:
        try:
            record = public.content(row, "candidate")
        except ValueError as exc:
            print(f"Public Gutenberg text {row['id']} unavailable: {exc}", flush=True)
            continue
        yield dict(id=record["id"], title=record["title"], author=record["author"],
                   language="en", source=record["raw"], aliases=[row["subtitle"]],
                   edition_url=record["catalog_url"], fetch_url=record["fetch_url"],
                   body_text=(ROOT / record["body"]["path"]).read_text())


def finnish_candidates():
    import gp1581_sources as catalogue

    public = catalogue.public
    public.WORK = WORK
    public.FI_ARCHIVE = NATIONAL / "nlfcl-fi-vrt.zip"
    public.FI_MARKER = NATIONAL / "nlfcl-fi-vrt.zip.md5"
    rows = sorted((row for row, size in catalogue.finnish_records()
                   if row.get("lang") == "fin" and row.get("urn") and "," in row.get("author", "")
                   and size >= 170_000 and re.fullmatch(r"18\d\d|19[0-3]\d", row.get("year", ""))
                   and len(norm(public.national_title(row))) >= 10
                   and not public.NO_TITLE.search(norm(row["title"]))
                   and not re.search(r"runoelma|näytelmä|näytö|komedia|ooppera|tragedia", row["title"], re.I)),
                  key=lambda row: sha256(f"1668:{row['urn']}".encode()).digest())
    for row in rows:
        record = public.finnish_content(row, "candidate")
        body = (ROOT / record["body"]["path"]).read_text()
        aliases = public.finnish_aliases(row, catalogue.defaultdict(set))
        yield dict(id=record["id"], title=record["title"], author=record["author"],
                   language="fi", source=record["body"], metadata=record["raw"],
                   archive_member=record["archive_member"], archive_text_id=row["id"],
                   edition_url=record["edition_url"], license=record["license"],
                   aliases=aliases["title"], body_text=body)


def choose(ref):
    metadata = prior_metadata(ref)
    assert set(EXACT_PRIOR) <= metadata.keys()
    hashes = {part for text, _ in metadata.values() for part in SHA_PATTERN.findall(text)}
    prior_titles = {path: " " + norm(text.encode().decode("unicode_escape")) + " "
                    for path, (text, _) in metadata.items() if text.isascii()}
    prior_titles.update({path: " " + norm(text) + " " for path, (text, _) in metadata.items()
                         if path not in prior_titles})
    works, rejected = {}, []
    for lang, candidates, labels in (("en", english_candidates(), LABELS[:3]),
                                      ("fi", finnish_candidates(), LABELS[3:])):
        open_labels = iter(labels)
        label = next(open_labels)
        for work in candidates:
            body = work.pop("body_text")
            body_hash = sha256(body.encode()).hexdigest()
            normal = normalized_body(body)
            normalized_hash = sha256(normal.encode()).hexdigest()
            if len(normal) < 5000:
                continue
            titles = {norm(title) for title in [work["title"], *work["aliases"]] if len(norm(title)) >= 10}
            identities = [work["id"].casefold()]
            if lang == "en":
                number = work["id"].split(":")[1]
                identities += ["pg" + number, "ebooks/" + number, "pg-" + number]
            work_hashes = {body_hash, normalized_hash, work["source"]["sha256"]}
            hits = [path for path, (text, _) in metadata.items()
                    if any(x in text.casefold() for x in identities)
                    or any(f" {title} " in prior_titles[path] for title in titles)]
            hash_hits = sorted(work_hashes & hashes)
            if hits or hash_hits or any(normalized_hash == previous["normalized_body_sha256"]
                                        for previous in works.values()):
                rejected.append(dict(id=work["id"], metadata_hits=hits, hash_hits=hash_hits))
                continue
            target = WORK / "sources" / (label + ".txt")
            target.write_text(body, encoding="utf-8")
            works[label] = dict(work, body=pin(target), normalized_body_sha256=normalized_hash)
            label = next(open_labels, None)
            if label is None:
                break
        if label is not None:
            raise ValueError(f"No vetted local {lang} work available for {label}: {rejected}")
    return dict(ref=ref, works=works, rejected=rejected, manifest_blobs={
        path: digest for path, (_, digest) in metadata.items()}, prior_sha256_fields=len(hashes)), hashes
