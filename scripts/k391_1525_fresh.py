"""Seal fresh 391-letter Noita plants and keep evaluation behind the output seal."""
import ast
from collections import defaultdict
from importlib import metadata
import json
from pathlib import Path
from random import Random
import re
import secrets
import shutil
from xml.etree import ElementTree

import k391_1525_run as experiment
from k391_1525_pins import panel, verify_settings
from lb1394_common import LENGTHS, READERS, awake, utc
from sc1409_replay_io import pin, read, verify, write

OUT, WORK = experiment.OUT, experiment.WORK
run, watch, previous, generator = experiment.run, experiment.watch, experiment.previous, experiment.generator
PLAN, PACKETS, SOURCES = (OUT / name for name in ("FRESH_PLAN.json", "FRESH_PACKETS.json", "SOURCE_RESERVATION.json"))
FRESH_WORK = WORK / "fresh"
SOLVER = (FRESH_WORK / "solver").resolve()
VAULT = WORK / "evaluator" / "fresh_seeds.json"
START = OUT / "FRESH_HANDOFF_START.json"
CHECK = OUT / "HANDOFF_CHECK.json"
MIN_REMAINING = 150 * 60
REPRODUCE = "~/eyeloop/venv/bin/python -B scripts/k391_1525_run.py fresh-handoff"
SOURCE_SEED = 15250029
OLDER_CATALOG = Path("results/pinsolve25rw_1521_20261120/FRESH_SOURCES.json")
NAMESPACES = dict(pg="http://www.gutenberg.org/2009/pgterms/",
                  dct="http://purl.org/dc/terms/",
                  rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#")
ADDITIONAL_METADATA = ("CALIBRATION_SOURCES.json", "FRESH_RESERVATION.json", "FRESH_SOURCE_SELECTION.json",
                       "RESERVATIONS.json", "LONGJOB_RESERVATIONS.json")


def remote_inventory(origin, inventory, used, metadata_names):
    from fg1389_sources import descriptors, evidence_record

    paths = run.git("ls-tree", "-r", "--name-only", origin, "--", "results").decode().splitlines()
    paths = [path for path in paths if Path(path).name in metadata_names and "generated" not in Path(path).parts]
    records = []
    for path in paths:
        local = Path(path)
        blob = run.git("rev-parse", f"{origin}:{path}").decode().strip()
        if local.is_file() and run.git("hash-object", path).decode().strip() == blob:
            data = local.read_bytes()
        else:
            data = run.git("show", f"{origin}:{path}")
        rows = [evidence_record(row) for row in descriptors(json.loads(data))]
        if rows:
            records.append(dict(path=path, git_blob=blob, count=len(rows)))
            inventory.extend(rows)
            used.update(work for row in rows for work in row["ids"])
    return records


def edition_metadata(public, row, aliases, language):
    pg = row["id"]
    errors = []
    for host in ("gutenberg.pglaf.org", "www.gutenberg.org", "mirrors.xmission.com/gutenberg"):
        url = f"https://{host}/cache/epub/{pg}/pg{pg}.rdf"
        try:
            data = public.fetch(url, 200_000, seconds=12)
            ebook = ElementTree.fromstring(data).find("pg:ebook", NAMESPACES)
            if ebook is None or ebook.get(f"{{{NAMESPACES['rdf']}}}about") != f"ebooks/{pg}":
                raise ValueError("Gutenberg RDF edition identity differs")
            rights = ebook.findtext("dct:rights", default="", namespaces=NAMESPACES)
            lang = ebook.findtext("dct:language/rdf:Description/rdf:value", namespaces=NAMESPACES)
            if rights.rstrip(".") != "Public domain in the USA" or lang != language:
                raise ValueError("Gutenberg RDF rights or language differs")
            for field, paths in (("title", ("dct:title", "dct:alternative")),
                                 ("author", ("dct:creator/pg:agent/pg:name", "dct:creator/pg:agent/pg:alias"))):
                names = list(aliases[field])
                for path in paths:
                    for item in ebook.findall(path, NAMESPACES):
                        name = re.sub(r"\$[a-z] ", "", item.text or "").strip()
                        if name:
                            names.append(name)
                            if field == "author" and ", " in name:
                                names.append(" ".join(reversed(name.split(", ", 1))))
                aliases[field] = list(dict.fromkeys(names))
            return data, url, rights
        except (OSError, ValueError, ElementTree.ParseError) as error:
            errors.append(str(error))
    raise ValueError("; ".join(errors))


def reserve():
    from fg1389_sources import evidence_record, norm
    from hy3025_fresh import METADATA_NAMES, inventory
    from pf1474_panel import aliases as matches
    import ro1475_sources as public

    run.git("fetch", "origin", "main")
    origin = run.git("rev-parse", "origin/main").decode().strip()
    tables = read(experiment.FREEZE)["assets"]
    history, used, receipts = inventory(tables)
    metadata_names = set(METADATA_NAMES + ADDITIONAL_METADATA)
    remote = remote_inventory(origin, history, used, metadata_names)
    direct = {
        "1514": "results/pinsolve30_25_1514_20261120/SOURCE_RESERVATION.json",
        "1520": "results/known718_1520_20261120/SOURCE_RESERVATION.json",
        "1521": str(OLDER_CATALOG),
    }
    assert set(direct.values()) <= {item["path"] for item in remote}
    prior_count = len(history)
    public.WORK = FRESH_WORK
    public.PATHS = ("notes", "scripts", "data/reference_texts/README.md", *(item["path"] for item in remote))
    archive = read(OLDER_CATALOG)["catalog"]
    if Path(archive["path"]).is_file():
        public.CATALOG = Path(verify(archive)["path"])
    else:
        public.CATALOG = FRESH_WORK / "sources" / "GUTINDEX.ALL"
    catalog = public.catalog()
    grouped = defaultdict(set)
    for gid, row in catalog.items():
        grouped[norm(row["title"])].add(gid)

    books, evidence, rejected = {}, {}, []
    rng = Random(SOURCE_SEED)
    for tag in generator.PLANTS:
        lang = tag[6:8]
        long_lang = {"en": "english", "fi": "finnish"}[lang]
        candidates = [row for gid, row in catalog.items()
                      if gid >= 3000 and row["language"] == long_lang and f"PG:{gid}" not in used
                      and not public.NO_TITLE.search(norm(row["title"]))
                      and not re.search(r"\d|;|näytelmä|runoelma|komedia", row["title"], re.I)
                      and len(row["author"].split()) >= 2
                      and not re.search(r" and | ja | et al\.", row["author"], re.I)]
        rng.shuffle(candidates)
        # One-word Finnish titles remain eligible, with title/author/edition validation.
        for row in candidates:
            if previous.remaining() <= 240 or shutil.disk_usage(WORK).free < 6 * watch.GIB:
                raise TimeoutError("Awake or disk floor reached during fresh public source reservation")
            gid = row["id"]
            source_id = f"PG:{gid}"
            names = public.aliases(row, grouped)
            base = dict(id=source_id, title=row["title"], author=row["author"], language=lang)
            identity = evidence_record(dict(base, PG_aliases=list(map(str, names["ids"])),
                                            author_aliases=names["author"], title_aliases=names["title"]))
            if (identity["ids"] & used or any(matches(identity, prior) for prior in history)
                    or public.audit(origin, names)):
                rejected.append(dict(id=source_id, reason="Prior work, title or author"))
                continue
            try:
                rdf, url, rights = edition_metadata(public, row, names, lang)
                identity["titles"].update(names["title"])
                identity["authors"].update(names["author"])
                if any(matches(identity, prior) for prior in history) or public.audit(origin, names):
                    raise ValueError("Prior Gutenberg edition alias")
                book = public.content(row, tag)
                identity["hashes"].update(evidence_record(book)["hashes"])
                if (any(matches(identity, prior) for prior in history)
                        or public.audit(origin, dict(ids=[], author=[], title=[]), identity["hashes"])):
                    raise ValueError("Prior body digest")
            except (OSError, ValueError) as error:
                rejected.append(dict(id=source_id, reason=str(error)))
                continue
            rights_file = FRESH_WORK / "sources" / str(gid) / "catalog.rdf"
            rights_file.write_bytes(rdf)
            book.update(language=lang, rights=rights, rights_url=url, rights_record=pin(rights_file),
                        title_aliases=names["title"], author_aliases=names["author"],
                        PG_aliases=list(map(str, names["ids"])))
            books[tag], evidence[tag] = book, names
            history.append(identity)
            used.update(identity["ids"])
            print("Verified public source", tag, source_id, flush=True)
            break
        else:
            raise RuntimeError(f"No unused verified public-domain edition for {tag}")

    run.git("fetch", "origin", "main")
    latest = run.git("rev-parse", "origin/main").decode().strip()
    changed = run.git("diff", "--name-only", origin, latest, "--", "results").decode().splitlines()
    public.PATHS += tuple(path for path in changed if Path(path).name in metadata_names)
    for tag, book in books.items():
        assert not public.audit(latest, evidence[tag], evidence_record(book)["hashes"]), book["id"]
    write(SOURCES, dict(books=books, historical_records=prior_count, inherited_receipts=receipts,
                        remote_metadata=remote, required_history=direct, origin_before=origin, origin_after=latest,
                        catalog=pin(public.CATALOG), candidate_order_seed=SOURCE_SEED, rejected=rejected))
    return books


def runtime_dependencies():
    """Hash the local import closure and installed runtime manifests used by the panel."""
    names = {
        experiment.WRAPPER, experiment.PINS, experiment.CHECKS,
        Path(__file__).relative_to(Path.cwd()),
        Path("scripts/k391_1525_run.py"),
        *(Path("scripts") / f"{name}.py" for name in
          ("pin1503_engine", "fg1389_run", "fg1389_sources", "lf1458_family", "kn25_1493_grade",
           "hy3025_fresh", "ro1475_sources", "cl1466_checks", "ds1484_checks")),
    }
    scripts = Path("scripts")
    checked = set()
    while names:
        path = names.pop()
        if path in checked:
            continue
        checked.add(path)
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.ImportFrom) and node.module:
                modules = [node.module]
            elif isinstance(node, ast.Import):
                modules = [item.name for item in node.names]
            else:
                continue
            for module in modules:
                local = scripts / (module.split(".", 1)[0] + ".py")
                if local.is_file() and local not in checked:
                    names.add(local)
    frozen = read(experiment.BASE / "FREEZE.json")
    settings = read(experiment.FREEZE)
    source = read(generator.SAMPLER)
    control = read(experiment.BASE / "CONTROL_INPUTS.json")
    revised = read(OUT / "FREEZE_ADAPTER.json")["dependencies"]
    revised_paths = {item["path"] for item in revised}
    immutable = [*frozen["sources"], *frozen["deps"], *frozen["receipts"], pin(generator.SAMPLER),
                 *source["source_model_pins"], *revised,
                 *(item for item in settings["dependencies"] if item["path"] not in revised_paths),
                 *settings["assets"],
                 settings["root_exporter"], *control["root_exporter"].values()]
    checked.update((watch.PYTHON.resolve(), experiment.BASE / "FREEZE.json", experiment.FREEZE, SOURCES,
                    OUT / "FREEZE_ADAPTER.json"))
    for package in ("numpy", "python-sat"):
        distribution = metadata.distribution(package)
        checked.update(distribution.locate_file(file) for file in distribution.files
                       if file.name in ("RECORD", "METADATA") or file.suffix in (".so", ".dylib"))
    verified = {item["path"]: verify(item) for item in immutable}
    verified.update({str(path): pin(path) for path in sorted(checked)})
    return list(verified.values())


