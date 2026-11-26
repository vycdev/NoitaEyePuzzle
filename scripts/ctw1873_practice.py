"""Build and audit copy-tied supply on synthetic Noita W4 practice decks."""

from collections import Counter, defaultdict
import ctypes
from hashlib import sha256
from itertools import chain
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import urlopen

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/copytiew4_1873"
OUT = ROOT / "results/copytiew4_1873_20261126"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
TRIM = ROOT / "results/commtrim_1761_20261125/RULE.json"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
PRIOR = ROOT / "results/letterem_1868_20261126/le1868_STAGE0.json"
VERSION = "1791 W4 / wr1784@5abe84da8 / copy supply step 1873"
DETECTOR = WORK / "bin/ctw1873_detect.dylib"
CATALOG_URL = "https://mirrors.xmission.com/gutenberg/GUTINDEX.ALL"
PILOT = ("en0", "en1", "fi0")
FOLLOWUP = ("en2", "en3", "fi1", "fi2")
LEDGER = {
    "COPYTIE29_20261121": "1544 compared tied and untied 29-card E+P.",
    "COPY83_20261125": "1754 added equations to a joint SAT reader fed by v4w.",
    "COPYLADDER_20261125": "1751 compared 57-card joint SAT and v6 reads.",
    "COPYZERO_20261125": "1759 checked maximal detections as SAT constraints.",
    "COPYTRIM_20261125": "1760 measured four-glyph trims and 83-card boundary errors.",
    "COMMTRIM_20261125": "1761 froze nine-glyph trims for map commutation.",
    "SELFEXT_20261126": "1825 used letters from named suffixes to check exact readers.",
    "PREFIXW4_20261126": "1837 shifted supplied prefixes and measured row exposure.",
    "LETTEREM_20261126": "1868 reweighted a bridge fit using inferred letters.",
    "CRIBREACH_20261125": "1768 measured spread and accuracy without a W4 proposer or reader.",
}
BOOKS = {
    "en": ((79985, "With the Russians in Manchuria", ()),
           (78661, "Heather's mistress", ()),
           (79991, "Hot countries", ()),
           (79979, "A gentleman from France", ()),
           (79974, "Sir William", ("A lesson in love",)),
           (79960, "The mysterious Miss Morrisot", ()),
           (79040, "Kronstadt", ("A woman of Kronstadt",)),
           (79070, "Meadow Brook", ("Meadow-Brook",)),
           (79731, "On the edge of a moor", ()),
           (77377, "Eva's apples", ()),
           (79525, "The flapper wife", ()),
           (79656, "The best short stories of 1916", ())),
    "fi": ((46785, "Ylös helvetistä", ()),
           (48939, "Heleija", ()),
           (57901, "Titanicin perikato", ()),
           (46458, "Rakkaita muistoja", ()),
           (35262, "Matkustus Belgiaan", ()),
           (75593, "Tapiolassa", ()),
           (65639, "Savonlinna 1475-1875", ()),
           (53258, "Kolme kertomusta", ())),
}


def path(group, name):
    return WORK / group / f"ctw1873_{name}"


def receipt(name):
    return OUT / f"ctw1873_{name}.json"


def remaining():
    start = read(receipt("START"))
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(name, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(14400 - left, 3),
               remaining_awake_seconds=round(left, 3), **fields)
    write(receipt(name), row)
    print(name, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name, minimum=60):
    if remaining() < minimum:
        raise TimeoutError(f"{name} reached the awake limit")
    checkpoint(name + "_START", status="RUNNING")


