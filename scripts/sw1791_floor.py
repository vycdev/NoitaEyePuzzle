"""Freeze and seal the fresh 720-letter W4 floor panel."""

from hashlib import sha256
import re
import secrets
import subprocess
import sys
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import urlopen

import lw1780_data as generator
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from hw1772_packets import matched_shuffle
from nj1775_model import bank
from se1731_panel import confirm_pushed, git
from sw1791_panel import (FLOOR_PROTOCOL, FLOOR_SEAL, OLD_FREEZE, OUT, WORK, canonical,
                          checkpoint, configure, prior, source_tag)
from wr1784_checks import derive

BOOKS = {
    "floor-en0": (35930, "Bevis: The Story of a Boy", "Richard Jefferies", "English"),
    "floor-en1": (29766, "Audrey Craven", "May Sinclair", "English"),
    "floor-fi0": (45358, "Muistojen komeroista", "Santeri Alkio", "Finnish"),
    "floor-fi1": (62112, "Sotalaivan valtaus", "Richard Melander", "Finnish"),
}
ORDER = (*BOOKS, "floor-en-shuffle", "floor-fi-shuffle")
PREVIOUS = ROOT / "results/sealw4na_1790_20261125/OPENED_PROTOCOL.json"
OPENED_COMMIT = "75892df3dc17cccb97c4ef67809b0e55b0740eb4"
REQUIRED_RECORDS = (
    "notes/SEALED83_840_20261124.md",
    "notes/BRACKET83_20261125.md",
    "notes/SEALCRIB720_20261125.md",
    "notes/SEALW4840_20261125.md",
    "notes/W4REPAIR_20261125.md",
    "notes/SEALW4NA_20261125.md",
    "results/sealed83_840_1739_20261124/V4W_FREEZE.json",
    "results/sealed83_840_1739_20261124/SEALED_INPUTS.json",
    "results/bracket83_1749_20261125/BRACKET_PROTOCOL.json",
    "results/bracket83_1749_20261125/SEALED_PROTOCOL.json",
    "results/bracket83_1749_20261125/SEALED_INPUTS.json",
    "results/sealcrib720_1773_20261125/FREEZE.json",
    "results/sealcrib720_1773_20261125/SEALED_INPUTS.json",
    "results/sealcrib720_1773_20261125/SOURCE_EXCLUSION_AT_FREEZE.json",
    "results/sealw4840_1777_20261125/STAGE0.json",
    "results/sealw4840_1777_20261125/STAGE2.json",
    "results/w4repair_1784_20261125/BOOKS.json",
    "results/w4repair_1784_20261125/FREEZE.json",
    str(PREVIOUS.relative_to(ROOT)),
    "scripts/sc1773_run.py",
    "scripts/s83_1753_session.py",
    "scripts/na1790_panel.py",
)
SOURCE_RECEIPTS = {
    "books.json", "sources.json", "source_exclusion.json", "source_exclusion_at_freeze.json",
    "open_books.json", "opened_books.json", "sealed_books.json", "public_sources.json",
    "bracket_protocol.json", "opened_protocol.json", "sealed_protocol.json", "v4w_freeze.json",
}


def source_audit(sources):
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    tracked = git("ls-tree", "-r", "--name-only", revision, "results/").stdout.decode().splitlines()
    # Only known names for public source and protocol metadata enter the allowlist.
    exact = [path for path in tracked if path.count("/") == 2
             and path.rsplit("/", 1)[-1].lower() in SOURCE_RECEIPTS
             and not path.startswith(str(OUT.relative_to(ROOT)) + "/")]
    paths = sorted(set(exact) | set(REQUIRED_RECORDS) | {"notes/IDEAS.md"})
    patterns = []
    for source in sources.values():
        book, title = source["id"], source["title"]
        title_variants = re.escape(title).replace("—", r"\s*[-–—]\s*")
        patterns.extend([
            title_variants, rf"(pg|(ebooks|files|epub)/){book}([^0-9]|$)",
            rf'"(id|ebook|book|book_id|gutenberg_id|work)"\s*:\s*"?{book}([^0-9]|$)',
            source["raw"]["sha256"], source["normalized_sha256"],
        ])
    expression = re.compile("|".join(patterns), re.I)
    batch = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, check=True,
                           input="".join(f"{revision}:{path}\n" for path in paths).encode(),
                           capture_output=True, timeout=45).stdout
    offset, matches = 0, []
    for path in paths:
        end = batch.index(b"\n", offset)
        _, kind, size = batch[offset:end].split()
        assert kind == b"blob", path
        stop = end + 1 + int(size)
        if expression.search(batch[end + 1:stop].decode("utf-8")):
            matches.append(path)
        offset = stop + 1
    assert offset == len(batch)
    assert not matches, matches
    return dict(revision=revision, reviewed=paths, matches=[],
                compared_fields=["edition ID", "title", "raw SHA-256", "normalized SHA-256"])


