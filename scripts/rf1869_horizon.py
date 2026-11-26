"""Measure the untouched-rotation approximation on synthetic puzzle decks."""

from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from random import Random
import re
import resource
from statistics import median
import subprocess
import sys
from time import process_time

from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1775_model import bank, practice_draw, separated
from nj1775_run import parse_body
from rr1769_measure import N, geometry


OUT = ROOT / "results/resetfit_1869_20261126"
WORK = OUT / "generated"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
START_UTC = "2026-11-26T20:38:57+00:00"
HARD_SECONDS = 12600
LAWS = ("L1249", "W4")
THRESHOLDS = (90, 75, 50)
CUTS = (20, 30, 40)
# For a pre-advance read, a left rotation pulls slot s+1 into s.
APPARENT_STEP = -1
SOURCE_CANDIDATES = {
    "en": ((38719, "A Romance of Wastdale"), (38663, "The Affair at the Semiramis Hotel"),
           (21846, "Crowded Out o' Crofield")),
    "fi": ((44856, "Kertomuksia Suomen historiasta IV"), (57170, "Louhilinna"),
           (75406, "Silmä yössä"), (76081, "Sydämet : Kertomuksia"),
           (74859, "Yölintu"), (75306, "Kultainen lyyra")),
}


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_baseline"]
    record = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / (name + ".json"), record)
    print(name, record["status"], record["awake_seconds"], flush=True)


def stage_start(number, cap, **fields):
    now = awake()
    baseline = read(OUT / "START.json")["awake_baseline"]
    existing = read(OUT / f"STAGE{number}_START.json")
    if existing:
        deadline = baseline + existing["deadline_awake_seconds"]
        check_time(deadline)
        free_disk()
        return deadline
    deadline = min(now + cap, baseline + HARD_SECONDS)
    check_time(deadline)
    checkpoint(f"STAGE{number}_START", status="RUNNING", stage_cap_seconds=cap,
               deadline_awake_seconds=round(deadline - baseline, 3), free_disk_bytes=free_disk(),
               **fields)
    return deadline


def check_time(deadline):
    if awake() >= deadline:
        raise TimeoutError("Measured awake deadline reached")


def cpu_time():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def seed(tag):
    return int.from_bytes(sha256(f"RESETFIT-1869/2026-11-26/{tag}".encode()).digest()[:16], "big")


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def git(*args, **kwargs):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True,
                          timeout=100, **kwargs).stdout


def pin_code():
    references = (
        "scripts/el1774_model.py", "scripts/nj1775_model.py", "scripts/nj1775_run.py",
        "scripts/lw1780_data.py", "scripts/cz1759_packets.py", "scripts/cz1759_model.py",
        "scripts/cz1760_packets.py", "scripts/cz1759_sources.py", "scripts/ls1748_data.py",
        "scripts/eg1279_generator.py", "scripts/fm1577_common.py", "scripts/tq1283_common.py",
        "scripts/wd1259_model.py", "scripts/rr1769_measure.py", "scripts/sw1791_panel.py",
        "scripts/sw1791_floor.py", "scripts/sw1791_oracle.py", "scripts/na1790_panel.py",
        "scripts/hw1772_packets.py", "results/sealw4na2_1791_20261125/PINS.json",
        str(FRAME.relative_to(ROOT)), str(FREEZE.relative_to(ROOT)),
    )
    archive = read(FREEZE)
    frozen_code = [verify(spec) for spec in archive["code"] + archive["inherited_code"]]
    verified_frame = verify(archive["framing"])
    assert len(frozen_code) == 119
    return dict(generators_and_replay=[pin(ROOT / path) for path in references],
                frozen_reader_code=frozen_code, frozen_framing=verified_frame,
                frozen_reader_revision="5abe84da8")