def build_packets(plan):
    old = generator.SECRETS
    generator.SECRETS = VAULT
    try:
        return generator.generate(plan)
    finally:
        generator.SECRETS = old
        run.environment()


def check_packets(sealed, plan):
    cases = sealed["cases"]
    assert set(cases) == set(generator.ORDER)
    assert set(sealed["answer_sha256"]) == set(generator.PLANTS)
    for packet in cases.values():
        assert (packet["n"], packet["a"], tuple(packet["readers"])) == (29, 27, READERS)
        assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == LENGTHS
        assert tuple(row.index(None) for row in packet["crib"]) == experiment.PREFIXES
        assert all(a != b for row in packet["ciphertext"] for a, b in zip(row, row[1:]))
    experiment.check_shuffle(cases[plan["null_parent"]], cases[generator.NULL])


def handoff_check():
    verify_settings()
    for path in (PLAN, PACKETS, SOURCES):
        run.published(path)
    plan, sealed = read(PLAN), read(PACKETS)
    check_packets(sealed, plan)
    assert sealed["plan"] == pin(PLAN)
    records = [verify(spec) for spec in plan["dependencies"]]
    records.extend(pin(path) for path in (PLAN, PACKETS, SOURCES))
    for book in plan["cases"].values():
        records.extend(verify(book[field]) for field in ("body", "raw", "rights_record"))
    assert VAULT.is_file() and VAULT.stat().st_mode & 0o777 == 0o600
    return dict(dependencies=records, versions=run.versions(), evaluator_unopened=True,
                evaluator_commitment=plan["seeds_sha256"], solver_children=0, command=REPRODUCE)


