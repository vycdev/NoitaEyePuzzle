"""Reserve and draw two new public-text W4 development cases after the freeze."""
import ast
import collections
import hashlib
import itertools
import random
import re
import unicodedata
import urllib.request

import wi1418_run as indexed
from lb1394_common import LENGTHS, ROOT, load, pin, write

BOOKS = {
    "en2": (17784, "English", ("The Story of Bawn", "Story of Bawn"),
            ("Katharine Tynan", "Tynan, Katharine", "Katharine Tynan Hinkson", "Katharine Hinkson")),
    "fi2": (79187, "Finnish", ("Hellettä", "Helletta"),
            ("Santeri Ivalo", "Ivalo, Santeri", "Santeri Ingman", "Ingman, Santeri")),
}
REGISTERS = (
    "results/heavymove_1321_20261111/RESERVATIONS.json",
    "results/tcladder_1283_20261110/RESERVATIONS.json",
    "results/tcladder_1283_20261110/v2/RESERVATIONS.json",
    "results/tcladder_1283_20261110/SOURCES.json",
    "results/tcladder_1283_20261110/v2/SOURCES.json",
    "results/tcladder_1283_20261110/LM.json",
    "results/tcladder_1283_20261110/v2/LM.json",
    "results/w4exact_1414_20261118/PLANT_FREEZE.json",
    "results/freshgate716_1389_20261117/USED_WORKS.json",
    "notes/W4EXACT_20261118.md",
    "notes/W4INDEX_20261118.md",
    "notes/IDEAS.md",
)
GENERATOR = (
    "scripts/tq1283_common.py",
    "scripts/tq1283_model.py",
    "scripts/hw1321_run.py",
    "results/eyegeom_1279_20261110/EYE_GEOMETRY.json",
)


def normalized(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", text))


def normalize_for_draw(text):
    clean = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z]+", clean))


def body_hash(text):
    return hashlib.sha256(normalize_for_draw(text).encode()).hexdigest()


def audit_aliases(book, registries):
    pg, _, titles, people = book
    aliases = [normalized(name) for name in (*titles, *people)]
    id_pattern = re.compile(rf"(?<![0-9a-f]){pg}(?![0-9a-f])", re.I)
    matches = []
    for path, raw in registries.items():
        text = f" {normalized(raw)} "
        hits = [name for name in aliases if f" {name} " in text]
        if id_pattern.search(raw):
            hits.append(f"PG:{pg}")
        if hits:
            matches.append(dict(register=path, aliases=hits))
    return matches


def fetch_book(work, case, book):
    pg, language, titles, authors = book
    url_base = "https://www.gutenberg.org"
    mirror = "/".join(str(pg)[:-1])
    routes = (url_base + f"/cache/epub/{pg}/pg{pg}.txt",
              url_base + f"/ebooks/{pg}.txt.utf-8",
              url_base + f"/files/{pg}/{pg}-0.txt",
              f"https://gutenberg.pglaf.org/{mirror}/{pg}/{pg}-0.txt")
    errors = []
    for url in routes:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as response:
                raw = response.read(4_000_001)
            assert 1000 < len(raw) <= 4_000_000, "Unexpected text length"
            text = raw.decode("utf-8-sig").replace("\r\n", "\n")
            start, end = [re.search(r"^\*\*\*\s*" + term +
                                    r" OF [^\n]+\*\*\*\s*$", text, re.I | re.M)
                          for term in ("START", "END")]
            assert start and end and start.end() < end.start(), "Missing edition bounds"
            header = text[:start.start()]
            marker = normalized(start.group())
            assert any(normalized(t) in marker for t in titles) or marker.endswith(f"ebook {pg}")
            for field, choices in (("Title", titles), ("Author", authors), ("Language", (language,))):
                value = re.search(r"^" + field + r":[ \t]*(.+)$", header, re.I | re.M)
                if value:
                    assert any(normalized(name) in normalized(value.group(1)) for name in choices), field
            body = text[start.end():end.start()].strip()
            assert len(normalize_for_draw(body)) > 1600
            raw_path, body_path = (work / "sources" / (case + suffix) for suffix in (".txt", ".body.txt"))
            raw_path.write_bytes(raw)
            body_path.write_text(body + "\n")
            return dict(id=f"PG:{pg}", language=language, title=titles[0], author=authors[0],
                        catalog=url_base+f"/ebooks/{pg}", fetch=url, title_aliases=titles,
                        author_aliases=authors, raw=pin(raw_path), body=pin(body_path),
                        normalized_body_sha256=body_hash(body), prior_fetch_errors=errors)
        except (AssertionError, OSError, UnicodeError) as exc:
            errors.append([url, str(exc)])
    raise RuntimeError(f"Could not validate PG:{pg}: {errors}")


