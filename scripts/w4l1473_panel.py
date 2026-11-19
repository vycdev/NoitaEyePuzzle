"""Conditional four-plant panel with separate source, answer and output seals."""
from dataclasses import replace
from hashlib import sha256
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.request import Request, urlopen

from cl1466_engine import load_case
from fg1389_run import match_null
from fg1389_sources import descriptors, evidence_record, norm, normalized_body, title_keys
from fg1412_sources import audit_null, source_inventory
from lb1394_common import LENGTHS
from lr1434_score import Model, select
from pf1451_pool import score_config
from sc1409_replay_io import pin, read, verify
from sg1470_packets import SCORE_RECEIPTS, VISIBLE_METADATA, comparison_hashes
from w4c1471_panel import candidate_books
from w4l1473_inputs import check_root, generator, make_plant, root_job, root_path, save_packet
from w4l1473_run import CAP, LANE1, LIMIT, before, check_child, commit_paths, committed, frozen, grade_case, output, solve_job
from w4l1473_watch import GIB, OUT, WORK, RESERVE, checkpoint, remaining, solo, supervise

ROOT = Path.cwd()
LANE3 = LANE1.with_name(LANE1.name + "-lane3")
EVAL = WORK / "evaluator"
INTAKE = WORK / "solver"
PLANTS = ("panel_en0", "panel_fi0", "panel_en1", "panel_fi1")
NULL = "panel_null"
POOL = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
METADATA = (*VISIBLE_METADATA, *SCORE_RECEIPTS,
            "results/clauselean_1466_20261119/FREEZE.json",
            "results/structgate716_1470_20261119/SOURCES.json",
            "results/w4clause_1471_20261119/PRACTICE_INPUTS.json",
            "results/w4exact_1414_20261118/PLANT_FREEZE.json",
            "results/styleen29_1468_20261119/LOCAL_SOURCE_AUDIT.json")
LANE3_RESERVATIONS = ("SOURCES.json", "SOURCE_RESERVATION.json", "SOURCE_POOL.json",
                      "FRESH_CHOICE.json", "SOURCE_CELLS.json", "PROTOCOL.json",
                      "GENERATION_FREEZE.json", "PANEL_PLAN.json")
PG = re.compile(r"(?:PG:|gutenberg\.org/(?:ebooks/|files/|cache/epub/))(\d+)", re.I)
DIGEST = re.compile(r"[a-f0-9]{64}")


def download(url, limit, timeout):
    if remaining() < CAP + RESERVE + 90:
        raise TimeoutError("Awake budget no longer permits panel sourcing and a solver wave")
    request = Request(url, headers={"User-Agent": "Public prose for synthetic puzzle research"})
    with urlopen(request, timeout=timeout) as response:
        data = response.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError(f"Unexpected public source length for {url}")
    return data


def fetch_book(directory, pg, title, author, language):
    raw_path = directory / f"pg{pg}.txt"
    catalog_url = f"https://www.gutenberg.org/ebooks/{pg}"
    digits = "/".join(str(pg)[:-1])
    urls = (f"https://gutenberg.pglaf.org/{digits}/{pg}/{pg}-0.txt",
            f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
            f"{catalog_url}.txt.utf-8")
    for url in urls:
        try:
            raw = raw_path.read_bytes() if raw_path.exists() else download(url, 4_000_000, 12)
            edition = raw.decode("utf-8-sig")
            start, end = [re.search(r"^\*\*\*\s*" + marker + r" OF .*?\*\*\*\s*$", edition, re.I | re.M)
                          for marker in ("START", "END")]
            if not start or not end or start.end() >= end.start():
                continue
            marker = norm(start.group())
            if not (norm(title) in marker or marker.endswith(f"ebook {pg}")):
                continue
            body = edition[start.end():end.start()]
            public_norm = normalized_body(body)
            if len(public_norm) < 10_000:
                continue
        except TimeoutError:
            if remaining() < CAP + RESERVE + 90:
                raise
            continue
        except (OSError, ValueError):
            continue
        raw_path.write_bytes(raw)
        path = raw_path.with_suffix(".body.txt")
        path.write_text(body)
        return dict(id=f"PG:{pg}", title=title, author=author, language=language,
                    catalog_url=catalog_url, fetch_url=url, body=pin(path), raw=pin(raw_path),
                    normalized_body_sha256=sha256(public_norm.encode()).hexdigest())
    return None


