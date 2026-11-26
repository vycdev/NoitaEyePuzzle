"""Audit four public books for GL1799, holding one out per language."""

from hashlib import sha256
import re
from urllib.error import URLError
from urllib.request import Request, urlopen

from cz1759_sources import reservation_hits
from ft1578_runtime import ROOT, pin, verify
from gl1799_runtime import WORK, check_time
from nj1775_run import parse_body

CANDIDATES = {
    "en": (
        (79991, "Hot countries"), (79979, "A gentleman from France"),
        (79960, "The mysterious Miss Morrisot"), (79947, "Sixty-four, ninety-four!"),
        (79942, "The Fearsome Island"), (79925, "The Ship of Ishtar"),
        (79909, "At the sign of the Blue Boar"), (79888, "Lying Lips"),
    ),
    "fi": (
        (60494, "Valkeneva tie"), (57902, "Viehättävä vastustajatar"),
        (51111, "Isät ja lapset"), (48939, "Heleija"),
        (46785, "Ylös helvetistä"), (46458, "Rakkaita muistoja"),
        (65639, "Savonlinna 1475-1875"),
    ),
}


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def load_book(spec):
    path = ROOT / spec["raw"]["path"]
    if not path.is_file():
        fetch(path, spec["url"])
    verify(spec["raw"], path)
    _, plain = parse_body(path.read_text(encoding="utf-8-sig"))
    assert digest(plain) == spec["normalized_sha256"]
    return plain


def fetch(path, url):
    path.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}), timeout=15) as response:
        data = response.read(4_000_001)
    if not 1000 < len(data) <= 4_000_000:
        raise ValueError("Public text hits acquisition bounds")
    path.write_bytes(data)


def audit_books(revision, limit):
    selected, excluded = {}, []
    seen_hashes = set()
    for lang, candidates in CANDIDATES.items():
        selected[lang] = {}
        for number, title in candidates:
            check_time(limit)
            tokens = re.findall(r"[^\W_]+", title.lower())
            title_pattern = r"[^\p{L}\p{N}]+".join(map(re.escape, tokens))
            identity = (rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
                        rf'|"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?)'
                        rf'{number}\b')
            hits = reservation_hits(revision, [title_pattern, identity])
            if hits:
                excluded.append(dict(id=number, title=title, matches=hits))
                continue
            mirror = f"https://mirrors.xmission.com/gutenberg/{'/'.join(str(number)[:-1])}/{number}/"
            path = WORK / "sources" / f"pg{number}.txt"
            attempted = [f"{mirror}{number}-0.txt", f"{mirror}{number}.txt"]
            for url in attempted:
                try:
                    if not path.is_file():
                        fetch(path, url)
                except (OSError, URLError, ValueError):
                    continue
                break
            else:
                excluded.append(dict(id=number, title=title, attempted=attempted))
                continue
            contents = path.read_text(encoding="utf-8-sig")
            header, plain = parse_body(contents)
            language = re.search(r"^Language:\s*(\w+)", header, re.I | re.M)
            if language is not None:
                assert language[1].lower() == {"en": "english", "fi": "finnish"}[lang]
            else:
                assert f"EBOOK {number} ***" in contents[:800]
            raw = pin(path)
            hashes = {raw["sha256"], digest(plain)}
            hits = reservation_hits(revision, sorted(hashes))
            if hits or seen_hashes & hashes or len(plain) < 25000:
                excluded.append(dict(id=number, title=title, matches=hits, characters=len(plain)))
                continue
            role = "reference" if selected[lang] else "plant"
            selected[lang][role] = dict(id=number, title=title, language=lang, url=url,
                                        normalized_sha256=digest(plain), raw=raw, characters=len(plain),
                                        language_evidence="eBook header" if language else "GUTINDEX.ALL",
                                        catalog=f"https://www.gutenberg.org/ebooks/{number}")
            seen_hashes.update(hashes)
            if role == "reference":
                break
        if set(selected[lang]) != {"plant", "reference"}:
            raise ValueError(f"Fresh public book selection exhausted for {lang}: {excluded}")
    return dict(audited_revision=revision, selected=selected, excluded=excluded,
                audit_scope="Step 1759's committed public source metadata allowlist, by ID, title and digest")
