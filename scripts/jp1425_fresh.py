"""Sample two alias-checked books with the generator used by step 1315."""
import ast
import collections
import hashlib
import html
import json
import random
import re
from statistics import median
import subprocess
import unicodedata
import urllib.parse
import urllib.request

from jp1425_packets import answer_path, case_path, render, sha_payload, verify, write_tracker
from jp1425_run import COUNT_CAP, count, published
from jp1425_runtime import OUT, ROOT, WORK, begin, checkpoint, load, pin, timed, write

BOOKS = WORK / "books"
COMMON = ROOT / "scripts/tq1283_common.py"
MODEL = ROOT / "scripts/tq1283_model.py"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
CANDIDATES = {
    "en": (79933, 79937, 79932, 79931),
    "fi": (79310, 79167, 79002, 79081),
}
SEEDS = {"en": 1425043000001, "fi": 1425043000002}
SOURCE_CLASSES = ("SOURCES*", "SOURCE_RESERVATIONS*", "RESERVATIONS*", "NOVELTY*")


def norm(s):
    text = html.unescape(urllib.parse.unquote(str(s)))
    text = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall("[a-z0-9]+", text))


def generator():
    # Load only the original generator definitions and constants. The old
    # module's top-level directory creation and experiment runner are skipped.
    env = dict(ROOT=ROOT, random=random, re=re, unicodedata=unicodedata,
               collections=collections, read=load)
    for path, names in ((COMMON, {"ABC", "L", "NODES", "normalize", "readers",
                                  "inverse", "defect", "legal", "keygen", "encrypt", "decrypt"}),
                        (MODEL, {"Union", "source"})):
        found = {}
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
                found[node.name] = node
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                var = node.targets[0]
                if isinstance(var, ast.Name) and var.id in names:
                    found[var.id] = node
        assert found.keys() == names, path
        exec(compile(ast.Module(body=list(found.values()), type_ignores=[]), str(path), "exec"), env)
    return env


