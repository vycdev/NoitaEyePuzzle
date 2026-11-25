"""Check the committed book reservations and bring in public practice prose."""

from hashlib import sha256
import re
from urllib.error import URLError
from urllib.request import Request, urlopen

from cz1759_sources import CANDIDATES, normalize, reservation_hits
import cz1759_sources as previous
from cz1760_runtime import OUT, WORK, checkpoint, invoke, pin, read, setup, write

RESERVATIONS = (
    "notes/IDEAS.md",
    "data/reference_texts/README.md",
    "results/copyzero_1759_20261125/SOURCES.json",
    ":(glob)results/*/RESERVATIONS*.json",
    ":(glob)results/*/SOURCE_RESERVATION*.json",
    ":(glob)results/*/RESERVATION_AUDIT*.json",
    ":(exclude,glob)results/jointpair_1746*/**",
    ":(exclude,glob)results/wholetextlong_1700*/**",
    ":(exclude,glob)results/*long*/**",
    ":(exclude,glob)results/*/*PRIVATE*",
    ":(exclude,glob)results/*/*ANSWER*",
    ":(exclude,glob)results/*/*REQUEST*",
    # The 1759 audit excludes aggregated numeric fields, whose values can
    # coincide with an ebook ID. Check the underlying reservation metadata.
    ":(exclude)results/marathon112_1239_20261110/RESERVED_SET1239.json",
    ":(exclude)results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json",
    ":(exclude)results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json",
)
EXCLUDED_IDS = {79726, 79694, 79953, 76577}


def identity_patterns(number, title):
    tokens = re.findall(r"[^\W_]+", title)
    return [r"[^\p{L}\p{N}]+".join(map(re.escape, tokens)),
            (rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
             rf'|"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?)'
             rf'{number}\b')]


def fetch(number, path, preferred=None):
    urls = [
        f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
        f"https://mirrors.xmission.com/gutenberg/{'/'.join(str(number)[:-1])}/{number}/{number}-0.txt",
    ]
    if preferred:
        urls = [preferred, *(url for url in urls if url != preferred)]
    if path.exists():
        return read(path.with_suffix(".origin.json"))["url"]
    for url in urls:
        try:
            with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                         timeout=20) as response:
                raw = response.read(4_000_001)
        except (URLError, TimeoutError) as error:
            print(f"{number} retrieval failed via {url}: {error}", flush=True)
            continue
        if 1000 < len(raw) <= 4_000_000:
            path.write_bytes(raw)
            write(path.with_suffix(".origin.json"), dict(url=url))
            return url
    return None


def select():
    path = OUT / "SOURCES.json"
    saved = read(path)
    if saved is not None:
        for book in saved["books"].values():
            if not fetch(book["id"], WORK / "sources" / f"pg{book['id']}.txt", book["url"]):
                raise RuntimeError(f"Could not restore pinned public book {book['id']}")
            assert pin(WORK / "sources" / f"pg{book['id']}.txt") == book["raw"]
        return saved["books"]

    ref = invoke(["git", "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
    previous.RECEIPTS = RESERVATIONS
    books, skipped = {}, []
    for lang, candidates in CANDIDATES.items():
        count = 0
        for number, title, author in candidates:
            if number in EXCLUDED_IDS:
                continue
            hits = reservation_hits(ref, identity_patterns(number, title))
            if hits:
                skipped.append(dict(id=number, title=title, reservations=hits))
                continue
            source = WORK / "sources" / f"pg{number}.txt"
            url = fetch(number, source)
            if url is None:
                skipped.append(dict(id=number, title=title, reason="public text unavailable"))
                continue
            raw = source.read_bytes()
            try:
                content = raw.decode("utf-8-sig")
                header, body, _ = re.split(r"^\*\*\* (?:START|END) OF .+\*\*\*\s*$",
                                            content, maxsplit=2, flags=re.M)
            except ValueError:
                skipped.append(dict(id=number, title=title, reason="incompatible text framing"))
                continue
            language = re.search(r"^Language:\s*(\w+)", header, re.M)
            normalized = normalize(body)
            if len(normalized) < 25_000 or (language and
                    language[1] != {"en": "English", "fi": "Finnish"}[lang]):
                skipped.append(dict(id=number, title=title, reason="length or language"))
                continue
            hashes = [sha256(value).hexdigest() for value in
                      (raw, body.strip().encode(), normalized.encode())]
            hits = reservation_hits(ref, hashes)
            if hits:
                skipped.append(dict(id=number, title=title, reservations=hits))
                continue
            assert hashes[-1] not in {book["normalized_sha256"] for book in books.values()}
            books[f"{lang}{count}"] = dict(id=number, language=lang, title=title, author=author,
                                          url=url, edition=f"https://www.gutenberg.org/ebooks/{number}",
                                          raw=pin(source), normalized_sha256=hashes[-1],
                                          normalized_chars=len(normalized), body_sha256=hashes[1])
            print(f"Approved {lang}{count} PG{number}", flush=True)
            count += 1
            if count == 2:
                break
        if count != 2:
            raise RuntimeError(f"Candidate list yielded {count} eligible {lang} books: {skipped}")
    checkpoint("SOURCES", status="PASS", origin=ref, books=books,
               reservation_scope=RESERVATIONS, skipped=skipped)
    return books


if __name__ == "__main__":
    setup()
    select()