def lane3_metadata():
    rev = subprocess.check_output(["git", "-C", str(LANE3), "rev-parse", "HEAD"], text=True).strip()
    prefix = "results/poolsel_1472_20261119/"
    chosen = [prefix + name for name in LANE3_RESERVATIONS]
    paths = subprocess.check_output(["git", "-C", str(LANE3), "ls-tree", "-r", "--name-only", rev, "--",
                                     *chosen], text=True).splitlines()
    docs, paths_pins = [], []
    for path in paths:
        raw = subprocess.check_output(["git", "-C", str(LANE3), "show", f"{rev}:{path}"])
        docs.append(json.loads(raw))
        paths_pins.append(dict(path=path, bytes=len(raw), sha256=sha256(raw).hexdigest()))
    return docs, dict(commit=rev, reservation_files=paths_pins)


def source_history(ns, freeze):
    known, ids, prior_pins = source_inventory()
    documents = [read(path) for path in METADATA]
    more, lane3 = lane3_metadata()
    documents.extend(more)
    raw_bodies, missing = {}, set()
    records = [*known]
    hashes = comparison_hashes()
    titles = set()

    def collect_fields(value, field=""):
        if isinstance(value, dict):
            for key, part in value.items():
                if key not in {"answer", "answers", "plaintext", "ciphertext", "crib", "key", "witness"}:
                    collect_fields(part, key)
        elif isinstance(value, list):
            for part in value:
                collect_fields(part, field)
        elif isinstance(value, str):
            ids.update(f"PG:{v}" for v in PG.findall(value))
            if field in {"title", "titles", "title_aliases"}:
                titles.update(title_keys([value]))
            if DIGEST.fullmatch(value):
                hashes.add(value)
        elif isinstance(value, int) and field in {"pg", "pg_id", "PG_aliases", "gutenberg_id"}:
            ids.add(f"PG:{value}")

    def body_from(spec):
        base = Path(spec["path"])
        if (not {"books", "sources"} & set(base.parts) or {"answers", "packets", "scratch"} & set(base.parts)
                or base.suffix != ".txt"):
            return
        choices = (ROOT / base, LANE1 / base, LANE3 / base)
        for path in dict.fromkeys(choices):
            if not path.is_file():
                continue
            candidate = pin(path)
            if candidate["sha256"] != spec["sha256"]:
                continue
            raw = path.read_text()
            normalized = ns["normalize"](raw)
            hashes.update((candidate["sha256"], sha256(normalized.encode()).hexdigest(),
                           sha256(normalized_body(raw).encode()).hexdigest()))
            raw_bodies[candidate["sha256"]] = (candidate, normalized)
            return
        missing.add(str(base))

    for doc in documents:
        collect_fields(doc)
        for row in descriptors(doc):
            records.append(evidence_record(row))
            if isinstance(row.get("body"), dict) and "path" in row["body"]:
                body_from(row["body"])
        selected = doc.get("chosen")
        if isinstance(selected, dict) and isinstance(selected.get("body"), dict):
            body_from(selected["body"])
    for row in freeze["source_pins"].values():
        body_from(row)
        ids.add(row["source_id"])
    for record in records:
        ids.update(record["ids"])
        hashes.update(record["hashes"])
        titles.update(title_keys(record["titles"]))
    return ids, hashes, titles, raw_bodies, dict(
        pinned_inventory=prior_pins, metadata=[pin(path) for path in METADATA], lane3=lane3,
        checked_ids=len(ids), normalized_and_published_hashes=len(hashes),
        available_body_pins=[spec for spec, _ in raw_bodies.values()], unavailable_bodies=sorted(missing),
        lineage={"1466": "1412 works via 1453", "1468": "Style reservation and 1412/1465 controls",
                 "1469": "New draws from 1412 works", "1470": "SOURCES and inherited inventory",
                 "1471": "Opened 1414 cases, no fresh panel", "1472": "Committed reservation metadata only"},
    )


