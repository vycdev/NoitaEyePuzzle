"""Reserve public works by bibliographic aliases and build the pooled table."""
from dataclasses import replace
from hashlib import sha256
import re
import subprocess
from urllib.request import Request, urlopen

import numpy as np

from fg1389_sources import descriptors, evidence_record
from lb1510_run import OUT, ROOT, WORK, headroom, pin, read, verify
from lo1505_plants import fold
from lr1434_score import Model
from pb1507_fresh import BOOKS as PRIOR_PROPOSALS, ALTERNATES, METADATA, FORBIDDEN
from fg1412_sources import source_inventory as inherited_inventory
from pf1474_panel import aliases

EXCLUDE = (*FORBIDDEN, "hy3025_1509", "hybrid30_25", "ro25_1504", "pin1503", "pinsolve38")
LANGUAGES = ("French", "Italian", "Spanish", "Portuguese", "Hungarian", "Polish")
TRAINING = (
    (13256, "French", "Le petit chose", "Alphonse Daudet",
     ("Le Petit Chose (Histoire d'un enfant)", "Little Whatshisname")),
    (22504, "Italian", "Il mistero del poeta", "Antonio Fogazzaro", ("The Poet's Mystery",)),
    (22505, "Italian", "Riconciliazione", "Tommasina Guidi", ("Reconciliation",)),
    (17073, "Spanish", "La Regenta", "Leopoldo Alas", ("Clarín", "Leopoldo García-Alas y Ureña")),
    (18220, "Portuguese", "A Cidade e as Serras", "Eça de Queirós",
     ("José Maria Eça de Queirós", "Eça Queiroz", "The City and the Mountains")),
    (63504, "Hungarian", "Midás király", "Zoltán Ambrus", ("King Midas",)),
    (34759, "Hungarian", "A vörös regina", "Árpád Abonyi", ("The Red Regina",)),
    (28014, "Polish", "Jeden miesiąc życia", "Ludwik Bruner", ("Jeden miesiąc życia: utwory prozą",)),
    (27178, "Polish", "Na śmierć, 1863", "Jan Gnatowski", ("Jan Łada",)),
)
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
LETTERS_EACH = 40_000
AUTHOR_ALIASES = {18220: ("Eça Queirós", "Eça de Queiroz"), 28014: ("Jan Sten",)}


def probe(spec):
    pg, language, title, author, titles = spec
    return evidence_record(dict(id=f"PG:{pg}", language=language, title=title, author=author,
                                title_aliases=titles, author_aliases=AUTHOR_ALIASES.get(pg, ())))


def inventory():
    records, excluded, inherited = inherited_inventory()
    records.extend(probe(spec) for spec in (*PRIOR_PROPOSALS, *ALTERNATES))
    reservations = set()
    for clone in (ROOT, ROOT.with_name("NoitaEyePuzzle"), ROOT.with_name("NoitaEyePuzzle-lane2")):
        names = (*METADATA, "STAGE2_PLAN", "RESERVATIONS", "SOURCE_SELECTION")
        patterns = [f"results/*/{name}.json" for name in names]
        listed = subprocess.check_output(
            ["git", "-C", str(clone), "ls-files", "-z", "--", *patterns], timeout=30)
        reservations.update(clone / item for item in listed.decode().split("\0")
                            if item and not any(term in item.lower() for term in EXCLUDE))
    reservations.update(ROOT / path for path in (
        "results/langoff_1505_20261120/STAGE0.json",
        "results/proofblind_1507_20261120/FREEZE.json",
        "results/eagersuffix30_1487_20261120/GATE_FREEZE.json",
        "results/known25_1493_20261120/FRESH_PLAN.json",
    ))
    metadata = {item["path"]: item for item in inherited}
    seen = {item["sha256"] for item in inherited}
    for path in sorted(reservations):
        if not path.is_file() or path.is_relative_to(OUT):
            continue
        item = pin(path)
        if item["sha256"] in seen:
            continue
        seen.add(item["sha256"])
        metadata[item["path"]] = item
        data = read(path)
        records.extend(evidence_record(row) for row in descriptors(data))
        if isinstance(data, dict) and isinstance(data.get("sources"), list):
            records.extend(evidence_record(row | {"id": f"PG:{row['pg']}"})
                           for row in data["sources"] if isinstance(row, dict) and isinstance(row.get("pg"), int))
    return records, excluded, list(metadata.values())