def source(path, edition, title, language, url=None):
    raw = path.read_text(encoding="utf-8-sig")
    header, body = parse_body(raw)
    metadata = raw[:8192]
    lang = "English" if language == "en" else "Finnish"
    declared = re.search(r"^language:\s*(\w+)", metadata, re.M | re.I)
    # The metadata-free 44856 text has an edition marker. Its catalogue and
    # HTML edition identify it as Finnish.
    assert (declared and declared[1].casefold() == lang.casefold()) or (
        edition == 44856 and declared is None and lang == "Finnish" and url), edition
    assert re.search(rf"(?:ebook\s+#?|/ebooks/){edition}\b", metadata, re.I), edition
    if title is None:
        title = re.search(r"^Title:\s*(.+)$", metadata, re.M | re.I)[1].strip()
    else:
        assert title.casefold() in " ".join(metadata.split()).casefold(), edition
    assert len(body) > 25000 and (header or metadata.startswith("***")), edition
    return dict(id=edition, title=title, language=language, raw=pin(path),
                normalized_sha256=sha256(body.encode()).hexdigest(),
                normalized_chars=len(body), catalogue=f"https://www.gutenberg.org/ebooks/{edition}",
                fetch_url=url), body


def draw(practice, book, law, tag, deadline):
    text, _ = practice.source(book, seed(f"{tag}/prose"))
    for attempt in range(64):
        check_time(deadline)
        sites = bank("no-adjacent", seed(f"{tag}/{attempt}/bank"))
        move_seed = seed(f"{tag}/{attempt}/key")
        stats, cipher = practice_draw(practice, text, law, sites, move_seed, audit=True)
        if not stats["doubles"]:
            break
    else:
        raise RuntimeError(f"No natural-zero key for {tag} in 64 draws")
    rng = Random(move_seed)
    reset = rng.sample(range(N), N)
    moves = [proposal(law, letter, rng) for letter in range(len(sites))]
    assert separated(sites, N)
    # The natural-zero generator retains the original row draw. Validate the
    # move shapes without imposing a universal rule for unused letter pairs.
    assert moves[0] == list(range(N))
    for row in moves[1:]:
        moved = [i for i, j in enumerate(row) if i != j]
        if law == "W4":
            assert len(moved) == 4
        else:
            assert len(moved) in (0, 3, 4)
            assert len(moved) != 4 or all(row[row[i]] == i for i in moved)
    assert encrypt(text, reset, moves, sites) == cipher
    assert decrypt(cipher, reset, moves, sites) == text
    receipt = dict(tag=tag, book=book["id"], family=law, language=book["language"],
                   attempt=attempt + 1, cipher_sha256=digest(cipher), key_commitment=digest([reset, sites, moves]),
                   verified_messages=len(cipher), verified_emissions=sum(map(len, cipher)), seed_label=tag)
    return receipt, (cipher, text, reset, moves, sites)


def rotation_agreement(cipher, text, reset, moves, sites):
    initial = [reset.index(glyph) for glyph in range(N)]
    # Independent check: replay against the same source on a purely rotating deck.
    pure = encrypt(text, reset, [list(range(N))] * len(sites), sites)
    agreement = []
    for seen, letters, pure_line in zip(cipher, text, pure, strict=True):
        picks = [(initial[glyph] + APPARENT_STEP * t) % N == sites[letter]
                 for t, (glyph, letter) in enumerate(zip(seen, letters, strict=True))]
        assert picks == [a == b for a, b in zip(seen, pure_line, strict=True)]
        agreement.append(picks)
    assert encrypt(text, reset, moves, sites) == cipher
    return agreement


def counts_by_clock(agreement):
    return [[sum(level), len(level)] for t in range(max(map(len, agreement)))
            if (level := [line[t] for line in agreement if t < len(line)])]


def crossings(counts):
    return {str(p): next((t for t, (k, n) in enumerate(counts) if k * 100 < n * p), None)
            for p in THRESHOLDS}