def fresh_roots(packets):
    control = read(experiment.BASE / "CONTROL_INPUTS.json")
    generator.SOLVER = SOLVER
    cases, entries = generator.open_cases(dict(cases=packets))
    (FRESH_WORK / "inputs").mkdir(exist_ok=True)
    (SOLVER / "assets").mkdir(parents=True, exist_ok=True)
    for asset in control["assets"]:
        source = Path(verify(asset)["path"])
        target = SOLVER / "assets" / source.name
        shutil.copyfile(source, target)
        verify(dict(asset, path=str(target)))
    experiment.inputs.WORK = FRESH_WORK
    try:
        timing = run.prepare_roots(cases, entries, WORK / "root_export")
    finally:
        experiment.inputs.WORK = WORK
    exported = generator.export_solver(entries, control)
    assert {path for path in SOLVER.rglob("*") if path.is_file()} == {Path(row["path"]) for row in exported}
    assert not VAULT.is_relative_to(SOLVER)
    watch.checkpoint("FRESH_ROOTS", status="PASS", cases=entries, timing=timing,
                     answer_free_solver_export=exported)
    return entries


def execute():
    experiment.stage("FRESH_RUN", packets=pin(PACKETS), order=generator.ORDER)
    sealed = read(PACKETS)
    entries = fresh_roots(sealed["cases"])
    solver = experiment.SOLVER
    experiment.SOLVER = SOLVER
    try:
        union_seal, receipts = experiment.search("FRESH", generator.ORDER, entries)
    finally:
        experiment.SOLVER = solver
    experiment.publish(("FRESH_RUN_START", "FRESH_ROOTS"), "Seal step 1525 fresh Noita union decisions", receipts)
    decisions = read(OUT / "FRESH_DECISIONS.json")["cases"]
    repairs = panel("FRESH", entries, union_seal, decisions, SOLVER)
    for name in ("FRESH_DECISIONS", "FRESH_PINS_DECISIONS", "FRESH_SEAL", "FRESH_PINS_POOLS"):
        run.published(OUT / f"{name}.json")
    experiment.stage("FRESH_GRADE", evaluator_unopened_before_remote_seals=True)
    packets, keys, offsets, attempts = build_packets(read(PLAN))
    assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
    assert {tag: generator.digest(key) for tag, key in keys.items()} == sealed["answer_sha256"]
    union = experiment.grade("FRESH", union_seal, entries, keys, shuffle=generator.NULL)
    repaired = repairs.grade(keys)
    passes, wrong, silent, combined = experiment.result_after_pins(union, repaired)
    null = union["cases"][generator.NULL]
    complete = (null["evaluable"] or null["certificates"]) and all(row["evaluable"] for row in repaired.values())
    result = "PASS" if complete and passes >= 3 and not wrong and silent else "FAIL" if complete else "INCOMPLETE"
    watch.checkpoint("STAGE3", status=result, union=union, after_pins=repaired, combined=combined,
                     selected_passes=passes, wrong_picks=wrong, null_silent=silent,
                     exact_packet_regeneration=True, source_offsets=offsets, revealed_seeds=read(VAULT))
    experiment.publish(("FRESH_GRADE_START", "STAGE3"), "Report the step 1525 fresh Noita panel")