def fetch_book(book):
    number, title, author, language = book
    catalogue = f"https://www.gutenberg.org/ebooks/{number}"
    mirror = generator.mirror(number)
    urls = (mirror, mirror.replace("-0.txt", ".txt"),
            f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
            f"{catalogue}.txt.utf-8", mirror.replace("mirrors.xmission.com/gutenberg",
                                                       "www.gutenberg.org/files"))
    path = WORK / "sources" / f"pg{number}.txt"
    meta = path.with_suffix(".json")
    saved = read(meta)
    if saved:
        verify(saved["raw"])
        return saved
    failures = []
    for url in urls:
        try:
            with urlopen(url, timeout=18) as stream:
                raw = stream.read(4_000_001)
            assert 1000 < len(raw) <= 4_000_000
            text = raw.decode("utf-8-sig")
            header, body = generator.parse_body(text)
            start = text[len(header):].lstrip().splitlines()[0]
            declared = re.search(r"^Language:\s*(.+)$", header, re.M | re.I)
            assert declared is None or declared[1].strip().casefold() == language.casefold()
            # Some Gutenberg mirror files publish the edition number in the
            # start marker and omit the catalogue header from the text export.
            normalize = lambda value: re.sub(r"[\W_]+", "", value.casefold())
            assert re.search(rf"\b{number}\b", start) or normalize(title) in normalize(header + start)
            assert len(body) >= 25000
        except (URLError, OSError, AssertionError, ValueError) as error:
            failures.append(f"{url} {error!r}")
            continue
        path.write_bytes(raw)
        row = dict(id=number, title=title, author=author, language=language,
                   catalogue=catalogue, fetch_url=url, raw=pin(path),
                   normalized_sha256=sha256(body.encode()).hexdigest(), normalized_chars=len(body))
        write(meta, row)
        return row
    raise OSError("\n".join(failures))


def books():
    sources = {tag: fetch_book(book) for tag, book in BOOKS.items()}
    assert len({row["normalized_sha256"] for row in sources.values()}) == 4
    return sources


def freeze(runtime):
    if FLOOR_PROTOCOL.exists():
        assert confirm_pushed(FLOOR_PROTOCOL)
        return
    checkpoint("STAGE3_START", status="FREEZING", free_disk_bytes=free_disk())
    git("fetch", "origin", "main")
    assert confirm_pushed(PREVIOUS) == OPENED_COMMIT
    opened = read(PREVIOUS)
    cuts, starts, budget = (opened[key] for key in ("cuts", "fixed_starts", "reader_budget_cpu_seconds"))
    assert tuple(cuts) == prior.SPREAD_720 and sum(cuts) == 720
    assert tuple(starts) == runtime.STARTS and len(starts) == 19 and budget == 1500
    assert opened["layout"] == "floor" and opened["workers"] == 2
    frozen = read(OLD_FREEZE)
    assert opened["freeze_commit"] == prior.FREEZE == confirm_pushed(OLD_FREEZE)
    code = {spec["path"]: verify(spec) for spec in frozen["code"] + frozen["inherited_code"]}
    for path in (ROOT / "scripts/sw1791_panel.py", ROOT / "scripts/sw1791_floor.py",
                 ROOT / "scripts/na1790_panel.py"):
        code[str(path.relative_to(ROOT))] = pin(path)
    sources = books()
    audit = source_audit(sources)
    checkpoint("FLOOR_SOURCES", status="DISJOINT", **audit)
    checkpoint("FLOOR_PROTOCOL", status="FROZEN_BEFORE_DRAW", sources=sources,
               source_audit=pin(OUT / "FLOOR_SOURCES.json"), code=list(code.values()),
               assets=read(OUT / "BUILD.json")["files"], opening_protocol=pin(PREVIOUS),
               reader_freeze=pin(OLD_FREEZE), framing=verify(frozen["framing"]), freeze_commit=prior.FREEZE,
               cards=83, width=4, layout="floor", supplied_sites=True,
               known_letters=720, total_letters=1027, cuts=cuts, fixed_starts=starts,
               proposal_work=frozen["proposal_work"], selection=frozen["selection"],
               reader_budget_cpu_seconds=budget, timer_reserve_cpu_seconds=frozen["timer_reserve_cpu_seconds"],
               cpu_accounting=frozen["cpu_accounting"], workers=2, order=ORDER, launch_floor_seconds=6600,
               seeds="Four independent 128-bit plant seeds and two independent 128-bit shuffle seeds.",
               draw="Step 1790's first natural-zero W4 floor deck in 64 attempts with no discarded rows.",
               shuffles={tag: source_tag(tag) for tag in ORDER if tag.endswith("-shuffle")},
               shuffle_rule="Reuse matched plant proposer inputs. Shuffle hidden-tail glyphs within each message, "
                            "keep the supplied prefixes and protected positions, and charge the full reader budget.",
               reveal="Grader runs chmod u+r only on the seed file and four answer files, "
                      "after all six decisions are committed and pushed, then verifies all byte counts and SHA-256.",
               qualification="At least 1007/1027 and every residual equivalent by independent physical replay "
                             "with a legal key reproducing all nine messages. Panel passes only with at least "
                             "three qualifying plants and both matched shuffles keyless. Oracle splits follow grading.",
               scope="Synthetic puzzles only.")
    revision = runtime.push("Freeze the W4 720-letter floor panel before drawing decks",
                            [FLOOR_PROTOCOL, OUT / "FLOOR_SOURCES.json", OUT / "STAGE3_START.json",
                             ROOT / "scripts/sw1791_floor.py", ROOT / "scripts/sw1791_panel.py"])
    assert confirm_pushed(FLOOR_PROTOCOL) == revision


