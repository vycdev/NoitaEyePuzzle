"""Freeze, seal, run and grade a fresh structured-reader panel in separate steps."""
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from urllib.request import Request, urlopen

from pf1474_common import (
    ASSETS, FRONT_CAP, LANE2, OUT, PROOF_CAP, ROOT, WORK, archive_pin, checkpoint, children,
    committed, digest, git, job, load, pin, remaining, setup, supervise, verify_key, verify_pin, write,
)
from pf1474_archives import REPOS, json_hash
from pf1474_select import attach, choose_c1, frontier_pool, native_case, ranked, save_case, select_proved

from fg1389_run import match_null, model_source
from fg1389_sources import descriptors, evidence_record, norm, normalized_body, title_keys
from fg1412_sources import audit_null, serialize, source_inventory
from lb1394_common import LENGTHS, PREFIXES, parse_packet
from lf1458_family import family, make_context
from lf1458_run import runtime
import lf1458_run

PANEL = WORK / "panel"
PACKETS = PANEL / "packets"
SOLVER = PANEL / "solver"
FG = ROOT / "results/freshgate716c_1412_20261118"
FAMILY_FILE = ROOT / "results/layoutfam_1458_20261119/FAMILY.json"
PLAN = OUT / "PANEL_PLAN.json"
INPUTS = OUT / "PANEL_INPUTS.json"
INTAKE = OUT / "PANEL_SOLVER_INPUTS.json"
ADMISSION = OUT / "PANEL_ADMISSION.json"
OUTPUTS = OUT / "PANEL_OUTPUTS.json"
LAYOUT_SEED = 147420261119
SOURCE_SEED = 1_474_003_000_000
KEY_SEED = 11_474_003_000_000
SEARCH_SEED = 1_474_004_000
NULL_SEED = 1_474_005_000
PLANTS = ("en0", "en1", "fi0", "fi1")
ORDER = ("null_en0", "en0", "fi0", "en1", "fi1")
BOOKS = (
    (45038, "Perlycross", "R. D. Blackmore", ["Richard Doddridge Blackmore"], ["Perlycross: A Tale of the Western Hills"], []),
    (1473, "The Absentee", "Maria Edgeworth", ["Edgeworth, Maria"], ["Tales of Fashionable Life"], [9414]),
    (34789, "Kaksi tolppaa; Pohjalais-Maija", "Gustaf Adolf Heman", ["G. A. Heman"], ["Muistelmia Hämeestä"], []),
    (71657, "Kansan hyväksi", "Helmi Setälä", ["Helmi Krohn", "Helmi Anni Krohn", "Anni Kurki"], [], []),
)
RESERVATIONS = (
    "freshgate716c_1412_20261118/FRESH_CHOICE.json",
    "freshgate38_1438_20261118/FRESH_CHOICE.json",
    "joint43_1425_20261118/FRESH_SOURCES.json",
    "styletrans29_1465_20261119/SOURCE_RESERVATION.json",
    "clauselean_1466_20261119/STAGE3_INPUTS.json",
    "styleen29_1468_20261119/SOURCE_RESERVATION.json",
    "frontentry_1469_20261119/PANEL_PLAN.json",
    "structgate716_1470_20261119/SOURCES.json",
    "w4clause_1471_20261119/FREEZE.json",
    "w4exact_1414_20261118/PLANT_FREEZE.json",
    "poolsel_1472_20261119/C2_FREEZE.json",
)
METADATA_BASENAMES = {"SOURCE_RESERVATION.json", "SOURCES.json", "FRESH_SOURCES.json",
                      "BOOK_RESERVATION.json", "PROTOCOL.json", "PANEL_PLAN.json", "FREEZE.json"}


def precommitted(path):
    assert committed(path, "HEAD"), f"Commit first: {path}"
    return git("log", "-1", "--format=%H", "--", str(path.relative_to(ROOT))).decode().strip()


def published(path):
    revision = precommitted(path)
    assert committed(path, "origin/main"), f"Push first: {path}"
    return revision


def aliases(left, right):
    return (left["ids"] & set(right["ids"]) or left["hashes"] & set(right["hashes"])
            or title_keys(left["titles"]) & title_keys(right["titles"])
            or {norm(name) for name in left["authors"]} & {norm(name) for name in right["authors"]})