def prepare():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    verify_settings()
    experiment.stage("STAGE3")
    assert not PLAN.exists() and not PACKETS.exists() and not VAULT.exists()
    books = reserve()
    run.environment()
    sampler = read(generator.SAMPLER)
    framing = dict(sampler["framing"], known_prefixes=experiment.PREFIXES, known_characters=391)
    dependencies = runtime_dependencies()
    seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80)) for tag in generator.PLANTS}
    seeds[generator.NULL] = secrets.randbits(80)
    VAULT.parent.mkdir(mode=0o700)
    write(VAULT, seeds)
    VAULT.chmod(0o600)
    settings = read(experiment.FREEZE)
    watch.checkpoint("FRESH_PLAN", status="FROZEN", freeze=pin(experiment.FREEZE), generator=pin(generator.SAMPLER),
                     source_reservation=pin(SOURCES), dependencies=dependencies, framing=framing, readers=READERS,
                     cases=books, seeds_sha256=generator.digest(seeds), null_parent=generator.PLANTS[0],
                     union=settings["union"], repair=settings["repair"], rule=settings["rule"])
    experiment.publish(("STAGE2", "STAGE3_START", "SOURCE_RESERVATION", "FRESH_PLAN"),
                       "Freeze step 1525 fresh Noita sources and seeds", (Path(__file__),))
    packets, keys, _, attempts = build_packets(read(PLAN))
    sealed = watch.checkpoint("FRESH_PACKETS", status="SEALED", plan=pin(PLAN), cases=packets,
                             answer_sha256={tag: generator.digest(key) for tag, key in keys.items()},
                             null_attempts=attempts)
    check_packets(sealed, read(PLAN))
    experiment.publish(("FRESH_PACKETS",), "Seal the step 1525 fresh 391-letter Noita inputs")
    del keys, seeds
    check = handoff_check()
    available = previous.remaining()
    if available >= MIN_REMAINING:
        execute()
    else:
        watch.checkpoint("HANDOFF_CHECK", status="PASS", **check)
        watch.checkpoint("STAGE3", status="SEALED_HANDOFF", remaining_at_decision=available,
                         fresh_launch_threshold=MIN_REMAINING, fresh_solver_children=0,
                         packets=pin(PACKETS), handoff=pin(CHECK), command=REPRODUCE)
        experiment.publish(("HANDOFF_CHECK", "STAGE3"), "Hand off the sealed step 1525 Noita panel")


def handoff():
    assert read(OUT / "STAGE3.json")["status"] == "SEALED_HANDOFF" and not START.exists()
    check = handoff_check()
    stored = read(CHECK)
    assert all(stored[key] == value for key, value in check.items())
    if shutil.disk_usage(WORK).free < 6 * watch.GIB:
        raise RuntimeError("Fresh handoff has less than 6 GiB free disk")
    write(START, dict(start_utc=utc(), awake_clock=awake(), hard_seconds=14400))
    previous.start = lambda: read(START)
    experiment.publish(("FRESH_HANDOFF_START",), "Start the sealed step 1525 Noita handoff")
    with previous.deadline(previous.remaining() - 15):
        execute()