def seal(runtime):
    if FLOOR_SEAL.exists():
        assert confirm_pushed(FLOOR_SEAL)
        return
    revision = confirm_pushed(FLOOR_PROTOCOL)
    frozen = read(FLOOR_PROTOCOL)
    for spec in frozen["code"] + frozen["assets"]:
        verify(spec)
    sources = frozen["sources"]
    model = generator.practice(sources)
    cuts = frozen["cuts"]
    assert list(frozen["order"]) == list(ORDER)
    seeds = {tag: secrets.randbits(128) for tag in ORDER}
    drawn, packet_pins, answer_pins, evidence = {}, {}, {}, {}
    for tag in ORDER:
        if tag in BOOKS:
            with patch.object(generator, "bank", lambda _, seed: bank("floor", seed)):
                packet, answer, detail = generator.draw(model, sources[tag], seeds[tag], cuts)
            path = WORK / "evaluator" / f"{tag}.answer.json"
            assert not path.exists(), path
            write(path, answer)
            answer_pins[tag] = pin(path)
            path.chmod(0)
            del answer
            drawn[tag] = packet
            evidence[tag] = dict(book=detail["book"], attempts=detail["attempts"],
                                 recorded_doubles=detail["stats"]["doubles"], sites=detail["sites"])
        else:
            packet, detail = matched_shuffle(drawn[source_tag(tag)], cuts, derive(seeds[tag], "shuffle"))
            evidence[tag] = dict(plant=source_tag(tag), changed=detail["changed"],
                                 protected_positions=detail["protected_positions"])
        path = WORK / "inputs" / f"{tag}.packet.json"
        write(path, packet)
        packet_pins[tag] = pin(path)
    path = WORK / "evaluator/floor-seeds.json"
    assert not path.exists(), path
    write(path, seeds)
    payload = canonical(seeds)
    seed_pin = dict(path=str(path.relative_to(ROOT)), bytes=len(payload), sha256=sha256(payload).hexdigest())
    verify(seed_pin)
    path.chmod(0)
    checkpoint("FLOOR_SEALED", status="SEALED_WITHOUT_READS", protocol_commit=revision,
               packet_commitments=packet_pins, answer_commitments=answer_pins,
               seed_commitment=seed_pin, draw_evidence=evidence, solver_runs=0, revealed_answers=0)
    commit = runtime.push("Seal four fresh W4 floor decks and two matched shuffles",
                          [FLOOR_SEAL])
    assert confirm_pushed(FLOOR_SEAL) == commit
    checkpoint("FLOOR_SEAL_PUSH", status="ALL_PACKETS_ON_ORIGIN", commit=commit, protocol_commit=revision)


if __name__ == "__main__":
    action, = sys.argv[1:]
    _, runtime = configure()
    if action == "sources":
        sources = books()
        source_audit(sources)
        print("Four local Gutenberg editions passed source intake.", flush=True)
    elif action == "seal":
        freeze(runtime)
        seal(runtime)
    else:
        raise ValueError(action)
