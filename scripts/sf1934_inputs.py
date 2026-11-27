"""Choose public Finnish sources and generate 600-letter W4 practice packets."""

from collections import Counter
from hashlib import sha256
import re
from secrets import randbits
from stat import S_IMODE
from unittest.mock import patch

import sj1902_intake as wiring
import sw1791_floor
from ft1578_runtime import ROOT, pin, read, verify, write
from se1731_panel import checked, git
from sf1934_run import RESERVE, WORK, begin, checkpoint, receipt, remaining

TAGS = ("R1", "R2", "S1", "S2", "S3", "S4")
VAULT = WORK / "evaluator/sealed.json"
OPENED = WORK / "evaluator/rehearsal.json"
CATALOGUE = WORK / "sources/GUTINDEX.ALL"
DRAW_LIMIT = 64


class InvalidCopySupply(Exception):
    """A detected copy conflicts with the planted text used to check the supply."""


def source_candidates(used):
    index = CATALOGUE.read_text(encoding="utf-8-sig")
    books = {}
    for entry in index.split("\n\n"):
        if "[Language: Finnish]" not in entry:
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", entry.strip().splitlines()[0])
        if match is None:
            continue
        title, author, number = match[1], match[2], int(match[3])
        if number in used or len(title) < 7 or re.search(r"\(\d+/\d+\)", title):
            continue
        if re.search(r"näytelmä|runous|runoelma|farssi|lyriikka", entry, re.I):
            continue
        books[number] = dict(id=number, title=title, author=author, language="Finnish",
                             raw={"sha256": f"unfetched-raw-{number}"},
                             normalized_sha256=f"unfetched-normalized-{number}")
    ordered = sorted(books, key=lambda number: sha256(f"1934/public-source/{number}".encode()).digest())
    return {number: books[number] for number in ordered[:80]}


def audit_sources():
    begin("SOURCES")
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    catalogue = read(ROOT / wiring.RESERVATION)
    usage = read(ROOT / wiring.panel.USAGE_1083)
    catalogued = {row["book"] for row in catalogue["books"]}
    used = set(usage["used_ids"])
    candidates = source_candidates(used)
    paths = [p for p in wiring.source_paths(revision)
             if not re.search(r"frontiers_1930|fr1930_|softties_1933|st1933_", p)]
    checks = {step: sum(f"_{step}_" in path for path in paths)
              for step in (1791, 1876, 1885, 1887, 1896, 1902, 1926)}
    assert all(checks.values()), checks
    # The earlier inventory listed an entire catalogue. The separate usage
    # receipt and all other reservations remain exclusions.
    eligible = lambda hits: set(hits) <= {wiring.RESERVATION}
    with patch.object(wiring, "WORK", WORK):
        initial = wiring.compare(revision, paths, candidates)
        downloaded, unavailable, authors = {}, {}, set()
        with patch.object(sw1791_floor, "WORK", WORK):
            for number, book in candidates.items():
                if not eligible(initial[number]) or book["author"] in authors:
                    continue
                try:
                    source = sw1791_floor.fetch_book(
                        (number, book["title"], book["author"], book["language"]))
                except (OSError, RuntimeError) as error:
                    unavailable[number] = str(error)
                    continue
                downloaded[number] = source
                authors.add(book["author"])
                if len(downloaded) >= 8:
                    break
        matches = wiring.compare(revision, paths, downloaded) if downloaded else {}
    chosen = [book for number, book in downloaded.items() if eligible(matches[number])]
    chosen = list({book["normalized_sha256"]: book for book in chosen}.values())
    selected = dict(zip(TAGS, chosen[:len(TAGS)]))
    checkpoint("SOURCES", "RESERVED" if len(selected) == len(TAGS) else "INSUFFICIENT",
               origin_revision=revision, records_checked=len(paths), earlier_step_records=checks,
               path_list_sha256=sha256("\n".join(paths).encode()).hexdigest(),
               public_catalogue=pin(CATALOGUE), earlier_reservation=pin(ROOT / wiring.RESERVATION),
               catalogue_only_ids_checked=len(catalogued - used), allocated_ids_excluded=len(used),
               source_usage=pin(ROOT / wiring.panel.USAGE_1083),
               initial_hits={n: hits for n, hits in initial.items() if hits},
               downloaded=downloaded, digest_pass_hits=matches, unavailable=unavailable,
               selected=selected, comparison=["edition ID", "title", "raw and normalized SHA-256"])
    if len(selected) < len(TAGS):
        raise RuntimeError(f"Only {len(selected)} source reservations passed.")
    return selected


