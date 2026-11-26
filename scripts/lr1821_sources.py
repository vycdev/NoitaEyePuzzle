"""Build practice language tables and audit their public source provenance."""

from hashlib import sha256
import re
import subprocess
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

from ft1578_runtime import ROOT, free_disk, pin, read, verify
from lr1821_run import OUT, WORK, check_clock, checkpoint
from ps1648_selector import load_model, train

PRIOR = ROOT / "results/poolselect_1648_20261123/SOURCES.json"
ARCHIVE = ROOT / "generated/fg1605/sources/nlfcl-fi-vrt.zip"
VRT = "nlfcl-fi-vrt/vrt/nlfcl_fi.vrt"
FI_IDS = {15, 17}
EN_IDS = {4537, 7308}


def normalize(text):
    decomposed = unicodedata.normalize("NFKD", text.lower())
    unaccented = "".join(x for x in decomposed if not unicodedata.combining(x))
    return bytes(26 if x == " " else ord(x) - 97
                 for x in re.sub("[^a-z]+", " ", unaccented).strip())


def english():
    for meta in read(PRIOR)["training"]["en"]:
        number = meta["work"]
        if number not in EN_IDS:
            continue
        path = WORK / f"pg{number}.txt"
        if not path.exists():
            free_disk()
            subprocess.run(["curl", "-fsSL", "--max-time", "25", "-o", str(path),
                            meta["fetch_url"]], check=True, timeout=30)
        raw = verify(meta["raw"], path)
        payload = path.read_bytes()
        try:
            content = payload.decode("utf-8-sig")
        except UnicodeDecodeError:
            content = payload.decode("iso8859-1")
        start = re.search(r"^\*\*\* *START OF .*?\*\*\*", content, re.M | re.S).end()
        end = re.search(r"^\*\*\* *END OF ", content, re.M).start()
        values = normalize(content[start:end])
        assert sha256(values).hexdigest() == meta["normalized_sha256"], number
        yield values, meta | {"raw": raw, "id": f"PG:{number}"}


def finnish():
    with ZipFile(ARCHIVE) as source, source.open(VRT) as stream:
        pending = set(FI_IDS)
        metadata, cells = None, []
        for raw in stream:
            if raw.startswith(b"<text "):
                match = re.search(rb'\bid="(\d+)"', raw)
                number = int(match[1])
                if number in pending:
                    header = raw.rstrip()
                    metadata = ElementTree.fromstring(header[:-1] + b"/>").attrib
                    assert metadata["license"] == "Public Domain" and metadata["lang"] == "fin"
                    cells = []
            elif metadata and raw.startswith(b"</text>"):
                text = " ".join(cells)
                letters = normalize(text)
                assert len(letters) > 25000
                target = WORK / f"nlfcl_{number}.txt"
                target.write_text(text, encoding="utf-8")
                yield letters, dict(id=metadata["urn"], catalogue=metadata["html_url"],
                                    title=metadata["title"], edition=number, raw=pin(target),
                                    normalized_sha256=sha256(letters).hexdigest(),
                                    letters=len(letters))
                pending.remove(number)
                if not pending:
                    break
                metadata = None
            elif metadata and not raw.startswith(b"<"):
                cells.append(raw.split(b"\t", 1)[0].decode("utf-8").strip())
        assert not pending, pending


def git(*args, **kwargs):
    free_disk()
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          timeout=45, **kwargs).stdout


def public_metadata(path):
    parts = path.split("/")
    if re.search(r"(?:^|[/_.-])(?:private|scratch|truth|answers?|raw|generated|historical-answer)"
                 r"(?:[/_.-]|$)", path, re.I):
        return False
    if parts[0] == "scripts":
        return len(parts) == 2 and path.endswith((".py", ".cjs"))
    if parts[0] == "notes":
        return len(parts) <= 3 and path.endswith(".md")
    if parts[0] == "results":
        return (len(parts) == 3 and path.endswith((".json", ".jsonl", ".md", ".tsv", ".csv"))
                and re.search(r"book|corpus|source|provenance|protocol|freeze|reproduce|resource"
                              r"|registry|input.?pins|seed.?exclusion", parts[-1], re.I))
    return path in {"AGENTS.md", "data/reference_texts/README.md",
                    "data/reference_texts/kalevala_manifest.json"}