def collapsed(cipher, agreement, frame):
    # Compare the declared shared opening groups with a literal ciphertext trie.
    levels = geometry(frame["opening_pairs"], min(map(len, cipher)))
    result = []
    for t, level in enumerate(levels):
        trie = defaultdict(int)
        for message, line in enumerate(cipher):
            trie[tuple(line[:t + 1])] |= 1 << message
        assert sorted(trie.values()) == sorted(mask for _, mask in level)
        for head, mask in level:
            assert all(agreement[i][t] == agreement[head][t]
                       for i in range(len(cipher)) if mask & (1 << i))
        result.append([sum(agreement[head][t] for head, _ in level), len(level)])
    for t in range(len(levels), max(map(len, cipher))):
        picks = [line[t] for line in agreement if t < len(line)]
        result.append([sum(picks), len(picks)])
    return result


def summarize(deck, frame):
    agreement = rotation_agreement(*deck)
    raw = counts_by_clock(agreement)
    nodes = collapsed(deck[0], agreement, frame)
    drops = crossings(raw)
    horizon = drops["75"] if drops["75"] is not None else len(nodes)
    return dict(physical_matches_by_clock=raw, unique_matches_by_clock=nodes,
                first_below_by_clock=drops, first_below_deduplicated=crossings(nodes),
                unique_at_cut={str(k): sum(n for _, n in nodes[:k]) for k in CUTS},
                unique_eligible_before_75=sum(n for _, n in nodes[:horizon]),
                unique_informative_before_75=sum(clean for clean, _ in nodes[:horizon]))


def stage0():
    start_delta = datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", dict(start_utc=START_UTC, awake_baseline=awake() - start_delta.total_seconds(),
                                      clock="CLOCK_UPTIME_RAW; baseline aligned to recorded UTC discovery",
                                      hard_awake_seconds=HARD_SECONDS, worker_processes=1, cpu_budget_seconds=14000))
    baseline = read(OUT / "START.json")["awake_baseline"]
    deadline = stage_start(0, max(1, baseline + 1200 - awake()))
    cpu = cpu_time()
    framing = read(FRAME)["framing"]
    rows, books, bodies = [], [], {}
    pins = pin_code()
    for law, lang, edition in zip(LAWS, ("en", "fi"), (1400, 11940), strict=True):
        path = ROOT / f"results/near_class_replication_20261025/generated/sources/pg{edition}.txt"
        book, body = source(path, edition, None, lang)
        books.append(book)
        bodies[edition] = body
        row, deck = draw(Practice(framing, bodies), book, law, f"control/{law}/{lang}", deadline)
        check = summarize(deck, framing)
        assert check["physical_matches_by_clock"][0] == [9, 9]
        rows.append(row)
    # Exercise every slot at every phase, including wraparound, with identity moves.
    controls = [[site] * N for site in range(N)]
    q = list(range(N))
    assert all(glyph == (site + t) % N
               for site, line in enumerate(encrypt(controls, q, [q] * N, q))
               for t, glyph in enumerate(line))
    checkpoint("STAGE0", status="PASS", free_disk_bytes=free_disk(), pins=pins, controls=rows,
               control_sources=books, apparent_advance=APPARENT_STEP, convention_slots=N * N,
               duplicate_review=dict(ledger="notes/IDEAS.md", map="data/research-map.json",
                                     revision=git("rev-parse", "HEAD", text=True).strip(),
                                     close_steps=[1769, 1770, 1818], exact_duplicate=False,
                                     older_joint_model="RING_ASSIGNMENT_SOLVER_20261027"),
               cpu_seconds=round(cpu_time() - cpu, 3))