def setup():
    for directory in ("assets", "bin", "inputs", "solve", "logs", "sources", "evaluator"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    environment(WORK / "ctw1873_tmp")


def git(*args, **kwargs):
    return subprocess.run(["git", "-c", "pack.threads=1", "-c", "gc.auto=0", *args],
                          cwd=ROOT, capture_output=True, timeout=60, **kwargs)


def pinned_version(spec, revision):
    verify(spec)
    previous = git("show", f"{revision}:{spec['path']}", check=True).stdout
    assert sha256(previous).hexdigest() == spec["sha256"], spec["path"]


def stage0():
    from lw1780_layout import physical

    begin("STAGE0")
    current = git("rev-parse", "origin/main", check=True).stdout.decode().strip()
    history = [ROOT / "notes/IDEAS.md", ROOT / "data/research-map.json",
               ROOT / "notes/pending/step1868_IDEAS_ROWS.md"]
    history.extend(ROOT / "notes" / f"{name}.md" for name in LEDGER)
    for record in history[:2]:
        text = git("show", f"{current}:{record.relative_to(ROOT)}", check=True).stdout.decode()
        assert "COPYTIEW4" not in text, "Recheck the ledger for a duplicate"

    prior = read(PRIOR)
    assert prior["reader_commit"] == READER and len(prior["code_pins"]) == 119
    for spec in [prior["reader_freeze"], *prior["code_pins"]]:
        pinned_version(spec, READER)
    for revision, specs in prior["additional_pins"].items():
        for spec in specs:
            pinned_version(spec, revision)
    for spec in prior["assets"].values():
        verify(spec)
    assert len(prior["assets"]) == 18
    trim = read(TRIM)
    verify(trim["protocol"])
    historical_only = {"scripts/ct1761_run.py", "scripts/ct1761_sources.py"}
    pinned_version(pin(TRIM), "ae647dcb8")
    for spec in trim["dependencies"]:
        if spec["path"] in historical_only:
            previous = git("show", f"ae647dcb8:{spec['path']}", check=True).stdout
            assert sha256(previous).hexdigest() == spec["sha256"]
        else:
            verify(spec)
    assert trim["trim"] == [9, 9]
    control = prior["known_key"]
    packet, key = (read(ROOT / verify(control[name])["path"]) for name in ("packet", "key"))
    replay = physical(packet, key, frozen_law=False)
    assert replay == control["replay"]
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", "-o", DETECTOR,
                    ROOT / "scripts/eg1279_detect.cpp"], cwd=ROOT, check=True, timeout=60)
    checkpoint("STAGE0", status="PASS", ledger=dict(origin_main=current, duplicate=False,
               review=LEDGER, files=[pin(record) for record in history]),
               code_files=119, additional_pins=prior["additional_pins"], native_assets=prior["assets"],
               reader_commit=READER, prior_receipt=pin(PRIOR), known_key=control,
               replay=replay, framing=pin(FRAME), trim=pin(TRIM), detector=pin(DETECTOR),
               trim_historical_only=sorted(historical_only))


def source_records(revision):
    """Build the exact allowlist from tracked public-prose and protocol filenames."""
    names = git("ls-tree", "-r", "--name-only", revision, "results", "notes",
                check=True).stdout.decode().splitlines()
    metadata = re.compile(r"SOURC|RESERV|BOOK|PROVENANCE|FREEZE|PROTOCOL|TRACKED", re.I)
    blocked = re.compile(r"PRIVATE|ANSWER|TRUTH|REQUEST|^results/[^/]*long", re.I)
    numeric_indexes = {
        "results/marathon112_1239_20261110/RESERVED_SET1239.json",
        "results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json",
        "results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json",
    }
    records = [name for name in names if name not in numeric_indexes and not blocked.search(name) and (
        (name.startswith("notes/") and name.endswith(".md")) or
        (name.startswith("results/") and name.count("/") == 2
         and name.endswith((".json", ".jsonl", ".md")) and metadata.search(Path(name).name))
    )]
    return [*records, "data/reference_texts/README.md"]


def search_records(revision, records, patterns):
    found = git("grep", "--threads=1", "-IlPi", "|".join(patterns), revision, "--", *records)
    if found.returncode not in (0, 1):
        raise RuntimeError(found.stderr.decode())
    return found.stdout.decode().splitlines()


def catalog():
    file = path("sources", "GUTINDEX.ALL")
    if not file.exists():
        with urlopen(CATALOG_URL, timeout=20) as stream:
            contents = stream.read(16_000_001)
        if len(contents) > 16_000_000:
            raise ValueError("public catalog larger than expected")
        file.write_bytes(contents)
    contents = file.read_text(encoding="utf-8-sig")
    assert "The Language of the eBooks is English, unless otherwise noted" in contents
    return contents, pin(file)