def source_terms(meta):
    if meta["id"].startswith("PG:"):
        number = meta["work"]
        identifiers = (rf"\b(?:PG[-_ :]*|(?:ebooks|files|epub)/){number}(?!\d)",
                       rf'"(?:id|ebook|book|book_id|gutenberg_id|work)"\s*:\s*"?{number}(?!\d)',
                       rf'\b{number}\s*,\s*["\']')
    else:
        handle = meta["catalogue"].split("/handle/", 1)[1]
        identifiers = (re.escape(meta["id"]), rf"\b{re.escape(handle)}(?!\d)")
    title = meta["title"].removesuffix(" -- Complete").split(" - ", 1)[0]
    return re.compile("|".join((*identifiers, re.escape(title), meta["raw"]["sha256"],
                                meta["normalized_sha256"])), re.I)


def audit(sources, plants, end):
    revision = git("rev-parse", "origin/main").decode().strip()
    inventory = git("ls-tree", "-rz", "--name-only", revision, "AGENTS.md", "notes",
                    "results", "scripts", "data/reference_texts").decode().split("\0")
    paths = sorted(path for path in inventory if path and public_metadata(path))
    expressions = {meta["id"]: source_terms(meta) for meta in sources}
    needles = {meta["id"]: (meta["title"].split()[0].casefold(), meta["raw"]["sha256"],
                            meta["normalized_sha256"], str(meta.get("work", meta["id"])).casefold(),
                            meta.get("catalogue", "").rsplit("/", 1)[-1])
               for meta in sources}
    hits = {name: [] for name in expressions}
    assert all(p["raw"]["sha256"] != s["raw"]["sha256"]
               and p["normalized_sha256"] != s["normalized_sha256"]
               and not expressions[s["id"]].search(p["title"] + " " + p["catalogue"])
               for p in plants.values() for s in sources)
    for start in range(0, len(paths), 120):
        check_clock(end)
        names = paths[start:start + 120]
        request = "".join(f"{revision}:{p}\n" for p in names).encode()
        batch = git("cat-file", "--batch", input=request)
        offset = 0
        for path in names:
            head = batch.index(b"\n", offset)
            _, kind, size = batch[offset:head].split()
            assert kind == b"blob"
            offset = head + 1 + int(size)
            content = batch[head + 1:offset].decode("utf-8", errors="replace")
            if path.endswith((".json", ".jsonl")):
                content = re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), content, flags=re.I)
            folded = content.casefold()
            for name, expression in expressions.items():
                if any(needle in folded for needle in needles[name]) and (match := expression.search(content)):
                    hits[name].append(dict(path=path, match=match[0]))
            offset += 1
        assert offset == len(batch)
    prior_1648 = str(PRIOR.relative_to(ROOT))
    allowed = {prior_1648, "scripts/ps1648_run.py"}
    unexpected = [hit for rows in hits.values() for hit in rows if hit["path"] not in allowed]
    checkpoint("SOURCE_AUDIT", status="PASS" if not unexpected else "REVIEW",
               revision=revision, prior_records=len(paths), path_list_sha256=sha256(
                   "\n".join(paths).encode()).hexdigest(), matches=hits, unexpected=unexpected,
               sources=sources, plant_edition_ids=sorted(x["id"] for x in plants.values()),
               excluded_candidates={"PG:394": "Cranford occurred in the 1795 fresh plants",
                                    "PG:13976": "Shares a reserved work title with step 1242"})
    if unexpected:
        raise ValueError(unexpected)


def build(end):
    books = {"en": list(english()), "fi": list(finnish())}
    sources = [meta for group in books.values() for _, meta in group]
    assert all(len(group) == 2 for group in books.values())
    audit(sources, read(OUT / "PINS.json")["books"], end)
    models = {}
    for lang, group in books.items():
        check_clock(end)
        path = WORK / f"model_{lang}.ngram.gz"
        train([values for values, _ in group], path)
        model = load_model(path)[4]
        assert model.size == 27**4
        table = WORK / f"order4_{lang}.bin"
        model.astype("<f8", copy=False).tofile(table)
        models[lang] = dict(counts=pin(path), table=pin(table),
                            training_letters=sum(len(values) for values, _ in group))
    checkpoint("MODELS", status="PASS", order=4, log="2", smoothing="Step 1648 alpha 12",
               vrt_archive=pin(ARCHIVE), training_sources=sources, models=models,
               implementation=pin(ROOT / "scripts/ps1648_selector.py"))