def audit_public_sources(books, deadline):
    revision = git("rev-parse", "origin/main", text=True).strip()
    # Enumerate names from the Git index, then open only notes, code and named
    # public source/protocol records. Leave evaluator, answer and run artifacts out.
    groups = ("notes", "scripts", "data/research-map.json", "data/reference_texts/README.md", "results")
    indexed = git("ls-tree", "-r", "--name-only", "-z", revision, "--", *groups, text=True).strip("\0").split("\0")
    source_record = re.compile(r"(?:[A-Z0-9_]*(?:BOOKS|SOURCE(?:S|_AUDIT|_EXCLUSION|_PROVENANCE)?|"
                               r"SOURCE_EXCLUSION_AT_FREEZE|PROVENANCE|RESERVATIONS)|"
                               r"[A-Z0-9_]*(?:PROTOCOL|FREEZE))(?:_[A-Z0-9]+)?\.(?:json|md)", re.I)
    excluded = ("private", "answer", "evaluator", "truth", "/scratch/", "letterem_1868", "sattrack_1867",
                "resetfit_1869", "rf1869_", "jointpair_1746", "wholetextlong_1700", "reserved_set1239",
                "reservation_audit1243")
    paths = []
    for path in indexed:
        if any(word in path.casefold() for word in excluded):
            continue
        part = path.split("/")
        if len(part) == 3 and part[0] == "results" and source_record.fullmatch(part[-1]):
            paths.append(path)
        elif (part[0] == "notes" and path.endswith(".md")) or (part[0] == "scripts" and path.endswith(".py")):
            paths.append(path)
        elif part[0] == "data":
            paths.append(path)

    fields = {}
    for book in books.values():
        edition = book["id"]
        title = r"[^\w]+".join(re.findall(r"[^\W_]+", book["title"].casefold()))
        identity = (rf'(?:pg|ebook\s*#?\s*|/(?:ebooks|epub|files)/|'
                    rf'"(?:id|book|gutenberg_id|book_id|edition|work)"\s*:\s*"?|\(\s*){edition}\b')
        fields[edition] = {
            "edition": re.compile(identity, re.I), "title": re.compile(rf"\b{title}\b", re.I),
            "raw hash": re.compile(book["raw"]["sha256"]), "normalized hash": re.compile(book["normalized_sha256"]),
        }

    manifest = WORK / "rf1869_public_source_audit_paths.txt"
    manifest.write_text("".join(f"{revision}:{path}\n" for path in paths))
    hits = []
    with manifest.open("rb") as queries, subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=ROOT, stdin=queries, stdout=subprocess.PIPE
    ) as child:
        try:
            for path in paths:
                check_time(deadline)
                header = child.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", (path, header)
                content = child.stdout.read(int(header[2])).decode("utf-8", errors="replace")
                assert child.stdout.read(1) == b"\n"
                for edition, patterns in fields.items():
                    matched = [name for name, pattern in patterns.items() if pattern.search(content)]
                    if matched:
                        hits.append(dict(id=edition, path=path, fields=matched))
            assert child.wait(timeout=5) == 0
        finally:
            if child.poll() is None:
                child.kill()
    return dict(revision=revision, paths_reviewed=len(paths), source_records=sum(p.startswith("results/") for p in paths),
                path_manifest_sha256=pin(manifest)["sha256"], matches=hits,
                checked_fields=["edition", "title", "raw SHA-256", "normalized SHA-256"])


def pooled(rows):
    def add_counts(field):
        return [[sum(v) for v in zip(*level, strict=True)]
                for level in zip(*(row[field] for row in rows), strict=True)]

    physical = add_counts("physical_matches_by_clock")
    unique = add_counts("unique_matches_by_clock")
    drops = crossings(physical)
    horizon = drops["75"] if drops["75"] is not None else len(unique)
    return dict(physical_matches_by_clock=physical, unique_matches_by_clock=unique,
                first_below_by_clock=drops, first_below_deduplicated=crossings(unique),
                informative_at_pooled_75=[sum(k for k, _ in row["unique_matches_by_clock"][:horizon]) for row in rows],
                median_per_deck_crossing={str(p): median(row["first_below_by_clock"][str(p)] for row in rows)
                                          for p in THRESHOLDS})