def reserve(spec, records, excluded):
    headroom(180)
    pg, language, title, author, titles = spec
    candidate = probe(spec)
    if candidate["ids"] & excluded or any(aliases(candidate, previous) for previous in records):
        raise ValueError("Reserved provider ID, work alias or author")
    terms = (f"PG:{pg}", f"/ebooks/{pg}", f"/epub/{pg}/", title, author, *titles, *AUTHOR_ALIASES.get(pg, ()))
    # Very short or generic English aliases are checked against the structured inventory.
    args = [arg for term in terms if term not in {"Reconciliation", "King Midas"}
            for arg in ("-e", term)]
    search = subprocess.run(
        ["rg", "--threads", "1", "-ilF", "-g", "*.md", "-g", "*.py", "-g", "!lb1510_*",
         "-g", "!LANGBLIND29*", *[arg for term in EXCLUDE for arg in ("-g", f"!*{term}*")],
         *args, "notes", "scripts", "data/reference_texts/README.md"],
        cwd=ROOT, text=True, capture_output=True, timeout=30)
    if search.returncode not in (0, 1):
        raise RuntimeError(search.stderr)
    if search.stdout:
        raise ValueError(f"Prior mention in {search.stdout.splitlines()}")
    row = catalog_text(pg, language, title, author, titles)
    actual = evidence_record(row)
    if any(aliases(actual, previous) for previous in records):
        raise ValueError("Downloaded edition matches a prior reservation")
    return row, actual


def bibliographic_match(value, expected):
    actual = fold(value)
    return any(fold(item) in actual or set(fold(item).split()) <= set(actual.split())
               for item in expected)


def edition_body(raw, pg, language, title, author, titles):
    try:
        text = raw.decode("utf-8-sig")
        encoding = "utf-8-sig"
    except UnicodeDecodeError:
        encoding = "iso-8859-2" if language in {"Polish", "Hungarian"} else "iso-8859-1"
        text = raw.decode(encoding)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    start = re.search(r"^\s*\*{3}\s*START OF [^\n]*\*{3}[ \t]*$", text, re.I | re.M)
    ends = list(re.finditer(
        r"^(?:[ \t]*\*{3}\s*END OF [^\n]*\*{3}[ \t]*|[ \t]*End of (?:the )?Project Gutenberg[^\n]*)$",
        text, re.I | re.M))
    end = next((match for match in ends if start and match.start() > start.end()), None)
    if start is None or end is None:
        raise ValueError("Missing Gutenberg body markers")
    header = text[:start.start()]
    fields = {key: re.search(rf"^{key}:[ \t]*([^\n]+)", header, re.I | re.M)
              for key in ("Title", "Author", "Language")}
    if not (bibliographic_match(fields["Title"][1] if fields["Title"] else start[0], (title, *titles))
            or re.search(rf"EBOOK\s+{pg}\s*\*\*\*", start[0], re.I)):
        raise ValueError("Title does not match the catalog")
    if fields["Author"] and not bibliographic_match(fields["Author"][1], (author, *AUTHOR_ALIASES.get(pg, ()))):
        raise ValueError("Author does not match the catalog")
    if fields["Language"] and language.lower() != fields["Language"][1].strip().lower():
        raise ValueError("Language does not match the catalog")
    body = fold(text[start.end():end.start()])
    if len(body) <= 25_000 or not set(body) <= set(ALPHABET):
        raise ValueError("Invalid folded prose length or alphabet")
    return body, encoding


