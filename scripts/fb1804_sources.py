"""Audit public puzzle prose and support Gutenberg's older Latin-1 editions."""

import re
from urllib.error import URLError

from sa1800_sources import audit_hits, digest, download, git, identity_patterns
from sa1800_sources import parse_body, RECEIPTS, ROOT, pin, verify


def select(work, revision, check, candidates):
    selected, discarded = {}, []
    prior_hashes = set()
    matched_files = git("ls-tree", "-r", "--name-only", revision).splitlines()
    for lang, candidates in candidates.items():
        selected[lang] = []
        for book, title in candidates:
            check()
            entry = dict(id=book, title=title, language=lang)
            matches = audit_hits(revision, identity_patterns(book, title))
            # Catch plain numbered source filenames too, without opening any payload.
            aliases = re.compile(rf"(?i)(?:^|/)(?:pg)?{book}(?:-0)?\.(?:txt|html|epub)$")
            matches += [path for path in matched_files if path.startswith(("data/reference_texts/", "results/"))
                        and aliases.search(path)]
            if matches:
                discarded.append(dict(**entry, disposition="prior metadata match", matches=sorted(set(matches))))
                continue
            digits = "/".join(str(book)[:-1])
            mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{book}/"
            editions = ((f"{mirror}{book}-0.txt", "utf-8-sig", "u"),
                        (f"{mirror}{book}-8.txt", "latin-1", "l"),
                        (f"{mirror}{book}.txt", "utf-8-sig", "a"),
                        (f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt", "utf-8-sig", "c"))
            errors = []
            for url, encoding, edition in editions:
                check()
                path = work / "sources" / f"pg{book}_{edition}.txt"
                # Only early preflight's primary-mirror copies use bare names.
                restored = work / "sources" / f"pg{book}.txt"
                if edition == "u" and restored.is_file() and not path.exists():
                    restored.rename(path)
                try:
                    if not path.is_file():
                        download(path, url)
                    contents = path.read_text(encoding=encoding)
                    header, plain = parse_body(contents)
                    break
                except (OSError, URLError, ValueError) as exc:
                    errors.append(f"{url}: {exc}")
                    path.unlink(missing_ok=True)
            else:
                discarded.append(dict(**entry, disposition="public download unavailable", errors=errors))
                continue
            label = re.search(r"^Language:\s*(\w+)", header, re.I | re.M)
            heading = re.search(r"^Title:\s*(.+)", header, re.I | re.M)
            language = {"en": "english", "fi": "finnish"}[lang]
            numeric_marker = f"EBOOK {book} ***" in contents[:1024]
            if (label and label[1].lower() != language or not label and not numeric_marker
                    or len(plain) < 60000):
                discarded.append(dict(**entry, disposition="metadata or length check", characters=len(plain)))
                continue
            raw = pin(path)
            body_hash = digest(plain)
            hashes = {raw["sha256"], body_hash, digest(re.sub(r"\s+", " ", plain).strip())}
            displayed_title = heading[1].strip() if heading else title
            true_title = re.split(r"\s*[:;]\s*", displayed_title, maxsplit=1)[0]
            matches = audit_hits(revision, [*identity_patterns(book, true_title), *sorted(hashes)])
            if matches or hashes & prior_hashes:
                discarded.append(dict(**entry, disposition="prior identity or digest", matches=matches))
                continue
            prior_hashes.update(hashes)
            selected[lang].append(dict(id=book, title=displayed_title, language=lang,
                                       raw=raw, normalized_sha256=body_hash, url=url, encoding=encoding,
                                       language_evidence="eBook header" if label else "Gutenberg catalog",
                                       characters=len(plain), catalog=f"https://www.gutenberg.org/ebooks/{book}"))
            if len(selected[lang]) == 2:
                break
        if len(selected[lang]) < 2:
            raise ValueError(f"Public candidates exhausted for {lang}: {discarded}")
    return dict(audited_revision=revision, selected=selected, discarded=discarded,
                metadata_path_count=len(git("ls-files", "--", *RECEIPTS).splitlines()),
                audit="Committed public provenance and source selectors. Catalog ID, title, raw and normalized SHA-256 checked. Ignored and unrecorded prior sources cannot be audited.")


def read_book(spec, work):
    path = ROOT / spec["raw"]["path"]
    if not path.is_file():
        path = work / "sources" / path.name
        if not path.is_file():
            download(path, spec["url"])
    verify(spec["raw"], path)
    _, plain = parse_body(path.read_text(encoding=spec["encoding"]))
    assert digest(plain) == spec["normalized_sha256"]
    return plain
