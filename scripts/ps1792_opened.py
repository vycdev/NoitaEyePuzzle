"""Register and run fresh synthetic floors with the frozen portfolio."""
import ast
from contextlib import contextmanager
from importlib.metadata import version
import platform
import re
import secrets
import stat
from unittest.mock import patch
from urllib.request import Request, urlopen

from ft1578_runtime import awake, free_disk, pin, read, verify, write
from ps1792_run import (ASSETS, OLD, OUT, PACKETS, ROOT, WORK, WORKERS, archive, begin,
                         checkpoint, configured, launch, meter, sound)
from ps1792_study import portfolio, RULE
from se1731_panel import confirm_pushed, publish
from sy1785_fresh import seal_secret

BOOKS = {"en": (4309, "Demos", "English"), "fi": (79287, "Korpi ja puutarha", "Finnish")}
OPEN_SEEDS = {"fresh-en": [1792720001, 1792830001], "fresh-fi": [1792720002, 1792830002],
              "fresh-en-shuffle": 1792720030}
PROBE_SEEDS = {"probe-en": [1792600001, 1792630001], "probe-en-shuffle": 1792600030}
SEALED_PLANTS = ("sealed-en0", "sealed-fi0", "sealed-en1", "sealed-fi1")
SEALED_MATCHES = {"sealed-en-shuffle": "sealed-en0", "sealed-fi-shuffle": "sealed-fi0"}
SEALED_ORDER = ("sealed-en0", "sealed-fi0", *SEALED_MATCHES, "sealed-en1", "sealed-fi1")
RULE_PATH = OUT / "STAGE2.json"
W4_BOOK_ROSTER = ROOT / "scripts/sw1791_floor.py"
SOURCE_SCOPES = (
    "results/sealed83_840_1739_20261124/V4W_FREEZE.json",
    "results/bracket83_1749_20261125/BRACKET_PROTOCOL.json",
    "results/bracket83_1749_20261125/SEALED_PROTOCOL.json",
    "results/sealcrib720_1773_20261125/FREEZE.json",
    "scripts/sy1785_fresh.py",
    "scripts/sd1786_fresh.py",
    "scripts/sd1716_packets.py",
    "scripts/ws1709_generate.py",
    "results/sealw4na_1790_20261125/OPENED_PROTOCOL.json",
    "results/sealw4840_1777_20261125/STAGE0.json",
    "results/sealw4840_1777_20261125/STAGE2.json",
    "results/hiddenw4_1772_20261125/SEALED_PROTOCOL.json",
    "results/hiddenw4_1772_20261125/OPEN_BOOKS.json",
    "results/w4repair_1784_20261125/BOOKS.json",
    "notes/IDEAS.md",
)


@contextmanager
def local_fresh():
    import sd1786_fresh

    with patch.multiple(sd1786_fresh, OUT=OUT, WORK=WORK, PACKETS=PACKETS, WORKERS=WORKERS,
                        worker=launch, stage=checkpoint):
        yield sd1786_fresh


