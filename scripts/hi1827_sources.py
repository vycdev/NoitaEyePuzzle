"""Public prose provenance and first-letter weights for the deck experiment."""

from collections import Counter
from hashlib import sha256
import re
import subprocess
from urllib.request import Request, urlopen

from cz1759_sources import normalize
from ft1578_runtime import ROOT, pin

WORK = ROOT / "generated/headerin_1827"
CANDIDATES = {
    "en": (
        (95, "The Prisoner of Zenda", "Anthony Hope"),
        (49851, "Preston Fight", "William Harrison Ainsworth"),
    ),
    "fi": (
        (14161, "Koskenlaskijan morsian", "Väinö Kataja"),
        (71809, "Viimeinen matka", "Konrad Lehtimäki"),
        (74607, "Heinärannan olympialaiset", "Väinö Kataja"),
    ),
}
AUDIT_PATHS = (
    "notes/IDEAS.md",
    "notes/EYE_FACTS.md",
    "data/research-map.json",
    "data/reference_texts/README.md",
    "results/near_class_replication_20261025/SOURCES.json",
    "results/eyelike_1774_20261125/PROTOCOL.json",
    "results/noadj_1775_20261125/PROTOCOL.json",
    "results/driftrule_1810_20261126/SOURCES_FINAL.json",
    "results/firstorder_1826_20261126/FREEZE.json",
    "results/firstorder_1826_20261126/PILOT.json",
)
SECTION = re.compile(r"^\*\*\* *(?:START|END) OF [^\n]+\*\*\*[ \t]*$", re.M)
SENTENCE_END = re.compile(r"""[.!?]+["'”’»)]*\s+""")


def hits(ref, pattern):
    run = subprocess.run(
        ["git", "grep", "--threads=1", "-I", "-i", "-l", "-P", pattern, ref, "--", *AUDIT_PATHS],
        cwd=ROOT, capture_output=True, text=True, timeout=30, check=False,
    )
    if run.returncode not in (0, 1):
        raise RuntimeError(run.stderr)
    return run.stdout.splitlines()


def read_prose(path, number, title, language):
    raw = path.read_text(encoding="utf-8-sig")
    markers = list(SECTION.finditer(raw))
    assert len(markers) == 2 and "START OF" in markers[0][0] and "END OF" in markers[1][0]
    header = raw[:markers[0].start()]
    body = raw[markers[0].end():markers[1].start()]
    actual = re.search(r"^Language:\s*(\w+)", header, re.M)
    if actual:
        assert actual[1].casefold() == {"en": "english", "fi": "finnish"}[language]
        assert re.search(rf"eBook\s*#?{number}\b", header, re.I)
    else:
        # The lean mirror editions omit metadata. The catalog supplies the language.
        assert all(f"EBOOK {number} ***" in marker[0] or normalize(title) in normalize(marker[0])
                   for marker in markers)
    middle = body[len(body) // 4:3 * len(body) // 4]
    prose = normalize(middle)
    sentences = map(normalize, SENTENCE_END.split(middle)[1:])
    starts = Counter(sentence[0] for sentence in sentences if sentence)
    assert len(prose) >= 25000 and len(starts) >= 9
    hashes = [sha256(payload).hexdigest() for payload in (body.strip().encode(), normalize(body).encode())]
    return prose, starts, hashes


def choose(ref, tick):
    selected, rejected = {}, []
    for language, candidates in CANDIDATES.items():
        selected[language] = []
        for number, title, author in candidates:
            tick()
            title_pattern = r"[^\p{L}\p{N}]+".join(re.escape(word) for word in title.split())
            number_pattern = (
                rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
                rf'|"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?)'
                rf'{number}\b'
            )
            prior = hits(ref, f"{title_pattern}|{number_pattern}")
            if prior:
                rejected.append(dict(number=number, title=title, hits=prior))
                continue
            path = WORK / f"pg{number}.txt"
            digits = "/".join(str(number)[:-1])
            url = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}-0.txt"
            if not path.exists():
                with urlopen(Request(url, headers={"User-Agent": "Public prose for Noita practice"}),
                             timeout=20) as response:
                    payload = response.read(4_000_001)
                assert 1000 < len(payload) <= 4_000_000
                path.write_bytes(payload)
            prose, starts, hashes = read_prose(path, number, title, language)
            raw = pin(path)
            prior = hits(ref, "|".join([raw["sha256"], *hashes]))
            if prior:
                rejected.append(dict(number=number, title=title, hits=prior))
                continue
            selected[language].append(dict(number=number, title=title, author=author, language=language,
                                           edition=f"https://www.gutenberg.org/ebooks/{number}", url=url,
                                           raw=raw, body_digests=hashes,
                                           middle_characters=len(prose), sentence_initials=dict(starts)))
            if len(selected[language]) == 2:
                break
        assert len(selected[language]) == 2, (language, rejected)
    return dict(books=selected, checked_ref=ref, checked_paths=list(AUDIT_PATHS), rejected=rejected)


def load_sources(audit):
    books = {}
    for language, specs in audit["books"].items():
        books[language] = []
        for spec in specs:
            path = ROOT / spec["raw"]["path"]
            assert pin(path) == spec["raw"]
            prose, starts, hashes = read_prose(path, spec["number"], spec["title"], language)
            assert hashes == spec["body_digests"] and starts == spec["sentence_initials"]
            tokens = [ord(letter) - ord("a") if letter != " " else 26 for letter in prose]
            books[language].append((tokens, tuple(starts.get(chr(97 + i), 0) for i in range(26))))
    return books