def book_metadata(case, specs):
    pg, title, author, names, titles, ids = specs
    return dict(id=f"PG:{pg}", case=case, language=case[:2], title=title, author=author,
                title_aliases=titles, author_aliases=names, PG_aliases=ids,
                catalog_url=f"https://www.gutenberg.org/ebooks/{pg}")


def fetch(book):
    pg = book["id"].split(":")[1]
    dirs = "/".join(pg[:-1])
    urls = (f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
            f"https://gutenberg.pglaf.org/{dirs}/{pg}/{pg}-0.txt",
            f"https://gutenberg.pglaf.org/{dirs}/{pg}/{pg}-8.txt",
            f"https://www.gutenberg.org/ebooks/{pg}.txt.utf-8",
            f"https://readingroo.ms/{dirs}/{pg}/{pg}-0.txt")
    folder = PANEL / "sources"
    folder.mkdir(parents=True, exist_ok=True)
    errors = []
    for url in urls:
        try:
            raw = folder / f"pg{pg}.txt"
            with urlopen(Request(url, headers={"User-Agent": "Public prose puzzle research"}),
                         timeout=14) as response:
                data = response.read(4_000_001)
            try:
                edition = data.decode("utf-8-sig")
                encoding = "utf-8-sig"
            except UnicodeDecodeError:
                if not url.endswith("-8.txt"):
                    raise
                edition = data.decode("iso-8859-1")
                encoding = "iso-8859-1"
            edition = edition.replace("\r\n", "\n")
            start, end = [re.search(r"\*\*\*\s*" + tag + r" OF [^\n]+", edition, re.I)
                          for tag in ("START", "END")]
            if not start or not end or start.end() >= end.start() or len(data) > 4_000_000:
                raise ValueError("Edition bounds unavailable")
            lang = {"en": "English", "fi": "Finnish"}[book["language"]]
            header = edition[:start.start()]
            for field, expected in (("Title", [book["title"], *book["title_aliases"]]),
                                    ("Author", [book["author"], *book["author_aliases"]]),
                                    ("Language", [lang])):
                value = re.search(r"^" + field + r":[ \t]*(.+)$", header, re.M | re.I)
                if value and not any(norm(choice) in norm(value[1]) for choice in expected):
                    raise ValueError(f"{field} differs")
            marker = norm(start.group())
            if not (norm(book["title"]) in marker or marker.endswith(f"ebook {pg}")):
                raise ValueError("Edition marker differs")
            body = edition[start.end():end.start()]
            if len(normalized_body(body)) < 25_000:
                raise ValueError("Corpus too short")
            raw.write_bytes(data)
            text = folder / f"pg{pg}_body.txt"
            text.write_text(body)
            return dict(book, raw=pin(raw), body=pin(text), fetch_url=url, encoding=encoding, fetch_errors=errors,
                        normalized_body_sha256=digest(normalized_body(body).encode()))
        except (OSError, ValueError) as exc:
            errors.append(dict(url=url, error=str(exc)))
    raise RuntimeError(f"Could not acquire {book['id']}: {errors}")


def recent_1473():
    # Read only committed source metadata in lane 2, including a source plan
    # that may be waiting to merge. Do not open that lane's puzzle packets.
    def read_git(*args):
        return subprocess.check_output(["git", "-C", str(LANE2), *args], timeout=30)

    import json
    head = read_git("rev-parse", "HEAD").decode().strip()
    documents = []
    for name in ("FREEZE.json", "GENERATOR_PIN.json", "PANEL_PROTOCOL.json", "SOURCE_RESERVATION.json"):
        path = f"results/w4ladder_1473_20261119/{name}"
        if not read_git("ls-tree", "--name-only", head, "--", path).strip():
            continue
        raw = read_git("show", f"{head}:{path}")
        documents.append((dict(commit=head, path=path, sha256=digest(raw), bytes=len(raw)), json.loads(raw)))
    assert any(item["path"].endswith("/FREEZE.json") for item, _ in documents), "1473 source freeze unavailable"
    records, bodies = [], []
    for _, document in documents:
        records.extend(evidence_record(row) for row in descriptors(document))
        for part in ("source_pins", "sources"):
            for row in document.get(part, {}).values():
                if isinstance(row, dict) and isinstance(row.get("source_id"), str):
                    records.append(evidence_record(dict(id=row["source_id"], body=row)))
                    bodies.append({key: row[key] for key in ("path", "bytes", "sha256")})
    return [item for item, _ in documents], records, bodies