def get_sources():
    from sd1716_packets import source_info
    from ws1709_generate import decode_source, normalize

    reviewed = {name: (ROOT / name).read_text() for name in SOURCE_SCOPES}
    declaration = next(node.value for node in ast.parse(W4_BOOK_ROSTER.read_text()).body
                       if isinstance(node, ast.Assign)
                       and any(isinstance(name, ast.Name) and name.id == "BOOKS" for name in node.targets))
    prior_w4 = ast.literal_eval(declaration)
    used_1791 = {row[0] for row in prior_w4.values()}
    sources_dir = WORK / "sources"
    sources_dir.mkdir(exist_ok=True)
    results = {}
    for lang, (number, title, language) in BOOKS.items():
        assert number not in used_1791 and not any(
            normalize(title) == normalize(row[1]) for row in prior_w4.values())
        normalized_title = rf"(?<![a-z]){re.escape(normalize(title))}(?![a-z])"
        id_ref = re.compile(rf"(?:\bpg[:_-]?|ebooks/|epub/|(?<=[ :,(])(?=\d)){number}\b", re.I)
        # Demos is also a common noun. Check quoted title fields for that book.
        title_ref = (re.compile(r"['\"]Demos(?:\s*:.*?)?['\"]", re.I) if lang == "en"
                     else re.compile(normalized_title))
        duplicates = [name for name, data in reviewed.items() if id_ref.search(data) or
                      title_ref.search(data if lang == "en" else normalize(data))]
        if duplicates:
            raise ValueError(f"Prior source match for {title}: {duplicates}")
        path = sources_dir / f"pg{number}.txt"
        mirrors = "/".join(str(number)[:-1]) + "/" + str(number)
        urls = (f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8",
                f"https://mirrors.xmission.com/gutenberg/{mirrors}/{number}-0.txt",
                f"https://mirrors.xmission.com/gutenberg/{mirrors}/{number}.txt")
        failures = []
        for url in urls:
            try:
                free_disk()
                with urlopen(Request(url, headers={"User-Agent": "Synthetic puzzle study"}),
                             timeout=15) as response:
                    raw = response.read(4_000_000)
                header, _ = decode_source(raw[:8000])
                actual_title = re.search(r"^Title:[ \t]*(.+)$", header, re.M | re.I)
                actual_lang = re.search(r"^Language:[ \t]*(.+)$", header, re.M | re.I)
                if actual_title:
                    title_matches = normalize(actual_title[1]).startswith(normalize(title))
                else:
                    marker = rf"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK {number} \*\*\*"
                    title_matches = bool(re.search(marker, header, re.M | re.I)) and any(
                        normalize(line) == normalize(title) for line in header.splitlines()[:30])
                if not (title_matches and actual_lang and
                        actual_lang[1].strip().casefold() == language.casefold()):
                    raise ValueError("Book header mismatch")
                path.write_bytes(raw)
                body, info = source_info(path)
                assert len(body) > 25000
            except (OSError, ValueError) as error:
                failures.append(f"{url}: {error}")
                continue
            break
        else:
            raise OSError(" | ".join(failures))
        assert not any(info["normalized_sha256"] in data for data in reviewed.values())
        assert not any(info["source"]["sha256"] in data for data in reviewed.values())
        results[lang] = info | dict(ebook=number, title=title, language=language, download=url,
                                    catalogue=f"https://www.gutenberg.org/ebooks/{number}")
    return results, [pin(ROOT / name) for name in SOURCE_SCOPES], sorted(used_1791)


