"""Fresh public source reservation and fast legal practice-key sampler."""
from ls1339_precheck import *
import collections
import html
import itertools
import urllib.parse
import urllib.request
import numpy as np
import functools
from html.parser import HTMLParser


def prose_paragraphs(page):
    class Collector(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.current, self.hidden, self.paragraphs = None, 0, []

        def handle_starttag(self, tag, attrs):
            if tag in ("style", "script"):
                self.hidden += 1
            if tag == "p":
                self.current = []

        def handle_endtag(self, tag):
            if tag == "p" and self.current is not None:
                self.paragraphs.append("".join(self.current).strip())
                self.current = None
            if tag in ("style", "script"):
                self.hidden = max(0, self.hidden - 1)

        def handle_data(self, data):
            if self.current is not None and not self.hidden:
                self.current.append(data)
    parser = Collector()
    parser.feed(page)
    return [value for value in parser.paragraphs
            if not re.search(r'public domain|copyright|creative commons|tekijänoikeu', value, re.I)]


def defs(path, names, namespace):
    nodes = [node for node in ast.parse(Path(path).read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)


def normalize(value):
    value = unicodedata.normalize("NFKD", value.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.sub("[^a-z]+", " ", value).split())


def audit_sources():
    namespace = dict(globals())
    defs(ROOT / "scripts/rw1264_sources.py", {"norm", "audit", "available"}, namespace)
    old = namespace["audit"]()
    norm = namespace["norm"]
    # The inherited audit treats every integer (including timing counters and
    # failed search ranges) as an ebook ID. Rebuild IDs from bibliographic
    # records, excluding attempts; no unperformed work is called a used work.
    numbers, titles, strings, plant_works = set(), set(), set(), []
    def visit(value, key=""):
        if isinstance(value, dict):
            if "title" in value and ("id" in value or "url" in value):
                titles.add(norm(value["title"]))
                if re.search(r'(?<!\d)(?:128[3-9]|129\d|13[0-2]\d|133[0-8])(?!\d)', path) and ("plant" in str(value.get("role", "")).lower() or "fresh" in str(value.get("role", "")).lower()):
                    plant_works.append(dict(value, reservation_path=path))
            for name, item in value.items():
                if name.lower() not in ("attempts", "files", "pins", "numeric", "strings", "metadata", "failed", "skipped"):
                    visit(item, name)
        elif isinstance(value, list):
            for item in value:
                visit(item, key)
        elif isinstance(value, str):
            if key.lower() in ("title", "id", "url", "pg_aliases", "provider_links", "book", "training", "heldout"):
                strings.add(norm(value))
                numbers.update(map(int, re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)', value, re.I)))
                if key.lower() == "title":
                    titles.add(norm(value))
        elif type(value) is int and key.lower() in ("pg_aliases", "pg", "pg_id", "gutenberg_id"):
            numbers.add(value)
    paths = [item["path"] for item in old["files"] if item["path"].endswith((".json", ".jsonl"))]
    blob = subprocess.check_output(["git", "cat-file", "--batch"], input="".join(old["revision"] + ":" + p + "\n" for p in paths).encode())
    cursor = 0
    for path in paths:
        end = blob.index(b"\n", cursor)
        size = int(blob[cursor:end].split()[2])
        cursor = end + 1
        data = blob[cursor:cursor + size]
        cursor += size + 1
        if path.endswith(".json"):
            visit(json.loads(data))
        else:
            for line in data.decode().splitlines():
                if line.strip():
                    visit(json.loads(line))
    prior = dict(revision=old["revision"], files=old["files"], numeric=sorted(numbers), titles=sorted(titles), strings=sorted(strings),
                 plant_works=plant_works, note="Bibliographic IDs only; timing integers and failed attempts excluded")
    write(G / "source_audit.json", prior)
    return prior, norm


def fetch(url, name):
    folder = G / "books"
    folder.mkdir(exist_ok=True)
    path = folder / name
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 public prose puzzle research"})
        with urllib.request.urlopen(request, timeout=20) as response:
            path.write_bytes(response.read())
    return path, path.read_text(encoding="utf-8-sig")


def reserve():
    clock("stage0_sources_before")
    prior, norm = audit_sources()
    books, attempts = [], []
    # Audit all tracked historical source/reservation records, stronger than
    # the requested 1283--1338 exclusion. Only public metadata is inspected.
    _, category = fetch("https://fi.wikisource.org/wiki/Luokka:Novellit", "fi_category.html")
    _, later = fetch("https://fi.wikisource.org/w/index.php?title=Luokka:Novellit&pagefrom=Oikeus", "fi_category_later.html")
    category += later
    candidates = list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace("_", " ")
        for v in re.findall(r'href="(/wiki/[^"#]+)"', category)
        if ":" not in urllib.parse.unquote(v[6:])))
    for title in reversed(candidates):
        if sum(b["language"] == "fi" for b in books) >= 5:
            break
        if norm(title) in prior["titles"] or norm(title) in prior["strings"]:
            continue
        try:
            url = "https://fi.wikisource.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
            path, page = fetch(url, "WS_" + hashlib.sha256(title.encode()).hexdigest()[:12] + ".html")
            aliases = sorted(set(map(int, re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)', page))))
            assert not set(aliases) & set(prior["numeric"]), "PG_ALIAS_USED"
            links = sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"', page)
                if any(z in v for z in ("gutenberg.org", "runeberg.org"))))
            assert all(norm(v) not in prior["strings"] for v in links), "PROVIDER_ALIAS_USED"
            paragraphs = [html.unescape(re.sub("<[^>]+>", "", value)).strip()
                for value in re.findall(r'<p\b[^>]*>(.*?)</p>', page, re.S)]
            paragraphs = [v for v in paragraphs if len(v) > 160 and len(v.split()) > 25]
            body = "\n\n".join(paragraphs)
            assert len(normalize(body)) >= 12000, "SHORT_OR_INDEX"
            words = collections.Counter(re.findall("[a-zåäö]+", body.lower()))
            assert words["ja"] >= 10 and words["ja"] > 3 * words["och"], "NOT_FI"
            bp = G / "books" / ("fi_" + str(sum(b["language"] == "fi" for b in books)) + ".txt")
            bp.write_text(normalize(body))
            books.append(dict(id="WS:fi:" + title.replace(" ", "_"), title=title, language="fi",
                url=url, PG_aliases=aliases, provider_links=links, raw=pin(path), body=pin(bp)))
            write(G / "sources_partial.json", dict(books=books, attempts=attempts))
            print("RESERVED", title, len(body), flush=True)
        except Exception as error:
            attempts.append(dict(title=title, error=str(error)))
    assert len(books) == 5, "NEED_FIVE_UNUSED_FINNISH_WORKS"
    # Public Gutenberg downloads currently return HTTP 503 in this runtime.
    # Use independent public Wikisource stories rather than a long failing scan.
    _, en_category = fetch("https://en.wikisource.org/wiki/Category:Short_stories", "en_category.html")
    en_candidates = list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace("_", " ")
        for v in re.findall(r'href="(/wiki/[^"#]+)"', en_category)
        if ":" not in urllib.parse.unquote(v[6:])))
    for title in reversed(en_candidates):
        clock("stage0_source_candidate")
        if sum(b["language"] == "en" for b in books) >= 5:
            break
        if norm(title) in prior["titles"] or norm(title) in prior["strings"]:
            continue
        try:
            url = "https://en.wikisource.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
            path, page = fetch(url, "WS_en_" + hashlib.sha256(title.encode()).hexdigest()[:12] + ".html")
            aliases = sorted(set(map(int, re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)', page))))
            assert not set(aliases) & set(prior["numeric"]), "PG_ALIAS_USED"
            links = sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"', page)
                if any(z in v for z in ("gutenberg.org", "runeberg.org"))))
            assert all(norm(v) not in prior["strings"] for v in links), "PROVIDER_ALIAS_USED"
            paragraphs = [html.unescape(re.sub("<[^>]+>", "", value)).strip()
                for value in re.findall(r'<p\b[^>]*>(.*?)</p>', page, re.S)]
            body = normalize("\n\n".join(v for v in paragraphs if len(v) > 160 and len(v.split()) > 25))
            assert len(body) >= 12000, "SHORT_OR_INDEX"
            assert body.split().count("the") >= 30, "NOT_EN"
            bp = G / "books" / ("en_" + str(sum(b["language"] == "en" for b in books)) + ".txt")
            bp.write_text(body)
            books.append(dict(id="WS:en:" + title.replace(" ", "_"), title=title, language="en",
                url=url, PG_aliases=aliases, provider_links=links, raw=pin(path), body=pin(bp)))
            write(G / "sources_partial.json", dict(books=books, attempts=attempts))
            print("RESERVED_EN", title, len(body), flush=True)
        except Exception as error:
            attempts.append(dict(title=title, error=str(error)))
    for bid in []:
        if sum(b["language"] == "en" for b in books) >= 5:
            break
        if bid in prior["numeric"]:
            continue
        try:
            url = f"https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt"
            path, page = fetch(url, f"PG{bid}.txt")
            lo = re.search(r"\*\*\* START OF .*?\*\*\*", page)
            hi = re.search(r"\*\*\* END OF .*?\*\*\*", page)
            assert lo and hi, "NO_MARKERS"
            header = page[:lo.start()]
            assert re.search(r"^Language:\s*(.+)", header, re.M)[1].strip() == "English", "NOT_EN"
            title = re.search(r"^Title:\s*(.+)", header, re.M)[1].strip()
            assert norm(title) not in prior["titles"] and norm(title) not in prior["strings"], "TITLE_USED"
            assert not re.search("poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.", title, re.I), "NOT_PROSE"
            mp, metadata = fetch(f"https://www.gutenberg.org/ebooks/{bid}", f"PG{bid}_metadata.html")
            subjects = [html.unescape(re.sub("<[^>]+>", "", value)).strip()
                for value in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>', metadata, re.S)]
            assert any(re.search("fiction|stories", value, re.I) for value in subjects), "NOT_NARRATIVE"
            text = normalize(page[lo.end():hi.start()])
            assert len(text) >= 12000, "SHORT"
            bp = G / "books" / ("en_" + str(sum(b["language"] == "en" for b in books)) + ".txt")
            bp.write_text(text)
            books.append(dict(id="PG:" + str(bid), title=title, language="en", url=url,
                raw=pin(path), metadata=pin(mp), PG_aliases=[bid], subjects=subjects, body=pin(bp)))
            write(G / "sources_partial.json", dict(books=books, attempts=attempts))
            print("RESERVED", bid, title, len(text), flush=True)
        except Exception as error:
            attempts.append(dict(id=bid, error=str(error)))
    assert len(books) == 10, "NEED_FIVE_UNUSED_ENGLISH_WORKS"
    for language in ("en", "fi"):
        for index, book in enumerate(b for b in books if b["language"] == language):
            book.update(role="train" if index < 2 else "validation" if index == 2 else "fresh", index=index)
    assert len({norm(b["title"]) for b in books}) == 10
    write(R / "SOURCES.json", dict(books=books, attempts=attempts, audit_revision=prior["revision"],
          audit_metadata_files=len(prior["files"]), source_audit=pin(G / "source_audit.json"),
          roles_frozen_before_training=True, alias_scope="all tracked source/reservation metadata: normalized titles, IDs, visible PG/Runeberg aliases"))
    clock("stage0_sources_checkpoint")


class FastKeys:
    """Uniform legal endpoints by exhaustive enumeration, no rejection loop."""
    def __init__(self):
        identity = list(range(29))
        rows = [identity]
        for a, b, c in itertools.combinations(range(29), 3):
            for cycle in ((b, c, a), (c, a, b)):
                row = identity[:]
                row[a], row[b], row[c] = cycle
                rows.append(row)
        for a, b, c, d in itertools.combinations(range(29), 4):
            for u, v, w, x in ((a, b, c, d), (a, c, b, d), (a, d, b, c)):
                row = identity[:]
                row[u], row[v] = row[v], row[u]
                row[w], row[x] = row[x], row[w]
                rows.append(row)
        self.rows = np.array(rows, np.uint8)
        assert len(self.rows) == 78562
        readers = np.array([29 * j // 27 for j in range(27)])
        self.banks = [np.array([0])] + [np.flatnonzero(np.all((self.rows[:, readers] + 1) % 29 != r, axis=1)) for r in readers[1:]]
        assert sorted(map(len, self.banks)) == [1] + [756] * 25 + [68356]

    def draw(self, rng):
        q = list(range(29))
        rng.shuffle(q)
        return dict(q=q, T=[self.rows[int(bank[rng.randrange(len(bank))])].astype(int).tolist() for bank in self.banks])


def fast_check():
    clock("stage0_fast_generator_before")
    api = model_api()
    bank = FastKeys()
    rng = random.Random(133900400)
    begin = time.monotonic()
    keys = [bank.draw(rng) for _ in range(100)]
    seconds = time.monotonic() - begin
    for key in keys:
        assert api["legal"](key, 29)
    text = [[rng.randrange(27) for _ in range(n)] for n in L]
    for key in keys[:4]:
        ct = api["encrypt"](text, key, 29)
        assert independent_encrypt(text, key) == ct
        assert api["decrypt"](ct, key, 29) == text
    write(R / "FAST_GENERATOR.json", dict(status="PASS", endpoints=len(bank.rows),
        rows_per_letter=list(map(len, bank.banks)), legal_keys=100, key_generation_seconds=seconds,
        independent_roundtrip_characters=4108, distribution="uniform legal endpoints: same conditional law as inherited rejection sampler; fresh uniform naming permutation"))
    clock("stage0_fast_generator_checkpoint")


@functools.lru_cache(maxsize=None)
def word_hash(word):
    return int.from_bytes(hashlib.blake2b(word.encode(), digest_size=8).digest(), "little")


def grams12(text, words=True):
    tokens = text.split() if words else list(text)
    if len(tokens) < 12:
        return set()
    values = np.array([word_hash(token) for token in tokens], np.uint64)
    codes = np.zeros(len(values) - 11, np.uint64)
    for offset in range(12):
        codes = codes * np.uint64(1000003) + values[offset:offset + len(codes)]
    return set(map(int, codes))


def isolation():
    clock("stage0_isolation_before")
    source = json.loads((R / "SOURCES.json").read_text())
    # Wikisource sometimes nests inline TemplateStyles inside a paragraph.
    # Remove style/script contents before stripping markup; they are not prose.
    for book in source["books"]:
        page = Path(book["raw"]["path"]).read_text(encoding="utf-8-sig")
        paragraphs = prose_paragraphs(page)
        body = normalize("\n\n".join(v for v in paragraphs if len(v) > 160 and len(v.split()) > 25))
        assert len(body) >= 10000, ("SHORT_AFTER_MARKUP_CLEANING", book["id"])
        Path(book["body"]["path"]).write_text(body)
        book["body"] = pin(book["body"]["path"])
    source["source_cleaning"] = "HTMLParser paragraph text; attributes, style/script contents and copyright/license paragraphs excluded; normalized A27"
    write(R / "SOURCES.json", source)
    prior = json.loads((G / "source_audit.json").read_text())
    roots = [ROOT, Path("/Users/vycdev/code/NoitaEyePuzzle"), Path("/Users/vycdev/code/NoitaEyePuzzle-lane3")]
    plants = {}
    for book in prior["plant_works"]:
        if book["id"] in plants:
            continue
        relative = book.get("body", {}).get("path", "")
        path = next((root / relative for root in roots if (root / relative).is_file()), None)
        assert path is not None, ("PUBLIC_PLANT_WORK_MISSING", book["id"], relative)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == book["body"]["sha256"]
        plants[book["id"]] = dict(text=normalize(path.read_text()), pin=pin(path))
    # Actual saved development texts, including their copy projections.
    for language in ("en", "fi"):
        path = roots[1] / "generated/tc1309/answers" / ("p29_" + language + ".json")
        text = json.loads(path.read_text())["plaintext"]
        plants["development_" + language] = dict(text=" ".join("".join(ABC[x] for x in row) for row in text), pin=pin(path))
    plant_word = set()
    plant_char = set()
    for item in plants.values():
        plant_word.update(grams12(item["text"]))
        plant_char.update(grams12(item["text"], False))
    rows = []
    bodies = {b["id"]: Path(b["body"]["path"]).read_text() for b in source["books"]}
    for book in source["books"]:
        text = bodies[book["id"]]
        word = grams12(text)
        char = grams12(text, False)
        rows.append(dict(id=book["id"], role=book["role"], prior_plant_12word_overlap=len(word & plant_word),
                         prior_plant_12char_overlap=len(char & plant_char), distinct_12char_grams=len(char)))
        assert not word & plant_word, ("TWELVE_WORD_PLANT_OVERLAP", book["id"])
    cross = []
    for a, b in itertools.combinations(source["books"], 2):
        hits = grams12(bodies[a["id"]]) & grams12(bodies[b["id"]])
        cross.append(dict(a=a["id"], b=b["id"], shared_12word_grams=len(hits)))
        assert not hits, ("CROSS_ROLE_OR_WORK_OVERLAP", a["id"], b["id"])
    write(R / "DATA_ISOLATION.json", dict(status="PASS", books=rows, cross_work=cross,
        prior_whole_plant_works=len(plants) - 2, actual_development_texts=2,
        prior_public_body_pins={name: value["pin"] for name, value in plants.items()},
        scope="All distinct bibliographically labelled plant/fresh works in 1283--1338 source reservations, entire public bodies plus actual development texts. Character-12 overlaps are reported, not treated as proof of duplicated works; exact word-12 overlaps must be zero.",
        aliases="IDs and normalized titles/visible provider aliases compared against all historical source reservations",
        procedural_separation=True))
    clock("stage0_isolation_checkpoint")


if __name__ == "__main__":
    if sys.argv[1] == "sources":
        reserve()
    elif sys.argv[1] == "fast-check":
        fast_check()
    elif sys.argv[1] == "isolation":
        isolation()
