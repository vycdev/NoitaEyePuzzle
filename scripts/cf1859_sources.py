"""Audit public book editions and extract consecutive sibling paragraphs."""
from collections import defaultdict
from pathlib import Path
from random import Random
import re
import subprocess
from unicodedata import normalize

from cf1856_setup import normalized
from cf1859_setup import ROOT, WORK, checkpoint, cpu, digest, git, pin, receipt, save, tick

CANDIDATES = {
    "en": (
        (79960, "The mysterious Miss Morrisot"), (79979, "A gentleman from France"),
        (79932, "Prince of peril"), (79913, "The next corner"),
        (79908, "The sign of evil"), (79906, "By Allah who made tigers"),
        (79888, "Lying lips"), (79991, "Hot countries"),
        (79070, "Meadow Brook"), (79130, "Thorns of regret"), (79556, "The gate marked private"),
        (78882, "Unconquered a romance"), (78836, "Awakening a study in possibilities"),
        (79040, "Kronstadt being the story of Marian Best and of Paul Zassulic"),
        (78976, "The show girl"), (78887, "The doctor's daughter"), (78482, "The discovery of Damaris"),
    ),
    "fi": (
        (79956, "Setä Samulin ylioppilaana"), (79949, "Lumimyrskyssä"),
        (79898, "Jumalten ja ihmisten suosikit"), (79754, "Viisas Mary"),
        (79753, "Puhdasta jälkeä"), (79752, "Kovan onnen mies"),
        (79729, "Naurun loppu"), (79728, "Maan suola"),
        (79718, "Kaunis Ambrosine"), (79710, "Auringon nousun maahan"),
        (79953, "Rocambole 1 3"), (79954, "Rocambole 2 3"), (79955, "Rocambole 3 3"),
        (79522, "Sanomalehtimiehet"), (79521, "Erkki"),
        (79458, "Oli kerran nuori tyttö"),
        (79948, "Suomalaisen talonpojan elämänvaiheet"), (79900, "Syntipukki"),
        (79897, "Ahkeruus ja rehellisyys"), (79313, "Ruotsin salo suomalaisia"),
        (79312, "Titianin ensimäinen rakkaus"), (79310, "Lyyli länsisuomalainen kyläkertomus"),
        (79309, "Lain ja oikeuden nimessä"), (79308, "Kangastusta"),
        (79307, "Iimäellä"), (79302, "Varjojen linnan prinssit"),
        (79281, "Herrasperheissä"), (79278, "Kun sydämet eroavat"), (79251, "Kallela kirja"),
        (79245, "Onnen poika vähäisiä muistokuvia"), (79235, "Vanha Raahe"),
        (79219, "Suomenselän meriltä"), (79209, "Rai Jakkerintytär"),
        (79187, "Hellettä"), (79186, "Elämän unelmia"), (79152, "Särjetty sydän"),
        (78868, "Pikku Suometar"), (78866, "Satukontti"), (78865, "Ritari Siniparta"),
        (78860, "Historiallisia öitä"), (78858, "Ruumiin ikävä"),
        (79001, "Kreivitär Käthe naimisissa"), (78649, "Valkea maa"),
        (78555, "Kaarinan kouluvuodet"), (78553, "Hyväntekijä"), (78568, "Piilopirtissä"),
        (77849, "Onnellinen mies"), (77824, "Kettusen komppanian Lapinmatka"),
        (77778, "Kansojen historia 4"), (77773, "Haamulinna"),
        (77713, "Kansojen historia 3"), (77635, "Kansojen historia 2"),
        (77578, "Kansojen historia 1"), (77547, "Eevan luokka"), (77459, "Valkoinen hirvi"),
        (77454, "Hra Baslèvren herääminen"), (77382, "Ikionnelliset"), (77211, "Kuollut Brügge"),
        (77114, "Noin suuri"), (77087, "Kyläraittien kuningas"), (76909, "Vanhojen neitien talo"),
        (76763, "Lasiseinä"), (76747, "Paras ystävätär"),
        (76697, "Historiallisia kuvauksia hätäajoilta ja vainovuosilta"),
        (76687, "Surutar"), (76657, "Nuppu"), (76589, "Mitä kylvää sitä niittää"),
        (76578, "Voittamaton"), (76437, "Labyrintti"), (76381, "Ei niin salattua ettei ilmi tulisi"),
        (76342, "Juhannustanssi"), (76251, "Aviovaimo"), (76202, "Karolus"),
        (79167, "Yösalo romaani"), (79287, "Korpi ja puutarha"), (78998, "Unelmien maa romaani"),
        (79033, "Elämän hurma"), (78869, "Valheen verkko romaani"),
        (79199, "Syylliset ja syyttömät"), (79301, "Sorron lapset punainen mies"),
        (79289, "Sirkus ja pyhimys"), (77556, "Anita Sorjola"), (77107, "Onnen unelma"),
    ),
}
RESERVED = re.compile(r"185[3578]|prefix6|sitesw4|pf1855_|sw1853_|pr1857_")
SENSITIVE = re.compile(r"(?:^|/)(?:scratch|raw|truth|generated)(?:/|$)|private|answer|sealed|vault",
                       re.I)
