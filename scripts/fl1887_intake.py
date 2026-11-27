"""Verify old W4 puzzle results and prepare fresh Finnish copy-supply packets."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations
import re
from shutil import copy2
from unittest.mock import patch

import cp1876_allocate as allocation
import cp1876_pilot as prior
import cr1413_prepare
import ctw1873_practice as geometry
import if1878_floor as equivalence
import lw1780_data
import sw1791_floor
from cz1759_packets import window_counts
from el1774_model import Practice
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from lw1780_layout import physical
from nj1775_model import bank
from nj1775_run import parse_body
from rc1879_moves import row_grades
from se1731_panel import checked, git
from wr1784_rule import bans, row_legal

OUT = ROOT / "results/finladder_1887_20261127"
WORK = ROOT / "generated/finladder_1887"
SCRIPT = ROOT / "scripts/fl1887_intake.py"
START = "2026-11-27T01:05:01+00:00"
AWAKE_LIMIT = 12600
QUOTAS = (600, 480, 360)
CASES = ("FA", "FB")
CANDIDATES = (
    (77556, "Anita Sorjola", "Martti Wuori"),
    (29127, "Epäilijä", "Kalle Aho"),
    (78620, "Puolan paanit", "Eino Leino"),
    (53633, "Pyhän Julianuksen legenda", "Gustave Flaubert"),
)
RESERVATIONS = "results/starprop_1083_20261105/RESERVATIONS1083.json"
USAGE = "results/starprop_1083_20261105/SOURCE_USAGE1083.json"
PREFETCH = "results/known25_1493_20261120/BULK_MANIFEST.json"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
LANE1_TASK = ROOT.parent.parent / "eyeloop/prompts/iter1885_task.md"


def path(label):
    return OUT / f"fl1887_{label}.json"


def input_path(name, suffix):
    return WORK / "inputs" / f"fl1887_{name}.{suffix}.json"


def remaining():
    return read(path("START"))["start_awake"] + AWAKE_LIMIT - awake()


def checkpoint(label, **details):
    left = remaining()
    record = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - left, 3),
                  remaining_awake_seconds=round(left, 3), **details)
    write(path(label), record)
    print(label, details.get("status"), record["awake_seconds"], flush=True)
    return record


def begin(label, reserve=180):
    if remaining() <= reserve:
        raise TimeoutError(f"Awake limit reached before {label}")
    return checkpoint(f"{label}_START", status="RUNNING", free_bytes=free_disk())


def start():
    OUT.mkdir(parents=True, exist_ok=True)
    if not path("START").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
        write(path("START"), dict(utc=START, start_awake=awake() - elapsed,
                                 hard_awake_seconds=AWAKE_LIMIT, clock="CLOCK_UPTIME_RAW"))


def seed(name, purpose):
    return int.from_bytes(sha256(f"Noita/1887/{name}/{purpose}".encode()).digest()[:16], "big")


def canonical(value):
    return equivalence.encoded(value)


def load(spec):
    return read(checked(spec))


def certify(packet, truth, candidate):
    """1878's fixed-schedule count with the W4 row predicate and a pinned reset."""
    replay = physical(packet, candidate, frozen_law=False)
    known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
    assert all(row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
               for x, row in enumerate(candidate["T"]))
    edits = [[m, i, x, y] for m, (a, b) in enumerate(zip(
        truth["plaintext"], candidate["plaintext"], strict=True))
             for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    forced_reset = list(enumerate(candidate["q"]))
    fixed = prior.clean_prefix(packet) | {"names": forced_reset}
    # 1878 was L1249-only. Its separate row_legal test already implements W4;
    # the prefix-only enumerator delegates the remaining sparse crib to replay.
    with patch.multiple(equivalence, shape=lambda row: True, remaining=remaining):
        counted = equivalence.count_keys(fixed, candidate["T"], cpu_limit=15)
    assert counted["key_count"] == 1 and counted["witness"] == candidate, counted["status"]
    same_reset = truth["q"] == candidate["q"]
    correct = replay["letters"] - len(edits)
    return dict(replay=replay, correct=correct, certified=len(edits), differences=edits,
                read=correct * 100 >= 98 * replay["letters"],
                same_reset_as_plant=same_reset, exact_planted_key=candidate == truth,
                fixed_schedule_certificate={k: v for k, v in counted.items() if k != "witness"},
                reset_sha256=sha256(canonical(candidate["q"])).hexdigest())


def ledger():
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    records = {}
    pattern = re.compile(r"(?i)\b(?:W4|1791|1876)\b")
    for name in ("notes/IDEAS.md", "data/research-map.json"):
        body = git("show", f"{revision}:{name}").stdout.decode()
        lines = set()
        for match in pattern.finditer(body):
            excerpt = body[max(0, match.start() - 160):match.end() + 160]
            if re.search(r"\b(480|360)\b", excerpt) and re.search(r"Finnish|FI\d|ladder", excerpt, re.I):
                lines.add(body.count("\n", 0, match.start()) + 1)
        records[name] = dict(pin=pin(ROOT / name), candidate_lines=sorted(lines))
        assert not re.search(r"FINLADDERW4|finladder_1887", body, re.I)
    return dict(revision=revision, identical=0, records=records,
                closest="1876 optimized 480-letter allocation without reading; 1885 uses L1249 at 600; "
                        "the low-supply Finnish runs use other decks, row menus or solvers.")


def archive_checks():
    entries = read(prior.receipt("STAGE1_INPUTS"))["inputs"]
    proposals = read(prior.receipt("STAGE1_PROPOSALS"))["cases"]
    exposure = read(prior.receipt("ROW_EXPOSURE"))["decks"]
    paired, check_a = {}, {}
    for tag in prior.TAGS:
        archived, truth = prior.replay_1873(tag)
        windows = load(prior.input_pin(tag, "windows"))
        tied = geometry.copy_letters(archived["crib"], windows["trimmed"])[0]
        paired[tag] = {}
        for arm, crib in (("untied", archived["crib"]), ("tied", tied)):
            name = f"{tag}-{arm}"
            spec = entries[name]["packet"]
            recorded = checked(spec)
            packet = archived | {"crib": crib}
            assert canonical(packet) == recorded.read_bytes()
            assert canonical(packet) == checked(prior.input_pin(tag, arm)).read_bytes()
            proposal = load(proposals[name]["selection"]["proposal"])
            score = row_grades(packet, truth, proposal["T"])
            raw_letters = sorted(score["equivalent_letters"] + score["wrong_letters"])
            assert raw_letters == read(prior.receipt("STAGE1"))["grades"][tag][arm]["wrong_rows"]
            paired[tag][arm] = score | dict(
                exposure={str(x): exposure[tag]["wrong_rows"][str(x)] for x in score["wrong_letters"]})
            if tag == "fi0":
                label = ("STAGE1_DECISION_" if arm == "tied" else "STAGE1_OPTIONAL_DECISION_") + name
                decision = read(prior.receipt(label))
                recovered = load(decision["witness"])
                assert canonical(recovered) == checked(decision["witness"]).read_bytes()
                replay = physical(packet, truth, frozen_law=False)
                assert replay["letters"] == 1027
                certified = certify(packet, truth, recovered)
                assert certified["same_reset_as_plant"] and certified["correct"] == 1023
                check_a[arm] = dict(certified, packet=spec, recovered_key=decision["witness"],
                                    known_key_roundtrip=replay, packet_and_key_bytes_verified=True)
    assert check_a["tied"]["differences"] == check_a["untied"]["differences"]
    assert check_a["tied"]["recovered_key"]["sha256"] == check_a["untied"]["recovered_key"]["sha256"]
    return check_a, paired


def source_matches(revision, paths, number, title, digests=()):
    title = re.escape(title).replace(r"\ ", r"\s+")
    expression = "|".join((title, rf"(?:\bpg[\s_-]*|/(?:ebooks|epub|files)/){number}(?!\d)",
                           rf'"(?:id|ebook|book|book_id|gutenberg_id|work)"\s*:\s*"?{number}(?!\d)',
                           rf"\(\s*{number}\s*,\s*['\"]", *digests))
    return [match for start in range(0, len(paths), 1200)
            for match in geometry.search_records(revision, paths[start:start + 1200], [expression])]


def books(revision):
    lane = LANE1 / "results/finpanel_1885_20261127"
    lane_sources = lane / "fp1885_sources.json"
    if lane_sources.exists():
        selected = read(lane_sources)["selected"]
        excluded = {book["id"] for book in selected.values()}
        lane_pins = [pin(lane_sources)]
        # Also exclude any candidate named in the source audit or the frozen protocol.
        for file in (lane_sources, lane / "fp1885_protocol.json", lane / "fp1885_seal.json"):
            if file.exists():
                if file != lane_sources:
                    lane_pins.append(pin(file))
                audit_text = file.read_text()
                excluded.update(number for number, title, _ in CANDIDATES
                                if re.search(rf"\b{number}\b", audit_text) or title in audit_text)
    else:
        text = LANE1_TASK.read_text()
        lane_pins = [pin(LANE1_TASK)]
        excluded = {number for number, title, _ in CANDIDATES
                    if re.search(rf"\b{number}\b", text) or title in text}
    historical = git("ls-tree", "-r", "--name-only", revision, "--", "notes", "scripts", "results",
                     "data/reference_texts").stdout.decode().splitlines()
    blocked = re.compile(r"private|(?:^|/)(scratch|generated|raw|answer|truth|evaluator)(?:/|$)|"
                         r"(?:^|[/_])(?:TRUTH|ANSWER)(?:[_.]|$)|^results/[^/]*long", re.I)
    paths = [item for item in historical if not blocked.search(item)
             and (item.startswith(("notes/", "scripts/", "data/reference_texts/"))
                  or (item.count("/") == 2 and re.search(
                      r"source|book|corpus|protocol|freeze|reserv|allowlist|manifest|audit|stage[01]|"
                      r"intake|inputs|catalog|reproduce|usage|handoff|grade", item.split("/")[-1], re.I)))]
    catalogue, usage = (read(ROOT / record) for record in (RESERVATIONS, USAGE))
    reserved = set(catalogue["finnish_reserved_ids"]) - set(usage["used_ids"])
    initial, final, chosen, bodies = {}, {}, {}, {}
    for number, title, author in CANDIDATES:
        begin(f"SOURCE_{number}")
        if number in excluded or number not in reserved:
            initial[number] = "excluded by 1885 or absent from the unused 1083 catalogue"
            continue
        allowed = {RESERVATIONS}
        if number == 77556:
            # The initial 1493 source intake stopped before drawing any packets.
            # The final 1493 Finnish packet sources were 77996 and 76798.
            allowed.update((PREFETCH, "scripts/cf1859_sources.py",
                            "results/countfield2_1859_20261126/cf1859_source_audit.json"))
            assert "77556" not in (ROOT / "results/known25_1493_20261120/FRESH_PACKETS.json").read_text()
            assert "77556" not in (ROOT / "results/known25_1493_20261120/SOURCE_RESERVATION.json").read_text()
        initial[number] = source_matches(revision, paths, number, title)
        if any(hit.split(":", 1)[1] not in allowed for hit in initial[number]):
            continue
        if number == 77556:
            manifest = read(ROOT / PREFETCH)
            spec = next(p for p in manifest["files"] if p["path"].endswith(f"/pg{number}.txt"))
            _, body = parse_body(checked(spec).read_text(encoding="utf-8-sig"))
            book = dict(id=number, title=title, author=author, language="Finnish", raw=spec,
                        normalized_sha256=sha256(body.encode()).hexdigest(), normalized_chars=len(body),
                        catalogue=f"https://www.gutenberg.org/ebooks/{number}",
                        earlier_pin=pin(ROOT / PREFETCH), prior_prefetch_only=True)
        else:
            # Regenerate the bytes for a catalogue-pinned edition absent locally.
            with patch.object(sw1791_floor, "WORK", WORK):
                try:
                    book = sw1791_floor.fetch_book((number, title, author, "Finnish"))
                except OSError as error:
                    final[number] = {"unavailable": str(error)}
                    continue
            _, body = parse_body(checked(book["raw"]).read_text(encoding="utf-8-sig"))
            book["earlier_pin"] = pin(ROOT / RESERVATIONS)
            book["regenerated_public_bytes"] = True
        assert len(body) >= 25000 and sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        final[number] = source_matches(revision, paths, number, title,
                                      (book["raw"]["sha256"], book["normalized_sha256"]))
        if any(hit.split(":", 1)[1] not in allowed for hit in final[number]):
            continue
        chosen[CASES[len(chosen)]] = book
        bodies[number] = body
        if len(chosen) == len(CASES):
            break
    status = "PASS" if len(chosen) == len(CASES) else "INCOMPLETE"
    checkpoint("SOURCES", status=status, revision=revision, checked_records=len(paths), chosen=chosen,
               prior_catalogue=pin(ROOT / RESERVATIONS), prior_allocations=pin(ROOT / USAGE),
               lane1_records=lane_pins, lane1_excluded=sorted(excluded),
               identity_hits=initial, identity_and_digest_hits=final,
               scope="Tracked public source and protocol provenance; use absent from recorded provenance cannot be audited.")
    if status != "PASS":
        raise RuntimeError("Fewer than two eligible catalogue-pinned Finnish editions")
    assert len({book["normalized_sha256"] for book in chosen.values()}) == 2
    return chosen, bodies


def stage0():
    begin("STAGE0")
    prior_stage = read(prior.receipt("STAGE0"))
    geometry_stage = load(prior_stage["preceding_stage0"])
    archive = load(geometry_stage["prior_receipt"])
    for spec in [archive["reader_freeze"], *archive["code_pins"]]:
        geometry.pinned_version(spec, geometry.READER)
    for revision, specs in geometry_stage["additional_pins"].items():
        for spec in specs:
            geometry.pinned_version(spec, revision)
    reader_wiring = load(pin(prior.receipt("READER_WIRING")))
    verify(reader_wiring["code"])
    rule_record = read(prior.receipt("ALLOCATION_RULE"))
    verify(rule_record["code"])
    for field in ("framing", "trim", "detector"):
        verify(geometry_stage[field])
    assets = {}
    for name, spec in prior_stage["native_assets"].items():
        target = WORK / "assets" / name
        copy2(checked(spec), target)
        assets[name] = verify(spec, target)
    detector = WORK / "assets/fl1887_detect.dylib"
    copy2(checked(geometry_stage["detector"]), detector)
    ledger_check = ledger()
    check_a, check_b = archive_checks()
    checkpoint("CHECK_A", status="CERTIFIED", certified=4, total=4, arms=check_a,
               matches_owner_gate_shape_for_one_practice_deck=True)
    checkpoint("CHECK_B", status="RESCORED", decks=check_b, exposure=pin(prior.receipt("ROW_EXPOSURE")))
    source, bodies = books(ledger_check["revision"])
    checkpoint("STAGE0", status="PASS", ledger=ledger_check, assets=assets, detector=pin(detector),
               reader=geometry.READER, pinned_code_files=len(archive["code_pins"]),
               historical_checks=[pin(path(name)) for name in ("CHECK_A", "CHECK_B")],
               sources=pin(path("SOURCES")))
    return source, bodies


def shuffle_with_fixed_messages(ciphertext, effective, protected, draw_seed):
    """Use 1876's shuffler on messages that admit a nontrivial rearrangement."""
    mutable, fixed = [], {}
    for m, (glyphs, known) in enumerate(zip(ciphertext, effective, strict=True)):
        cells = [i for i, x in enumerate(known) if x < 0 and (m, i) not in protected]
        values = [glyphs[i] for i in cells]
        distinct = len(set(values)) > 1
        if distinct and len(cells) <= 7:
            distinct = False
            candidate = glyphs.copy()
            for order in set(permutations(values)):
                if list(order) == values:
                    continue
                for i, card in zip(cells, order, strict=True):
                    candidate[i] = card
                if all(x != y for x, y in zip(candidate, candidate[1:])):
                    distinct = True
                    break
        if distinct:
            mutable.append(m)
        else:
            fixed[m] = dict(eligible=len(cells), changed=0, attempts=0,
                            reason="No distinct legal rearrangement")
    assert mutable
    index = {m: i for i, m in enumerate(mutable)}
    remapped = {(index[m], i) for m, i in protected if m in index}
    changed, checks = STOCK_SHUFFLE([ciphertext[m] for m in mutable], [effective[m] for m in mutable],
                                    remapped, draw_seed)
    result = [changed[index[m]] if m in index else row.copy() for m, row in enumerate(ciphertext)]
    receipt = [checks[index[m]] if m in index else fixed[m] for m in range(len(result))]
    assert sum(item["changed"] for item in receipt) > 0
    assert all(Counter(a) == Counter(b) for a, b in zip(ciphertext, result, strict=True))
    return result, receipt


STOCK_SHUFFLE = cr1413_prepare.matched_null


def stage1(books, bodies):
    begin("STAGE1")
    detector = checked(read(path("STAGE0"))["detector"])
    model = Practice(read(geometry.FRAME)["framing"], bodies)
    entries = {}
    for tag in CASES:
        master = seed(tag, "deck")
        with patch.object(lw1780_data, "bank", lambda _, s: bank("floor", s)):
            deck, truth, draw = lw1780_data.draw(model, books[tag], master, [1] * 9)
        assert deck["sites"] == list(bank("floor", master)) and draw["stats"]["doubles"] == 0
        assert physical(deck, truth, frozen_law=False)["letters"] == 1027
        with patch.object(geometry, "DETECTOR", detector):
            maximal, trimmed = geometry.detect(deck["ciphertext"])
        windows = {"maximal": maximal, "trimmed": trimmed}
        write(input_path(tag, "answer"), truth)
        write(input_path(tag, "windows"), windows)
        by_rung = {}
        for quota in QUOTAS:
            offered, cuts = allocation.allocate(model.lengths, trimmed, quota)
            assert sum(cuts) == quota
            original, tied, diagnostic = allocation.apply(truth["plaintext"], trimmed, cuts)
            packet = deck | {"crib": tied}
            mask = [[int(x is not None) + int(x is not None and old is None)
                     for x, old in zip(row, old_row, strict=True)]
                    for row, old_row in zip(tied, original, strict=True)]
            mask_file, packet_file = (input_path(f"{tag}-{quota}", kind) for kind in ("mask", "packet"))
            write(mask_file, dict(cuts=cuts, mask=mask))
            write(packet_file, packet)
            assert diagnostic["added"] <= offered
            assert not diagnostic["wrong"] and not diagnostic["supplied_conflicts"], diagnostic
            assert physical(packet, truth, frozen_law=False) == draw["physical"]
            record = dict(packet=pin(packet_file), mask=pin(mask_file), cuts=cuts, offers=offered,
                          contiguous=sum(prior.cuts(tied)), effective=quota + diagnostic["added"],
                          **diagnostic)
            if tag == "FA":
                with patch.object(geometry, "DETECTOR", detector), patch.object(
                    cr1413_prepare, "matched_null", shuffle_with_fixed_messages
                ):
                    shuffle, audit = prior.shuffle(packet, windows, seed("FA", "shuffle"))
                dest = input_path(f"shuffle-{quota}", "packet")
                write(dest, shuffle)
                record.update(shuffle=pin(dest), shuffle_audit=audit)
            by_rung[str(quota)] = record
        entries[tag] = dict(book=books[tag]["id"], seed=master, sites=deck["sites"], attempts=draw["attempts"],
                            cipher_sha256=sha256(canonical(deck["ciphertext"])).hexdigest(),
                            known_replay=draw["physical"], answer=pin(input_path(tag, "answer")),
                            windows=pin(input_path(tag, "windows")),
                            geometry=window_counts(model.windows, maximal), rungs=by_rung)
    return checkpoint("STAGE1", status="ROUND_TRIPPED_AND_ALLOCATED", decks=entries)
