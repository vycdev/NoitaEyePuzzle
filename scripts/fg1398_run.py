"""Execute the frozen fresh 7/16 Noita puzzle gate."""
import collections
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import fg1389_run as previous

ROOT = previous.ROOT
WORK = ROOT / "generated/fg1398"
RESULTS = ROOT / "results/freshgate716b_1398_20261118"
HANDOFF = ROOT / "results/nodecost2_1393_20261117"
PAST = previous.R
frozen = previous.frozen
read, write, pin = previous.read, previous.write, previous.pin
awake, utc = previous.awake, previous.utc
previous.G = frozen.G = WORK
previous.R = frozen.R = RESULTS
os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"),
                  TEMP=str(WORK / "tmp"), XDG_CACHE_HOME=str(WORK / "cache"),
                  CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
START = RESULTS / "START.json"
CASES = previous.CASES
HARD = 14_400
BUDGET = 3_600
WATCH = BUDGET + 12
FLAGS = ["-O3", "-std=c++17", "-Wno-deprecated-declarations"]


def elapsed():
    return awake() - read(START)["start_awake"]


def checkpoint(name, **fields):
    previous.checkpoint(name, **fields)


def begin(index, cap):
    now = elapsed()
    remaining = HARD - now
    if remaining <= 0:
        raise RuntimeError("Four-hour awake deadline reached")
    checkpoint(f"STAGE{index}_START", cap_seconds=cap, hard_remaining=remaining)
    return min(now + cap, HARD)


def verify_pin(expected, path=None):
    actual = pin(path or ROOT / expected["path"])
    if any(actual[key] != expected[key] for key in ("bytes", "sha256")):
        raise RuntimeError(f"Frozen pin mismatch: {actual['path']}")
    return actual