def admit_draw(model, book):
    original = wiring.allocation.apply

    def check_supply(*args):
        crib, tied, counts = original(*args)
        if counts["wrong"] or counts["supplied_conflicts"]:
            raise InvalidCopySupply(counts)
        return crib, tied, counts

    rejects = []
    for _ in range(DRAW_LIMIT):
        if remaining() <= RESERVE:
            raise TimeoutError("Awake limit while generating valid synthetic copy supplies")
        master = randbits(160)
        packet, truth, details = wiring.draw(model, book, master)
        maximal, trimmed = wiring.geometry.detect(packet["ciphertext"])
        windows = dict(maximal=maximal, trimmed=trimmed)
        try:
            with patch.object(wiring.allocation, "apply", check_supply):
                supplied, mask, counts = wiring.with_supply(model, packet, truth, windows, 600)
        except InvalidCopySupply as error:
            rejects.append(error.args[0])
            continue
        return supplied, mask, counts, windows, truth, details, master, rejects
    raise RuntimeError(f"All {DRAW_LIMIT} draws for edition {book['id']} failed the inherited copy check")


def make_cases(tags, shuffle_tags, sealed):
    sources = read(receipt("SOURCES"))["selected"]
    books = {tag: sources[tag] for tag in tags}
    bodies = {book["id"]: wiring.parse_body(checked(book["raw"]).read_text(
        encoding="utf-8-sig"))[1] for book in books.values()}
    frame = read(wiring.geometry.FRAME)["framing"]
    model = wiring.Practice(frame, bodies)
    assert len(model.windows) == 18
    packets, answers = {}, {}
    detector = ROOT / verify(read(receipt("ASSETS"))["detector"])["path"]
    with patch.multiple(wiring, INPUTS=WORK / "packets", DETECTOR=detector), patch.object(
            wiring.geometry, "DETECTOR", detector):
        for tag, book in books.items():
            supplied, mask, counts, windows, truth, details, master, rejects = admit_draw(model, book)
            shuffle_seed = randbits(160)
            answers[tag] = dict(key=truth, draw=details, master=master, shuffle_seed=shuffle_seed,
                                book=book["id"], windows=windows)
            packets[tag] = wiring.packet_files(tag, supplied, mask, counts, source=book["id"],
                                               detected_windows=len(windows["maximal"]),
                                               invalid_copy_draws=rejects,
                                               known_key_roundtrip=details["physical"])
            if tag not in shuffle_tags:
                continue
            with patch.object(wiring.cr1413_prepare, "matched_null",
                              wiring.ladder.shuffle_with_fixed_messages):
                shuffled, evidence = wiring.ties.shuffle(supplied, windows, shuffle_seed)
            assert all(shuffled[k] == v for k, v in supplied.items() if k != "ciphertext")
            assert all(Counter(a) == Counter(b) for a, b in zip(
                supplied["ciphertext"], shuffled["ciphertext"], strict=True))
            assert all(a == b for orig, shuf, crib in zip(
                supplied["ciphertext"], shuffled["ciphertext"], supplied["crib"], strict=True)
                       for a, b, letter in zip(orig, shuf, crib, strict=True) if letter is not None)
            assert evidence["changed"] > 0 and evidence["windows_preserved"]
            evidence.pop("seed")
            control = f"{tag}-shuffle"
            packets[control] = wiring.packet_files(control, shuffled, mask, counts,
                                                   matched=tag, shuffle=evidence)
    assert len({x["master"] for x in answers.values()}) == len(tags)
    assert len({p["packet"]["sha256"] for p in packets.values()}) == len(packets)
    vault = VAULT if sealed else OPENED
    assert not vault.exists()
    write(vault, answers)
    commitment = pin(vault)
    vault.chmod(0 if sealed else 0o600)
    assert S_IMODE(vault.stat().st_mode) == (0 if sealed else 0o600)
    return packets, commitment


if __name__ == "__main__":
    audit_sources()
