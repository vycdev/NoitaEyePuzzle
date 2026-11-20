"""Freeze, seal and conditionally run a fresh withheld-reader practice panel."""
from collections import defaultdict
import json
import os
from pathlib import Path
from random import Random
import re
from secrets import randbits
from xml.etree import ElementTree

import pr1521_run as run
from pr1521_run import (CAP, CASES, GIB, MINIMUM, NULL, OUT, PRIOR, PYTHON, ROOT, TEXTS, WORK,
                        Job, awake, checked, committed, pin, read, runtime, write)
import ro25b_fresh as generator

PLAN = OUT / "FRESH_PLAN.json"
INPUTS = OUT / "FRESH_PACKETS.json"
SEAL = OUT / "FRESH_INPUT_SEAL.json"
SOURCES = OUT / "FRESH_SOURCES.json"
SEED = WORK / "evaluator" / "fresh_seed.json"
MIN_ENTRY = 9000
SOURCE_SEED = 15210029
HANDOFF = "~/eyeloop/venv/bin/python -B scripts/pr1521_run.py fresh-handoff"


def sources():
    from fg1389_sources import evidence_record, norm
    from hy3025_fresh import METADATA_NAMES, inventory
    from pf1474_panel import aliases
    import ro1475_sources as public

    public.WORK = WORK
    public.CATALOG = checked(read(PRIOR / "FRESH_SOURCES.json")["catalog"])
    folder = WORK / "sources"
    folder.mkdir(exist_ok=True)
    metadata = public.catalog()
    grouped = defaultdict(set)
    for pg, row in metadata.items():
        grouped[norm(row["title"])].add(pg)
    tables = [pin(WORK / "assets" / f"{name}.bin") for name in ("lm_en", "lm_fi", "S_en", "S_fi")]
    runtime.git("fetch", "origin", "main")
    origin = runtime.git("rev-parse", "origin/main").decode().strip()
    prior, used, metadata_pins = inventory(tables)
    updates = runtime.git("diff", "--name-only", "HEAD", origin, "--", "results").decode().splitlines()
    public.PATHS = ("notes", "scripts", "data/reference_texts/README.md",
                    *(row["path"] for row in metadata_pins if row["path"].startswith("results/")),
                    *(path for path in updates if Path(path).name in METADATA_NAMES),
                    str((PRIOR / "FRESH_SOURCES.json").relative_to(ROOT)))
    namespaces = dict(pg="http://www.gutenberg.org/2009/pgterms/",
                      dct="http://purl.org/dc/terms/",
                      rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#")
    rng = Random(SOURCE_SEED)
    books, rejected = [], []
    prior.extend(evidence_record(row) for row in read(PRIOR / "FRESH_SOURCES.json")["books"])
    for tag in CASES[:-1]:
        language = {"en": "english", "fi": "finnish"}[tag[:2]]
        eligible = [row for pg, row in metadata.items()
                    if 60000 <= pg <= 78500 and row["language"] == language
                    and f"PG:{pg}" not in used and len(norm(row["title"]).split()) >= 2
                    and len(row["author"].split()) >= 2
                    and not public.NO_TITLE.search(norm(row["title"]))
                    and not re.search(r"[0-9;]", row["title"])
                    and not re.search(r",| and | ja | et al\.", row["author"], re.I)]
        rng.shuffle(eligible)
        for row in eligible[:120]:
            pg = row["id"]
            names = public.aliases(row, grouped)
            card = dict(id=f"PG:{pg}", title=row["title"], author=row["author"])
            identity = evidence_record(card)
            if (identity["ids"] & used or any(aliases(identity, old) for old in prior)
                    or public.audit(origin, names)):
                rejected.append(dict(id=card["id"], reason="prior work or alias"))
                continue
            try:
                rdf_url = f"https://gutenberg.pglaf.org/cache/epub/{pg}/pg{pg}.rdf"
                record = public.fetch(rdf_url, 200_000)
                edition = ElementTree.fromstring(record).find("pg:ebook", namespaces)
                if edition is None or edition.get(f"{{{namespaces['rdf']}}}about") != f"ebooks/{pg}":
                    raise ValueError("Gutenberg RDF edition identity differs")
                rights = edition.findtext("dct:rights", namespaces=namespaces, default="")
                body_language = edition.findtext("dct:language/rdf:Description/rdf:value",
                                                 namespaces=namespaces)
                if rights.rstrip(".") != "Public domain in the USA" or body_language != tag[:2]:
                    raise ValueError("Gutenberg RDF rights or language differs")
                for field, fields in (("title", ("dct:title", "dct:alternative")),
                                      ("author", ("dct:creator/pg:agent/pg:name",
                                                  "dct:creator/pg:agent/pg:alias"))):
                    for path in fields:
                        for node in edition.findall(path, namespaces):
                            name = re.sub(r"\$[a-z] ", "", node.text or "").strip()
                            if name:
                                names[field].append(name)
                                if field == "author" and ", " in name:
                                    names[field].append(" ".join(reversed(name.split(", ", 1))))
                    names[field] = list(dict.fromkeys(names[field]))
                identity["authors"].update(names["author"])
                identity["titles"].update(names["title"])
                if any(aliases(identity, old) for old in prior) or public.audit(origin, names):
                    raise ValueError("Gutenberg RDF alias already used")
                book = public.content(row, tag)
            except (OSError, ValueError, ElementTree.ParseError) as error:
                rejected.append(dict(id=card["id"], reason=str(error)))
                continue
            if (any(aliases(evidence_record(book), old) for old in prior)
                    or public.audit(origin, dict(ids=[], author=[], title=[]),
                                    [book["normalized_body_sha256"]])):
                rejected.append(dict(id=card["id"], reason="prior edition digest"))
                continue
            metadata_file = folder / str(pg) / "catalog.rdf"
            metadata_file.write_bytes(record)
            book.update(aliases=names, author_aliases=names["author"], title_aliases=names["title"],
                        PG_aliases=list(map(str, names["ids"])), rights=rights,
                        rights_record=pin(metadata_file), rights_url=rdf_url)
            books.append(book)
            prior.append(evidence_record(book))
            print("SOURCE_VERIFIED", tag, book["id"], flush=True)
            break
        else:
            raise RuntimeError(f"No checked public-domain edition for {tag}")
    runtime.git("fetch", "origin", "main")
    latest = runtime.git("rev-parse", "origin/main").decode().strip()
    if latest != origin:
        updates = runtime.git("diff", "--name-only", origin, latest, "--", "results").decode().splitlines()
        public.PATHS += tuple(path for path in updates if Path(path).name in METADATA_NAMES)
        for book in books:
            assert not public.audit(latest, book["aliases"], [book["normalized_body_sha256"]]), book["id"]
    write(SOURCES, dict(books=books, rejected=rejected, selection_seed=SOURCE_SEED,
                        origin_before=origin, origin_after=latest, prior_receipts=metadata_pins,
                        prior_records=len(prior) - 4, catalog=pin(public.CATALOG)))


def freeze():
    stage = OUT / "STAGE2.json"
    assert read(stage)["status"] == "PASS"
    run.stage("STAGE3", 12 * 60)
    if not SOURCES.is_file():
        timing, = runtime.pair_jobs(Job(WORK / "fresh_sources_worker", 540, lambda _: [
            PYTHON, "-B", ROOT / "scripts/pr1521_run.py", "fresh-sources"], isolated=False))
        assert timing["reaped"] and timing["watchdog"] is None and not timing["returncode"]
    dependencies = run.frozen_dependencies()
    choice_freeze = read(ROOT / "results/agree38_1502_20261120/FREEZE.json")
    dependencies += [pin(checked(row)) for row in choice_freeze["scripts"]]
    dependencies += [pin(ROOT / "scripts" / name) for name in (
        "pr1521_run.py", "pr1521_stages.py", "pr1521_fresh.py", "ro1475_sources.py",
        "ro25_inputs.py", "ro25b_fresh.py")]
    rows = [row for row in run.menu() if row["row_zero_legal"]]
    stride = [row["id"] for row in rows if row["id"].startswith("stride-")
              and not any(alias.startswith("floor-") for alias in row["aliases"])]
    floor = [row["id"] for row in rows if row["id"] not in stride]
    assert len(stride) == 2 and len(floor) == 4
    SEED.parent.mkdir(mode=0o700, exist_ok=True)
    with os.fdopen(os.open(SEED, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
        json.dump({field: randbits(64) for field in ("layout", "draws", "null")}, stream, sort_keys=True)
        stream.write("\n")
    runtime.checkpoint("FRESH_PLAN", status="FROZEN_BEFORE_GENERATION", development=pin(stage),
                       sources=pin(SOURCES), dependencies=dependencies, seed_sha256=pin(SEED)["sha256"],
                       layout_candidates=dict(stride=stride, floor=floor),
                       layout_draw="Both distinct stride layouts and two sampled floor layouts, shuffled",
                       framing=dict(law="L1249", cards=29, readers="from F withheld", known=410, total=1027,
                                    lengths=run.ro25_inputs.LENGTHS, prefixes=run.ro25_inputs.PREFIXES),
                       budgets=dict(lazy_seconds=1200, eager_seconds=1200, lazy_texts=400,
                                    eager_texts=400, pin_seconds=CAP, pin_texts=TEXTS,
                                    refuter_prop_seconds=12, refuter_clause_seconds=35, root_seconds=90,
                                    workers=2, rss_limit_bytes=4 * GIB, disk_floor_bytes=6 * GIB,
                                    fresh_min_remaining=MIN_ENTRY),
                       pin_rule="Per layout, all available certificates unanimous, leave six-letter tails free",
                       selector="C1 once across all survivors; shared fallback restricted to original lazy and eager",
                       success=dict(minimum_correct=MINIMUM, passes=3, exact_messages=9,
                                    zero_wrong_picks=True, silent_suffix_shuffle=True),
                       synthetic_only=True)
    run.publish(("STAGE2", "STAGE3_START", "FRESH_SOURCES", "FRESH_PLAN"),
                "Freeze step 1521 fresh readers-withheld puzzle gate",
                ("pr1521_run.py", "pr1521_stages.py", "pr1521_fresh.py"))


def generate():
    committed(PLAN, "origin/main")
    generator.PROTOCOL, generator.SECRET = PLAN, SEED
    return generator.generate()


def build_packets():
    packets, answers = generate()
    assert list(packets) == ["en0", NULL, "en1", "fi0", "fi1"]
    assert all(not ({"readers", "sites"} & row.keys()) for row in packets.values())
    write(INPUTS, packets)
    SEED.chmod(0)
    runtime.checkpoint("FRESH_INPUT_SEAL", status="SEALED", plan=pin(PLAN), packets=pin(INPUTS),
                       answer_sha256={tag: generator.normalized_hash(row) for tag, row in answers.items()},
                       reader_positions_absent=True, plaintext_answers_on_disk=False,
                       evaluator_seed_file_mode="000", handoff_command=HANDOFF)


def seal():
    freeze()
    timing, = runtime.pair_jobs(Job(WORK / "fresh_packet_worker", 180, lambda _: [
        PYTHON, "-B", ROOT / "scripts/pr1521_run.py", "fresh-packets"]))
    assert timing["reaped"] and timing["watchdog"] is None and not timing["returncode"]
    run.publish(("FRESH_PACKETS", "FRESH_INPUT_SEAL"), "Seal step 1521 fresh reader-withheld puzzle packets")
    if runtime.remaining() >= MIN_ENTRY:
        solve()
    else:
        runtime.checkpoint("STAGE3", status="SEALED_HANDOFF", solver_calls=0, handoff_command=HANDOFF,
                           input_seal=pin(SEAL), launch_minimum_seconds=MIN_ENTRY)
        run.publish(("STAGE3",), "Hand off the sealed step 1521 fresh puzzle panel")


def solve():
    from pr1521_stages import run_views

    assert runtime.remaining() >= MIN_ENTRY and SEED.stat().st_mode & 0o777 == 0
    plan = read(PLAN)
    for row in plan["dependencies"]:
        checked(row)
    seal_revision = committed(SEAL, "origin/main")
    sealed = read(SEAL)
    assert committed(checked(sealed["packets"]), "origin/main") == seal_revision
    inputs = read(checked(sealed["packets"]))
    runtime.checkpoint("FRESH_RUN_START", status="RUNNING", packet_commit=seal_revision)
    directory = WORK / "fresh"
    census, entries = run.roots(inputs, directory, export=True)
    runtime.checkpoint("FRESH_ROOTS", status="SEALED", census=census, entries=entries)
    views, upstream = {}, {}
    for tag in run.baseline.ORDER:
        upstream[tag] = {layout: run.baseline.jobs(entry, directory / "search" / tag / layout)
                         for layout, entry in entries[tag].items() if entry["root_state"] == "ROOT_COMPLETE"}
        views[tag] = run.load_view(entries[tag], upstream[tag])
        runtime.checkpoint(f"FRESH_SEARCH_{tag.upper()}", status="SEALED", arms=upstream[tag])
    solves, selected, revision = run_views("FRESH", views, entries)
    decisions = read(OUT / "FRESH_DECISIONS.json")["cases"]
    assert all(row[0] == decisions[tag] for tag, row in selected.items())
    runtime.checkpoint("FRESH_GRADE_START", status="OPENING_SEALED_OUTPUTS", outputs_commit=revision)
    SEED.chmod(0o600)
    try:
        packets, answers = generate()
    finally:
        SEED.chmod(0)
    assert json.loads(json.dumps(packets)) == inputs
    assert {tag: generator.normalized_hash(row) for tag, row in answers.items()} == sealed["answer_sha256"]
    rows = {tag: run.grade_view(view, solves[tag], *selected[tag], answers.get(tag))
            for tag, view in views.items()}
    evaluable = all(row["evaluable"] for row in rows.values()) and all(
        entry["root_state"] in {"ROOT_COMPLETE", "UNSAT"}
        for layouts in entries.values() for entry in layouts.values())
    successes = sum(row["qualifies"] for row in rows.values())
    wrong = sum(row["wrong_pick"] for row in rows.values())
    null = rows[NULL]
    silent = bool(null["evaluable"] and not null["pick"] and not null["readable"] and all(
        entry["root_state"] in {"ROOT_COMPLETE", "UNSAT"} for entry in entries[NULL].values()))
    status = "PASS" if evaluable and successes >= 3 and not wrong and silent else (
        "FAIL" if evaluable else "INCOMPLETE")
    runtime.checkpoint("FRESH_GRADE", status=status, passes=successes, wrong_picks=wrong,
                       shuffle_silent=silent, cases=rows, outputs_commit=revision)
    runtime.checkpoint("STAGE3", status=status, passes=successes, grade=pin(OUT / "FRESH_GRADE.json"),
                       input_seal=pin(SEAL))
    run.publish(("FRESH_GRADE_START", "FRESH_GRADE", "STAGE3"), "Record the fresh step 1521 gate grade")


def handoff():
    clock = WORK / "handoff_clock.json"
    assert SEAL.is_file() and not (OUT / "FRESH_RUN_START.json").exists()
    began = awake()
    write(clock, dict(start_awake=began, deadline_awake=began + 13500))
    os.environ["RO25B_HANDOFF_CLOCK"] = str(clock)
    solve()


def run_action(action):
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    {"fresh-seal": seal, "fresh-sources": sources, "fresh-packets": build_packets,
     "fresh-handoff": handoff}[action]()
