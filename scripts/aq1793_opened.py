"""Freeze, open and optionally seal the anonymous 720-letter practice trial."""

from contextlib import contextmanager
import re
import secrets
import stat
from unittest.mock import patch
from urllib.request import Request, urlopen

from ft1578_runtime import awake, free_disk, pin, read, verify, write
from ps1792_opened import code_closure, make_plant, runtime_versions
from se1731_panel import confirm_pushed, publish
from sy1785_fresh import seal_secret

from aq1793_run import (ASSETS, BUDGET, OLD, OUT, PACKETS, ROOT, RULE, WORK, WORKERS,
                        archive, begin, checkpoint, end, grade_case, launch, meter, read_case)

FREEZE = OUT / "STAGE2.json"
BOOKS = {"en": (1023, "Bleak House", "English"),
         "fi": (11296, "Työmiehen vaimo", "Finnish")}
OPEN_SEEDS = {"opened-en": [1793720001, 1793830001], "opened-fi": [1793720002, 1793830002],
              "opened-en-shuffle": 1793720030}
OPEN_MATCH = {"opened-en-shuffle": "opened-en"}
PROBE_SEEDS = {"probe-en": [1793600001, 1793630001], "probe-fi": [1793600002, 1793630002]}
SEALED_PLANTS = ("sealed-en0", "sealed-fi0", "sealed-en1", "sealed-fi1")
SEALED_MATCH = {"sealed-en-shuffle": "sealed-en0", "sealed-fi-shuffle": "sealed-fi0"}
SEALED_ORDER = (*SEALED_PLANTS[:2], *SEALED_MATCH, *SEALED_PLANTS[2:])
LIFT = ("After pushing all six decisions, chmod u+r on the named seed and answer files only. "
        "Verify each SHA-256 and size against its pushed commitment before grading. "
        "Any mismatch voids the panel.")
SOURCES = (
    "results/sealed83_840_1739_20261124/V4W_FREEZE.json",
    "results/bracket83_1749_20261125/BRACKET_PROTOCOL.json",
    "results/bracket83_1749_20261125/SEALED_PROTOCOL.json",
    "results/sealcrib720_1773_20261125/FREEZE.json",
    "results/soundsym_1786_20261125/PROTOCOL.json",
    "results/soundsym_1786_20261125/STAGE0.json",
    "results/soundsym_1786_20261125/STAGE3.json",
    "results/portsym_1792_20261125/STAGE2.json",
    "scripts/s83_1749_inputs.py",
    "scripts/sd1716_packets.py",
    "scripts/ws1709_generate.py",
    "scripts/sy1785_fresh.py",
    "scripts/sd1786_fresh.py",
)
OWNED = ("reader", "worker", "run", "checks", "opened")


@contextmanager
def fresh_helpers():
    import sd1786_fresh

    with patch.multiple(sd1786_fresh, OUT=OUT, WORK=WORK, PACKETS=PACKETS, WORKERS=WORKERS,
                        worker=launch, stage=checkpoint):
        yield sd1786_fresh


