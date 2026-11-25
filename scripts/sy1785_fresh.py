"""Freeze and run the fresh 720-letter practice pair, then seal the handoff."""

import os
import re
import secrets
import shutil
import stat
import sys
from urllib.request import Request, urlopen

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from sy1785_run import (ARCHIVES, CLOSEOUT, MIN_CORRECT, OUT, PACKETS, V4W, WORK, WORKERS, at,
                       checkpoint, decision, end, export_packet, grade, launch, new_shuffle, seed_selection)

BOOKS = {
    "fresh-en": (4274, "Wives and Daughters", "English", "Wives-and-Daughters_4274/master/4274.txt"),
    "fresh-fi": (13850, "Panu", "Finnish", "Panu_13850/master/13850-8.txt"),
    "sealed-en1": (550, "Silas Marner", "English", "Silas-Marner_550/master/550.txt"),
    "sealed-fi1": (20272, "Helsinkiin", "Finnish", "Helsinkiin_20272/master/20272-8.txt"),
}
OPEN_SEEDS = {"fresh-en": [1785720001, 1785830001], "fresh-fi": [1785720002, 1785830002],
              "fresh-en-shuffle": 1785720030}
OPEN_CASES = ("fresh-en", "fresh-fi", "fresh-en-shuffle")
SEALED_PLANTS = ("sealed-en0", "sealed-fi0", "sealed-en1", "sealed-fi1")
SEALED_ORDER = ("sealed-en0", "sealed-fi0", "sealed-en-shuffle",
                "sealed-fi-shuffle", "sealed-en1", "sealed-fi1")
SEALED_BOOKS = {"sealed-en0": "fresh-en", "sealed-fi0": "fresh-fi",
                "sealed-en1": "sealed-en1", "sealed-fi1": "sealed-fi1"}
CAP = 1500


def book_receipts():
    from sd1716_packets import source_info
    from ws1709_generate import BOOKS as SOURCE57, decode_source, normalize

    scopes = (
        (V4W, "books"),
        (ARCHIVES[1753] / "BRACKET_PROTOCOL.json", "books"),
        (ARCHIVES[1753] / "SEALED_PROTOCOL.json", "stage2_books"),
        (ARCHIVES[1773] / "FREEZE.json", "books"),
    )
    old = [row for path, key in scopes for row in read(path)[key].values()]
    old_ids = {row.get("ebook") for row in old} | {row["id"] for row in SOURCE57.values()}
    old_titles = {normalize(row["title"]) for row in old if "title" in row}
    old_hashes = {row["normalized_sha256"] for row in old}
    old_hashes |= {row["source"]["sha256"] for row in old}
    allocation = ROOT / "results/cribshape83_1767_20261125/FREEZE.json"
    assert read(allocation)["cuts"]["720"]["S"] == read(scopes[1][0])["cuts"]["720"]
    source_dir = WORK / "sources"
    source_dir.mkdir(exist_ok=True)
    result = {}
    for tag, (ebook, title, language, mirror) in BOOKS.items():
        if awake() >= end() - CLOSEOUT:
            raise TimeoutError(f"Awake limit before downloading {title}")
        assert ebook not in old_ids and normalize(title) not in old_titles
        path = source_dir / f"pg{ebook}.txt"
        urls = (f"https://www.gutenberg.org/cache/epub/{ebook}/pg{ebook}.txt",
                f"https://www.gutenberg.org/ebooks/{ebook}.txt.utf-8",
                f"https://raw.githubusercontent.com/GITenberg/{mirror}")
        failures = []
        for url in urls:
            try:
                free_disk()
                with urlopen(Request(url, headers={"User-Agent": "Synthetic puzzle research"}),
                             timeout=12) as response:
                    raw = response.read(4_000_000)
                header, _ = decode_source(raw[:7000])
                actual_title = re.search(r"^Title:[ \t]*(.+)$", header, re.M | re.I)
                actual_lang = re.search(r"^Language:[ \t]*(.+)$", header, re.M | re.I)
                if not (actual_title and normalize(actual_title[1]).startswith(normalize(title))
                        and actual_lang and actual_lang[1].strip().casefold() == language.casefold()):
                    raise ValueError("Book header did not match")
                path.write_bytes(raw)
                body, info = source_info(path)
                assert len(body) > 25000
            except (OSError, ValueError) as error:
                failures.append(f"{url}: {error}")
                continue
            break
        else:
            raise OSError(" | ".join(failures))
        assert info["normalized_sha256"] not in old_hashes and info["source"]["sha256"] not in old_hashes
        result[tag] = info | dict(ebook=ebook, title=title, language=language, url=url,
                                  catalog=f"https://www.gutenberg.org/ebooks/{ebook}")
        old_hashes.update({info["normalized_sha256"], info["source"]["sha256"]})
    return result, [pin(path) for path, _ in scopes] + [pin(allocation)]


