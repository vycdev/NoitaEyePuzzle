"""Audit and pin public prose for the value-ordered Noita puzzle screen."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess

from cz1759_sources import normalize
from fd1847_setup import ROOT, git, pin
from ls1748_data import encode

CANDIDATES = (
    ("en", 4305, "The Unclassed"),
    ("en", 1685, "The Mystery of the Yellow Room"),
    ("fi", 72684, "Kesäyö"),
    ("fi", 60478, "Toisen oma"),
    ("fi", 74697, "Nälkätalvena"),
    ("fi", 72652, "Tullikavaltajia"),
    ("fi", 50748, "Kulmuja"),
    ("fi", 52922, "Elämän loppuessa"),
)
BASE = "96cd048aa955eb40df458df2dbb6186e35a0495d"
OUT = Path("results/valuedeck_1852_20261126")
TEMP = OUT / "generated"
EXCLUDED = re.compile(r"private|answer|truth|peel6_1851|pl1851_|retrefute_1849|rr1849_", re.I)
META = re.compile(
    r"(?:[A-Z0-9]+_)?(?:SOURCE|BOOK|CORPORA|SEED|FREEZE|ROSTER|PROTOCOL|COMMITMENT|"
    r"GENERATED_MANIFEST|BULK_MANIFEST|FRESHNESS|PROVENANCE)[A-Z_0-9]*\.(?:json|md)"
)
META_STEMS = (
    "SOURCE", "BOOK", "CORPORA", "SEED", "FREEZE", "ROSTER", "PROTOCOL", "COMMITMENT",
    "GENERATED_MANIFEST", "BULK_MANIFEST", "FRESHNESS", "PROVENANCE",
)
MARKER = re.compile(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$", re.M)


def book_text(raw):
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    text = text.replace("\r\n", "\n")
    front, body, _ = MARKER.split(text, maxsplit=2)
    return front, normalize(body)


def corpus(body):
    tokens = encode(body, 27)
    return tokens[len(tokens) // 4:3 * len(tokens) // 4]


def download(candidates):
    books = {}
    for lang, number, title in candidates:
        partition = "/".join(str(number)[:-1])
        stem = f"https://mirror.csclub.uwaterloo.ca/gutenberg/{partition}/{number}/{number}"
        suffix = "" if number == 4305 else "-0"
        url = f"{stem}{suffix}.txt"
        path = TEMP / f"vd1852_pg{number}.txt"
        if not path.is_file():
            subprocess.run(["curl", "-fLsS", "--connect-timeout", "15", "--max-time", "45",
                            "--retry", "1", "-o", str(path), url], cwd=ROOT, check=True)
        front, body = book_text(path.read_bytes())
        language = {"en": "English", "fi": "Finnish"}[lang]
        declared = re.search(r"^Language:\s*(\w+)", front, re.M | re.I)
        assert not declared or declared[1].casefold() == language.casefold(), number
        assert normalize(title) in normalize(front) + " " + body[:1200], number
        assert len(corpus(body)) >= 10_000, number
        books[number] = dict(id=number, language=lang, title=title,
                             url=url, catalog=f"https://www.gutenberg.org/ebooks/{number}",
                             raw=pin(path), normalized_sha256=sha256(body.encode()).hexdigest(),
                             middle_half_tokens=len(corpus(body)))
    return books


def audit(books, check):
    """Check the prior ledger, research notes and named public source metadata."""
    selectors = ["data/research-map.json", "notes/*.md", "scripts/*.py", "scripts/*.md"]
    selectors += [f"data/reference_texts/*.{ext}" for ext in ("json", "md")]
    selectors += [f"results/*/*{stem}*.{ext}" for stem in META_STEMS for ext in ("json", "md")]
    exclusions = ["**/*private*", "**/*answer*", "**/*truth*", "**/*peel6_1851*",
                  "**/*pl1851_*", "**/*retrefute_1849*", "**/*rr1849_*"]
    paths = git("grep", "--threads=1", "-z", "-l", "-I", "-F", "-e", "", BASE, "--",
                *(f":(top,glob){pattern}" for pattern in selectors),
                *(f":(top,glob,icase,exclude){pattern}" for pattern in exclusions))
    allowlist = [entry.split(":", 1)[1] for entry in paths.decode().split("\0") if entry]
    allowlist = sorted(path for path in allowlist if not path.startswith("results/")
                       or META.fullmatch(Path(path).name))
    assert all(not EXCLUDED.search(path) for path in allowlist)
    patterns = {}
    prefilters = {}
    for number, spec in books.items():
        title = re.escape(spec["title"])
        raw_hash = spec["raw"]["sha256"]
        normalized = spec["normalized_sha256"]
        patterns[number] = re.compile(
            (rf'(?:\bpg|/ebooks/|/epub/|/files/|\bgutenberg[ /#:]*){number}(?!\d)'
             rf'|"(?:book|id|gutenberg_id|book_id|pg)"\s*:\s*"?{number}(?!\d)'
             rf'|\b{title}\b|{raw_hash}|{normalized}').encode(), re.I
        )
        prefilters[number] = (str(number).encode(), spec["title"].encode().lower(),
                              raw_hash.encode(), normalized.encode())
    hits = {i: [] for i in books}
    manifest = TEMP / "vd1852_scoped_source_allowlist.txt"
    manifest.write_text("".join(f"{BASE}:{name}\n" for name in allowlist))
    audit_bytes = 0
    with manifest.open("rb") as source, subprocess.Popen(
            ["git", "-c", "pack.threads=1", "cat-file", "--batch"], cwd=ROOT,
            stdin=source, stdout=subprocess.PIPE) as proc:
        try:
            for name in allowlist:
                check()
                header = proc.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (name, header)
                size = int(header[2])
                data = proc.stdout.read(size)
                assert len(data) == size and proc.stdout.read(1) == b"\n"
                audit_bytes += size
                lowered = data.lower()
                for number, pattern in patterns.items():
                    if not any(needle in lowered for needle in prefilters[number]):
                        continue
                    for match in pattern.finditer(data):
                        lo = max(0, match.start() - 80)
                        hi = min(len(data), match.end() + 80)
                        hits[number].append(dict(path=name, matched=match.group().decode(),
                                                 context=data[lo:hi].decode(errors="replace")))
        finally:
            proc.stdout.close()
        assert proc.wait(timeout=10) == 0
    return dict(revision=BASE, metadata_paths=len(allowlist), audit_bytes=audit_bytes,
                allowlist=pin(manifest), hits=hits,
                scope="Checked exact prior tracked paths for edition ID, title and raw or normalized hash. "
                      "Unpublished corpus provenance cannot be audited from tracked records.")