def catalog_text(pg, language, title, author, titles):
    digit_path = "/".join(str(pg)[:-1])
    directory = WORK / "sources"
    directory.mkdir(exist_ok=True)
    raw_path = directory / f"pg{pg}.txt"
    body_path = directory / f"pg{pg}.folded"
    url_path = raw_path.with_suffix(".url")
    mirrors = (f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
               *(f"https://{host}/{digit_path}/{pg}/{pg}{suffix}.txt"
                 for host in ("gutenberg.pglaf.org", "mirrors.xmission.com/gutenberg")
                 for suffix in ("-0", "-8", "")),
               f"https://www.gutenberg.org/ebooks/{pg}.txt.utf-8")
    errors = []
    for url in mirrors:
        try:
            if raw_path.is_file():
                raw = raw_path.read_bytes()
                url = url_path.read_text().strip()
            else:
                request = Request(url, headers={"User-Agent": "Public prose puzzle research"})
                with urlopen(request, timeout=12) as stream:
                    raw = stream.read(4_000_001)
            if not 1000 < len(raw) <= 4_000_000:
                raise ValueError("Unexpected edition size")
            body, encoding = edition_body(raw, pg, language, title, author, titles)
        except (OSError, UnicodeError, ValueError) as error:
            errors.append(f"{url}: {error}")
            if raw_path.exists():
                break
            continue
        if not raw_path.exists():
            raw_path.write_bytes(raw)
            url_path.write_text(url + "\n")
        body_path.write_text(body)
        return dict(id=f"PG:{pg}", title=title, author=author, title_aliases=list(titles),
                    author_aliases=list(AUTHOR_ALIASES.get(pg, ())),
                    language=language, catalog_url=f"https://www.gutenberg.org/ebooks/{pg}",
                    fetch_url=url, fetch_errors=errors, encoding=encoding, raw=pin(raw_path),
                    body=pin(body_path), normalized_body_sha256=sha256(body.encode()).hexdigest(),
                    folded_length=len(body))
    raise RuntimeError(f"Public edition PG:{pg} unavailable: {errors}")


def training_slice(text):
    letters = 0
    start = 1000
    for stop in range(start, len(text)):
        letters += text[stop] != " "
        if letters == LETTERS_EACH:
            return text[start:stop+1]
    raise ValueError(f"Fewer than {LETTERS_EACH} letters after the 1000-symbol trim")


def table(works, path):
    sequences = [np.fromiter((ALPHABET.index(char) for char in text), np.int64) for text in works]
    previous = None
    with path.open("wb") as stream:
        for order in range(1, 6):
            counts = np.zeros(27**order, dtype=np.int32)
            for sequence in sequences:
                index = np.zeros(len(sequence)-order+1, dtype=np.int64)
                for offset in range(order):
                    index = 27*index + sequence[offset:offset+len(index)]
                counts += np.bincount(index, minlength=len(counts)).astype(np.int32)
            groups = counts.reshape(-1, 27)
            if order == 1:
                probability = (counts.astype(float) + .1) / (counts.sum() + 2.7)
            else:
                previous_by_suffix = np.tile(previous, 27).reshape(-1, 27)
                probability = ((groups + 10*previous_by_suffix) /
                               (groups.sum(axis=1, keepdims=True) + 10)).ravel()
            assert np.allclose(probability.reshape(-1, 27).sum(axis=1), 1, rtol=0, atol=2e-15)
            np.log(probability).astype("<f8").tofile(stream)
            previous = probability
    assert path.stat().st_size == 8 * sum(27**order for order in range(1, 6))


def train():
    records, excluded, metadata = inventory()
    books, works, rejected = {}, [], []
    for spec in TRAINING:
        pg, language, *_ = spec
        if language in books:
            continue
        try:
            row, actual = reserve(spec, records, excluded)
            text = training_slice(verify(row["body"]).read_text())
        except (ValueError, RuntimeError) as error:
            rejected.append(dict(pg=pg, reason=str(error)))
            continue
        records.append(actual)
        works.append(text)
        books[language] = row | dict(training_symbols=len(text), training_letters=LETTERS_EACH,
                                     training_sha256=sha256(text.encode()).hexdigest())
    if tuple(books) != LANGUAGES:
        raise RuntimeError(f"Missing approved training languages {set(LANGUAGES)-set(books)}: {rejected}")
    path = WORK / "S_m.bin"
    table(works, path)
    return dict(sources=books, table=pin(path), rejected=rejected, inventory=metadata)


def pooled_model(case, path):
    # The pooled file carries orders one through five in the C1 layout.
    return Model(replace(case, lm=str(path), source_model=str(path)))