def freeze():
    from s83_1749_inputs import cuts
    from se1731_panel import publish
    from sh1723_run import SCHEDULE

    dev = read(OUT / "STAGE1.json")
    assert dev["status"] == "PASS" and dev["selected_s"]
    checkpoint("STAGE2_START", status="RUNNING", free_bytes=free_disk())
    sources, excluded = book_receipts()
    base = read(V4W)
    assets = read(OUT / "STAGE0.json")["assets"]
    native = WORK / "kernels.dylib"
    shutil.copy2(at(assets["kernels.dylib"]), native)
    assets = assets | {"native_proposer": pin(native)}
    assert assets["native_proposer"]["sha256"] == assets["kernels.dylib"]["sha256"]
    source_shape = read(ARCHIVES[1753] / "BRACKET_PROTOCOL.json")["cuts"]["720"]
    assert source_shape == cuts(720) and sum(source_shape) == 720
    paths = sorted((ROOT / "scripts").glob("sy1785_*.py"))
    checkpoint("STAGE2", status="FROZEN_BEFORE_FRESH_DRAW", symbolic_rows=dev["selected_s"],
               selected_rule=pin(OUT / "STAGE1_START.json"), stage1=pin(OUT / "STAGE1.json"),
               cards=83, framing="1753 proportional spread", cuts=source_shape, supplied=720,
               inferred=0, v4w=pin(V4W), worker_count=1, assets=assets,
               order=OPEN_CASES, open_seeds=OPEN_SEEDS, source_pins=sources,
               source_exclusion_receipts=excluded, source_exclusions=[1739, 1749, 1753, 1767, 1773],
               start_order=base["start_order"], work_counts=base["work_counts"], schedule=pin(SCHEDULE),
               reader=dict(cpu_seconds=CAP, kernel_timer_seconds=CAP, search_target_cpu_seconds=CAP,
                           footprint_limit_bytes=5 * (1 << 30), incumbent_share=.26,
                           fallback="All 128 saved rows per nonsymbolic letter; no additional proposals."),
               rule=dict(correct_min=MIN_CORRECT, reencrypted_messages=9,
                         require_match_shuffle_without_key=True,
                         full_budget_or_terminal_restricted_proof=True,
                         outcome_a="Both plants qualify and the shuffle returns no key.",
                         outcome_b="One plant qualifies and the shuffle returns no key.",
                         outcome_c="Neither plant qualifies and the shuffle returns no key."),
               sealed_on_a=dict(plants=SEALED_PLANTS, order=SEALED_ORDER,
                                min_plant_pass=3, matched_nulls=2,
                                seeds="Private 63-bit text and 64-bit key/shuffle seeds; publish the file hash."),
               code=list(map(pin, paths)))
    receipts = sorted(path for path in OUT.glob("*.json") if not path.name.startswith("FRESH_"))
    return publish("Freeze the 83-card symbolic reader at 720 practice letters", [*paths, *receipts])["STAGE2.json"]