def public_book(number, title, lang, index):
    from cz1759_sources import normalize
    from nj1775_run import mirror

    file = path("sources", f"pg{number}.txt")
    entry = re.search(rf"^(.+?)\s{{2,}}{number}\s*?\n((?:[^\n]+\n)*)", index, re.M)
    if not entry or not normalize(entry[1]).startswith(normalize(title)):
        raise ValueError("edition and title did not match the public catalog")
    expected = {"en": "English", "fi": "Finnish"}[lang]
    catalog_language = re.search(r"\[Language: (\w+)\]", entry[2])
    catalog_language = catalog_language[1] if catalog_language else "English"
    if catalog_language != expected:
        raise ValueError("language did not match the public catalog")
    urls = (mirror(number), f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
            mirror(number).replace("-0.txt", ".txt"))
    errors = []
    for url in urls:
        try:
            with urlopen(url, timeout=20) as stream:
                payload = stream.read(4_000_001)
            if not 1000 < len(payload) <= 4_000_000:
                raise ValueError("unexpected file size")
            text = payload.decode("utf-8-sig")
            _, body, _ = re.split(r"^\*\*\* (?:START|END) OF [^\n]+\*\*\*\s*$",
                                  text, maxsplit=2, flags=re.M)
            front = text[:9000]
            edition = re.search(rf"(?:ebook\s*#?\s*|/ebooks/){number}\b", front, re.I)
            language = re.search(r"^Language:\s*(\w+)", front, re.I | re.M)
            prose = normalize(body)
            if (normalize(title) not in normalize(front) or not edition
                    or (language and language[1].casefold() != expected.casefold()) or len(prose) < 25000):
                raise ValueError("public edition, language or prose length did not match")
        except (ValueError, URLError, TimeoutError) as error:
            errors.append(f"{url}: {error}")
        else:
            file.write_bytes(payload)
            return dict(id=number, title=title, language=lang, url=url, raw=pin(file),
                        edition=f"https://www.gutenberg.org/ebooks/{number}",
                        verified_language=catalog_language,
                        body_sha256=sha256(body.strip().encode()).hexdigest(),
                        normalized_sha256=sha256(prose.encode()).hexdigest(),
                        normalized_chars=len(prose)), prose
    raise ValueError("; ".join(errors))


def select_books(tags):
    from cz1760_sources import identity_patterns

    ref = git("rev-parse", "origin/main", check=True).stdout.decode().strip()
    records = source_records(ref)
    index, catalog_pin = catalog()
    chosen, skipped, bodies = {}, [], {}
    earlier = read(receipt("SOURCES")) if tags == FOLLOWUP else None
    used = {book["id"] for book in earlier["books"].values()} if earlier else set()
    for lang, candidates in BOOKS.items():
        required = [tag for tag in tags if tag.startswith(lang)]
        for number, title, aliases in candidates:
            if not required:
                break
            if number in used:
                continue
            expressions = [*identity_patterns(number, title)]
            if len(title) <= 6:
                expressions[0] = rf'(?:title|book)"?\s*:\s*"{re.escape(title)}"'
            expressions.extend(identity_patterns(number, alias)[0] for alias in aliases)
            hits = search_records(ref, records, expressions)
            if hits:
                skipped.append(dict(id=number, hits=hits, check="identity"))
                continue
            try:
                spec, prose = public_book(number, title, lang, index)
            except ValueError as error:
                skipped.append(dict(id=number, error=str(error)))
                continue
            digests = [spec["raw"]["sha256"], spec["body_sha256"], spec["normalized_sha256"]]
            hits = search_records(ref, records, digests)
            if hits:
                skipped.append(dict(id=number, hits=hits, check="content"))
                continue
            assert spec["normalized_sha256"] not in {s["normalized_sha256"] for s in chosen.values()}
            chosen[required.pop(0)] = spec
            bodies[number] = prose
            print(f"Approved {lang} edition PG{number}", flush=True)
        if required:
            checkpoint("SOURCE_RETRY", status="CANDIDATES_EXHAUSTED",
                       origin_main=ref, books=chosen, skipped=skipped)
            raise RuntimeError(f"Public source intake incomplete for {required}: {skipped}")
    name = "SOURCES" if tags == PILOT else "FOLLOWUP_SOURCES"
    checkpoint(name, status="PASS", origin_main=ref, checked_records=records,
               public_catalog=catalog_pin, public_catalog_url=CATALOG_URL,
               books=chosen, skipped=skipped)
    return chosen, bodies


def seed(tag, name):
    return int.from_bytes(sha256(f"Noita/1873/{tag}/{name}".encode()).digest()[:16], "big")


def random_prefixes(lengths, supplied, draw_seed):
    """Randomize the allocation of 1791-style contiguous message prefixes."""
    slots = [m for m, length in enumerate(lengths) for _ in range(length - 1)]
    counts = Counter(Random(draw_seed).sample(slots, supplied - len(lengths)))
    return [counts[m] + 1 for m in range(len(lengths))]


