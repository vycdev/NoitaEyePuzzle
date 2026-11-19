"""Reserve public prose and commit fresh L1249 packets before any search."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import subprocess
from urllib.request import Request, urlopen

from fg1389_run import match_null, model_source
from fg1389_sources import descriptors, evidence_record, norm, normalized_body, title_keys
import fg1412_sources as source_history
from lb1394_common import LENGTHS, PREFIXES
from lf1458_family import family, make_context
from se1468_grade import planted_scores, rules_pin
from se1468_packets import replay
from sg1470_common import (
    ASSETS, CAP, FG, INPUTS, LF, OUT, PLANTS, ROOT, ST, TEXT_LIMIT, WORK,
    checked, checkpoint, committed, ensure, git, load, pin, setup, write,
)

BOOKS = (
    (22193, "An Englishwoman’s Home", "Mrs. A. Burnett Smith", ("Annie S. Swan", "Annie Shepherd Swan")),
    (54463, "John Herring", "Sabine Baring-Gould", ("S. Baring-Gould",)),
    (71242, "Sydänmailta", "Veikko Korhonen", ("Korhonen, Veikko",)),
    (75611, "Helin kesä", "Eva Hirn", ("Hirn, Eva",)),
)
HIST = FG / "GENERATION_FREEZE.json"
RESERVATION = OUT / "SOURCES.json"
PROTOCOL, SEAL = OUT / "PROTOCOL.json", OUT / "SEALED_INPUTS.json"
LAYOUT_SEED = 147020261119
SOURCE_SEED, KEY_SEED, SEARCH_SEED, NULL_SEED = 1470003000000, 11470003000000, 1470004000, 1470005000
VISIBLE_METADATA = (
    "results/freshgate716c_1412_20261118/FRESH_CHOICE.json",
    "results/freshgate38_1438_20261118/FRESH_CHOICE.json",
    "results/joint43_1425_20261118/FRESH_SOURCES.json",
    "results/styletrans29_1465_20261119/SOURCE_RESERVATION.json",
    "results/styleen29_1468_20261119/SOURCE_RESERVATION.json",
    "results/layoutfam_1458_20261119/PROTOCOL.json",
    "results/layoutdec_1460_20261119/PROTOCOL.json",
)
SCORE_RECEIPTS = (
    "results/styletrans29_1465_20261119/SOURCE_SCORES.json",
    "results/styleen29_1468_20261119/SOURCE_SCORES.json",
)
INHERITED_WORKS = "results/freshgate716_1389_20261117/USED_WORKS.json"


def fetch(case, book):
    pg, title, author, aliases = book
    target = WORK / "sources"
    target.mkdir(exist_ok=True)
    raw_path, body_path = target / f"pg{pg}.txt", target / f"{case}_body.txt"
    language = "English" if case.startswith("en") else "Finnish"
    catalog = f"https://www.gutenberg.org/ebooks/{pg}"
    urls = (f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
            f"https://www.gutenberg.org/ebooks/{pg}.txt.utf-8",
            f"https://gutenberg.pglaf.org/{'/'.join(str(pg)[:-1])}/{pg}/{pg}-0.txt")
    errors = []
    for url in urls:
        try:
            if raw_path.exists():
                raw = raw_path.read_bytes()
            else:
                with urlopen(Request(url, headers={"User-Agent": "Public prose puzzle research"}),
                             timeout=22) as response:
                    raw = response.read(4_000_001)
            ensure(1000 < len(raw) <= 4_000_000, "Unexpected edition length")
            clean = raw.decode("utf-8-sig").replace("\r\n", "\n")
            start, end = [re.search(r"\*\*\*\s*" + mark + r" OF [^\n]*", clean, re.I)
                          for mark in ("START", "END")]
            ensure(start and end and start.end() < end.start(), "Missing Gutenberg delimiters")
            marker = norm(start.group())
            ensure(norm(title) in marker or marker.endswith(f"ebook {pg}"), "Edition marker mismatch")
            header, body = clean[:start.start()], clean[start.end():end.start()]
            for field, aliases_for_field in (("Title", (title,)), ("Author", (author, *aliases)),
                                             ("Language", (language,))):
                value = re.search(r"^" + field + r":[ \t]*(.+)$", header, re.M | re.I)
                ensure(not value or any(norm(alias) in norm(value[1]) for alias in aliases_for_field),
                       f"{field} mismatch for PG:{pg}")
            raw_path.write_bytes(raw)
            body_path.write_text(body, encoding="utf-8")
            return dict(case=case, id=f"PG:{pg}", title=title, author=author, author_aliases=aliases,
                        language=case[:2], catalog_url=catalog, fetch_url=url, fetch_errors=errors,
                        raw=pin(raw_path), body=pin(body_path),
                        normalized_body_sha256=sha256(normalized_body(body).encode()).hexdigest())
        except (OSError, ValueError) as exc:
            errors.append(dict(url=url, reason=str(exc)))
    raise RuntimeError(f"Could not verify public edition PG:{pg}: {errors}")


def scope():
    original = load(HIST)
    for spec in original["source_model_pins"]:
        checked(spec)
    framing = original["framing"]
    ensure(tuple(framing["lengths"]) == LENGTHS and tuple(framing["known_prefixes"]) == PREFIXES
           and sum(PREFIXES) == 449, "Frozen 1412 framing differs")
    return model_source(framing), original


def reservation():
    inherited, ids, evidence = source_history.source_inventory()
    paths = [ROOT / item for item in VISIBLE_METADATA]
    # 1466 panel lineage uses 1412's opened books. The named published protocol
    # and report document it even while the engine/report awaits origin.
    cl_meta = ROOT.with_name("NoitaEyePuzzle-lane2") / "results/clauselean_1466_20261119/FREEZE.json"
    cl_freeze = load(cl_meta)
    ensure(set(cl_freeze["source_answers"]) == set(PLANTS), "1466 source lineage differs")
    ids |= {row["id"] for row in load(HIST)["cases"]}
    records = [*inherited, *(evidence_record(row) for path in paths for row in descriptors(load(path)))]
    for path in (ROOT / INHERITED_WORKS, *paths):
        evidence.append(pin(path))
    evidence.append(pin(cl_meta))
    # Read allowlisted source metadata and declared metadata/code areas only.
    search = []
    for pg, title, author, aliases in BOOKS:
        search.append(rf"\b{pg}\b")
        for alias in (title, author, *aliases):
            for value in {alias, norm(alias)}:
                search.append(r"\b" + r"[\W_]+".join(map(re.escape, re.findall(r"[^\W_]+", value))) + r"\b")
    query = subprocess.run(["rg", "-il", "-g", "*.md", "-g", "*.py", "-g", "*.json", "-g", "!sg1470_*",
                            "|".join(search), "notes", "scripts", "data/reference_texts/README.md"],
                           cwd=ROOT, text=True, capture_output=True, timeout=90)
    ensure(query.returncode == 1 and not query.stdout, f"Prior source aliases: {query.stdout} {query.stderr}")
    books = []
    for case, raw in zip(PLANTS, BOOKS, strict=True):
        book = fetch(case, raw)
        own = evidence_record(book)
        ensure(not own["ids"] & ids, f"Reserved catalog ID for {case}")
        for old in [*records, *(evidence_record(item) for item in books)]:
            ensure(not (own["ids"] & set(old["ids"]) or own["hashes"] & set(old["hashes"])
                        or title_keys(own["titles"]) & title_keys(old["titles"])
                        or {norm(name) for name in own["authors"]} & {norm(name) for name in old["authors"]}),
                   f"Reserved work, author alias or normalized edition for {case}")
        books.append(book)
    write(RESERVATION, dict(books=books, historical_records=len(records), excluded_ids=sorted(ids),
                           evidence=evidence, metadata_search_matches=[], revision=git("rev-parse", "HEAD").decode().strip(),
                           lineage={"1460": "1412 opened prose", "1466": "1412 opened prose via 1453",
                                    "1468": "Noita orb-room text and 1412/1465 comparators",
                                    "1469": "New draws from the already excluded 1412 works, per lane 1 generator"},
                           passage_audit="Hash selected normalized plants against available published comparison hashes; compare full drawn windows with available pinned prior source bodies."))


def freeze():
    ensure(not PROTOCOL.exists(), "Preserve the existing protocol")
    _, historical = scope()
    reservation()
    layouts = load(LF / "FAMILY.json")["29"]
    computed = [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    ensure(layouts == computed and len({tuple(r["readers"]) for r in layouts}) == 82, "F changed")
    legal = [r for r in layouts if r["row_zero_legal"] and "floor-00" not in r["aliases"]]
    ensure(len(legal) == 5, "Expected five eligible non-default layouts")
    drawn = random.Random(LAYOUT_SEED).sample(legal, 4)
    selector = load(ST / "STAGE2.json")["config"]
    ensure(selector == dict(min_candidates=20, max_first_to_consensus=15, min_gap_ratio=2.5),
           "1468 C1-S config changed")
    c1 = rules_pin()
    tables = [item for item in load(FG / "RUN_FREEZE.json")["assets"]
              if Path(item["path"]).name in {"lm_en.bin", "S_en.bin", "lm_fi.bin", "S_fi.bin"}]
    ensure(len(tables) == 4, "Missing 1412 scoring pins")
    for item in tables:
        checked(item)
    engine = OUT / "ENGINE_PIN.json"
    protocol = dict(
        engine=pin(engine) if engine.exists() else "pending 1466 report commit on origin/main",
        sources=pin(RESERVATION), framing=dict(historical["framing"], readers="true layout from F supplied"),
        framing_source=pin(HIST), family=pin(LF / "FAMILY.json"), eligible=[r["id"] for r in legal],
        layout_seed=LAYOUT_SEED, layout_draw="random.Random(seed).sample in F receipt order, without replacement",
        cases=[dict(case=case, source_seed=SOURCE_SEED+i, key_seed=KEY_SEED+i, search_seed=SEARCH_SEED+i,
                    layout=layout["id"], readers=layout["readers"])
               for i, (case, layout) in enumerate(zip(PLANTS, drawn, strict=True))],
        null=dict(parent="en0", recipe=historical["null_recipe"], seed=NULL_SEED,
                  search_seed=SEARCH_SEED+4),
        budget=dict(awake_seconds_per_case=CAP, distinct_text_limit=TEXT_LIMIT,
                    root_preparation_seconds=90, max_workers=2, rss_watchdog_bytes=4<<30, disk_floor_bytes=6<<30),
        primary=c1, secondary=dict(config=selector, implementation=pin(ROOT / "scripts/se1468_selector.py")),
        scoring_tables=tables, accuracy=dict(minimum=1007, total=1027, passing_plants=3,
            null="No C1 return", equivalence="Legal returned key reproduces all nine ciphertexts"),
        misses="Memory watchdog first. Qualifying text in pool but missed means selection-limited. Otherwise below-floor plant or higher-S wrong incumbent means model-limited; absence under the cap means search-limited.",
        seal="Commit input and regenerated-answer hashes before any solving. Commit output hashes and both decisions before answer regeneration.",
        no_eye_ciphertext=True,
        code=[pin(ROOT / "scripts" / name) for name in (
            "sg1470_common.py", "sg1470_packets.py", "sg1470_gate.py", "sg1470_refute.py",
            "lf1458_family.py", "se1468_grade.py", "lr1434_score.py", "se1468_selector.py",
            "se1468_packets.py", "lf1458_refute.py", "lf1458_build.py")],
    )
    write(PROTOCOL, protocol)


def normalized_hash(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def solver_packet(case, readers, text, cipher):
    language = case[:2]
    crib = [row[:count] + [None] * (len(row)-count) for row, count in zip(text, PREFIXES, strict=True)]
    packet = dict(n=29, a=27, readers=readers, language=language, ciphertext=cipher, crib=crib)
    solver = dict(n=29, a=27, names=[], moves=[[0, list(range(29))]], ciphertext=cipher, crib=crib,
                  lm=str((ASSETS / f"lm_{language}.bin").relative_to(ROOT)),
                  source_model=str((ASSETS / f"S_{language}.bin").relative_to(ROOT)), sites=readers)
    return packet, solver


def materialize(row, book, model):
    body = checked(book["body"]).read_text()
    text, offsets = model["source"](body, row["source_seed"])
    context = make_context(row["readers"])
    key, tries = context["keygen"](row["key_seed"], 29)
    cipher = context["encrypt"](text, key, 29)
    ensure(context["decrypt"](cipher, key, 29) == text and context["legal"](key, 29, 27), "Sampler replay")
    ensure(all(x != y for body in cipher for x, y in zip(body, body[1:])), "Adjacent repeat in plant")
    packet, solver = solver_packet(row["case"], row["readers"], text, cipher)
    answer = dict(key, plaintext=text)
    decoded = replay(packet, answer)
    ensure(len(decoded) == 1027, "Independent push/pull replay failed")
    return packet, solver, answer, offsets, tries, model["normalize"](body)


def comparison_hashes():
    def visit(data):
        if isinstance(data, list):
            for child in data:
                yield from visit(child)
        elif isinstance(data, dict):
            if isinstance(data.get("text_sha256"), str):
                yield data["text_sha256"]
            for child in data.values():
                yield from visit(child)
    return {digest for rel in SCORE_RECEIPTS if (ROOT / rel).exists() for digest in visit(load(ROOT / rel))}


def prior_bodies(model):
    records = [row for rel in VISIBLE_METADATA for row in descriptors(load(ROOT / rel))]
    # Non-PG source style is outside historical bibliography descriptors.
    style = load(ST / "SOURCE_RESERVATION.json")
    if isinstance(style.get("chosen"), dict):
        records.append(style["chosen"])
    known = {}
    missing = set()
    for row in records:
        spec = row.get("body")
        if not isinstance(spec, dict) or "path" not in spec:
            continue
        path = ROOT / spec["path"]
        if not path.resolve().is_relative_to(ROOT) or not path.is_file():
            missing.add(row["id"])
            continue
        if spec["sha256"] not in known:
            known[spec["sha256"]] = (pin(checked(spec)), model["normalize"](path.read_text()))
    return list(known.values()), sorted(missing)


def generate():
    revision = committed(PROTOCOL, "origin/main")
    committed(RESERVATION, "origin/main")
    ensure(not SEAL.exists(), "Preserve existing input seal")
    model, _ = scope()
    protocol = load(PROTOCOL)
    books = load(checked(protocol["sources"]))["books"]
    history, missing = prior_bodies(model)
    old = comparison_hashes()
    rows = {}
    for row, book in zip(protocol["cases"], books, strict=True):
        case = row["case"]
        packet, solver, answer, offsets, tries, norm_body = materialize(row, book, model)
        widths = max(LENGTHS)
        for offset in offsets:
            raw_window = norm_body[offset:offset+widths]
            ensure(len(raw_window) == widths and all(raw_window not in text for _, text in history),
                   f"Prior normalized source window reused by {case}")
        scores = planted_scores(packet, answer)
        ensure(scores["text_sha256"] not in old, f"Prior normalized plaintext reused by {case}")
        old.add(scores["text_sha256"])
        target = INPUTS / f"{case}.json"
        write(target, solver)
        rows[case] = dict(input=pin(target), source_id=book["id"], layout=row["layout"],
                          answer_sha256=normalized_hash(answer), suffix_scores=scores, roundtrip_messages=9)
        if case == protocol["null"]["parent"]:
            control, attempts = match_null(packet, protocol["null"]["seed"])
            from fg1412_sources import audit_null

            def tuple_rows(value):
                return dict(value, ciphertext=[tuple(row) for row in value["ciphertext"]])

            audit_null(tuple_rows(packet), tuple_rows(control), protocol["null"]["seed"])
            for before, after, length in zip(packet["ciphertext"], control["ciphertext"], PREFIXES, strict=True):
                ensure(before[:length] == after[:length] and before[length:] != after[length:]
                       and Counter(before[length:]) == Counter(after[length:]), "Null mismatch")
            target = INPUTS / "null_en0.json"
            write(target, dict(solver, ciphertext=control["ciphertext"]))
            rows["null_en0"] = dict(input=pin(target), layout=row["layout"], parent=case,
                                    independently_replayed_shuffles=9, attempts=attempts)
    write(SEAL, dict(protocol=pin(PROTOCOL), pre_generation_origin_commit=revision, cases=rows,
                    available_prior_body_pins=[spec for spec, _ in history],
                    unavailable_prior_bodies_checked_by_metadata=missing, no_normalized_overlap=True,
                    answers="Only hashes persisted; evaluator regenerates keys and plaintext after the published decision seal.",
                    planted_message_replays=36, null_shuffle_replays=9))
    checkpoint("STAGE1", status="SEALED", input_seal=pin(SEAL), planted_messages=36, null_messages=9)


if __name__ == "__main__":
    import sys

    setup()
    {"freeze": freeze, "generate": generate}[sys.argv[1]]()