def get_sources():
    from sd1716_packets import source_info
    from ws1709_generate import decode_source, normalize

    reviewed = {path: (ROOT / path).read_text() for path in SOURCES}
    parent = WORK / "sources"
    parent.mkdir(exist_ok=True)
    books = {}
    for lang, (number, title, language) in BOOKS.items():
        name = re.compile(rf"(?<![a-z]){re.escape(normalize(title))}(?![a-z])")
        ref = re.compile(rf"(?:pg[:_-]?|ebooks/|epub/|(?<=\W)){number}(?!\d)", re.I)
        assert not any(name.search(normalize(text)) or ref.search(text) for text in reviewed.values())
        destination = parent / f"pg{number}.txt"
        mirror = "/".join(str(number)[:-1]) + "/" + str(number)
        urls = (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8",
                f"https://mirrors.xmission.com/gutenberg/{mirror}/{number}-0.txt",
                f"https://mirrors.xmission.com/gutenberg/{mirror}/{number}.txt")
        failures = []
        for url in urls:
            try:
                free_disk()
                with urlopen(Request(url, headers={"User-Agent": "Synthetic puzzle study"}),
                             timeout=18) as response:
                    raw = response.read(4_000_000)
                header, _ = decode_source(raw[:8000])
                source_title = re.search(r"^Title:[ \t]*(.+)$", header, re.M | re.I)
                source_lang = re.search(r"^Language:[ \t]*(.+)$", header, re.M | re.I)
                marker = rf"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK {number} \*\*\*"
                title_ok = (normalize(source_title[1]).startswith(normalize(title)) if source_title else
                            re.search(marker, header, re.M | re.I) and any(
                                normalize(line) == normalize(title) for line in header.splitlines()[:30]))
                if not (title_ok and source_lang and source_lang[1].strip().casefold() == language.casefold()):
                    raise ValueError("Gutenberg header disagrees with catalogued book")
                destination.write_bytes(raw)
                body, spec = source_info(destination)
                assert len(body) > 25000
            except (OSError, ValueError) as error:
                failures.append(f"{url}: {error}")
                continue
            break
        else:
            raise OSError(" | ".join(failures))
        assert all(spec["normalized_sha256"] not in text and spec["source"]["sha256"] not in text
                   for text in reviewed.values())
        books[lang] = spec | dict(title=title, ebook=number, language=language, download=url,
                                  catalogue=f"https://www.gutenberg.org/ebooks/{number}")
    return books, [pin(ROOT / path) for path in SOURCES]


