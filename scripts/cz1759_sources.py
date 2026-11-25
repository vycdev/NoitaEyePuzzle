"""Choose fresh public prose against the committed source reservations."""

from hashlib import sha256
import re
import subprocess
import unicodedata
from urllib.request import Request, urlopen

from ft1578_runtime import ROOT, pin

CANDIDATES = {
    "en": (
        (79726, "The house of the Falcon", "Harold Lamb"),
        (79694, "Bad girl", "Viña Delmar"),
        (79525, "The flapper wife", "Beatrice Burton"),
        (79731, "On the edge of a moor", "Amy Le Feuvre"),
        (78661, "Heather's mistress", "Amy Le Feuvre"),
        (77377, "Eva's apples", "William Alexander Gerhardie"),
        (75548, "A time of terror", "Douglas Morey Ford"),
    ),
    "fi": (
        (79953, "Rocambole (1/3)", "Ponson du Terrail"),
        (76577, "Maailman toinen puoli", "Heikki Välisalmi"),
        (75090, "Heräävä heimo", "Vilho Helanen"),
        (67565, "Palkkapiian päiväkirja", "Ain’Elisabet Pennanen"),
        (79956, "Setä Samulin ylioppilaana", "Margit Borg"),
        (79949, "Lumimyrskyssä", "Adolf Schmitthenner"),
        (79898, "Jumalten ja ihmisten suosikit", "Elsa Soini"),
        (79900, "Syntipukki", "Johannes Agapetus Törngren"),
        (79728, "Maan suola", "Väinö Kolkkala"),
        (79310, "Lyyli Länsisuomalainen kyläkertomus", "Väinö Kolkkala"),
        (79287, "Korpi ja puutarha", "Joel Lehtonen"),
        (79289, "Sirkus ja pyhimys", "Joel Lehtonen"),
        (75595, "Raakaleenkorjuu", "Sheila Kaye-Smith"),
    ),
}
RECEIPTS = (
    "notes/IDEAS.md", "data/reference_texts/README.md",
    *(f":(glob)results/*/*{word}*.{ext}" for word in
      ("SOURCE", "Source", "RESERV", "Reserv", "BOOK", "PROVENANCE",
       "FREEZE", "PROTOCOL", "PANEL", "COMMITMENT")
      for ext in ("json", "md", "jsonl")),
    ":(exclude,glob)results/jointpair_1746*/**",
    ":(exclude,glob)results/wholetextlong_1700*/**",
    ":(exclude,glob)results/*long*/**",
    ":(exclude,glob)results/*/*PRIVATE*",
    ":(exclude,glob)results/*/*ANSWER*",
    ":(exclude,glob)results/*/*REQUEST*",
    # These derived sets include numbers extracted from administrative fields.
    # Their underlying source receipts stay in scope.
    ":(exclude)results/marathon112_1239_20261110/RESERVED_SET1239.json",
    ":(exclude)results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json",
    ":(exclude)results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json",
)
POINTER = "https://www.gutenberg.org"


def normalize(text):
    decomposed = unicodedata.normalize("NFKD", text.lower())
    bare = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub("[^a-z]+", " ", bare).strip()


def reservation_hits(ref, expressions):
    command = ["git", "grep", "--threads=1", "-I", "-i", "-l", "-P",
               "|".join(expressions), ref, "--", *RECEIPTS]
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=60)
    if run.returncode not in (0, 1):
        raise RuntimeError(run.stderr)
    return run.stdout.splitlines()


def select(directory, ref):
    directory.mkdir(exist_ok=True)
    books, discarded = {}, []
    for lang, candidates in CANDIDATES.items():
        count = 0
        for number, title, author in candidates:
            tokens = re.findall(r"[^\W_]+", title.lower())
            title_pattern = r"[^\p{L}\p{N}]+".join(map(re.escape, tokens))
            identity_pattern = (
                rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:epub|ebooks|files|etext)/'
                rf'|"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?)'
                rf'{number}\b'
            )
            hits = reservation_hits(ref, [title_pattern, identity_pattern])
            if hits:
                discarded.append(dict(id=number, title=title, matches=hits))
                continue
            digits = "/".join(str(number)[:-1])
            url = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}-0.txt"
            raw_path = directory / f"pg{number}.txt"
            if not raw_path.exists():
                with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                             timeout=25) as response:
                    raw = response.read(4_000_001)
                assert 1000 < len(raw) <= 4_000_000
                raw_path.write_bytes(raw)
            raw = raw_path.read_text(encoding="utf-8-sig")
            header, body, _ = re.split(r"^\*\*\* (?:START|END) OF .+\*\*\*\s*$",
                                        raw, maxsplit=2, flags=re.M)
            language = re.search(r"^Language:\s*(\w+)", header, re.M)
            if language:
                assert language[1] == dict(en="English", fi="Finnish")[lang]
            else:
                assert f"EBOOK {number} ***" in raw[:200]
            plain = normalize(body)
            if len(plain) < 25000:
                discarded.append(dict(id=number, title=title, normalized_chars=len(plain)))
                continue
            hashes = [sha256(value).hexdigest() for value in
                      (raw_path.read_bytes(), body.strip().encode(), plain.encode())]
            hits = reservation_hits(ref, hashes)
            if hits:
                discarded.append(dict(id=number, title=title, matches=hits))
                continue
            label = f"{lang}{count}"
            books[label] = dict(id=number, title=title, author=author, language=lang,
                                edition=f"{POINTER}/ebooks/{number}", url=url, raw=pin(raw_path),
                                normalized_sha256=hashes[-1], normalized_chars=len(plain))
            count += 1
            if count == 2:
                break
        assert count == 2, (lang, discarded)
    return dict(origin=ref, books=books, discarded=discarded,
                checked="Committed source metadata: ebook number, title, raw and body digests",
                excluded="Prohibited job folders, requests and answers")


def read_body(spec):
    raw = (ROOT / spec["raw"]["path"]).read_text(encoding="utf-8-sig")
    _, body, _ = re.split(r"^\*\*\* (?:START|END) OF .+\*\*\*\s*$",
                           raw, maxsplit=2, flags=re.M)
    text = normalize(body)
    assert sha256(text.encode()).hexdigest() == spec["normalized_sha256"]
    return text
