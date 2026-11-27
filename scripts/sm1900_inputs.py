"""Rebuild the opened practice decks and compare equal-count crib shapes."""

from collections import Counter
from hashlib import sha256
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
from time import process_time
from urllib.request import urlopen
from unittest.mock import patch

import cp1876_pilot as ties
from ctw1873_practice import FRAME
import ctw1873_practice as geometry
from el1774_model import Practice
import ex1890_exposure as archive_tools
import fl1887_intake as ladder
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
import lw1780_data
from lw1780_layout import physical
from nj1775_model import bank
from nj1775_run import parse_body

WORK = ROOT / "generated/shortmsg_1900"
OUT = ROOT / "results/shortmsg_1900_20261127"
OLD = ROOT / "results/finladder_1887_20261127"
OLD_1894 = ROOT / "results/altmenu_1894_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
RUNGS = {"FA": (600, 480, 360), "FB": (600, 480, 360), "EN1": (600,)}
RULE_C = ("Fill prefixes in increasing message length, breaking ties by original message order. "
          "Fill each message completely before starting the next. Apply the archived one-hop "
          "copy ties to this original supply mask.")
SPREAD = (
    "For FA and FB, reserve one letter per message and distribute the remaining letters over the nine reset-anchored prefixes.",
    "From 12 seeded starts, climb by exchanging prefix length between two messages to maximize distinct reachable copies. Break ties lexicographically.",
)
RESERVE = 300
CPU_START = process_time()


def receipt(label):
    return OUT / f"sm1900_{label}.json"


def local(tag, kind):
    return WORK / "inputs" / f"sm1900_{tag}.{kind}.json"