def freeze():
    from s83_1749_inputs import cuts
    from sd1716_packets import GEOMETRY

    started = begin("STAGE2")
    dev = read(OUT / "STAGE1.json")
    assert dev["status"] == "PASS" and not FREEZE.exists()
    plan = archive.at(dev["plan"])
    old = read(OLD / "STAGE2.json")
    assert cuts(720) == old["cuts"] and pin(GEOMETRY) == old["synthetic_geometry"]
    assert sorted(old["start_order"]) == list(range(19))
    files = [ROOT / "scripts" / f"aq1793_{part}.py" for part in OWNED]
    books, reviewed = get_sources()
    checkpoint("STAGE2", status="FROZEN_BEFORE_DRAW", development=pin(OUT / "STAGE1.json"),
               plan=pin(plan), rare_rule=read(plan)["rare_rule"], grade=RULE,
               books=books, reviewed_prior_books=reviewed, code=code_closure(files),
               assets=read(OUT / "STAGE0.json")["assets"], runtime=runtime_versions(),
               schedule=old["schedule"], v4w=old["v4w"], protected_geometry_pin=old["protected_geometry_pin"],
               synthetic_geometry=old["synthetic_geometry"], start_order=old["start_order"],
               work_counts=old["work_counts"], selected={"rule": "sound"}, reader_cpu_seconds=BUDGET,
               cards=83, workers=1, footprint_bytes=5 << 30, supplied=720, inferred=0,
               floor_sites=[83*x//27 for x in range(27)], cuts=cuts(720),
               seeds=OPEN_SEEDS, order=tuple(OPEN_SEEDS), matches=OPEN_MATCH,
               shuffle="Preserve supplied prefix, protected framing, glyph histogram and no adjacent repeats. "
                       "Verify matching proposal signature before reusing the donor's proposal.",
               outcomes={"A": "2/2 with keyless shuffle", "B": "1/2 with keyless shuffle",
                         "C": "0/2 with keyless shuffle", "FALSE_READ": "shuffle yields a legal key"},
               sealed={"plants": SEALED_PLANTS, "matches": SEALED_MATCH, "order": SEALED_ORDER,
                       "gate": "3/4 qualify with both shuffles keyless", "lift": LIFT},
               probe={"condition": "Outcome A and at least 4200 awake seconds remain",
                      "cuts": cuts(600), "seeds": PROBE_SEEDS, "order": tuple(PROBE_SEEDS)},
               cpu_seconds=meter() - started)
    commit = publish("Freeze anonymous rare-letter recovery at 720 practice letters",
                     [*files, *sorted(OUT.glob("*.json"))])[FREEZE.name]
    return checkpoint("FREEZE_PUSH", status="PUSHED", commit=commit, protocol=pin(FREEZE))


def frozen():
    commit = confirm_pushed(FREEZE)
    rule = read(FREEZE)
    assert rule["runtime"] == runtime_versions()
    for spec in (*rule["code"], *rule["assets"].values(), rule["plan"], rule["schedule"], rule["v4w"],
                 rule["synthetic_geometry"], rule["protected_geometry_pin"]):
        archive.at(spec)
    return rule, commit


def experiment(label, rule, freeze_commit, seeds, order, cuts, matches):
    from sc1409_replay_io import text_hash

    started = begin(label)
    vault = WORK / f"{label.lower()}-evaluator"
    vault.mkdir(mode=0o700)
    entries, answers, digests, shuffle_rows = {}, {}, {}, {}
    with fresh_helpers() as helper:
        for tag in order:
            if tag in matches:
                donor = entries[matches[tag]]
                packet, audit = archive.new_shuffle(read(donor["packet"]), seeds[tag])
                entries[tag] = helper.packet_entry(tag, packet, "sound")
                assert entries[tag]["signature"] == donor["signature"]
                shuffle_rows[tag] = audit
                continue
            source = rule["books"][tag.split("-")[1][:2]]
            packet, answer = make_plant(tag, source, seeds[tag], cuts)
            digests[tag] = text_hash(answer["plaintext"])
            answers[tag] = seal_secret(vault / f"{tag}.answer.json", answer)
            del answer
            entries[tag] = helper.packet_entry(tag, packet, "sound")
        assert len(set(digests.values())) == len(digests)
        if label == "PROBE600":
            old = read(OUT / "STAGE3_INPUTS.json")["text_hashes"]
            assert not (set(digests.values()) & set(old.values()))
        checkpoint(label + "_INPUTS", status="DRAWN_ANSWERS_LOCKED", freeze_commit=freeze_commit,
                   cases={tag: helper.describe(entry) for tag, entry in entries.items()},
                   answers=answers, text_hashes=digests, shuffle=shuffle_rows, cuts=cuts)

        trials = {}
        plan = archive.at(rule["plan"])
        for tag in order:
            entry = entries[tag]
            if tag in matches:
                entry["proposal"] = entries[matches[tag]]["proposal"]
            else:
                entry.update(helper.propose(tag, entry, rule))
            decision = read_case(tag, entry, plan)
            trials[tag] = checkpoint(f"DECISION_{tag}", **decision)

    receipts = [OUT / f"DECISION_{tag}.json" for tag in order]
    summary = OUT / f"{label}_DECISIONS.json"
    checkpoint(summary.stem, status="SEALED_BEFORE_GRADING", decisions=list(map(pin, receipts)),
               freeze_commit=freeze_commit, answers=answers)
    committed = publish(f"Seal {label.lower()} anonymous practice decisions before grading",
                        [*receipts, summary, OUT / f"{label}_INPUTS.json",
                         *(OUT / f"PROPOSAL_{tag}.json" for tag in answers)])[summary.name]

    for tag, trial in trials.items():
        if tag in matches:
            trial["grade"] = grade_case(entries[tag], trial, control=True)
        else:
            spec = answers[tag]
            path = ROOT / spec["path"]
            assert stat.S_IMODE(path.stat().st_mode) == 0
            path.chmod(stat.S_IRUSR)
            try:
                verify(spec, path)
                trial["grade"] = grade_case(entries[tag], trial, truth=read(path))
            finally:
                path.chmod(0)
    qualified = sum(trial["grade"].get("qualifies", 0) for trial in trials.values())
    nulls = [trials[tag]["grade"] for tag in matches]
    status = ("COMPLETE" if not nulls else "FALSE_READ" if any(r["has_key"] for r in nulls) else
              "INCOMPLETE" if any(not r["keyless"] for r in nulls) else ("C", "B", "A")[qualified])
    return checkpoint(label, status=status, qualified=qualified, shuffle_keyless=sum(r["keyless"] for r in nulls),
                      cases=trials, decisions_commit=committed, gate_credit=False,
                      cpu_seconds=meter() - started)


def seal(rule, commit):
    from sc1409_replay_io import text_hash

    started = begin("SEALED")
    directory = WORK / "sealed"
    vault = directory / "evaluator"
    vault.mkdir(mode=0o700, parents=True)
    seeds = {tag: [secrets.randbits(63), secrets.randbits(64)] for tag in SEALED_PLANTS}
    seeds.update({tag: secrets.randbits(64) for tag in SEALED_MATCH})
    private = seal_secret(vault / "private-seeds.json", seeds)
    seed_receipt = OUT / "SEALED_SEEDS.json"
    checkpoint(seed_receipt.stem, status="LOCKED_BEFORE_DRAW", freeze_commit=commit, seed_file=private)
    seed_commit = publish("Commit the locked seeds for the anonymous 720-letter panel",
                          [OUT / "STAGE3.json", seed_receipt])[seed_receipt.name]
    answers, packets, audits, digests = {}, {}, {}, {}
    for tag in SEALED_ORDER:
        if awake() >= end() - 180:
            raise TimeoutError(f"Awake limit before drawing {tag}")
        if tag in SEALED_MATCH:
            donor = read(ROOT / packets[SEALED_MATCH[tag]]["path"])
            packet, audit = archive.new_shuffle(donor, seeds[tag])
            audits[tag] = {k: v for k, v in audit.items() if k != "seed"}
        else:
            source = rule["books"][tag.split("-")[1][:2]]
            packet, answer = make_plant(tag, source, seeds[tag], rule["cuts"])
            digests[tag] = text_hash(answer["plaintext"])
            answers[tag] = seal_secret(vault / f"{tag}.answer.json", answer)
            del answer
        path = directory / f"{tag}.packet.json"
        write(path, packet)
        packets[tag] = pin(path)
    assert len(set(digests.values())) == 4
    for spec in (*answers.values(), private):
        path = ROOT / spec["path"]
        assert stat.S_IMODE(path.stat().st_mode) == 0 and path.stat().st_size == spec["bytes"]
    manifest = OUT / "SEALED_INPUTS.json"
    checkpoint(manifest.stem, status="SEALED_UNSEARCHED", seed_file=private, answers=answers,
               inputs=packets, shuffle=audits, freeze=pin(FREEZE), freeze_commit=commit,
               seed_commit=seed_commit, order=SEALED_ORDER, matches=SEALED_MATCH, lift=LIFT,
               root_exports=0, proposer_starts=0, reader_runs=0, grader_reopens=0,
               cpu_seconds=meter() - started)
    pushed = publish("Seal four anonymous 720-letter plants and two matched shuffles",
                     [manifest, OUT / "SEALED_START.json"])[manifest.name]
    checkpoint("SEALED_PUSH", status="PUSHED", commit=pushed, manifest=pin(manifest))


def opened():
    rule, commit = frozen()
    opened_result = experiment("STAGE3", rule, commit, rule["seeds"], rule["order"],
                               rule["cuts"], rule["matches"])
    if opened_result["status"] == "A":
        seal(rule, commit)
        if end() - awake() >= 4200:
            probe = rule["probe"]
            experiment("PROBE600", rule, commit, probe["seeds"], probe["order"], probe["cuts"], {})
        else:
            checkpoint("PROBE600", status="SKIPPED_AWAKE_LIMIT")


def main(action, *args):
    assert not args
    if action == "freeze":
        return freeze()
    if action == "opened":
        return opened()
    raise ValueError(action)