def code_closure(owned):
    """Pin local imported modules and the inherited source-extraction inputs."""
    directory = ROOT / "scripts"
    pending = list(owned) + [directory / name for name in (
        "sd1786_fresh.py", "eg1279_common.py", "eg1279_priors.py", "eg1279_generator.py",
        "rx1254_soft.py", "cr1413_prepare.py")]
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
            if isinstance(node, ast.Import):
                pending.extend(directory / (item.name.split(".")[0] + ".py") for item in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                pending.append(directory / (node.module.split(".")[0] + ".py"))
    return list(map(pin, sorted(seen)))


def runtime_versions():
    return {"python": platform.python_version(),
            **{name: version(name) for name in ("numpy", "scipy", "python-sat")}}


def freeze():
    from nj1606_common import DECK
    from s83_1749_inputs import cuts
    from sd1716_packets import GEOMETRY
    from sh1723_run import SCHEDULE

    started = begin("STAGE2")
    development = read(OUT / "STAGE1.json")
    assert development["status"] == "PASS"
    assert not RULE_PATH.exists()
    plan = read(archive.at(development["plan"]))
    books, reviewed, prior_w4 = get_sources()
    v4w = read(archive.V4W)
    framing = pin(GEOMETRY)
    assert framing["sha256"] == read(DECK / "STAGE0.json")["geometry"]["sha256"]
    assert cuts(720) == read(ROOT / "results/cribshape83_1767_20261125/FREEZE.json")["cuts"]["720"]["S"]
    owned = [ROOT / "scripts" / ("ps1792_" + part + ".py")
             for part in ("run", "study", "evidence", "worker", "opened")]
    proofs = read(OUT / "STAGE0.json")["assets"]
    checkpoint("STAGE2", status="FROZEN_BEFORE_FRESH_DRAW", stage1=pin(OUT / "STAGE1.json"),
               plan=plan, rule=RULE, code=code_closure(owned), assets=proofs,
               runtime=runtime_versions(), selected={"rule": "sound"}, v4w=pin(archive.V4W), old_protocol=pin(OLD / "PROTOCOL.json"),
               books=books, reviewed_source_metadata=reviewed,
               step_1791_books={"public_source_declaration": pin(W4_BOOK_ROSTER), "ids": prior_w4},
               reader_cpu_seconds=600, footprint_bytes=5 * (1 << 30), workers=1, cards=83,
               supplied=720, inferred=0, cuts=cuts(720), floor_sites=[83*x//27 for x in range(27)],
               synthetic_geometry=framing, protected_geometry_pin=pin(DECK / "STAGE0.json"),
               schedule=pin(SCHEDULE), start_order=v4w["start_order"], work_counts=v4w["work_counts"],
               seeds=OPEN_SEEDS, order=tuple(OPEN_SEEDS), matches={"fresh-en-shuffle": "fresh-en"},
               matched_shuffle="Shuffle unrevealed ciphertext while preserving original prefix, "
               "glyph histogram, protected positions, and the absence of adjacent repeats. Reuse "
               "the donor's proposal bank only after verifying their prefix/root signatures agree.",
               outcomes={"A": "2/2 qualify, shuffle keyless", "B": "1/2 qualify, shuffle keyless",
                         "C": "0/2 qualify, shuffle keyless", "FALSE_READ": "shuffle returns legal key"},
               sealed={"order": SEALED_ORDER, "plants": SEALED_PLANTS, "matches": SEALED_MATCHES,
                       "qualifying_plants": 3, "keyless_shuffles": 2,
                       "locks": "chmod u+r on the seed and answer files only, after all six decisions are pushed."},
               probe={"condition": "Outcome A and at least 3600 awake seconds remain",
                      "cuts": cuts(600), "seeds": PROBE_SEEDS, "gate_credit": False},
               cpu_seconds=meter() - started)
    results = sorted(OUT.glob("*.json"))
    commit = publish("Freeze the L1249 portfolio and register the 720-letter practice seeds",
                     [*owned, *results])[RULE_PATH.name]
    checkpoint("FREEZE_PUSH", status="PUSHED", commit=commit, cpu_seconds=meter() - started,
               protocol=pin(RULE_PATH))


def make_plant(tag, spec, seeds, cuts):
    from nj1606_common import mask
    from sd1716_packets import plant
    from sd1786_rule import certify

    source = archive.at(spec["source"])
    packet, answer = plant(tag, source, *seeds)
    packet = mask(packet, cuts)
    assert sum(x is not None for body in packet["crib"] for x in body) == sum(cuts)
    assert packet["sites"] == [83*x//27 for x in range(27)]
    certify(packet, answer, "sound")
    return packet, answer


def assert_frozen():
    commit = confirm_pushed(RULE_PATH)
    frozen = read(RULE_PATH)
    assert frozen["runtime"] == runtime_versions()
    assert frozen["plan"]["cpu_seconds"] == frozen["reader_cpu_seconds"]
    assert sum(frozen["plan"]["allocations"].values()) == frozen["reader_cpu_seconds"]
    for spec in (*frozen["code"], *frozen["assets"].values(), frozen["schedule"], frozen["v4w"],
                 frozen["synthetic_geometry"], frozen["protected_geometry_pin"]):
        archive.at(spec)
    return frozen, commit


def draw(tag_prefix, frozen, commit, seeds, order, cuts, matches):
    entries, truths, audits = {}, {}, {}
    vault = WORK / f"{tag_prefix.lower()}-evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    with local_fresh() as helper:
        for tag in order:
            if tag in matches:
                donor = entries[matches[tag]]
                packet, audit = archive.new_shuffle(read(donor["packet"]), seeds[tag])
                entries[tag] = helper.packet_entry(tag, packet, "sound")
                assert entries[tag]["signature"] == donor["signature"]
                audits[tag] = {k: v for k, v in audit.items() if k != "seed"}
                continue
            lang = tag.split("-")[1][:2]
            packet, answer = make_plant(tag, frozen["books"][lang], seeds[tag], cuts)
            truths[tag] = seal_secret(vault / f"{tag}.answer.json", answer)
            del answer
            entries[tag] = helper.packet_entry(tag, packet, "sound")
        frozen_inputs = {tag: helper.describe(entry) for tag, entry in entries.items()}
    return entries, truths, audits, frozen_inputs


def decided_experiment(label, frozen, commit, seeds, order, cuts, matches):
    started = begin(label)
    entries, truths, audits, input_pins = draw(label, frozen, commit, seeds, order, cuts, matches)
    checkpoint(f"{label}_INPUTS", status="DRAWN_ANSWERS_LOCKED", freeze_commit=commit,
               packets=input_pins, answers=truths, matches=matches, shuffles=audits, cuts=cuts)
    trials = {}
    with local_fresh() as helper:
        for tag in order:
            entry = entries[tag]
            if tag in matches:
                entry.update({k: entries[matches[tag]][k] for k in ("proposal", "soft")})
            else:
                entry.update(helper.propose(tag, entry, frozen))
            with configured():
                pick, selection = sound.select(tag, entry)
            trial = portfolio(tag, entry, pick, frozen["plan"])
            trials[tag] = trial | dict(selection=selection, pick=pin(pick), input=input_pins[tag],
                                       proposal=pin(entry["proposal"]), soft=pin(entry["soft"]))
            checkpoint(f"DECISION_{tag}", **trials[tag])
    receipts = [OUT / f"DECISION_{tag}.json" for tag in order]
    decision_summary = OUT / f"{label}_DECISIONS.json"
    checkpoint(decision_summary.stem, status="SEALED_BEFORE_GRADING", freeze_commit=commit,
               decisions=list(map(pin, receipts)), answers=list(truths.values()))
    decisions_commit = publish(f"Seal {label.lower()} L1249 practice decisions before grading",
                               [*receipts, decision_summary])[decision_summary.name]
    for tag, trial in trials.items():
        if tag in matches:
            trial["grade"] = sound.grade(entries[tag], trial, "sound", control=True)
            continue
        spec = truths[tag]
        path = ROOT / spec["path"]
        assert stat.S_IMODE(path.stat().st_mode) == 0
        path.chmod(stat.S_IRUSR)
        try:
            verify(spec, path)
            trial["grade"] = sound.grade(entries[tag], trial, "sound", truth=read(path))
        finally:
            path.chmod(0)
    plants = sum(trial["grade"].get("qualifies", 0) for trial in trials.values())
    null = next(trials[tag]["grade"] for tag in matches)
    outcome = ("FALSE_READ" if null["has_key"] else
               "INCOMPLETE" if not null["keyless"] or any(
                   t["status"] not in {"LEGAL_KEY", "TIME_CAP", "RESTRICTED_UNSAT"} for t in trials.values())
               else ("C", "B", "A")[plants] if label == "STAGE3" else "COMPLETE")
    return checkpoint(label, status=outcome, qualified=plants, shuffle_keyless=null["keyless"],
                      cases=trials, decisions_commit=decisions_commit, cpu_seconds=meter() - started,
                      gate_credit=False)



def seal(frozen, commit):
    assert read(OUT / "STAGE3.json")["status"] == "A"
    started = begin("SEALED")
    vault = WORK / "sealed-seeds"
    vault.mkdir(mode=0o700, exist_ok=True)
    seeds = {tag: [secrets.randbits(63), secrets.randbits(64)] for tag in SEALED_PLANTS}
    seeds.update({tag: secrets.randbits(64) for tag in SEALED_MATCHES})
    spec = seal_secret(vault / "private-seeds.json", seeds)
    seed_path = OUT / "SEALED_SEEDS.json"
    checkpoint(seed_path.stem, status="LOCKED_BEFORE_DRAW", freeze_commit=commit, seed_file=spec)
    seed_commit = publish("Commit the locked seeds for the sealed 720-letter L1249 panel",
                          [OUT / "STAGE3.json", seed_path])[seed_path.name]
    truths, audits, inputs = {}, {}, {}
    answers = WORK / "sealed-evaluator"
    answers.mkdir(mode=0o700, exist_ok=True)
    packet_dir = WORK / "sealed-packets"
    packet_dir.mkdir(mode=0o700, exist_ok=True)
    for tag in SEALED_ORDER:
        if tag in SEALED_MATCHES:
            donor = read(ROOT / inputs[SEALED_MATCHES[tag]]["packet"]["path"])
            packet, audit = archive.new_shuffle(donor, seeds[tag])
            audits[tag] = {k: v for k, v in audit.items() if k != "seed"}
        else:
            packet, key = make_plant(tag, frozen["books"][tag.split("-")[1][:2]], seeds[tag], frozen["cuts"])
            truths[tag] = seal_secret(answers / f"{tag}.answer.json", key)
            del key
        packet_path = packet_dir / f"{tag}.packet.json"
        write(packet_path, packet)
        inputs[tag] = {"packet": pin(packet_path)}
    for record in (*truths.values(), spec):
        path = ROOT / record["path"]
        assert stat.S_IMODE(path.stat().st_mode) == 0 and path.stat().st_size == record["bytes"]
    manifest = OUT / "SEALED_INPUTS.json"
    checkpoint(manifest.stem, status="SEALED_UNREAD", inputs=inputs, answers=truths, seed_file=spec,
               order=SEALED_ORDER, matches=SEALED_MATCHES, shuffle_audits=audits,
               freeze=pin(RULE_PATH), freeze_commit=commit, seed_commit=seed_commit,
               reader_attempts=0, proposal_runs=0, root_exports=0, grader_reopens=0,
               cpu_seconds=meter() - started,
               lift_lock=frozen["sealed"]["locks"])
    seal_commit = publish("Seal four L1249 720-letter plants and two matched shuffles",
                          [manifest, OUT / "SEALED_START.json"])[manifest.name]
    checkpoint("SEALED_PUSH", status="PUSHED", commit=seal_commit, manifest=pin(manifest),
               cpu_seconds=meter() - started)


def run():
    frozen, commit = assert_frozen()
    stage = decided_experiment("STAGE3", frozen, commit, frozen["seeds"], frozen["order"],
                              frozen["cuts"], frozen["matches"])
    if stage["status"] != "A":
        return
    remaining_on_a = stage["remaining_awake_seconds"]
    seal(frozen, commit)
    if remaining_on_a >= 3600:
        probe = frozen["probe"]
        return decided_experiment("PROBE600", frozen, commit, probe["seeds"], tuple(probe["seeds"]),
                                  probe["cuts"], {"probe-en-shuffle": "probe-en"})
    checkpoint("PROBE600", status="SKIPPED_AWAKE_LIMIT", remaining_on_a=remaining_on_a)


def main(action, *args):
    assert not args
    if action == "freeze":
        return freeze()
    if action == "opened":
        return run()
    raise ValueError(action)