def remaining():
    start = read(receipt("START"))
    return start["start_awake"] + start["awake_limit"] - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - CPU_START + children.ru_utime + children.ru_stime


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(12600 - left, 3), awake_remaining=round(left, 3),
               invocation_cpu_seconds=round(cpu(), 6), **fields)
    write(receipt(label), row)
    print(label, fields.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(label, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Awake closeout reserve reached before {label}")
    return checkpoint(f"{label}_START", status="RUNNING", free_bytes=free_disk(), **fields)


def archived(spec):
    for directory in (ROOT, LANE2):
        path = directory / spec["path"]
        if path.is_file():
            verify(spec, path)
            return path
    raise FileNotFoundError(spec["path"])


def fold_pending():
    ledger = ROOT / "notes/IDEAS.md"
    rows = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        mark = f"<!-- FOLDED1900 {spec['path']} {spec['sha256']} -->"
        body = ledger.read_text()
        if mark not in body:
            handoff = re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", path.read_text().strip())
            with ledger.open("a") as stream:
                stream.write(f"\n\n{mark}\n{handoff}\n")
        path.unlink()
        rows.append(spec)
    return rows


def fetch_source(book):
    try:
        path = archived(book["raw"])
    except FileNotFoundError:
        path = WORK / "sources" / f"pg{book['id']}.txt"
        if not path.exists():
            errors = []
            for url in (book["fetch_url"], f"https://www.gutenberg.org/files/{book['id']}/{book['id']}-0.txt"):
                try:
                    with urlopen(url, timeout=25) as stream:
                        raw = stream.read(book["raw"]["bytes"] + 1)
                    if len(raw) != book["raw"]["bytes"] or sha256(raw).hexdigest() != book["raw"]["sha256"]:
                        raise ValueError(f"Public byte pin differs at {url}")
                except (OSError, ValueError) as error:
                    errors.append(str(error))
                    continue
                path.write_bytes(raw)
                break
            else:
                raise OSError("; ".join(errors))
    source = verify(book["raw"], path)
    _, body = parse_body(path.read_text(encoding="utf-8-sig"))
    assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
    return body, source


def archived_deck(tag, old, books):
    if tag == "EN1":
        parent = ties.PREVIOUS
        book = read(parent / "ctw1873_SOURCES.json")["books"]["en1"]
        with patch.object(ties, "checked", archived):
            body = ties.book_body(book)
        source = pin(archived(book["raw"]))
        case = read(parent / "ctw1873_STAGE1.json")["cases"]["en1"]
        seed, cuts, expected = geometry.seed("en1", "deck"), case["cuts"], case["files"]["key"]
    else:
        book = books[tag]
        body, source = fetch_source(book)
        declaration = old["declarations"][tag]
        seed, cuts, expected = declaration["seed"], [1] * 9, declaration["answer"]
        assert seed == ladder.seed(tag, "deck")
    model = Practice(read(FRAME)["framing"], {book["id"]: body})
    with patch.object(lw1780_data, "bank", lambda _, s: bank("floor", s)):
        deck, truth, _ = lw1780_data.draw(model, book, seed, cuts)
    assert len(ladder.canonical(truth)) == expected["bytes"]
    assert archive_tools.digest(truth) == expected["sha256"]
    if tag == "EN1":
        specs = read(ties.PREVIOUS / "ctw1873_CLOSEOUT.json")["retained_files"]
        orig = next(s for s in specs if s["path"].endswith("/ctw1873_en1.untied.json"))
        assert archive_tools.digest(deck) == orig["sha256"]
    else:
        assert archive_tools.digest(deck["ciphertext"]) == declaration["cipher_sha256"]
        assert deck["sites"] == declaration["sites"]
    assert deck["sites"] == list(bank("floor", seed))
    return deck, truth, source, seed


def write_pinned(path, data, expected=None):
    write(path, data)
    return verify(expected, path) if expected else pin(path)


def intake():
    begin("STAGE0")
    folded = fold_pending() or (read(receipt("FOLD")) or {}).get("handoffs", [])
    if folded:
        write(receipt("FOLD"), dict(handoffs=folded))
        from subprocess import run
        import sys

        run([sys.executable, "-B", "scripts/build_research_map.py"], check=True)
        run(["node", "tests/test_research_map.cjs"], check=True)
    old_path = OLD / "fl1887_FREEZE.json"
    old = read(old_path)
    for spec in (*old["code"], *old["historical_protocols"], old["reader_freeze"]):
        verify(spec)
    assets = {}
    pins = read(ties.receipt("STAGE0"))["native_assets"]
    for name, spec in pins.items():
        dest = WORK / "assets" / name
        copy2(archived(spec), dest)
        assets[name] = verify(old["assets"][name], dest)
    detector_spec = read(ties.PREVIOUS / "ctw1873_STAGE0.json")["detector"]
    detector = WORK / "assets" / "detect.dylib"
    copy2(archived(detector_spec), detector)
    detector_pin = verify(detector_spec, detector)
    books = read(OLD / "fl1887_SOURCES.json")["chosen"]
    archive_600 = read(OLD / "fl1887_CERTIFICATES.json")["rungs"]["600"]
    old_en_mask = read(OLD_1894 / "am1894_INTAKE.json")["decks"]["EN1"]["frozen"]["600"]["mask"]
    old_en_packet = read(ties.receipt("STAGE1_INPUTS"))["inputs"]["en1-tied"]["packet"]
    decks = {}
    for tag, quotas in RUNGS.items():
        deck, truth, source, seed = archived_deck(tag, old, books)
        with patch.object(geometry, "DETECTOR", detector):
            maximal, trimmed = geometry.detect(deck["ciphertext"])
        windows = dict(maximal=maximal, trimmed=trimmed)
        if tag == "EN1":
            specs = read(ties.PREVIOUS / "ctw1873_CLOSEOUT.json")["retained_files"]
            expected_windows = next(s for s in specs if s["path"].endswith("/ctw1873_en1.windows.json"))
        else:
            expected_windows = old["declarations"][tag]["windows"]
        if tag == "EN1":
            archived_windows = read(archived(expected_windows))
            assert all(archive_tools.digest(archived_windows[field]) == archive_tools.digest(data)
                       for field, data in windows.items())
            windows = archived_windows
        windows_pin = write_pinned(local(tag, "windows"), windows, expected_windows)
        spread = {}
        for quota in quotas:
            cuts, rule = archive_tools.supply_reference(tag, truth, windows, quota)
            packet, mask, _ = archive_tools.make_packet(deck, truth, windows, cuts)
            if tag == "EN1":
                expected_packet, expected_mask = old_en_packet, old_en_mask
            else:
                archived_rung = old["declarations"][tag]["rungs"][str(quota)]
                assert list(cuts) == archived_rung["cuts"]
                expected_packet, expected_mask = archived_rung["packet"], archived_rung["mask"]
            label = f"{tag}-{quota}-spread"
            spread[str(quota)] = dict(packet=write_pinned(local(label, "packet"), packet, expected_packet),
                                      mask=write_pinned(local(label, "mask"), mask, expected_mask),
                                      cuts=list(cuts), allocation=rule)
            if quota == 600:
                known = physical(packet, truth, frozen_law=False)
                assert known == dict(messages=9, letters=1027, forward=True, reverse=True, decoded=True)
                archived_read = None
                if tag in archive_600:
                    candidate = archive_tools.reconstruct(truth, archive_600[tag])
                    assert archive_tools.digest(candidate) == archive_600[tag]["recovered_key_sha256"]
                    with patch.object(ladder, "remaining", remaining):
                        archived_read = ladder.certify(packet, truth, candidate)
                    assert archived_read["read"] and archived_read["correct"] == archive_600[tag]["correct"]
        decks[tag] = dict(source=source, seed=seed, lengths=list(map(len, truth["plaintext"])),
                          answer=write_pinned(local(tag, "answer"), truth), windows=windows_pin,
                          spread=spread, planted_round_trip=known, archived_600_read=archived_read)
    checkpoint("STAGE0", status="PASS", decks=decks, prior_freeze=pin(old_path),
               folded=folded, detector=detector_pin, assets=assets, spread_rule=SPREAD,
               overlap="Steps 1767 and 1773 tested L1249 at 720 or more. Step 1890 balances adjacent-pair exposure. The ledger and map have no same-deck W4 rule C experiment at these quotas.")


def concentrated(lengths, quota):
    cuts = [0] * len(lengths)
    for m in sorted(range(len(lengths)), key=lambda i: (lengths[i], i)):
        cuts[m] = min(lengths[m], quota)
        quota -= cuts[m]
        if quota == 0:
            return cuts
    raise ValueError("Supply exceeds total message length")


def exposure(packet, mask, effective):
    """Count ordered pairs by acting row and exclude each message's terminal use."""
    pairs = Counter()
    uses = Counter()
    active = lambda code: code != 0 if effective else code == 1
    for msg, marks in zip(packet["crib"], mask["mask"], strict=True):
        for x, y, u, v in zip(msg, msg[1:], marks, marks[1:]):
            if active(u):
                uses[x] += 1
                if active(v):
                    pairs[x, y] += 1
    pair_rows = Counter()
    for (x, _), hits in pairs.items():
        pair_rows[x] += hits
    return dict(supplied=sum(active(code) for row in mask["mask"] for code in row),
                adjacent_pairs=sum(pairs.values()), distinct_pairs=len(pairs),
                adjacent_pairs_per_row=[pair_rows[x] for x in range(packet["a"])],
                zero_adjacent_rows=[x for x in range(packet["a"]) if not pair_rows[x]],
                supplied_uses_per_row=[uses[x] for x in range(packet["a"])],
                zero_supplied_rows=[x for x in range(packet["a"]) if not uses[x]])


def mask_stats(packet, mask, quota):
    base, tied = (exposure(packet, mask, effective) for effective in (False, True))
    assert base["supplied"] == sum(mask["cuts"]) == quota
    assert tied["supplied"] == sum(x is not None for row in packet["crib"] for x in row)
    cuts = ties.cuts(packet["crib"])
    return dict(original=base, effective=tied, contiguous=sum(cuts), contiguous_cuts=cuts,
                whole_original=sum(cut == len(row) for cut, row in zip(mask["cuts"], packet["crib"], strict=True)))


def build():
    begin("STAGE1", rule=RULE_C, reader_calls=0)
    stage0 = read(receipt("STAGE0"))
    cases = {}
    for tag, deck in stage0["decks"].items():
        truth, windows = (read(ROOT / verify(deck[field])["path"]) for field in ("answer", "windows"))
        for quota_string, spread in deck["spread"].items():
            quota = int(quota_string)
            key = f"{tag}-{quota}"
            packet, mask = (read(ROOT / verify(spread[field])["path"]) for field in ("packet", "mask"))
            cuts = concentrated(deck["lengths"], quota)
            c_packet, c_mask, _ = archive_tools.make_packet(packet, truth, windows, cuts)
            entry = dict(packet=write_pinned(local(key, "packet"), c_packet),
                         mask=write_pinned(local(key, "mask"), c_mask), cuts=cuts,
                         concentrated=mask_stats(c_packet, c_mask, quota), spread=mask_stats(packet, mask, quota))
            if quota == 480:
                detector = ROOT / stage0["detector"]["path"]
                seed = ladder.seed(tag, "shuffle")
                with patch.object(geometry, "DETECTOR", detector), patch(
                    "cr1413_prepare.matched_null", ladder.shuffle_with_fixed_messages
                ):
                    shuffle, audit = ties.shuffle(c_packet, windows, seed)
                assert all(g == h for code, g, h in zip(
                    sum(c_mask["mask"], []), sum(c_packet["ciphertext"], []), sum(shuffle["ciphertext"], [])
                ) if code)
                entry["shuffle"] = dict(packet=write_pinned(local(key + "-shuffle", "packet"), shuffle), audit=audit)
            cases[key] = entry
    checkpoint("STAGE1", status="PACKETS_BUILT", cases=cases, reader_calls=0, rule=RULE_C)