def audit():
    # Restrict discovery to tracked source-provenance metadata. No packet,
    # answer, generated data, or other lane's workspace is an audit input.
    glob_patterns = [f":(glob)results/*/{base}.{ext}"
                     for base in SOURCE_CLASSES for ext in ("json", "jsonl")]
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", *glob_patterns],
                                    cwd=ROOT, timeout=20).decode().split("\0")
    paths = [p for p in paths if p and not re.search(r"(1420|1421)", p)]
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                                       timeout=20).strip()
    values, ids, receipts = set(), set(), []

    def visit(value, field=""):
        if isinstance(value, dict):
            for key, item in value.items():
                if key not in {"files", "metadata", "pins"}:
                    visit(item, key)
        elif isinstance(value, list):
            for item in value:
                visit(item, field)
        elif isinstance(value, str):
            cleaned = re.sub(r"^WS:(?:fi:)?", "", value, flags=re.I)
            values.add(norm(cleaned))
            if "title" in field.lower():
                values.add(norm(cleaned.split(":", 1)[0]))
            ids.update(int(m) for m in re.findall(
                r"(?:gutenberg\.org/(?:ebooks/|etext/|files/|cache/epub/)|\bPG[:_ -]?)(\d+)",
                value, re.I))
            if value.isdigit() and field in {"id", "number", "PG_aliases"}:
                ids.add(int(value))
        elif type(value) is int and field.lower() in {"id", "book", "number", "pg_aliases"}:
            ids.add(value)

    for p in sorted(set(paths)):
        data = (ROOT / p).read_bytes()
        if p.endswith(".jsonl"):
            for line in data.splitlines():
                if line.strip():
                    visit(json.loads(line))
        else:
            visit(json.loads(data))
        receipts.append(dict(path=p, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    stamp = dict(revision=revision, files=receipts)
    write(WORK / "source_audit.json", stamp)
    return values, ids, stamp


def fetch(url, filename):
    path = BOOKS / filename
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Noita puzzle prose sources)"})
        with urllib.request.urlopen(request, timeout=12) as response:
            assert urllib.parse.urlparse(response.geturl()).hostname == "www.gutenberg.org"
            data = response.read(4 * 1024 * 1024 + 1)
        assert len(data) <= 4 * 1024 * 1024
        path.write_bytes(data)
    return path, path.read_text(encoding="utf-8-sig")


def book(lang, known_titles, known_ids, normalize):
    attempts = []
    for number in CANDIDATES[lang]:
        try:
            if number in known_ids:
                raise ValueError("Previously recorded Gutenberg ID")
            url = f"https://www.gutenberg.org/ebooks/{number}"
            metadata_path, metadata = fetch(url, f"PG{number}.html")
            raw_url = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
            raw_path, raw = fetch(raw_url, f"PG{number}.txt")
            start = re.search(r"\*\*\* START OF [^\n]*\*\*\*", raw)
            end = re.search(r"\*\*\* END OF [^\n]*\*\*\*", raw)
            assert start and end, "Missing body markers"
            header = raw[:start.start()]
            title = re.search(r"^Title:[ \t]*(.+)", header, re.M)[1].strip()
            language = re.search(r"^Language:[ \t]*(.+)", header, re.M)[1].strip()
            assert language == {"en": "English", "fi": "Finnish"}[lang], "Wrong language"
            meta = re.search(r'name="title" content="([^"]+)"', metadata)
            titles = {title, re.split(r"\s*:\s*", title, maxsplit=1)[0]}
            if meta:
                titles.add(html.unescape(re.split(r" by ", meta[1], maxsplit=1)[0]))
            uniform = re.search(r'Uniform Title</th>\s*<td[^>]*>(.*?)</td>', metadata, re.S)
            if uniform:
                titles.add(html.unescape(re.sub("<[^>]*>", "", uniform[1])).strip())
            aliases = sorted(set(re.findall(
                r'href="([^"]*(?:wikisource\.org|runeberg\.org)[^"]*)"', metadata, re.I)))
            candidates = {norm(value) for value in [*titles, *aliases]}
            assert candidates.isdisjoint(known_titles), "Previously recorded title or provider alias"
            for alias in aliases:
                short = urllib.parse.urlsplit(html.unescape(alias)).path.rsplit("/", 1)[-1]
                assert norm(short.replace("_", " ")) not in known_titles, "Previously recorded alias title"
            body = raw[start.end():end.start()]
            assert len(normalize(body)) >= 12000, "Short source body"
            body_path = BOOKS / f"PG{number}.body.txt"
            body_path.write_text(body)
            return body, dict(title=title, aliases=aliases, queried_titles=sorted(titles),
                              book_id=number, url=url, raw_url=raw_url, page=pin(metadata_path),
                              raw=pin(raw_path), body=pin(body_path), attempts=attempts)
        except (OSError, ValueError, TypeError, AssertionError) as exc:
            attempts.append(dict(id=number, error=str(exc)))
    raise RuntimeError(f"{lang} public source acquisition failed: {attempts}")


def make():
    BOOKS.mkdir(exist_ok=True)
    env = generator()
    names, ids, stamp = audit()
    sources = {}
    prior_texts = {sha_payload(verify(load(answer_path(case)), load(case_path(case))))
                   for case in ("1315001", "1315004")}
    for lang, anchor in SEEDS.items():
        body, selected = book(lang, names, ids, env["normalize"])
        tag = f"fresh_{lang}"
        for seed in range(anchor, anchor + 20):
            try:
                text, offsets = env["source"](body, seed)
                break
            except AssertionError:
                continue
        else:
            raise RuntimeError(f"No generator draw matched the opening tree for {lang}")
        key, attempts = env["keygen"](seed + 10**13, 43)
        ct = env["encrypt"](text, key, 43)
        assert env["decrypt"](ct, key, 43) == text
        assert all(x != y for row in ct for x, y in zip(row, row[1:]))
        packet = dict(n=43, a=27, language=lang, readers=env["readers"](43),
                      ciphertext=ct,
                      crib=[[x if i < len(row) * 3 // 4 else None for i, x in enumerate(row)]
                            for row in text])
        witness = dict(key, plaintext=text)
        physical = verify(witness, packet)
        assert len(physical) == 1027
        digest = sha_payload(physical)
        assert digest not in prior_texts
        prior_texts.add(digest)
        assert sum(x is not None for row in packet["crib"] for x in row) == 766
        write(case_path(tag), packet)
        write(answer_path(tag), witness)
        sources[lang] = dict(selected, input=pin(case_path(tag)), answer=pin(answer_path(tag)),
                             seed=seed, first_seed=anchor, deck_seed=seed + 10**13,
                             draw_offsets=offsets, key_draws=attempts, text_sha256=digest)
    checkpoint("FRESH_SOURCES", sources=sources, source_metadata_paths=len(stamp["files"]),
               source_audit=pin(WORK / "source_audit.json"), alias_audit_revision=stamp["revision"],
               generator=[pin(p) for p in (COMMON, MODEL, GEOMETRY)])


def measure(revision):
    begin("STAGE3")
    published(revision)
    timed_receipt = timed(
        "fresh_sources", ["/Users/vycdev/eyeloop/venv/bin/python", "-B", __file__, "make"], 240)
    assert timed_receipt["returncode"] == 0 and timed_receipt["watchdog"] is None
    sources = load(OUT / "FRESH_SOURCES.json")["sources"]
    rows = {}
    for lang, spec in sources.items():
        tag = f"fresh_{lang}"
        packet = load(case_path(tag))
        tracker = write_tracker(tag, load(answer_path(tag)))
        path = render(tag, packet, seconds=COUNT_CAP, seed=spec["seed"] % (1 << 32),
                      tracker=tracker)
        data, receipt = count(tag, 43, path)
        assert data["truth_survives"]
        rows[lang] = dict(a=median(r["initial"] for r in data["letters"][1:]),
                          filtered=median(r["retained"] for r in data["letters"][1:]), **receipt)
    checkpoint("STAGE3", status="COMPLETE", rows=rows)


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "make":
        make()
    else:
        measure(sys.argv[1])