SOURCE_METADATA = re.compile(r"(?:STAGE[01]|PROTOCOL|.*(?:SOURCE|CORPOR|BOOK|PROVENANCE|MANIFEST)"
                             r"[A-Z0-9_.-]*)\.json", re.I)
HEADING = re.compile(
    r"(?:(?:CHAPTER|BOOK|PART|SECTION|LUKU|OSA|KIRJA|NÄYTÖS)\s+(?:[IVXLCDM]+|\d+)"
    r"\b|(?:[IVXLCDM]+|\d+)\.?$|(?:[IVXLCDM]+|\d+)\.[—–-])", re.I)
BODY_START = re.compile(r"(?im)^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*\n")
BODY_END = re.compile(r"(?im)^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK")
BREAK = re.compile(r"\n[ \t]*\n(?:[ \t]*\n)*")


def source_pattern(book, title):
    title_tokens = re.findall(r"\w+", title.lower())
    words = r"\W+".join(map(re.escape, title_tokens))
    return re.compile(
        rf"(?:\b(?:pg|ebook|etext)[#:_ /-]*|/(?:ebooks|epub|files|etext)/|"
        rf"gutenberg.{{0,16}}|\bbook\s+|/){book}(?!\d)"
        rf'|"(?:id|pg|book|work|ebook|number|source_id|book_id|gutenberg|gutenberg_id)"'
        rf'\s*:\s*"?{book}(?!\d)|(?<!\w){words}(?!\w)', re.I)