def propose(tag, entry, rule):
    from ji1728_run import choose, proposal_row
    from s83_1739_calibrate import check_work

    order = rule["start_order"]
    schedule = read(at(rule["schedule"]))["starts"]
    rows = []
    for index in order:
        output = WORKERS / f"{tag}-v4-start{index:02d}.json"
        later = []
        if index == 18:
            base = next(row for row in rows if row["index"] == 17)
            later = [at(base[k]) for k in ("proposal", "soft")]
        timing = launch(output.stem, "native-work",
                        [entry["prefix"], entry["root"], output, index, *later], None)
        row = proposal_row(entry["prefix"], output, index, timing)
        check_work(row, schedule)
        rows.append(row)
        write(WORKERS / f"{tag}.starts.json", rows)
        print(tag, "proposal", index, row["hits"], round(timing["cpu_seconds"], 3), flush=True)
    picked = choose(rows)
    checkpoint("PROPOSALS_" + tag, status="SELECTED", starts=len(rows), selection=picked,
               rows=pin(WORKERS / f"{tag}.starts.json"), proposal_signature=entry["signature"],
               cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in rows))
    return {k: at(picked[k]) for k in ("proposal", "soft")}


def make_plant(tag, source, seeds, cuts):
    from nj1606_common import mask, replay
    from sd1716_packets import plant

    packet, answer = plant(tag, source, *seeds)
    packet = mask(packet, cuts)
    assert sum(x is not None for row in packet["crib"] for x in row) == 720
    replay(packet, answer, "L1249")
    return packet, answer


def seal_secret(path, payload):
    assert not path.exists()
    write(path, payload)
    spec = pin(path)
    path.chmod(0)
    assert stat.S_IMODE(path.stat().st_mode) == 0 and not os.access(path, os.R_OK)
    return spec


def describe(entry):
    return {k: pin(entry[k]) for k in ("packet", "root", "prefix")} | {"signature": entry["signature"]}


def sealed(rule, freeze_commit):
    from se1731_panel import publish

    assert read(OUT / "STAGE3.json")["status"] == "A"
    checkpoint("SEALED_START", status="RUNNING", free_bytes=free_disk())
    vault = WORK / "sealed-evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    seeds = {tag: [secrets.randbits(63), secrets.randbits(64)] if tag in SEALED_PLANTS
             else secrets.randbits(64) for tag in SEALED_ORDER}
    seed_spec = seal_secret(vault / "private-seeds.json", seeds)
    checkpoint("SEALED_SEED_FREEZE", status="FROZEN_BEFORE_SEALED_DRAW",
               freeze_commit=freeze_commit, seeds=seed_spec, source_keys=SEALED_BOOKS)
    seed_commit = publish("Freeze private seeds for the symbolic-row practice panel",
                          [OUT / "SEALED_SEED_FREEZE.json"])["SEALED_SEED_FREEZE.json"]
    inputs, answers, match_audits = {}, {}, {}
    for tag in SEALED_PLANTS:
        book = rule["source_pins"][SEALED_BOOKS[tag]]
        packet, answer = make_plant(tag, at(book["source"]), seeds[tag], rule["cuts"])
        answers[tag] = seal_secret(vault / f"{tag}.answer.json", answer)
        del answer
        entry = export_packet(tag, packet)
        inputs[tag] = describe(entry)
        if tag.endswith("0"):
            null_tag = tag.removesuffix("0") + "-shuffle"
            null, audit = new_shuffle(packet, seeds[null_tag])
            control = export_packet(null_tag, null)
            assert control["signature"] == entry["signature"]
            inputs[null_tag] = describe(control)
            # The private seed itself belongs only in the evaluator file.
            match_audits[null_tag] = {k: v for k, v in audit.items() if k != "seed"}
    assert set(inputs) == set(SEALED_ORDER)
    for spec in [*answers.values(), seed_spec]:
        path = ROOT / spec["path"]
        assert stat.S_IMODE(path.stat().st_mode) == 0 and path.stat().st_size == spec["bytes"]
    checkpoint("SEALED_INPUTS", status="SEALED_UNREAD", freeze_commit=freeze_commit,
               freeze=pin(OUT / "STAGE2.json"), answers=answers, seeds=seed_spec, seed_commit=seed_commit, inputs=inputs,
               order=SEALED_ORDER, shuffles=match_audits, grader_reopens=0, reader_attempts=0,
               source_keys=SEALED_BOOKS,
               rule="At least 3 of 4 plants qualify at 98% with 9 exact re-encryptions. Both matched shuffles must produce no key.")
    publish("Seal the fresh 720-letter symbolic-row practice panel",
            [OUT / "SEALED_INPUTS.json", OUT / "SEALED_START.json"])


