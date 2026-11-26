"""Audit and pin public prose for the first-appearance practice packets."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.request import Request, urlopen

from cz1759_sources import RECEIPTS, normalize
from ft1578_runtime import ROOT, pin

BASELINE = "4d01b9b690c794fc3cc60a34e44eeeca81b25814"
CANDIDATES = {
    "en": (
        (78481, "Miss Bracegirdle and others"),
        (78201, "Daphne Bruno"),
        (35078, "The Mesa Trail"),
        (38302, "The Lonely Ones"),
        (77976, "The valley of ghosts"),
        (77472, "Pan's garden"),
        (77001, "Moon of madness"),
        (73223, "The mill house mystery"),
    ),
    "fi": (
        (79954, "Rocambole 2: Neiti Baccarat"),
        (79955, "Rocambole 3: Rocambolen nuoruus"),
        (79948, "Suomalaisen talonpojan elämänvaiheet"),
        (79754, "Viisas Mary"),
        (79524, "Jerusalemin suutari"),
        (77285, "Viettejä"),
        (76479, "Kuolevan laulun mailta"),
        (76375, "Väärään hautaan"),
        (77355, "Kotiliedeltä"),
        (55050, "Kotiinpaluu ja muita novelleja"),
        (69100, "Vain tytön rakkaus"),
        (72851, "Veneellä poikki Suomenniemen"),
        (71364, "Aada Wilde"),
        (19047, "Sysmäläinen"),
    ),
}
METADATA = (*RECEIPTS, "notes/EYE_FACTS.md",
            ":(exclude,glob)results/*1820*/**",
            ":(exclude,glob)results/*/generated/**")
# Language checked in the official edition catalog when a text omits its header.
CATALOG_LANGUAGE = {
    77976: "en",
    **dict.fromkeys((79954, 79955, 79948, 79754, 79524, 77285, 76479, 76375,
                     55050, 69100, 72851, 71364, 19047), "fi"),
}


def hits(expressions):
    result = subprocess.run(
        ["git", "grep", "--threads=1", "-I", "-i", "-l", "-P", "|".join(expressions),
         BASELINE, "--", *METADATA],
        cwd=ROOT, capture_output=True, text=True, timeout=100,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return result.stdout.splitlines()


def title_key(title):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", title).casefold()))


def parse(payload, edition, title, language):
    raw = payload.decode("utf-8-sig")
    header, start, body, _, _ = re.split(
        r"^(\*\*\* (?:START|END) OF [^\r\n]+\*\*\*[^\S\n]*)$", raw, maxsplit=2, flags=re.M
    )
    actual = re.search(r"^Language:[ \t]*(\w+)", header, re.M | re.I)
    if actual:
        assert actual[1] == {"en": "English", "fi": "Finnish"}[language], edition
        verified_by = "text header"
    elif actual := re.match(r"\s*Language:[ \t]*(\w+)", body, re.I):
        assert actual[1] == {"en": "English", "fi": "Finnish"}[language], edition
        verified_by = "text front matter"
    else:
        assert CATALOG_LANGUAGE.get(edition) == language, edition
        verified_by = "edition catalog"
    assert re.search(rf"\b{edition}\b", header + start), f"Edition marker missing: {edition}"
    assert title_key(title) in title_key(header + start + body[:2000]), f"Title mismatch: {title}"
    return body, normalize(body), verified_by


def digest(payload):
    return sha256(payload).hexdigest()


def fetch(edition, path, tick):
    primary = f"https://www.gutenberg.org/cache/epub/{edition}/pg{edition}.txt"
    mirror = f"https://mirrors.xmission.com/gutenberg/{'/'.join(str(edition)[:-1])}/{edition}/{edition}-0.txt"
    if path.exists():
        return path.read_bytes(), primary
    for url in (primary, mirror):
        tick()
        try:
            with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                         timeout=20) as response:
                payload = response.read(4_000_001)
            if 10_000 <= len(payload) <= 4_000_000:
                path.write_bytes(payload)
                return payload, url
        except OSError:
            continue
    raise OSError(f"No public plaintext download for Gutenberg {edition}")


def select(directory: Path, tick):
    books, rejected = {}, []
    for language, candidates in CANDIDATES.items():
        selected = 0
        for edition, title in candidates:
            tick()
            title_pattern = r"[^\p{L}\p{N}]+".join(title_key(title).split())
            identity = (
                r'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
                r'|"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?)'
                rf'{edition}\b'
            )
            collisions = hits([identity, title_pattern])
            if collisions:
                rejected.append(dict(edition=edition, title=title, identity_hits=collisions))
                continue
            path = directory / f"pg{edition}.txt"
            try:
                payload, url = fetch(edition, path, tick)
                body, normalized, verified_by = parse(payload, edition, title, language)
            except (OSError, ValueError, AssertionError) as error:
                rejected.append(dict(edition=edition, title=title, source_error=str(error)))
                continue
            hashes = [digest(data) for data in (
                payload, body.strip().encode(), normalized.encode()
            )]
            collisions = hits(hashes)
            if collisions or len(normalized) < 25_000:
                rejected.append(dict(edition=edition, title=title, digest_hits=collisions,
                                     normalized_chars=len(normalized)))
                continue
            books[f"{language}{selected}"] = dict(
                id=edition, title=title, language=language,
                catalog=f"https://www.gutenberg.org/ebooks/{edition}",
                download=url, raw=pin(path), body_sha256=hashes[1],
                normalized_sha256=hashes[2], normalized_chars=len(normalized),
                language_verified_by=verified_by, identity_hits=[], digest_hits=[],
            )
            selected += 1
            if selected == 2:
                break
        if selected != 2:
            raise RuntimeError(f"Only {selected} audited {language} books: {rejected}")
    assert len({b["normalized_sha256"] for b in books.values()}) == 4
    return dict(books=books, rejected=rejected, baseline=BASELINE,
                reservation_scope=list(METADATA),
                checked="Edition, title, raw bytes, stripped book body and folded book body")
