"""Audit and restore public Gutenberg prose before drawing practice packets."""

from hashlib import sha256
import re
import subprocess
import unicodedata
from urllib.error import URLError
from urllib.request import Request, urlopen

from cz1759_sources import RECEIPTS as LEGACY
from ft1578_runtime import ROOT, pin, verify
from nj1775_run import parse_body

CANDIDATES = {
    "en": ((79552, "The castaways"), (33823, "The Gay Adventure"),
           (28237, "A Vanished Hand"), (2639, "Villa Rubein"),
           (26235, "The Mistress of Shenstone"), (9192, "The Channings"),
           (79798, "The mother's mission"), (79799, "Buried diamonds"),
           (79990, "The death of Ivan Ilyitch")),
    "fi": ((71288, "Ikuinen arvoitus"), (64784, "Velan kahleissa"),
           (65408, "Pikku-veikon kirja"), (50359, "Avioliiton ilveily"),
           (52554, "Eksyksissä"), (46458, "Rakkaita muistoja"),
           (65639, "Savonlinna 1475-1875"), (79754, "Viisas Mary"),
           (79753, "Puhdasta jälkeä")),
}
# Only committed public source metadata, cataloguing notes and source selectors.
# The historic exclusions are last and remain active for every added selector.
RECEIPTS = (
    "notes/IDEAS.md", "data/research-map.json", "data/reference_texts/README.md",
    ":(glob)notes/*SOURCE*.md", ":(glob)notes/*CORPUS*.md",
    ":(glob)scripts/*sources.py", ":(glob)scripts/*corpus*.py",
    *(f":(glob)results/*/*{word}*.{ext}"
      for word in ("CORP", "Corpora", "TEXT_MANIFEST", "BOOKS", "BROKER")
      for ext in ("json", "md", "jsonl")),
    *LEGACY,
    ":(exclude,icase,glob)results/**/*private*",
    ":(exclude,icase,glob)results/**/*truth*",
    ":(exclude,icase,glob)results/**/*answer*",
)


def digest(value):
    return sha256(value.encode("utf-8")).hexdigest()


def git(*args, acceptable=(0,)):
    done = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, timeout=90)
    if done.returncode not in acceptable:
        raise RuntimeError(done.stderr)
    return done.stdout.strip()


def audit_hits(revision, patterns):
    matches = git("grep", "--threads=1", "-I", "-i", "-l", "-P", "|".join(patterns),
                  revision, "--", *RECEIPTS, acceptable=(0, 1))
    return [path.removeprefix(revision + ":") for path in matches.splitlines()]


def identity_patterns(number, title):
    words = re.findall(r"[^\W_]+", title, flags=re.UNICODE)
    title_pattern = r"[^\p{L}\p{N}]+".join(map(re.escape, words))
    ascii_title = unicodedata.normalize("NFKD", title)
    ascii_words = re.findall(r"[^\W_]+", "".join(
        c for c in ascii_title if not unicodedata.combining(c)))
    ascii_pattern = r"[^\p{L}\p{N}]+".join(map(re.escape, ascii_words))
    identity = (rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
                rf'|\b(?:ebook_id|source_id|gutenberg_id|book_id|gutenberg)\b"?\s*[:=]\s*"?)'
                rf'{number}\b'
                rf'|(?<!\d){number}(?:-0)?\.txt\b')
    return sorted({title_pattern, ascii_pattern, identity})


def download(path, url):
    with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}), timeout=12) as response:
        contents = response.read(4_000_001)
    if not 1000 < len(contents) <= 4_000_000:
        raise ValueError("Unexpected size for a public text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)


def select(work, revision, check):
    selected, discarded = {}, []
    prior_hashes = set()
    matched_files = git("ls-tree", "-r", "--name-only", revision).splitlines()
    for lang, candidates in CANDIDATES.items():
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
            path = work / "sources" / f"pg{book}.txt"
            digits = "/".join(str(book)[:-1])
            mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{book}/"
            urls = (f"{mirror}{book}-0.txt", f"{mirror}{book}.txt",
                    f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt")
            errors = []
            for url in urls:
                check()
                try:
                    if not path.is_file():
                        download(path, url)
                    contents = path.read_text(encoding="utf-8-sig")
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
                                       raw=raw, normalized_sha256=body_hash, url=url,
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
        path = work / "sources" / f"pg{spec['id']}.txt"
        if not path.is_file():
            download(path, spec["url"])
    verify(spec["raw"], path)
    _, plain = parse_body(path.read_text(encoding="utf-8-sig"))
    assert digest(plain) == spec["normalized_sha256"]
    return plain


def split_book(plain, stage):
    """Each main cohort has a disjoint third before inherited middle-half sampling."""
    assert stage in (1, 2, 3)
    words = plain.split()
    lo, hi = (stage - 1) * len(words) // 3, stage * len(words) // 3
    return " ".join(words[lo:hi])