def local_definitions(filename, names, namespace):
    source = ROOT / "scripts" / filename
    nodes = [node for node in ast.parse(source.read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"), namespace)


def generate(work, binary, policy, checkpoint, run):
    (work / "sources").mkdir(exist_ok=True)
    registries = {path: (ROOT / path).read_text() for path in REGISTERS}
    reservations = {}
    for case, book in BOOKS.items():
        matches = audit_aliases(book, registries)
        assert not matches, f"{case} source aliases already present: {matches}"
        edition = fetch_book(work, case, book)
        hashes = [edition[k]["sha256"] for k in ("raw", "body")] + [edition["normalized_body_sha256"]]
        assert all(h not in raw for raw in registries.values() for h in hashes)
        reservations[case] = edition
    assert len({entry["normalized_body_sha256"] for entry in reservations.values()}) == len(BOOKS)
    checkpoint("OPTIONAL_RESERVATIONS", sources=reservations, generator_pins=[pin(ROOT / p) for p in GENERATOR],
               checked_registries=[pin(ROOT / p) for p in REGISTERS], policy=policy)

    catalogue = work / "catalogue29.txt"
    run([("optional_catalogue", [binary, "--list-w4", 29, catalogue], 30)])
    prior = load(ROOT / "results/w4index_1418_20261118/STAGE0.json")["catalogue"]
    assert pin(catalogue)["sha256"] == prior["sha256"]
    moves = [tuple(map(int, line.split())) for line in catalogue.read_text().splitlines()]
    assert len(moves) == 221474
    model = dict(ABC="abcdefghijklmnopqrstuvwxyz ", L=LENGTHS, ROOT=ROOT, read=load,
                 NODES=[(2, [(0,1,2), (3,4,5,6,7,8)]),
                        (5, [(3,), (4,6,7,8), (5,)]), (9, [(4,), (6,7,8)]),
                        (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])],
                 random=random, collections=collections, re=re, unicodedata=unicodedata)
    local_definitions("tq1283_common.py", ("normalize", "readers", "encrypt", "decrypt",
                                          "defect", "inverse"), model)
    local_definitions("tq1283_model.py", ("Union", "source"), model)
    receipts = {}
    for case, edition in reservations.items():
        body = (ROOT / edition["body"]["path"]).read_text()
        rejected = []
        readers = model["readers"](29)
        start = policy["source_seeds"][case]
        for seed in range(start, start+32):
            rng = random.Random(seed+policy["key_seed_offset"])
            key_rows, tries = [list(range(29))], [1]
            for reader in readers[1:]:
                attempts = 0
                while True:
                    attempts += 1
                    candidate = moves[rng.randrange(len(moves))]
                    if all((candidate[r]+1) % 29 != reader for r in readers):
                        break
                key_rows.append(list(candidate))
                tries.append(attempts)
            q = list(range(29))
            rng.shuffle(q)
            key = dict(q=q, T=key_rows)
            try:
                assert sum(model["defect"](row) % 2 for row in key_rows) >= 8, "W4 key parity check"
                text, offsets = model["source"](body, seed)
            except AssertionError as exc:
                rejected.append(dict(seed=seed, check=str(exc)))
                continue
            break
        else:
            raise RuntimeError(f"{case} did not meet the frozen generator assertions in 32 seeds")
        ciphertext = model["encrypt"](text, key, 29)
        packet = dict(n=29, a=27, readers=readers, ciphertext=ciphertext, language=case[:2],
                      crib=[[x if i < len(msg)//2 else None for i, x in enumerate(msg)] for msg in text])
        truth = dict(plaintext=text, **key)
        assert list(map(len, text)) == list(LENGTHS)
        assert sum(x is not None for x in itertools.chain.from_iterable(packet["crib"])) == 511
        assert model["decrypt"](ciphertext, key, 29) == text
        assert len(indexed.physical(truth, packet)) == 1027
        assert all(left != right for msg in ciphertext for left, right in zip(msg, msg[1:]))
        ip, ans = (work / "inputs" / (case + suffix) for suffix in ("_50.json", ".truth.json"))
        write(ip, packet)
        write(ans, truth)
        receipts[case] = dict(reservation=edition["id"], source_seed=seed,
                              key_seed=seed+policy["key_seed_offset"], source_offsets=offsets,
                              rejections=rejected, key_attempts=tries, packet=pin(ip), answer=pin(ans))
    checkpoint("OPTIONAL_INPUTS", cases=receipts, catalogue=pin(catalogue), known_characters=511)