def choose_sources(ns, freeze):
    ids, hashes, titles, bodies, history = source_history(ns, freeze)
    directory = WORK / "sources"
    directory.mkdir(exist_ok=True)
    pool_path = directory / "pg_catalog.csv"
    if not pool_path.exists():
        pool_path.write_bytes(download(POOL, 65_000_000, 35))
    with pool_path.open(encoding="utf-8-sig", newline="") as stream:
        pool = list(csv.DictReader(stream))
    books = {}
    for language in ("en", "fi"):
        candidates = candidate_books(pool, language, {int(i[3:]) for i in ids if i.startswith("PG:")}, titles)
        slots = [label for label in PLANTS if label.startswith(f"panel_{language}")]
        for pg, title, author in candidates[:30]:
            if title_keys([title]) & titles:
                continue
            book = fetch_book(directory, pg, title, author, language)
            if not book:
                continue
            normalized = ns["normalize"](Path(book["body"]["path"]).read_text())
            same = (evidence_record(book)["hashes"] | {sha256(normalized.encode()).hexdigest()}) & hashes
            if same or title_keys([title]) & titles:
                continue
            books[slots.pop(0)] = book
            ids.add(book["id"])
            hashes.update(evidence_record(book)["hashes"])
            titles.update(title_keys([title]))
            if not slots:
                break
        if slots:
            raise RuntimeError(f"Public book pool did not yield verified fresh {language} sources")
    return books, history, hashes, bodies, pin(pool_path)


def panel_search(label, spec, rung):
    packet = INTAKE / f"{label}.json"
    root = INTAKE / f"{label}.root.json"
    shutil.copyfile(verify(spec["packet"])["path"], packet)
    shutil.copyfile(verify(spec["root"])["path"], root)
    base = solve_job(label, packet.resolve(), root.resolve(), rung)
    return replace(base, command=lambda start: [
        str((ROOT / arg).resolve()) if str(arg).startswith(("scripts/", f"{WORK}/")) else arg
        for arg in base.command(start)
    ], cwd=INTAKE.resolve())