def copy_letters(crib, windows):
    """Apply one hop from original supplied cells to their detected twins."""
    offers = defaultdict(set)
    known_conflicts = set()
    for i, s, j, t, width in windows:
        for k in range(width):
            a, b = (i, s + k), (j, t + k)
            x, y = crib[a[0]][a[1]], crib[b[0]][b[1]]
            if x is not None and y is not None and x != y:
                known_conflicts.add((a, b))
            if x is not None and y is None:
                offers[b].add(x)
            if y is not None and x is None:
                offers[a].add(y)
    tied = [row.copy() for row in crib]
    added, contested = [], []
    for (m, i), letters in sorted(offers.items()):
        if len(letters) == 1:
            letter, = letters
            tied[m][i] = letter
            added.append((m, i, letter))
        else:
            contested.append((m, i, sorted(letters)))
    return tied, added, contested, sorted(known_conflicts)


def detect(cipher):
    from ct1761_measure import trim
    from cz1759_model import signature_hits
    from cz1759_packets import Hit, LENGTHS

    assert tuple(map(len, cipher)) == LENGTHS
    discover = ctypes.CDLL(str(DETECTOR)).discover
    discover.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int]
    discover.restype = ctypes.c_int
    glyphs = (ctypes.c_int * sum(LENGTHS))(*(glyph for body in cipher for glyph in body))
    native_hits = (Hit * 4096)()
    count = discover(glyphs, native_hits, len(native_hits))
    assert 0 <= count <= len(native_hits)
    hits = sorted((hit.i, hit.s, hit.j, hit.u, hit.n) for hit in native_hits[:count])
    assert hits == signature_hits(cipher)

    return hits, trim(hits, *read(TRIM)["trim"])


def draw(tag, model, book, supplied):
    from cz1759_packets import window_counts
    from cz1759_model import physical_windows
    import lw1780_data
    from lw1780_layout import physical
    from nj1775_model import bank

    cuts = random_prefixes(model.lengths, supplied, seed(tag, "supply"))
    with patch.object(lw1780_data, "bank", lambda _, s: bank("floor", s)):
        packet, key, draw_info = lw1780_data.draw(model, book, seed(tag, "deck"), cuts)
    replay = physical(packet, key, frozen_law=False)
    assert replay == dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
    assert len(model.windows) == 18 and not physical_windows(packet, key, model.windows)
    hits, trimmed = detect(packet["ciphertext"])
    tied, added, contested, conflict = copy_letters(packet["crib"], trimmed)
    wrong = [(m, i, offered, key["plaintext"][m][i]) for m, i, offered in added
             if offered != key["plaintext"][m][i]]
    paths = {}
    for kind, folder, data in (
            ("untied", "inputs", packet), ("tied", "inputs", packet | {"crib": tied}),
            ("windows", "inputs", dict(maximal=hits, trimmed=trimmed, added=added)),
            ("key", "evaluator", key)):
        file = path(folder, f"{tag}.{kind}.json")
        write(file, data)
        paths[kind] = pin(file)
        if kind == "key":
            file.chmod(0)
    return dict(book=book["id"], supplied=supplied, cuts=cuts, seed=seed(tag, "deck"), replay=replay,
                supply_seed=seed(tag, "supply"), no_double_attempts=draw_info["attempts"],
                rows_outside_universal_predicate=draw_info["rows_excluded_by_frozen_no_double_predicate"],
                window_audit=window_counts(model.windows, hits),
                maximal_glyphs=sum(hit[-1] for hit in hits), trimmed_glyphs=sum(hit[-1] for hit in trimmed),
                added=len(added), wrong=len(wrong), wrong_cells=wrong, contested=contested,
                original_conflicts=conflict, files=paths)