def audit(books):
    inherited, excluded, sources = source_inventory()
    head = git("rev-parse", "origin/main").decode().strip()
    # List only filenames reserved for public source metadata. Never inspect
    # the contents of a sealed packet or search a general results tree.
    reservations = ("SOURCE_RESERVATION.json", "BOOK_RESERVATION.json", "SOURCES.json",
                    "FRESH_SOURCES.json", "FRESH_CHOICE.json", "USED_WORKS.json")
    paths = git("ls-files", *(f"results/*/{name}" for name in reservations)).decode().splitlines()
    late_commits = git("log", "-24", "--format=%H", head, "--", "notes/pending").decode().splitlines()
    late = sorted({path for commit in late_commits
                   for path in git("diff-tree", "--no-commit-id", "--name-only", "-r", commit).decode().splitlines()
                   if re.match(r"^results/[^/]+_147[23]_\d{8}/", path)
                   and Path(path).name in METADATA_BASENAMES and (ROOT / path).is_file()})
    named = sorted({ROOT / "results" / value for value in RESERVATIONS}
                   | {ROOT / path for path in (*paths, *late)})
    lane_pins, lane_records, lane_sources = recent_1473()
    records = [*inherited, *lane_records]
    history_books = list(lane_sources)
    for path in named:
        assert path.is_file(), f"Fetch and integrate source receipt before reserving: {path}"
        documents = list(descriptors(load(path)))
        records.extend(evidence_record(row) for row in documents)
        history_books.extend(row["body"] for row in documents if isinstance(row.get("body"), dict))
        sources.append(pin(path))
    for i, book in enumerate(books):
        descriptor = evidence_record(book)
        assert not descriptor["ids"] & excluded
        assert not any(aliases(descriptor, previous) for previous in records)
        assert not any(aliases(descriptor, evidence_record(previous)) for previous in books[:i])

    # The structured metadata pass handles normalized aliases. Search the
    # ordinary notes and code for supplemental literal mentions.
    terms = set()
    for book in books:
        evidence = evidence_record(book)
        for work in evidence["ids"]:
            pg = work.split(":")[1]
            terms.update((work, f"/ebooks/{pg}", f"/epub/{pg}/"))
        for label in evidence["titles"] | evidence["authors"]:
            terms.update((label, norm(label)))
    arguments = [argument for term in sorted(terms) for argument in ("-e", term)]
    proc = subprocess.run(
        ["rg", "-i", "-l", "-F", "--threads", "1", "-g", "*.md", "-g", "*.py", "-g", "!pf1474_*",
         *arguments, "notes", "scripts", "data/reference_texts/README.md"],
        cwd=ROOT, capture_output=True, text=True, timeout=40)
    assert proc.returncode == 1, (proc.stdout, proc.stderr)
    return dict(origin=head, source_receipts=sources, checked_records=len(records),
                prior_body_pins=history_books, later_step_metadata=late, lane2_step_1473=lane_pins,
                alias_text_hits=[], no_step_1472_fresh_panel=load(
                    ROOT / "results/poolsel_1472_20261119/STAGE2.json")["status"])