def audit():
    start = cpu()
    checkpoint("stage1_source_audit_start")
    revision = git("rev-parse", "HEAD").decode().strip()
    # Select administrative and source-bearing tracked paths before opening any blob.
    paths = git("ls-tree", "-r", "--name-only", revision, "--", "notes", "scripts", "data",
                "results").decode().splitlines()
    allowed, excluded = [], 0
    for path in paths:
        if SENSITIVE.search(path):
            continue
        name = Path(path)
        eligible = (
            (path.startswith("notes/") and name.suffix == ".md")
            or (path.startswith("scripts/") and name.suffix in (".py", ".cpp", ".js", ".md", ".c"))
            or (path.startswith("data/") and name.suffix in (".json", ".md"))
            or (path.startswith("results/") and SOURCE_METADATA.fullmatch(name.name))
        )
        if eligible and RESERVED.search(path.lower()):
            excluded += 1
        elif eligible:
            allowed.append(path)
    manifest = WORK / "cf1859_audit_allowlist.txt"
    manifest.write_text("".join(f"{revision}:{name}\n" for name in allowed))
    patterns = {}
    for group in CANDIDATES.values():
        for book, title in group:
            patterns[book] = (max(re.findall(r"\w+", title.lower()), key=len), source_pattern(book, title))
    hits = {book: [] for book in patterns}
    # This exact historical artifact lists candidates, including unconsumed books.
    inventory = "results/resync_mask_997_20261104/SOURCE_INVENTORY997.json"
    with manifest.open("rb") as inputs, subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=ROOT, stdin=inputs, stdout=subprocess.PIPE,
    ) as child:
        try:
            for path in allowed:
                tick()
                header = child.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (path, header)
                size = int(header[2])
                data = child.stdout.read(size)
                assert len(data) == size and child.stdout.read(1) == b"\n"
                content = data.decode("utf-8", errors="replace").lower()
                for book, (title_word, pattern) in patterns.items():
                    if (str(book) in content or title_word in content) and pattern.search(content):
                        hits[book].append(path)
        finally:
            child.stdout.close()
        assert child.wait(timeout=10) == 0
    catalogue = WORK / "cf1859_gutindex.txt"
    save("source_audit", dict(revision=revision, candidates=CANDIDATES, paths=len(allowed),
                              catalogue={"url": "https://mirrors.xmission.com/gutenberg/GUTINDEX.ALL",
                                         "snapshot": pin(catalogue)},
                              excluded_reserved_paths=excluded, allowlist=pin(manifest), hits=hits,
                              inventory_only_path=inventory,
                              scope="Current tracked history snapshot, including earlier ledger, report, "
                                    "source/provenance, protocol and script metadata. Reserved lane and "
                                    "protected paths were removed before blob access."))
    checkpoint("stage1_source_audit_complete", paths=len(allowed), excluded_reserved=excluded,
               hit_counts={book: len(rows) for book, rows in hits.items()},
               cpu_seconds=round(cpu() - start, 3))