def stage3():
    dev = read(OUT / "STAGE2.json")
    rung = dev["widest_panel_rung"]
    if rung is None:
        return
    before(3)
    freeze = frozen()
    EVAL.mkdir(mode=0o700, exist_ok=True)
    INTAKE.mkdir(exist_ok=True)
    assets = INTAKE / "generated/cg1426/assets"
    assets.mkdir(parents=True, exist_ok=True)
    for spec in freeze["assets"]:
        path = Path(verify(spec)["path"])
        if path.suffix == ".bin":
            target = assets / path.name
            if not target.exists():
                target.hardlink_to(path.resolve())
    ns = generator(freeze["sampler"])
    books, history, hashes, bodies, pool = choose_sources(ns, freeze)
    plan = checkpoint("PANEL_PROTOCOL", status="FROZEN_BEFORE_GENERATION", rung=rung, books=books,
                      inventory=history, catalogue=pool, catalogue_url=POOL, budget_seconds=CAP,
                      text_limit=LIMIT, solver_freeze=pin(OUT / "FREEZE.json"),
                      cases={tag: dict(text_seed=14730300+i, key_seed=10000014730400+i)
                             for i, tag in enumerate(PLANTS)},
                      null=dict(parent=PLANTS[0], seed=14730500, rule="matched suffix shuffle"),
                      pass_rule="3/4 C1 >=1007, all returns legally replay all nine, null zero texts.",
                      order="EN0 and FI0 first, then EN1 and FI1, then null. Keep null if later plants are dropped.")
    commit_paths("Reserve and freeze W4 ladder fresh panel", [OUT / "PANEL_PROTOCOL.json"])

    specs, cases = {}, {}
    for tag in PLANTS:
        book = books[tag]
        case, answer, spec = make_plant(ns, tag, rung, book["language"], book["body"],
                                        **plan["cases"][tag], answer_dir=EVAL)
        normalized = ns["normalize"](Path(book["body"]["path"]).read_text())
        for offset in spec["draw_offsets"]:
            span = normalized[offset:offset+max(LENGTHS)]
            assert len(span) == max(LENGTHS) and all(span not in prior for _, prior in bodies.values()), tag
        assert spec["text_sha256"] not in hashes
        hashes.add(spec["text_sha256"])
        spec["source_id"] = book["id"]
        answer_path = Path(spec["answer"]["path"])
        answer_path.chmod(0)
        specs[tag] = spec
        cases[tag] = case
    parent = cases[plan["null"]["parent"]]
    control, attempts = match_null(parent.packet(), plan["null"]["seed"])
    audit_null(parent.packet() | {"ciphertext": [tuple(row) for row in parent.ciphertext]},
               control | {"ciphertext": [tuple(row) for row in control["ciphertext"]]}, plan["null"]["seed"])
    cases[NULL] = replace(parent, ciphertext=control["ciphertext"])
    specs[NULL] = dict(packet=save_packet(NULL, cases[NULL]), attempts=attempts, round_trip_shuffles=9)
    for tag, case in cases.items():
        child = check_child(solo(root_job(tag, case, rung)))
        check_root(tag, case, rung)
        specs[tag].update(root=pin(root_path(tag)), root_child=child)
    _, current = lane3_metadata()
    if current["reservation_files"] != history["lane3"]["reservation_files"]:
        new_ids, new_hashes, new_titles, *_ = source_history(ns, freeze)
        for book in books.values():
            own = evidence_record(book)
            assert not (own["ids"] & new_ids or own["hashes"] & new_hashes or
                        title_keys(own["titles"]) & new_titles), "A concurrent reservation overlaps the panel"
    checkpoint("PANEL_INPUT_SEAL", status="SEALED_BEFORE_SEARCH", cases=specs, lane3_latest=current,
               answer_files_permission="000 until output seal", solver_directory=str(INTAKE))
    commit_paths("Seal synthetic W4 panel packets and answer hashes", [OUT / "PANEL_INPUT_SEAL.json"])
    committed(OUT / "PANEL_INPUT_SEAL.json")

    def run_batch(tags):
        def lane(tag):
            timing = yield panel_search(tag, specs[tag], rung)
            path = output(tag)
            return dict(timing=timing, output=pin(path) if path.exists() else None)
        return supervise(**{tag: lane(tag) for tag in tags})

    raw = run_batch(PLANTS[:2])
    if remaining() > 2 * CAP + RESERVE + 60:
        raw.update(run_batch(PLANTS[2:]))
        raw.update(run_batch([NULL]))
    elif remaining() > CAP + RESERVE + 60:
        raw.update(run_batch([PLANTS[2], NULL]))
    missing = [tag for tag in (*PLANTS, NULL) if tag not in raw]
    for tag, row in raw.items():
        result = read(verify(row["output"])["path"]) if row["output"] else {}
        records = [record for record in result.get("certificates", [])
                   if record["seconds"] + result["solver_startup_seconds"] <= row["timing"]["budget_seconds"]
                   and record["peak_rss_bytes"] < 4 * GIB]
        picked = select(Model(cases[tag]), records, score_config()["thresholds"])[0]["C1"]
        row["C1_text_sha256"] = None if picked is None else records[picked]["text_sha256"]
    checkpoint("PANEL_OUTPUT_SEAL", status="SEALED_BEFORE_GRADING", cases=raw,
               not_run=missing, reason="Awake time remaining" if missing else None)
    commit_paths("Seal W4 fresh panel solver outputs before grading", [OUT / "PANEL_OUTPUT_SEAL.json"])
    committed(OUT / "PANEL_OUTPUT_SEAL.json")
    grades = {}
    for tag, result in raw.items():
        if result["output"]:
            verify(result["output"])
        answer = None
        if tag in PLANTS:
            path = Path(specs[tag]["answer"]["path"])
            path.chmod(0o600)
            answer = read(verify(specs[tag]["answer"])["path"])
            check_root(tag, cases[tag], rung, answer)
        grades[tag] = grade_case(tag, load_case(specs[tag]["packet"]["path"]), rung, result["timing"], answer)
        selected = grades[tag]["C1"]
        assert (None if selected is None else selected["text_sha256"]) == result["C1_text_sha256"]
    passes = sum(grades[tag]["pass_98"] for tag in PLANTS if tag in grades)
    null = grades.get(NULL)
    null_pass = bool(null and null["certificates"] == 0 and null["timing"]["watchdog"] != "memory")
    checkpoint("STAGE3", status="PASS" if passes >= 3 and null_pass else "FAIL", rung=rung,
               cases=grades, passes=passes, null_pass=null_pass, not_run=missing)