def stage1():
    from el1774_model import Practice

    assert read(receipt("STAGE0"))["status"] == "PASS"
    begin("STAGE1")
    stage0_record = read(receipt("STAGE0"))
    verify(stage0_record["detector"])
    verify(stage0_record["framing"])
    verify(stage0_record["trim"])
    books, bodies = select_books(PILOT)
    checkpoint("DRAW_RULE", status="FROZEN_BEFORE_DRAW", stages=dict(pilot=PILOT, followup=FOLLOWUP),
               source_geometry=pin(FRAME), trim=pin(TRIM), supplied=[600, 480], layout="floor",
               seed_namespace="First 128 bits of SHA-256(Noita/1873/<tag>/<purpose>), big endian",
               supply="At least one prefix letter per message, then sample remaining quota slots without replacement.",
               ties="One hop from original supplied positions, only if incoming offers agree.",
               draws="1791 W4 prior, take first no-double key before detection or copy grading.",
               gate=dict(mean_added_min=60, wrong_copies_max=0), books=pin(receipt("SOURCES")))
    model = Practice(read(FRAME)["framing"], bodies)
    cases = {tag: draw(tag, model, books[tag], 600) for tag in PILOT}
    average = sum(case["added"] for case in cases.values()) / len(cases)
    wrong = sum(case["wrong"] for case in cases.values())
    checkpoint("STAGE1", status="PASS" if average >= 60 and not wrong else "GATE_MISS",
               mean_added=average, wrong_copies=wrong, cases=cases)


def close_at_supply_gate():
    from lw1780_layout import physical

    begin("CLOSEOUT")
    stage = read(receipt("STAGE1"))
    assert stage["status"] == "GATE_MISS"
    frozen = read(receipt("DRAW_RULE"))
    verify(frozen["books"])
    for source in read(receipt("SOURCES"))["books"].values():
        verify(source["raw"])
    check = {}
    keep = [read(receipt("STAGE0"))["detector"], read(receipt("SOURCES"))["public_catalog"]]
    for label, case in stage["cases"].items():
        files = case["files"]
        original, tied, windows = (read(ROOT / verify(files[field])["path"])
                                   for field in ("untied", "tied", "windows"))
        key_file = ROOT / files["key"]["path"]
        key_file.chmod(0o400)
        try:
            key = read(ROOT / verify(files["key"])["path"])
        finally:
            key_file.chmod(0)
        assert physical(original, key) == case["replay"]
        assert original | {"crib": tied["crib"]} == tied
        assert detect(original["ciphertext"]) == tuple(
            [tuple(hit) for hit in windows[field]] for field in ("maximal", "trimmed"))
        recorded = {tuple(item) for item in windows["added"]}
        actual = {(m, i, after) for m, (a, b) in enumerate(zip(original["crib"], tied["crib"], strict=True))
                  for i, (before, after) in enumerate(zip(a, b, strict=True)) if before != after}
        assert actual == recorded and len(actual) == case["added"]
        assert all(original["crib"][m][i] is None and x is not None for m, i, x in actual)
        assert sum(x is not None for x in chain.from_iterable(original["crib"])) == 600
        wrong = sum(key["plaintext"][m][i] != x for m, i, x in actual)
        assert wrong == case["wrong"]
        if not wrong:
            assert physical(tied, key) == case["replay"]
        keep.extend(files.values())
        check[label] = dict(supplied=600, added=len(actual), wrong=wrong, physical=case["replay"])
    assert sum(c["added"] for c in check.values()) / len(check) == stage["mean_added"]
    assert sum(c["wrong"] for c in check.values()) == stage["wrong_copies"]
    stop = dict(reason="Stage 1 required mean addition of at least 60 and zero incorrect copies.",
                disposition="NOT_ADMITTED", cases_launched=0, proposal_cpu_seconds=0,
                reader_cpu_seconds=0, recovered_keys=0, wrong_proposal_rows=None,
                shuffle="NOT_RUN", owner_gate_credit=False)
    checkpoint("STAGE2", status="NOT_ADMITTED", supplied=600, decision=stop)
    checkpoint("STAGE3", status="NOT_ADMITTED", supplied=480, decision=stop)
    keep.extend(source["raw"] for source in read(receipt("SOURCES"))["books"].values())
    keep.append(pin(path("sources", "GUTINDEX.2026")))
    checkpoint("CLOSEOUT", status="COMPLETE", replay=check, retained_files=keep,
               retained_bytes=sum(spec["bytes"] for spec in keep), deleted_bytes=0,
               tracked=dict(date="2026-11-26", step=1873, solver=VERSION, sites="supplied floor",
                            base_letters=600, effective_letters=[600+c["added"] for c in check.values()],
                            result="Supply gate miss; no lower W4 recovery rung tested.",
                            cpu=dict(proposal=0, reader=0, task_cap=18000, pilot_reader_cap=2400)),
               other_clones_opened=[], eye_ciphertext_reads=0)


if __name__ == "__main__":
    setup()
    for action in sys.argv[1:]:
        {"stage0": stage0, "stage1": stage1, "close": close_at_supply_gate}[action]()