def paragraphs(raw):
    text = normalize("NFC", raw.decode("utf-8-sig").replace("\r\n", "\n"))
    begin, end = BODY_START.search(text), BODY_END.search(text)
    assert begin and end and begin.end() < end.start()
    text = text[begin.end():end.start()]
    boundaries = [0, *(m.end() for m in BREAK.finditer(text)), len(text)]
    # Discard three percent of edition blocks per end to keep front/back matter out.
    trim = max(1, (len(boundaries) - 1) * 3 // 100)
    groups, rows = [], []
    for i in range(trim, len(boundaries) - 1 - trim):
        block = text[boundaries[i]:boundaries[i + 1]].strip()
        tokens = re.findall(r"[a-zåäö0-9]+", block.lower())
        first_line = block.split("\n", 1)[0]
        if not tokens or (len(first_line) <= 85 and HEADING.match(first_line)):
            if rows:
                groups.append(rows)
                rows = []
        else:
            opening = " ".join(tokens)[:160]
            rows.append((i, opening))
    if rows:
        groups.append(rows)
    return groups


def sibling_blocks(raw):
    for section in paragraphs(raw):
        for offset in range(0, len(section) - 8, 9):
            yield section[offset:offset + 9]


def catalogue_languages():
    path = WORK / "cf1859_gutindex.txt"
    assert pin(path) == receipt("source_audit")["catalogue"]["snapshot"]
    sources = {}
    for record in path.read_text(encoding="utf-8-sig").split("\n\n"):
        book = re.search(r"(?m)^.+?\s{2,}(\d{5})[A-C]?\s*$", record)
        if book:
            language = re.search(r"\[Language: ([^\]]+)\]", record)
            sources[int(book[1])] = language[1] if language else "English"
    return sources


def fetch():
    start = cpu()
    checkpoint("stage1_sources_start")
    audit_receipt = receipt("source_audit")
    old_books = {p["id"]: p["sha256"] for p in receipt("stage0")["earlier_normalized_books"]}
    results, failed = defaultdict(dict), {}
    catalog_language = catalogue_languages()
    for language, candidates in CANDIDATES.items():
        for book, title in candidates:
            tick()
            mentions = audit_receipt["hits"][str(book)]
            if any(path != audit_receipt["inventory_only_path"] for path in mentions) or book in old_books:
                continue
            path = WORK / f"cf1859_pg{book}.txt"
            digits = "/".join(str(book)[:-1])
            mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{book}/{book}"
            urls = [mirror + "-0.txt", mirror + ".txt",
                    f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt"]
            for url in urls:
                if subprocess.run(["curl", "-qfsSL", "--max-time", "20", "--output", str(path), url],
                                  cwd=ROOT, timeout=25).returncode == 0:
                    break
            else:
                failed[book] = "Public plain-text URLs unavailable."
                continue
            try:
                raw = path.read_bytes()
                text = normalized(raw)
                header = raw[:8192].decode("utf-8-sig", errors="replace")
                expected = {"en": "English", "fi": "Finnish"}[language]
                raw_language = re.search(r"(?im)^Language:[ \t]*([^\n\r]+)", header)
                assert catalog_language[book] == expected
                assert raw_language is None or raw_language[1].strip() == expected
                marker = BODY_START.search(raw.decode("utf-8-sig").replace("\r\n", "\n"))
                numeric_marker = re.search(r"(?i)EBOOK (\d+) \*\*\*", marker[0])
                assert numeric_marker is None or int(numeric_marker[1]) == book
                assert len(text) >= 90_000
                counts = sum(1 for _ in sibling_blocks(raw))
                assert counts > 0
            except (AssertionError, UnicodeDecodeError):
                failed[book] = "Edition failed language, body or paragraph-capacity check."
                path.unlink()
                continue
            normalized_pin = digest(text.encode())
            assert normalized_pin not in old_books.values()
            results[language][book] = dict(id=book, title=title, url=url,
                                           catalogue=f"https://www.gutenberg.org/ebooks/{book}",
                                           raw=pin(path), prior_catalogue_mentions=mentions,
                                           language_verified_by=("GUTINDEX and text front matter"
                                                                 if raw_language else "GUTINDEX"),
                                           normalized_sha256=normalized_pin,
                                           normalized_chars=len(text), disjoint_sibling_blocks=counts)
    allocations = {}
    for language in CANDIDATES:
        books = list(results[language].values())
        assert len(books) >= 3, (language, list(results[language]), failed)
        allocations[language] = dict(topology=books[:2], natural=books[2:])
    save("sources", dict(books=allocations, failures=failed,
                         allocation="First two audit-clear usable editions in each language go to "
                                    "the imposed-tree arm. All remaining usable editions go to the "
                                    "natural sibling paragraph arm. The named comprehensive inventory "
                                    "records candidate metadata and does not by itself constitute prior "
                                    "source use. All other hits exclude the edition. Allocation uses no score."))
    checkpoint("stage1_sources_complete", allocations={
        lang: {arm: {b["id"]: b["disjoint_sibling_blocks"] for b in books}
               for arm, books in roles.items()} for lang, roles in allocations.items()},
               cpu_seconds=round(cpu() - start, 3))


def natural_pool(source, seed, historical_hashes):
    pools = {}
    for language, roles in source.items():
        per_book = []
        for book in roles["natural"]:
            raw_pin = book["raw"]
            path = ROOT / raw_pin["path"]
            assert pin(path) == raw_pin
            blocks = [
                (book["id"], tuple(units))
                for units in sibling_blocks(path.read_bytes())
                if all(digest(row.encode()) not in historical_hashes for _, row in units)
            ]
            Random(seed(f"sort/{book['id']}")).shuffle(blocks)
            per_book.append(iter(blocks))
        # Rotate through books in source order until every book is exhausted.
        pools[language] = []
        while per_book:
            next_round = []
            for iterator in per_book:
                block = next(iterator, None)
                if block is not None:
                    pools[language].append(block)
                    next_round.append(iterator)
            per_book = next_round
    return pools


if __name__ == "__main__":
    import sys
    {"audit": audit, "fetch": fetch}[sys.argv[1]]()