def opened():
    from se1731_panel import confirm_pushed

    frozen = OUT / "STAGE2.json"
    freeze_commit = confirm_pushed(frozen)
    rule = read(frozen)
    assert rule["status"] == "FROZEN_BEFORE_FRESH_DRAW"
    for spec in rule["code"]:
        at(spec)
    for spec in rule["assets"].values():
        at(spec)
    checkpoint("STAGE3_START", status="RUNNING", freeze_commit=freeze_commit, free_bytes=free_disk())
    entries, answers = {}, {}
    for tag in OPEN_CASES[:2]:
        packet, answer = make_plant(tag, at(rule["source_pins"][tag]["source"]),
                                    rule["open_seeds"][tag], rule["cuts"])
        entries[tag] = export_packet(tag, packet)
        path = PACKETS / f"{tag}.opened-answer.json"
        write(path, answer)
        answers[tag] = path
    null_tag = OPEN_CASES[-1]
    null, checks = new_shuffle(read(entries["fresh-en"]["packet"]), rule["open_seeds"][null_tag])
    entries[null_tag] = export_packet(null_tag, null)
    assert entries[null_tag]["signature"] == entries["fresh-en"]["signature"]
    checkpoint("FRESH_INPUTS", status="DRAWN", freeze_commit=freeze_commit, sources=rule["source_pins"],
               inputs={tag: describe(entry) for tag, entry in entries.items()},
               opened_references={tag: pin(path) for tag, path in answers.items()}, shuffle=checks)
    trial = {}
    for tag in OPEN_CASES:
        match = tag == null_tag
        proposal = ({k: entries["fresh-en"][k] for k in ("proposal", "soft")} if match
                    else propose(tag, entries[tag], rule))
        entries[tag].update(proposal)
        picked, select_time = seed_selection(tag, entries[tag])
        row = decision(tag, entries[tag], picked, rule["symbolic_rows"], CAP, full_budget=True)
        proposal_cpu = 0 if match else read(OUT / f"PROPOSALS_{tag}.json")["cpu_seconds"]
        checkpoint("FRESH_DECISION_" + tag, **row, selection_receipt=pin(picked), selection_timing=select_time,
                   inputs=describe(entries[tag]), reused_proposal_from="fresh-en" if match else None,
                   proposal_cpu_seconds=proposal_cpu)
        trial[tag] = row | dict(proposal_cpu_seconds=proposal_cpu,
                                grade=grade(tag, entries[tag], row, control=match,
                                            truth=None if match else read(answers[tag])))
    qualified = sum(trial[tag]["grade"]["qualifies"] for tag in OPEN_CASES[:2])
    control = trial[null_tag]["grade"]
    outcome = ("FALSE_READ" if control["has_key"] else "INCOMPLETE" if not control["keyless_within_budget"]
               else ("C", "B", "A")[qualified])
    checkpoint("STAGE3", status=outcome, cases=trial, plants_qualified=qualified,
               shuffle_keyless=control["keyless_within_budget"], freeze_commit=freeze_commit)
    checkpoint("TRACKED_ROW", status=outcome, cards=83, supplied=720, mode="opened",
               starts=19, reader_cpu_budget=CAP, symbolic_rows=rule["symbolic_rows"],
               plants_qualified=qualified, shuffle_keyless=control["keyless_within_budget"])
    if outcome == "A":
        sealed(rule, freeze_commit)


def main():
    environment(WORK / "tmp")
    interruptible()
    mode = sys.argv[1]
    if mode == "freeze":
        freeze()
    elif mode == "opened":
        opened()
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
