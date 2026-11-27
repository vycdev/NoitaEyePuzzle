"""Build synthetic separator puzzle panels and independent round-trip controls."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from secrets import randbits
from subprocess import PIPE, STDOUT, Popen, run
import sys
from time import process_time
from urllib.request import urlopen

from ft1578_runtime import ROOT, awake, pin, read, utc, write

WORK = ROOT / "generated/sepsolve_1942"
OUT = ROOT / "results/sepsolve_1942_20261127"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
CATALOGUE = ROOT / "generated/sealff600_1934/sources/GUTINDEX.ALL"
BASE = "3811b102d"
TRAINING = {
    "en": (1400, "results/near_class_replication_20261025/generated/sources/pg1400.txt"),
    "fi": (11940, "results/near_class_replication_20261025/generated/sources/pg11940.txt"),
}
TAGS = {"D1": "fi", "D2": "en", "T1": "fi", "T2": "fi", "T3": "en", "T4": "en"}
RESERVATIONS = (
    "results/starprop_1083_20261105/RESERVATIONS1083.json",
    "results/starprop_1083_20261105/SOURCE_USAGE1083.json",
    "results/sealff600_1934_20261127/SOURCES_INITIAL.json",
    "results/sealff600_1934_20261127/SOURCES.json",
    "results/prefixfresh_1937_20261127/SOURCES.json",
    "results/sealff600b_1938_20261127/SOURCES.json",
)
# As in step 1873, ignore numeric indexes that fold unrelated fields into an
# edition census. Their underlying use and reservation records stay in scope.
DERIVED_NUMBER_INDEXES = {
    "results/marathon112_1239_20261110/RESERVED_SET1239.json",
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json",
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json",
}
SOURCE_PATH = re.compile(r"source|book|corpus|reserv|catalog|protocol|freeze|manifest|provenance|usage", re.I)
EXCLUDED = re.compile(
    r"private|recoverafter_1941|ra1941_|(?:^|[/_.-])(?:raw|scratch|answers?|truth|vault|evaluator|generated)(?:[/_.-]|$)",
    re.I,
)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
N, A, SPACE = 83, 27, 26
IDENTITY = list(range(N))


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_start"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status"), f"{elapsed:.1f}s", flush=True)
    return row


def begin(name, allowance):
    current = awake()
    start = read(OUT / "START.json")["awake_start"]
    previous = read(OUT / f"{name}_START.json")
    if previous:
        if current >= previous["deadline_awake"]:
            raise TimeoutError(f"{name} awake deadline")
        return previous["deadline_awake"]
    end = min(start + 14400 - 120, start + 1800 if name == "STAGE0" else current + allowance)
    if current >= end:
        raise TimeoutError(f"{name} awake deadline")
    checkpoint(f"{name}_START", status="RUNNING", deadline_awake=end, stage_cap=allowance)
    return end


def git(*args):
    return run(["git", "-c", "pack.threads=1", *args], cwd=ROOT, stdout=PIPE,
               check=True, timeout=90).stdout


def catalogue_candidates(reserved):
    """Use a pinned local copy of the public catalogue, with reproducible ordering."""
    catalog = CATALOGUE.read_text(encoding="utf-8-sig")
    candidates = {"fi": [], "en": []}
    for record in catalog.split("\n\n"):
        lines = record.strip().splitlines()
        if not lines:
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", lines[0])
        if not match:
            continue
        title, author, number = match[1], match[2], int(match[3])
        language = re.search(r"\[Language: ([^\]]+)\]", record)
        lang = {"Finnish": "fi", "English": "en"}.get(language[1] if language else "English")
        if (lang is None or number in reserved or not 20000 <= number <= 80000
                or len(title) < 10 or len(title.split()) < 2
                or re.search(r"näytelmä|runous|runoelma|farssi|lyriikka|poems|plays|\(\d+/\d+\)|vol\.", title, re.I)):
            continue
        candidates[lang].append(dict(id=number, title=title, author=author, language=lang))
    for lang, rows in candidates.items():
        rows.sort(key=lambda book: sha256(f"1942/public/{book['id']}".encode()).digest())
        candidates[lang] = rows[:90]
    return candidates


def provenance_paths(revision):
    names = git("ls-tree", "-r", "--name-only", revision, "--",
                "notes", "results", "scripts", "data/reference_texts").decode().splitlines()
    return [p for p in names if p not in DERIVED_NUMBER_INDEXES and not EXCLUDED.search(p) and (
        p.startswith("notes/") and p.endswith(".md")
        or p.startswith("scripts/") and p.endswith(".py")
        or p.startswith("results/") and p.count("/") == 2
        and p.endswith((".md", ".json", ".jsonl")) and SOURCE_PATH.search(Path(p).name)
        or p in ("data/reference_texts/README.md", *RESERVATIONS)
    )]


def audit(revision, paths, books, deadline):
    """Stream the allowlisted public provenance and check IDs, titles and digests."""
    terms = {}
    by_id = {book["id"] for book in books}
    ids = "|".join(map(str, sorted(by_id)))
    identity = re.compile(
        rf'(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|/(?:ebooks|epub|files|etext)/'
        rf'|"(?:(?:source_|book_|gutenberg_)?id|book|edition|ebook|work)"\s*:\s*"?'
        rf'|(?<!\w)\(\s*)({ids})(?!\d)'
    )
    for book in books:
        words = (book["title"].casefold(), book.get("raw", {}).get("sha256"), book.get("body_sha256"))
        for term in filter(None, words):
            terms.setdefault(term, set()).add(book["id"])
    escaped = re.compile(r"\\u([0-9a-f]{4})")
    hits = {n: [] for n in by_id}
    request = WORK / "tmp/provenance-request.txt"
    request.write_text("".join(f"{revision}:{path}\n" for path in paths))
    with request.open("rb") as stream, Popen(
        ["git", "-c", "pack.threads=1", "cat-file", "--batch"], cwd=ROOT, stdin=stream, stdout=PIPE,
    ) as child:
        try:
            for path in paths:
                if awake() >= deadline:
                    raise TimeoutError("Provenance audit awake limit")
                _, kind, count = child.stdout.readline().split()
                assert kind == b"blob"
                data = child.stdout.read(int(count)).decode("utf-8", "replace").casefold()
                assert child.stdout.read(1) == b"\n"
                if "\\u" in data:
                    data = escaped.sub(lambda m: chr(int(m[1], 16)), data).casefold()
                found = {int(n) for n in identity.findall(data)}
                for term, editions in terms.items():
                    if term in data:
                        found.update(editions)
                for number in found:
                    hits[number].append(path)
        except BaseException:
            child.terminate()
            raise
        assert child.wait() == 0
    return hits


def numbers(value):
    if isinstance(value, dict):
        for name, child in value.items():
            if name in ("id", "book_id", "edition_id") and isinstance(child, int):
                yield child
            elif name in ("used_ids", "excluded_lane1_editions"):
                yield from (n for n in child if isinstance(n, int))
            else:
                yield from numbers(child)
    elif isinstance(value, list):
        for child in value:
            yield from numbers(child)


def fetch(book):
    from nj1775_run import mirror, parse_body

    number, title = book["id"], book["title"]
    expected = {"en": "English", "fi": "Finnish"}[book["language"]]
    path = WORK / "sources" / f"pg{number}.txt"
    urls = (mirror(number), mirror(number).replace("-0.txt", ".txt"),
            f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt")
    failures = []
    for url in urls:
        try:
            if path.exists():
                raw = path.read_bytes()
            else:
                with urlopen(url, timeout=8) as stream:
                    raw = stream.read(4_000_001)
            assert 1000 < len(raw) <= 4_000_000
            source = raw.decode("utf-8-sig")
            _, body = parse_body(source)
            front = source[:6000]
            declared = re.search(r"^Language:\s*([a-z]+)", front, re.M | re.I)
            assert declared is None or declared[1].casefold() == expected.casefold()
            clean = lambda value: re.sub(r"[^\w]+", "", value.casefold())
            assert clean(title) in clean(front) or re.search(rf"\b{number}\b", front)
            assert len(body) >= 25000
        except (OSError, AssertionError, ValueError) as error:
            failures.append(f"{url}: {error!r}")
        else:
            if not path.exists():
                path.write_bytes(raw)
            return book | dict(url=url, raw=pin(path),
                               body_sha256=sha256(body.encode()).hexdigest(), chars=len(body)), body
    raise OSError("; ".join(failures))


def sources(deadline):
    revision = git("rev-parse", "origin/main").decode().strip()
    paths = provenance_paths(revision)
    explicit = {p: git("show", f"{revision}:{p}") for p in RESERVATIONS}
    reservation_records = {name: json.loads(payload) for name, payload in explicit.items()}
    reserved = set().union(*(set(numbers(record)) for record in reservation_records.values()))
    reserved.update(n for n, _ in TRAINING.values())
    # The 1083 index lists most Finnish Gutenberg editions. Its separate
    # usage ledger and the 1934/1937/1938 source commitments exclude real allocations.
    index = RESERVATIONS[0]
    catalogue_only = set(reservation_records[index]["finnish_reserved_ids"]) - reserved

    def use_hits(edition, matches):
        return [p for p in matches if p != index or edition not in catalogue_only]

    candidates = catalogue_candidates(reserved)
    hits = audit(revision, paths, [b for group in candidates.values() for b in group], deadline)
    print("Origin title/ID screen", {lang: sum(not use_hits(b["id"], hits[b["id"]]) for b in rows)
                                    for lang, rows in candidates.items()}, flush=True)
    selected, bodies, rejected = {}, {}, {}
    for lang, candidates_for_language in candidates.items():
        accepted = []
        pool = iter(candidates_for_language)
        while len(accepted) < 3:
            trial = []
            while len(trial) < 3 - len(accepted):
                if awake() >= deadline:
                    raise TimeoutError("Intake expired during public book selection")
                try:
                    book = next(pool)
                except StopIteration as error:
                    raise RuntimeError(f"Public catalogue exhausted for {lang}") from error
                if use_hits(book["id"], hits[book["id"]]):
                    continue
                try:
                    trial.append(fetch(book))
                except OSError as error:
                    rejected[book["id"]] = str(error)
                    print(f"Edition {book['id']} unavailable: {error}", flush=True)
            final_hits = audit(revision, paths, [meta for meta, _ in trial], deadline)
            for meta, body in trial:
                matches = use_hits(meta["id"], final_hits[meta["id"]])
                if matches:
                    rejected[meta["id"]] = matches
                elif meta["author"].casefold() not in {m["author"].casefold() for m in accepted}:
                    accepted.append(meta)
                    bodies[meta["id"]] = body
        selected.update(zip((tag for tag in TAGS if TAGS[tag] == lang), accepted, strict=True))
    assert len({b["body_sha256"] for b in selected.values()}) == 6
    checkpoint("SOURCES", status="RESERVED", selected=selected, origin=revision,
               catalogue=pin(CATALOGUE), provenance_paths=len(paths),
               provenance_path_digest=sha256("\n".join(paths).encode()).hexdigest(),
               reservations={name: sha256(raw).hexdigest() for name, raw in explicit.items()},
               reserved_editions=len(reserved), bare_1083_catalogue_entries=len(catalogue_only),
               excluded_numeric_indexes=sorted(DERIVED_NUMBER_INDEXES),
               selected_actual_use_hits={book["id"]: [] for book in selected.values()},
               initial_matches={n: p for n, p in hits.items() if p},
               rejected=rejected, training={lang: {"id": number, "raw": pin(ROOT / path)}
                                           for lang, (number, path) in TRAINING.items()})
    return selected, bodies


def derive(master, label):
    return int.from_bytes(sha256(f"ss1942/{master}/{label}".encode()).digest()[:16], "big")


def frozen_key(law, bank_seed, move_seed):
    """The Separator and L1249 branches of the pushed 1941 Python generator."""
    from el1774_model import proposal
    from nj1775_model import bank

    sites = list(bank("no-adjacent", bank_seed))
    rng = Random(move_seed)
    reset = rng.sample(range(N), N)
    if law == "L1249":
        rows = [proposal("L1249", a, rng) for a in range(A)]
    else:
        width = int(law.removeprefix("Separator"))
        support = rng.sample(range(N), width)
        images = rng.sample(support, width)
        while any(a == b for a, b in zip(support, images, strict=True)):
            images = rng.sample(support, width)
        move = IDENTITY.copy()
        for a, b in zip(support, images, strict=True):
            move[a] = b
        rows = [IDENTITY] * (A - 1) + [move]
    return dict(reset=reset, rows=rows, sites=sites)


def generator_check(cases):
    """Byte-for-byte glyph comparison with the upstream compiled audit hook."""
    from fm1577_common import decrypt, encrypt

    lines, expected = [], []
    for key, plain, cipher in cases:
        reset, rows, sites = (key[x] for x in ("reset", "rows", "sites"))
        assert decrypt(cipher, reset, rows, sites) == plain
        assert encrypt(plain, reset, rows, sites) == cipher
        for p, c in zip(plain, cipher, strict=True):
            lines.extend((sites, reset, *rows, [len(p)], p))
            expected.append("".join(f"{glyph} " for glyph in c) + "\n")
    encoded = str(len(expected)) + "\n" + "".join(" ".join(map(str, row)) + "\n" for row in lines)
    binary = WORK / "bin/ss1942-generator"
    observed = run([binary, "audit"], input=encoded.encode(), stdout=PIPE, stderr=STDOUT,
                   check=True, timeout=45).stdout
    assert observed == "".join(expected).encode()
    return dict(messages=len(expected), characters=sum(sum(map(len, p)) for _, p, _ in cases),
                output_sha256=sha256(observed).hexdigest())


def draw(tag, book, model, deadline, width=16, master=None, compare=None):
    from cz1759_model import prefix_lengths
    from fm1577_common import encrypt

    master = randbits(160) if master is None else master
    plain, offsets = model.source(book, derive(master, "source"))
    assert tuple(map(len, plain)) == LENGTHS
    largest = [max(depth for i, j, depth in model.pairs if m in (i, j)) for m in range(9)]
    controls = {}
    for name, law in (("plant", f"Separator{width}"), ("n1", "L1249")):
        if awake() >= deadline:
            raise TimeoutError("Stage awake deadline during practice draw")
        key = frozen_key(law, derive(master, f"{name}/bank"), derive(master, f"{name}/move"))
        cipher = encrypt(plain, key["reset"], key["rows"], key["sites"])
        assert prefix_lengths(cipher) == model.pairs
        controls[name] = dict(key=key, cipher=cipher)
    cipher = controls["plant"]["cipher"]
    rng = Random(derive(master, "n2"))
    for shuffle_attempt in range(1, 65):
        shuffled = []
        for body, start in zip(cipher, largest, strict=True):
            suffix = body[start:]
            rng.shuffle(suffix)
            shuffled.append(body[:start] + suffix)
        if prefix_lengths(shuffled) == model.pairs and all(a != b for a, b in zip(cipher, shuffled)):
            break
    else:
        raise RuntimeError("64 suffix permutations all changed the shared opening tree")
    assert all(Counter(a) == Counter(b) and a[:start] == b[:start] and a != b for a, b, start in
               zip(cipher, shuffled, largest, strict=True))
    controls["n2"] = dict(cipher=shuffled)
    packets = {}
    for name, control in controls.items():
        path = WORK / "packets" / f"{tag}-{name}.txt"
        # The only case-specific input to the nothing-supplied native reader.
        encoded = ("\n".join(" ".join(map(str, body)) for body in control["cipher"]) + "\n").encode()
        if compare is None:
            path.write_bytes(encoded)
            packets[name] = pin(path)
        else:
            packets[name] = compare["packets"][name]
            assert len(encoded) == packets[name]["bytes"] and sha256(encoded).hexdigest() == packets[name]["sha256"]
    checked = generator_check([(control["key"], plain, control["cipher"])
                               for name, control in controls.items() if name != "n2"])
    answer = WORK / "eval" / f"{tag}.json"
    value = dict(plaintext=plain, keys={k: controls[k]["key"] for k in ("plant", "n1")},
                 source=book, offsets=offsets, master=master)
    if compare is not None:
        encoded = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        assert sha256(encoded).hexdigest() == compare["answer"]["sha256"]
        assert checked == compare["native_replay"]
        return checked
    write(answer, value)
    sealed = pin(answer)
    answer.chmod(0 if tag.startswith("T") else 0o600)
    return dict(packets=packets, answer=sealed, native_replay=checked, shuffle_cuts=largest,
                shuffle_attempt=shuffle_attempt,
                plant_adjacent_doubles=sum(a == b for row in cipher for a, b in zip(row, row[1:])),
                n1_adjacent_doubles=sum(a == b for row in controls["n1"]["cipher"]
                                        for a, b in zip(row, row[1:])))


def intake():
    from el1774_model import Practice

    started = process_time()
    deadline = begin("STAGE0", 1800)
    freeze_path = "results/recoverafter_1941_20261127/FREEZE.json"
    freeze = json.loads(git("show", f"{BASE}:{freeze_path}"))
    upstream = {p["path"]: p for p in freeze["dependencies"]}
    source = pin(ROOT / "scripts/ss1942_generator.cpp")
    assert source["sha256"] == upstream["scripts/ra1941_sim.cpp"]["sha256"]
    # Audit the copied Python branches against the actual pinned module in memory.
    model_source = git("show", f"{BASE}:scripts/ra1941_model.py")
    assert sha256(model_source).hexdigest() == upstream["scripts/ra1941_model.py"]["sha256"]
    namespace = {}
    exec(compile(model_source, "ss1942-pinned-model", "exec"), namespace)
    checked_keys = 0
    for law in ("Separator16", "Separator32", "L1249"):
        for seed in range(32):
            q, rows, sites = namespace["key"](law, seed, 255 - seed)
            assert frozen_key(law, seed, 255 - seed) == dict(reset=q, rows=rows, sites=list(sites))
            checked_keys += 1
    selected, bodies = sources(deadline)
    model = Practice(read(FRAME)["framing"], bodies)
    decks = {}
    for tag, book in selected.items():
        decks[tag] = draw(tag, book, model, deadline)
    checkpoint("STAGE0", status="PASS", generator_revision=BASE, generator=source,
               generator_binary=pin(WORK / "bin/ss1942-generator"),
               upstream_freeze_sha256=sha256(git("show", f"{BASE}:{freeze_path}")).hexdigest(),
               pinned_python_key_checks=checked_keys, framing=pin(FRAME),
               source_recipe="1937/1938's 1902/1774 18-window opening-tree practice source",
               decks=decks, cpu_seconds=round(process_time() - started, 3))


def replay_opened():
    """Regenerate and compare the development packets without opening T."""
    from el1774_model import Practice
    from ft1578_runtime import verify
    from nj1775_run import parse_body

    deadline = begin("OPENED_REPLAY", 180)
    stage = read(OUT / "STAGE0.json")
    verify(stage["generator_binary"])
    verify(stage["framing"])
    books = read(OUT / "SOURCES.json")["selected"]
    results = {}
    for tag in ("D1", "D2"):
        book = books[tag]
        checked = verify(book["raw"])
        _, body = parse_body((ROOT / checked["path"]).read_text(encoding="utf-8-sig"))
        assert sha256(body.encode()).hexdigest() == book["body_sha256"]
        frame = Practice(read(FRAME)["framing"], {book["id"]: body})
        spec = stage["decks"][tag]
        truth = read(ROOT / verify(spec["answer"])["path"])
        results[tag] = draw(tag, book, frame, deadline, master=truth["master"], compare=spec)
    return checkpoint("OPENED_REPLAY", status="PASS", results=results,
                      inputs="D1 and D2 only; all six ciphertext packets and both answer hashes")


if __name__ == "__main__":
    (replay_opened if sys.argv[1:] == ["replay-opened"] else intake)()