def plan():
    assert load(OUT / "STAGE2.json")["status"] == "GO"
    assert not PLAN.exists()
    if not (OUT / "STAGE3_START.json").exists():
        checkpoint("STAGE3_START", status="RESERVING")
    books = [fetch(book_metadata(case, specs)) for case, specs in zip(PLANTS, BOOKS, strict=True)]
    audits = audit(books)
    specification = load(FG / "GENERATION_FREEZE.json")
    for pin_ in specification["source_model_pins"]:
        verify_pin(pin_)
    framing = specification["framing"]
    assert tuple(framing["lengths"]) == LENGTHS and tuple(framing["known_prefixes"]) == PREFIXES
    choices = load(FAMILY_FILE)["29"]
    assert choices == [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    eligible = [row for row in choices if row["row_zero_legal"] and "floor-00" not in row["aliases"]]
    rng = Random(LAYOUT_SEED)
    floor = rng.sample([row for row in eligible if row["id"].startswith("floor-")], 2)
    stride = rng.sample([row for row in eligible if row["id"].startswith("stride-")], 2)
    rows = [dict(case=case, book=book, layout=layout, source_seed=SOURCE_SEED + i*1000,
                 key_seed=KEY_SEED + i, search_seed=SEARCH_SEED + i)
            for i, (case, book, layout) in enumerate(zip(PLANTS, books, (floor[0],stride[0],floor[1],stride[1]), strict=True))]
    definition = dict(sources=audits, sampler=pin(FG / "GENERATION_FREEZE.json"), framing=framing,
                      selector=pin(OUT / "FREEZE.json"), layouts=pin(FAMILY_FILE), layout_seed=LAYOUT_SEED,
                      layout_policy="Sample distinct floor and stride IDs from F; assign one of each to each language.",
                      cases=rows, frontier=load(OUT / "PINS.json")["frontier"], null=dict(
                          case="null_en0", parent="en0", seed=NULL_SEED, search_seed=SEARCH_SEED+4,
                          recipe=specification["null_recipe"]),
                      source_rule="First disjoint fresh windows among 1,000 fixed successive seeds, normalized aliases checked before generation.",
                      schedule=dict(order=ORDER, stride_drop_first=["en1", "fi1"], null_last=True,
                                    closeout_reserve=420, frontier_seconds=FRONT_CAP,
                                    proof_seconds=PROOF_CAP, root_seconds=90, workers=2,
                                    proof_limit=3, rss_bytes=4 << 30, disk_floor_bytes=6 << 30),
                      pass_rule=dict(required=3, denominator=4, correct=1007, exact_reencrypt=9,
                                     null_no_return=True, readability_control=True),
                      synthetic_only=True, driver=pin(Path(__file__).resolve()))
    write(PLAN, definition)


def render(plan):
    """Answer assembly is used only by the pre-search sealer and post-seal grader."""
    model = model_source(plan["framing"])
    previous = {}
    missing = []
    for item in [*plan["sources"]["prior_body_pins"],
                 *load(ROOT / "results/structgate716_1470_20261119/SEALED_INPUTS.json")["available_prior_body_pins"]]:
        if item["sha256"] in previous:
            continue
        try:
            prior = archive_pin(item, *REPOS)
        except FileNotFoundError:
            missing.append(item["path"])
            continue
        previous[item["sha256"]] = model["normalize"](prior.read_text())
    result = {}
    for row in plan["cases"]:
        layout = row["layout"]
        readers = layout["readers"]
        book = row["book"]
        body = (ROOT / verify_pin(book["body"])["path"]).read_text()
        normalized = model["normalize"](body)
        width = max(LENGTHS)
        for seed in range(row["source_seed"], row["source_seed"] + 1000):
            text, draws = model["source"](body, seed)
            intervals = sorted(draws)
            if any(right-left < width for left, right in zip(intervals, intervals[1:])):
                continue
            windows = [normalized[offset:offset+width] for offset in draws]
            if any(window in prior for window in windows for prior in previous.values()):
                continue
            break
        else:
            raise RuntimeError("No disjoint source windows in the frozen seed range")
        previous[book["body"]["sha256"]] = normalized
        context = make_context(readers)
        key, tries = context["keygen"](row["key_seed"], 29)
        cipher = context["encrypt"](text, key, 29)
        assert context["decrypt"](cipher, key, 29) == text
        assert all(x != y for line in cipher for x, y in zip(line, line[1:]))
        packet = dict(ciphertext=cipher, readers=readers, language=row["case"][:2],
                      crib=[line[:n] + [None] * (len(line)-n) for line, n in zip(text, PREFIXES, strict=True)])
        answer = dict(key, plaintext=text, readers=readers)
        result[row["case"]] = (packet, answer, dict(seed=seed, offsets=draws, key_rejections=tries,
                                                   missing_prior_bodies=sorted(set(missing))))
    parent, _, _ = result[plan["null"]["parent"]]
    shuffled, attempts = match_null(parent, plan["null"]["seed"])
    result[plan["null"]["case"]] = (shuffled, None, dict(shuffle_attempts=attempts))
    return result


def seal_inputs():
    assert not INPUTS.exists()
    revision = published(PLAN)
    spec = load(PLAN)
    prepared = render(spec)
    PACKETS.mkdir(parents=True, exist_ok=True)
    lf1458_run.PACKETS, lf1458_run.ASSETS = PACKETS, ASSETS
    schedule = {row["case"]: row["search_seed"] for row in (*spec["cases"], spec["null"])}
    rows = {}
    for case, (packet, answer, source) in prepared.items():
        directory = SOLVER / case
        infile = PACKETS / (case + ".txt")
        serialize(infile, packet, schedule[case])
        native, sites = runtime(case, packet["readers"], FRONT_CAP, directory)
        clause = directory / "clause.json"
        puzzle = native_case(infile, packet["readers"])
        save_case(puzzle, clause)
        if answer:
            verified = verify_key(puzzle, answer)
            assert len(verified) == 1027
        rows[case] = dict(input=pin(infile), native=pin(native), readers=pin(sites), clause=pin(clause),
                          reader_coordinates=packet["readers"], source=source,
                          answer_sha256=json_hash(answer) if answer else None)
    audit_null(parse_packet(PACKETS / "en0.txt"), parse_packet(PACKETS / "null_en0.txt"), spec["null"]["seed"])
    public = {case: {key: value for key, value in row.items()
                     if key not in ("source", "answer_sha256")} for case, row in rows.items()}
    write(INTAKE, dict(cases=public, frontier=spec["frontier"], schedule=spec["schedule"],
                       selector=spec["selector"], driver=spec["driver"]))
    checkpoint("PANEL_INPUTS", status="SEALED", protocol=revision, cases=rows, intake=pin(INTAKE),
               answer_bytes_persisted=False, exact_plant_messages=36, matched_null_messages=9)


def frontier_case(frontier, case, row):
    directory = SOLVER / case / "frontier"
    target = directory / "native.json"
    native, sites = (ROOT / verify_pin(row[key])["path"] for key in ("native", "readers"))
    return job(directory, FRONT_CAP + 3, [frontier, native, target, "--reader-layout", sites, "--entry"]), target


def final_alias_check():
    input_commit = published(INPUTS)
    assert published(INTAKE) == input_commit
    spec = load(PLAN)
    updated, reservations, _ = recent_1473()
    for row in spec["cases"]:
        assert not any(aliases(evidence_record(row["book"]), item) for item in reservations), (
            "A concurrent 1473 reservation overlaps the sealed panel")
    checkpoint("PANEL_ADMISSION", status="ALIAS_CHECKED", seal_commit=input_commit,
               latest_1473_metadata=updated)


def run_panel():
    assert not OUTPUTS.exists()
    input_commit = published(INTAKE)
    admit = load(ADMISSION)
    assert admit["status"] == "ALIAS_CHECKED" and admit["seal_commit"] == input_commit
    intake = load(INTAKE)
    frozen = intake["cases"]
    for item in (intake["selector"], intake["driver"]):
        verify_pin(item)
    selector = load(ROOT / intake["selector"]["path"])
    for item in [*selector["implementation"], *selector["scoring"], selector["guards"]]:
        verify_pin(item)
    frontier = ROOT / verify_pin(intake["frontier"])["path"]
    reserve = intake["schedule"]["closeout_reserve"]
    checkpoint("PANEL_RUN_START", status="RUNNING", seal_commit=input_commit, reader=pin(INTAKE))
    completed, dropped = {}, []
    for offset in range(0, len(ORDER), 2):
        batch = []
        for case in ORDER[offset:offset+2]:
            must = case in ORDER[:3]
            worst = FRONT_CAP + 3 + 90 + 3*PROOF_CAP + reserve
            target = SOLVER / case / "frontier/child.json"
            if not target.exists() and not must and remaining() < worst:
                dropped.append(case)
                continue
            batch.append((case, *frontier_case(frontier, case, frozen[case])))
        pending = [(case, task) for case, task, _ in batch if not (task.directory / "child.json").exists()]
        if pending:
            children(*(task for _, task in pending))
        pools, native_data = {}, {}
        for case, task, native in batch:
            report = load(task.directory / "child.json")
            assert report["returncode"] == 0 or report["watchdog"]
            row = frozen[case]
            packet = ROOT / verify_pin(row["clause"])["path"]
            case_obj = native_case(ROOT / row["input"]["path"], row["reader_coordinates"])
            pool = frontier_pool(packet, case_obj, native, report["watchdog"])
            ordered = ranked(pool)
            # Warm all witnesses the selector can touch before the two solvers
            # run. Disk streaming then cannot delay the watchdog.
            selected, _ = choose_c1(pool, ordered)
            if selected is None:
                for candidate in ordered[:3]:
                    far = next((r for r in pool.entries if sum(x != y for x, y in
                               zip(r["flat"], candidate["flat"], strict=True)) > 20), None)
                    if far:
                        attach(pool, [far])
            pools[case] = pool
            native_data[case] = (report, load(native) if native.exists() else {},
                                 [pin(path) for path in sorted(task.directory.glob("native.json*"))])
        if pools:
            selection = supervise(*(select_proved(pool, SOLVER / case / "decision") for case, pool in pools.items()))
            for row, (case, (report, native, streams)) in zip(selection, native_data.items(), strict=True):
                completed[case] = dict(decision=row, child=report, streams=streams,
                                       native={key: native.get(key) for key in (
                                           "status", "expanded", "elapsed_seconds", "beam_pruned", "distinct_texts")},
                                       floor_clear=sum(r["old4"] >= -2.46 for r in pools[case].entries))
            checkpoint(f"PANEL_BATCH_{offset//2+1}", status="REAPED", cases=list(pools))
    checkpoint("PANEL_OUTPUTS", status="SEALED", inputs=pin(INTAKE), cases=completed,
               dropped=dropped, answers_revealed=False)


def grade():
    revision = published(OUTPUTS)
    checkpoint("PANEL_GRADE_START", status="RUNNING", seal_commit=revision)
    spec, sealed = load(PLAN), load(OUTPUTS)
    rendered, inputs = render(spec), load(INPUTS)["cases"]
    grade = {}
    for case, row in sealed["cases"].items():
        for item in row["streams"]:
            verify_pin(item)
        _, truth, _ = rendered[case]
        packet = ROOT / verify_pin(inputs[case]["input"])["path"]
        framed = native_case(packet, inputs[case]["reader_coordinates"])
        if truth:
            assert json_hash(truth) == inputs[case]["answer_sha256"]
            actual = verify_key(framed, truth)
        else:
            actual = None
        decision = row["decision"]
        item = dict(pool=decision["count"], status=decision["status"], proof=decision["attempts"],
                    frontier=row["native"], readable_pool=row["floor_clear"])
        for label, field in (("C1", "C1_pick"), ("C1_P", "C1_P_pick")):
            pick = decision[field]
            item[label] = None
            if pick:
                key = load(ROOT / verify_pin(pick["witness"])["path"])
                flat = verify_key(framed, key)
                assert digest(flat) == pick["text_sha256"]
                residual = ([i for i, (x,y) in enumerate(zip(flat, actual, strict=True)) if x != y]
                            if actual is not None else None)
                item[label] = dict(correct=1027-len(residual) if residual is not None else None,
                                   residuals=residual, exact_messages=9, text_sha256=digest(flat))
                if label == "C1_P" and decision["status"] == "PROVED" and residual is not None:
                    assert len(residual) <= 20
        grade[case] = item
    null = grade["null_en0"]
    counts = {name: sum(bool(row[name] and row[name]["correct"] >= 1007)
                        for case, row in grade.items() if case in PLANTS) for name in ("C1", "C1_P")}
    clean_null = null["C1_P"] is None and null["readable_pool"] == 0
    passed = counts["C1_P"] >= 3 and clean_null
    checkpoint("STAGE3", status="PASS" if passed else "FAIL", counts=counts, cases=grade,
               null_clean=clean_null, omitted=sealed["dropped"], output_seal_commit=revision)


if __name__ == "__main__":
    setup()
    {"plan": plan, "inputs": seal_inputs, "admit": final_alias_check,
     "run": run_panel, "grade": grade}[sys.argv[1]]()