def command(tag, argv, limit, deadline):
    previous.clock("before_child_" + tag, launch=True)
    timeout = min(limit, deadline - elapsed())
    if timeout <= 0:
        raise RuntimeError(f"No awake time for {tag}")
    started = awake()
    args = [str(value) for value in argv]
    with (WORK / "tmp" / (tag + ".log")).open("x") as log:
        child = subprocess.Popen(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    previous.event("CHILDREN", event="launch", tag=tag, pid=child.pid, args=args,
                   watchdog_seconds=timeout)
    reason = None
    try:
        child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        reason = "WATCHDOG"
        raise
    except BaseException:
        reason = "INTERRUPTED"
        raise
    finally:
        if child.poll() is None:
            child.kill()
        child.wait()
        info = dict(pid=child.pid, returncode=child.returncode, seconds=awake() - started,
                    stop_reason=reason)
        previous.event("CHILDREN", event="reap", tag=tag, **info)
    if child.returncode:
        raise RuntimeError(f"{tag} returned {child.returncode}. See {tag}.log.")
    return info


def stage0(start_utc=None):
    if not START.exists():
        start_time = datetime.fromisoformat(start_utc) if start_utc else datetime.now(timezone.utc)
        offset = (datetime.now(timezone.utc) - start_time).total_seconds()
        write(START, dict(start_utc=start_time.isoformat(), start_awake=awake() - offset,
                          hard_awake_seconds=HARD, worker_slots=2))
    deadline = min(begin(0, 900), 900)
    try:
        pre = read(HANDOFF / "STAGE0.json")
        build = read(HANDOFF / "BUILD_fast.json")
        handoff = read(HANDOFF / "STAGE3.json")
        assert pre["status"] == "PASS" and handoff["kept_fast"] and handoff["handoff_eligible"]
        assert build["binary"] == handoff["executable"]
        lineage = frozen.records(HANDOFF / "CHILDREN.jsonl")
        build_call, = [row["args"] for row in lineage if row["tag"] == "build_fast"
                       and row["event"] == "launch"]
        assert build_call == ["clang++", *FLAGS, "-I", str(ROOT / "scripts"),
                              str(ROOT / build["source"]["path"]), "-o",
                              str(ROOT / build["binary"]["path"])]
        upstream = read(previous.FREEZE)
        assert (upstream["flags"], upstream["experiment"], upstream["beam_width"],
                upstream["beam_bytes"], upstream["threads"]) == ([], "frequent", 20_000, 256 << 20, 1)
        historical = {row["path"]: row for row in pre["verified_pins"]}
        pins = [upstream["runner"], upstream["source"], upstream["adapter"], upstream["rule"],
                *upstream["tables"]]
        assert all(historical[row["path"]] == row for row in pins)
        checked = [verify_pin(item) for item in pins + [build["patch"], *build["headers"]]]
        generation = read(PAST / "GENERATION_FREEZE.json")
        checked += [verify_pin(row) for row in [generation["driver"], *generation["source_model_pins"]]]
        rule = read(ROOT / upstream["rule"]["path"])
        assert (rule["chosen_rule"], rule["k"], rule["R2_agreement"], rule["readability_floor"],
                frozen.FLOOR) == ("R2", 20, .98, -2.46, -2.46)
        source = ROOT / build["source"]["path"]
        binary = ROOT / build["binary"]["path"]
        rebuilt = not binary.exists()
        if rebuilt:
            source = WORK / "fast.cpp"
            command("patch_fast", ["patch", "-s", "-o", source, ROOT / upstream["source"]["path"],
                                   "-i", ROOT / build["patch"]["path"]], 12, deadline)
            verify_pin(build["source"], source)
            binary = WORK / "fast"
            command("build_fast", ["clang++", *FLAGS, "-I", ROOT / "scripts", source, "-o", binary],
                    60, deadline)
        checked += [verify_pin(build["source"], source), verify_pin(build["binary"], binary)]
        assert "(256ull<<20)" in source.read_text()

        manifest = read(HANDOFF / "BULK_MANIFEST.json")
        manifest_rows = manifest if isinstance(manifest, list) else next(
            value for value in manifest.values() if isinstance(value, list) and value
            and isinstance(value[0], dict) and "path" in value[0])
        archive_pin, = [row for row in manifest_rows
                        if row["path"].endswith("/fast_dev_en0.json.expansions.jsonl")]
        verify_pin(archive_pin)
        dev = verify_pin(read(HANDOFF / "RUN_fast_dev_en0.json")["input"])
        header, *body = (ROOT / dev["path"]).read_text().splitlines()
        tokens = header.split()
        tokens[3] = "300"
        # Allow the time cap to determine the number of records, then compare every record.
        body[-1] = "- 0 frequent"
        replay = WORK / "inputs/dev_en0.txt"
        replay.write_text("\n".join([" ".join(tokens), *body]) + "\n")
        output = WORK / "outputs/dev_en0.json"
        child = command("dev_en0", [binary, replay, output], 312, deadline)
        result = read(output)
        assert result["status"] == "CAPPED", result["status"]
        actual = Path(str(output) + ".expansions.jsonl")
        digest = hashlib.sha256()
        count = 0
        with actual.open("rb") as log, (ROOT / archive_pin["path"]).open("rb") as archive:
            for line in log:
                if not line.endswith(b"\n"):
                    break
                count += 1
                if line != archive.readline():
                    raise ValueError(f"1393 complete branch record differs or is unavailable at row {count}")
                digest.update(line)
        assert count > 0
        replay_receipt = dict(records=count, sha256=digest.hexdigest(), archive=archive_pin,
                              files=[pin(replay), pin(output), pin(actual)], child=child,
                              elapsed_seconds=result["elapsed_seconds"])

        old_seals = read(PAST / "SEALED_INPUTS.json")["rows"]
        entry = next(row for row in old_seals if row["case"] == "en0")
        # This 1389 synthetic witness was already revealed and is explicitly authorized.
        packet = frozen.parse(ROOT / verify_pin(entry["input"])["path"])
        truth = read(ROOT / verify_pin(entry["answer"])["path"])
        frozen.verify(truth, packet)
        prepared = frozen.serialize(packet, "dev_roundtrip_en0", cap=15, key=truth, width=0)
        round_out = WORK / "outputs/dev_roundtrip_en0.json"
        round_child = command("dev_roundtrip_en0", [binary, prepared, round_out], 20, deadline)
        witness = frozen.records(Path(str(round_out) + ".texts.jsonl"))[0]["witness"]
        frozen.verify(witness, packet)
        assert witness["plaintext"] == truth["plaintext"] and read(round_out)["distinct_texts"] == 1
        assert len(witness["plaintext"]) == 9 and sum(map(len, witness["plaintext"])) == 1027
        if elapsed() > deadline:
            raise RuntimeError("Stage 0 exceeded 900 awake seconds")
        checkpoint("FREEZE", status="PASS", binary=verify_pin(build["binary"], binary), rebuilt=rebuilt,
                   reference_receipts=[pin(HANDOFF / name) for name in
                                       ("HANDOFF.md", "BUILD_fast.json", "STAGE3.json", "STAGE0.json")],
                   build_flags=FLAGS, runtime_flags=[], verified_pins=checked,
                   tables=upstream["tables"], rule=upstream["rule"], rule_name="R2",
                   readability_floor=-2.46, frontier_bytes=256 << 20, beam_width=20_000,
                   experiment="frequent", seconds_per_case=BUDGET, cases=list(CASES),
                   worker_slots=2, threads_per_case=1, minimum_disk_bytes=6 << 30,
                   plant_protocol=upstream["plant_protocol"], minimum_characters=1007,
                   pass_rule="At least 3 of 4 with legal equivalent R2 returns and a completed clean null",
                   cap_rule="A native CAPPED endpoint counts if R2 returns; external timeout is incomplete",
                   replay=replay_receipt, roundtrip=dict(case="1389 en0", characters=1027, messages=9,
                                                        child=round_child))
        checkpoint("STAGE0", status="PASS", freeze=pin(RESULTS / "FREEZE.json"))
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", reason=f"{type(error).__name__}: {error}")
        raise


def deadline_for(index):
    stage = read(RESULTS / f"STAGE{index}_START.json")
    return min(HARD, stage["awake_seconds"] + stage["cap_seconds"])


def require_time(deadline, stage):
    if elapsed() >= deadline:
        raise RuntimeError(f"{stage} ran out of measured awake time")


def git_output(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=30).strip()


def freeze_sources():
    import fg1389_sources as audit

    deadline = begin(1, 2_400)
    assert read(RESULTS / "FREEZE.json")["status"] == "PASS"
    audit.G = WORK
    audit.remaining = lambda index: deadline_for(index) - elapsed()
    audit.CANDIDATES = (
        ("en0", 79070, "Meadow Brook", "Mary Jane Holmes", "New York: Federal Book Company, 1857",
         ("Meadowbrook", "Meadow-Brook"), ("Mary Jane Hawes Holmes",)),
        ("en1", 77802, "No enemy", "Ford Madox Ford", "New York: Macaulay, 1929",
         ("No Enemy: A Tale of Reconstruction", "On Earth Peace"), ("Ford Madox Hueffer",)),
        ("fi0", 79199, "Syylliset ja syyttömät", "Lauri Haarla", "Helsinki: Otava, 1929",
         ("Syylliset ja syyttömät: Yhteiskuntaromaani", "Skyldiga och oskyldiga"), ()),
        ("fi1", 79245, "Onnen poika", "Joel Lehtonen", "Hämeenlinna: Arvi A. Karisto, 1925",
         ("Onnen poika: Vähäisiä muistokuvia",), ()),
    )
    external_bibliography = {
        "en0": "https://onlinebooks.library.upenn.edu/webbin/who/Holmes%2C%20Mary%20Jane%2C%201825-1907",
        "en1": "https://rmc.library.cornell.edu/EAD/htmldocs/RMM04605.html",
        "fi0": "https://www.finna.fi/Record/fikka.3721336",
        "fi1": "https://www.finna.fi/Record/fikka.5790098",
    }
    old_inventory = PAST / "USED_WORKS.json"
    old_choice = PAST / "FRESH_CHOICE.json"
    cohort = ROOT / "results/portfolio_1360_20261117/FREEZE.json"
    parent_sources = ROOT / "results/confsel_1356_20261117/FRESH_SOURCES.json"
    parent_inputs = ROOT / "results/confsel_1356_20261117/FRESH_INPUTS.json"
    parent_plan = ROOT / "results/confsel_1356_20261117/FRESH_GENERATION_FREEZE.json"
    job = ROOT / "results/longbudget_1394_20261117/PLAN.json"
    practice = ROOT / "results/rung716_1346_20261117/PROTOCOL.json"
    dev_sources = ROOT / "results/tctime_1298_20261111/PROTOCOL.json"
    try:
        original = read(old_inventory)
        verify_pin(read(old_choice)["inventory"])
        assert len(original["works"]) == 50
        inherited = original["cohort_lineage"]["1360 and 1372 portfolio continuation"]
        assert {row["tag"]: row["input"]["sha256"] for row in read(cohort)["cases"]} == {
            row["tag"]: row["input"]["sha256"] for row in read(parent_inputs)["rows"]
        }
        portfolio_works = {row["tag"]: [book for book in read(parent_sources)["books"]
                                        if book["language"] == row["language"]][row["book_index"]]["id"]
                           for row in read(parent_plan)["cases"]}
        assert all(inherited[tag] == work for tag, work in portfolio_works.items())
        old_works = {row["tag"]: row["id"] for row in read(old_choice)["books"]}
        practice_works = {row['tag']: row['book'] for row in read(practice)['inputs']}
        job_works = {}
        for row in read(job)["cases"]:
            tag = row["case"]
            if tag in portfolio_works:
                job_works[tag] = portfolio_works[tag]
            elif tag.startswith("1389_"):
                job_works[tag] = old_works[tag.removeprefix("1389_").removeprefix("null_")]
            elif tag == "1378_en1":
                # The 1378 en1 packet descended from 1368, 1367, 1365 and 1346.
                # Exclude the entire 1298 dev-source roster as well as the 1346 one.
                job_works[tag] = practice_works["en1_r716"]
            else:
                raise ValueError(f"Unresolved 1394 input lineage {tag}")
        works = list(original["works"])
        additions = list(read(old_choice)["books"]) + read(parent_sources)["books"]
        for path in (practice, dev_sources):
            additions.extend(audit.descriptors(read(path)))
        works.extend(audit.evidence_record(row) for row in additions)

        # Scan the named metadata areas for the candidate identifiers and aliases.
        # Result files are restricted to the explicit work inventories above.
        import re
        needles = []
        for _, book, title, _, _, aliases, _ in audit.CANDIDATES:
            needles.append(rf"(^|[^0-9a-f]){book}([^0-9a-f]|$)")
            for alias in (title, *aliases):
                for spelling in (audit.norm(alias), alias):
                    words = re.findall(r"[^\W_]+", spelling)
                    pattern = r"[\W_]+".join(re.escape(word) for word in words)
                    needles.append(rf"\b{pattern}\b")
        lookup = "|".join(needles)
        result = subprocess.run(
            ["rg", "-il", "--glob", "*.md", "--glob", "*.py", "--glob", "*.json",
             "--glob", "!fg1398_run.py", lookup, "notes", "scripts", "data/reference_texts/README.md"],
            cwd=ROOT, text=True, capture_output=True, timeout=min(90, deadline - elapsed()))
        if result.returncode not in (0, 1):
            raise RuntimeError(f"Public-work metadata scan returned {result.returncode}: {result.stderr}")
        if result.stdout:
            raise ValueError(f"Prior project metadata matched a candidate identifier or title: {result.stdout.strip()}")
        pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
        books = audit.reserve({"works": works})
        require_time(deadline, "Stage 1")
        for book in books:
            book["additional_bibliography"] = external_bibliography[book["tag"]]
        entries = [dict(case=book["tag"], id=book["id"], source_seed=1_398_003_000_000 + index,
                        key_seed=11_398_003_000_000 + index, search_seed=1_398_004_000 + index)
                   for index, book in enumerate(books)]
        checkpoint("FRESH_CHOICE", books=books, inherited_work_groups=50,
                   inventory_pins=[pin(path) for path in (old_inventory, old_choice, cohort,
                                   parent_sources, parent_inputs, parent_plan, job, practice, dev_sources)],
                   portfolio_works=portfolio_works, long_job_works=job_works,
                   pending_rows=[pin(path) for path in pending],
                   metadata_checked_at=git_output("rev-parse", "HEAD"),
                   candidate_alias_search=dict(regex=lookup, areas=["notes", "scripts", "reference text README"],
                                               matches=[]),
                   excluded_candidates={"PG:79310": "Previously used at step 971",
                                        "PG:79898": "Previously used at step 1228"},
                   checks="Catalog IDs, titles, aliases, editions, and raw/body/normalized digests",
                   chosen_before_message_draws=True)
        generation = read(PAST / "GENERATION_FREEZE.json")
        checkpoint("GENERATION_FREEZE", decoder=pin(RESULTS / "FREEZE.json"),
                   work_selection=pin(RESULTS / "FRESH_CHOICE.json"), driver=pin(Path(__file__)),
                   prior_generator=generation["driver"], source_model_pins=generation["source_model_pins"],
                   cases=entries, null_seed=1_398_005_000, null_search_seed=1_398_004_004,
                   null_recipe=generation["null_recipe"], known_characters=449,
                   seconds_per_case=BUDGET, threshold_correct=1007, min_passing_plants=3,
                   seals=generation["seals"], no_eye_input=True)
    except Exception as error:
        checkpoint("STAGE1", status="FAIL", reason=f"{type(error).__name__}: {error}")
        raise


def packet_with_budget(model, tag, packet, protocol, seed):
    packed, path = previous.serialize_fresh(model, tag, packet, protocol, seed)
    header, *body = path.read_text().splitlines()
    values = header.split()
    assert values[3] == "1200"
    values[3] = str(BUDGET)
    path.write_text("\n".join([" ".join(values), *body]) + "\n")
    return packed, path


def generate():
    generation_path = RESULTS / "GENERATION_FREEZE.json"
    previous.confirmed_in_head(generation_path)
    generation = read(generation_path)
    deadline = deadline_for(1)
    try:
        for item in [generation["decoder"], generation["work_selection"], generation["driver"],
                     generation["prior_generator"], *generation["source_model_pins"]]:
            verify_pin(item)
        assert not any((WORK / "answers").iterdir()), "Preserve any existing fresh answers"
        books = read(RESULTS / "FRESH_CHOICE.json")["books"]
        protocol = read(RESULTS / "FREEZE.json")["plant_protocol"]
        model = previous.model_source(protocol)
        assert model["readers"](29) == protocol["readers"]
        counts = [divmod(length * 7, 16) for length in protocol["lengths"]]
        prefixes = [base for base, _ in counts]
        ranked = sorted(range(len(counts)), key=lambda index: (-counts[index][1], index))
        for index in ranked[:round(sum(protocol["lengths"]) * 7 / 16) - sum(prefixes)]:
            prefixes[index] += 1
        assert prefixes == protocol["known_prefixes"] and sum(prefixes) == 449
        rows = []
        for entry, book in zip(generation["cases"], books, strict=True):
            require_time(deadline, "Stage 1")
            tag = entry["case"]
            assert entry["id"] == book["id"]
            text, offsets = model["source"]((ROOT / verify_pin(book["body"])["path"]).read_text(),
                                             entry["source_seed"])
            key, tries = model["keygen"](entry["key_seed"], protocol["cards"])
            ciphertext = model["encrypt"](text, key, protocol["cards"])
            assert [len(row) for row in ciphertext] == protocol["lengths"]
            assert all(a != b for row in ciphertext for a, b in zip(row, row[1:]))
            packet = dict(ciphertext=ciphertext, readers=protocol["readers"], language=book["language"],
                          crib=[[letter if pos < keep else None for pos, letter in enumerate(row)]
                                for row, keep in zip(text, prefixes, strict=True)])
            if tag == "en0":
                null_packet, attempts = previous.match_null(packet, generation["null_seed"])
            packed, path = packet_with_budget(model, tag, packet, protocol, entry["search_seed"])
            assert packed["q"] == [-1] * 29 and packed["T"][1:] == [[-1] * 29] * 26
            witness = dict(key, plaintext=text)
            frozen.verify(witness, packed)
            assert model["decrypt"](ciphertext, key, protocol["cards"]) == text
            secret = WORK / "answers" / (tag + ".json")
            fd = os.open(secret, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as handle:
                json.dump(dict(witness, source_id=entry["id"], draw_offsets=offsets,
                               row_rejections=tries), handle)
                handle.write("\n")
            rows.append(dict(case=tag, source_id=book["id"], language=book["language"], input=pin(path),
                             answer=pin(secret), characters=1027, supplied=449, planted_roundtrip_messages=9))
        _, null = packet_with_budget(model, "null_en0", null_packet, protocol, generation["null_search_seed"])
        rows.append(dict(case="null_en0", source_id=books[0]["id"], language="en", input=pin(null),
                         matched_to="en0", suffix_shuffle_attempts=attempts))
        require_time(deadline, "Stage 1")
        checkpoint("SEALED_INPUTS", rows=rows, freeze=pin(generation_path), answers_sealed=True,
                   decode_started=False)
        checkpoint("STAGE1", status="PASS", plant_messages=36, plant_characters=4108,
                   inputs=pin(RESULTS / "SEALED_INPUTS.json"))
    except Exception as error:
        checkpoint("STAGE1", status="FAIL", reason=f"{type(error).__name__}: {error}")
        raise