def horizon_panel(panel, books, bodies, deadline):
    frame = read(FRAME)["framing"]
    practice = Practice(frame, bodies)
    rows = []
    for law in LAWS:
        for lang in SOURCE_CANDIDATES:
            candidates = panel[lang]
            for number in range(5):
                tag = f"horizon/{law}/{lang}/{number}"
                edition = candidates[number % len(candidates)]
                row, deck = draw(practice, books[edition], law, tag, deadline)
                rows.append(row | summarize(deck, frame))
    return rows


def prepare_sources(deadline):
    books, bodies = {}, {}
    rejected = [dict(id=44322, reason="Multiline Gutenberg markers do not match the pinned parser."),
                dict(id=79174, reason="Already drawn in step 1796.")]
    for lang, entries in SOURCE_CANDIDATES.items():
        for edition, title in entries:
            path = WORK / "sources" / f"pg{edition}.txt"
            try:
                url = path.with_suffix(".url").read_text().strip()
                book, body = source(path, edition, title, lang, url)
            except (FileNotFoundError, AssertionError, ValueError) as error:
                rejected.append(dict(id=edition, reason=type(error).__name__))
                continue
            books[edition] = book
            bodies[edition] = body
    audit = audit_public_sources(books, deadline)
    reserved = {hit["id"] for hit in audit["matches"]}
    panel = {lang: [edition for edition, _ in entries if edition in books and edition not in reserved][:2]
             for lang, entries in SOURCE_CANDIDATES.items()}
    ready = all(len(books) == 2 for books in panel.values())
    selected = {edition: books[edition] for editions in panel.values() for edition in editions}
    checkpoint("SOURCES", status="PASS" if ready else "SOURCE_SHORTAGE", selected=selected, panel=panel,
               audit=audit, rejected_preflight=rejected)
    assert ready, panel
    assert len({bodies[edition] for edition in selected}) == len(selected)
    return panel, selected, bodies


def load_sources(receipt):
    books, bodies = {}, {}
    for book in receipt["selected"].values():
        path = ROOT / verify(book["raw"])["path"]
        edition = book["id"]
        books[edition], bodies[edition] = source(path, edition, book["title"], book["language"], book["fetch_url"])
        assert books[edition] == book
    return receipt["panel"], books, bodies


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    deadline = stage_start(1, 1800, zero_based_clock=True, apparent_advance=APPARENT_STEP,
                           gate="At least 30 distinct emissions with true rotation agreement before the first "
                                "clock below 75% on each deck. Shared opening nodes count once.")
    cpu = cpu_time()
    saved = read(OUT / "SOURCES.json")
    if saved and saved["status"] == "PASS":
        panel, books, bodies = load_sources(saved)
    else:
        panel, books, bodies = prepare_sources(deadline)
    rows = horizon_panel(panel, books, bodies, deadline)
    by_family = {law: pooled([row for row in rows if row["family"] == law]) for law in LAWS}
    by_language_and_family = {f"{law}/{lang}": pooled([row for row in rows if row["family"] == law
                                                      and row["language"] == lang])
                              for law in LAWS for lang in panel}
    passed = sum(row["unique_informative_before_75"] >= 30 for row in rows)
    checkpoint("STAGE1", status="PASS" if passed == len(rows) else "DATA_STOP", passed=passed, decks=len(rows),
               deck_scores=rows, pooled_families=by_family, pooled_cells=by_language_and_family,
               cpu_seconds=round(cpu_time() - cpu, 3))


def replay():
    source_receipt = read(OUT / "SOURCES.json")
    assert source_receipt["status"] == "PASS"
    archived = read(OUT / "STAGE1.json")["deck_scores"]
    panel, books, bodies = load_sources(source_receipt)
    rows = horizon_panel(panel, books, bodies, awake() + 120)
    assert rows == archived
    print(f"Reproduced {len(rows)} practice commitments and every per-clock count.")


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    environment(WORK)
    {"stage0": stage0, "stage1": stage1, "replay": replay}[sys.argv[1] if len(sys.argv) > 1 else "stage0"]()
