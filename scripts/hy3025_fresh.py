"""Build an answer-free fresh 30-card export using the 1487/1498 plant generator."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import json
import re
import secrets
import shutil
import subprocess

from ds1484_packets import graph, replay
from fg1389_run import match_null, model_source
from fg1389_sources import descriptors, evidence_record, norm
from fg1412_sources import source_inventory
from hy1497_case import load_case
from hy1497_io import Case, native_input, pin, read, verify, write
from hy1497_run import publish, published
from kn25_1493_inputs import reframe
from lf1458_family import make_context
import pf1474_panel as public_sources

from hy3025_inputs import DECK, OUT, PREFIXES, READERS, TOTAL, WORK, validate
from hy3025_run import FRESH_ENTRY_SECONDS, SEARCH_SECONDS, batch, checkpoint, remaining, run_pairs, seal_and_grade, setup
from hy1497_watch import Job

PLANTS = ("fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1")
SHUFFLE = "fresh_shuffle"
ORDER = (PLANTS[0], PLANTS[2], PLANTS[1], PLANTS[3], SHUFFLE)
BOOKS = (
    ("en", 14756, "The Man in the Twilight", "Ridgwell Cullum", ["Sidney Groves Burghard"], [], []),
    ("en", 28489, "The Belovéd Vagabond", "William John Locke", ["William J. Locke"], ["The Beloved Vagabond"], []),
    ("en", 60072, "The Forlorn Hope", "Edmund Yates", [], ["The Forlorn Hope: A Novel"], [60073]),
    ("fi", 76542, "Korven raatajat", "Vilho Haanpää", [], ["Kuvaus torpparioloista"], []),
    ("fi", 65687, "Äidit", "Jalmari Finne", [], ["Äidit: Romaani kansannaisista"], []),
    ("fi", 54489, "Yksinäisiä", "L. Onerva", ["Hilja Onerva Lehtinen"], ["Yksinäisiä: Romaani nykyajalta"], []),
    ("fi", 65422, "Ykskylän uneksija", "Jalmari Hahl", [], ["Ykskylän uneksija: Kertoelma"], []),
    ("fi", 75748, "Niniven lapset", "Maila Talvio", ["Maila Mikkola"], ["Niniven lapset: Romaani"], []),
)
SOURCE = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
SEEDS = WORK / "answers" / "fresh_seeds.json"
SOLVER = (WORK / "fresh_solver").resolve()
TABLES = (Path("results/tcladder_1283_20261110/v2/LM.json"),
          Path("results/lmbest_1370_20261117/S_FREEZE.json"))
METADATA_NAMES = ("SOURCE_RESERVATION.json", "BOOK_RESERVATION.json", "SOURCES.json", "FRESH_SOURCES.json",
                  "FRESH_CHOICE.json", "USED_WORKS.json", "FRESH_PLAN.json", "PANEL_PLAN.json", "SOURCE_AUDIT.json")


def commitment(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def inventory(assets):
    prior, excluded, pins = source_inventory()
    table_hashes = {item["sha256"] for item in assets}
    old4, old5 = (read(path) for path in TABLES)
    covered = {row["native_table"]["sha256"] for row in old4["models"]}
    covered.update(row["sha256"] for row in old5["tables"] if re.search(r"/S_(en|fi)\.bin$", row["path"]))
    assert covered == table_hashes
    excluded.update(v for row in old4["models"] for v in [*row["training"], row["heldout"]])
    excluded.update(row["id"] for row in old5["training"])

    patterns = [f"results/*/{name}" for name in METADATA_NAMES]
    known = subprocess.check_output(["git", "ls-files", *patterns], text=True, timeout=30).splitlines()
    extra = ("results/eagersuffix30_1487_20261120/GATE_FREEZE.json",
             "results/deckstep30_1484_20261119/INPUTS.json",
             "results/w4ladder_1473_20261119/FREEZE.json",
             "results/tcladder_1283_20261110/v2/SOURCES.json",
             "results/training_1370_20261117/SOURCES.json")
    documents = {}
    for path in sorted(set(known) | {str(p) for p in (*TABLES, *map(Path, extra)) if p.is_file()}):
        folder = Path(path).parent.name
        if re.search(r"150[67]|long.?job", folder, re.I):
            continue
        documents[path] = read(path)
        prior.extend(evidence_record(row) for row in descriptors(documents[path]))
        pins.append(pin(path))
    return prior, excluded, pins


def reserve(assets):
    prior, excluded, pins = inventory(assets)
    counts = {"en": 0, "fi": 0}
    books, skipped = {}, {}
    public_sources.PANEL = WORK / "fresh"
    for lang, *spec in BOOKS:
        if counts[lang] == 2:
            continue
        tag = f"fresh_{lang}{counts[lang]}"
        book = public_sources.book_metadata(f"{lang}{counts[lang]}", spec)
        identity = evidence_record(book)
        aliases = [*identity["titles"], *identity["authors"]]
        aliases.extend(norm(value) for value in list(aliases))
        pg = str(spec[0])
        terms = [*aliases, book["id"], f"/ebooks/{pg}", f"/epub/{pg}/"]
        rg = subprocess.run(["rg", "-i", "-l", "-F", "--threads", "1", "-g", "!hy3025_*",
                             *(value for term in terms for value in ("-e", term)),
                             "notes", "scripts", "data/reference_texts/README.md"],
                            text=True, capture_output=True, timeout=40)
        assert rg.returncode in (0, 1), rg.stderr
        if identity["ids"] & excluded or any(public_sources.aliases(identity, row) for row in prior) or rg.stdout:
            skipped[book["id"]] = dict(reason="Prior work or author metadata", mentions=rg.stdout.splitlines())
            continue
        try:
            book = public_sources.fetch(book)
        except RuntimeError as exc:
            skipped[book["id"]] = dict(reason=str(exc))
            continue
        identity = evidence_record(book)
        if any(public_sources.aliases(identity, row) for row in prior):
            skipped[book["id"]] = dict(reason="Prior body hash")
            continue
        prior.append(identity)
        books[tag] = book
        counts[lang] += 1
    assert set(books) == set(PLANTS), (counts, skipped)
    return books, dict(receipts=pins, records_checked=len(prior) - 4, excluded_ids=sorted(excluded),
                       training_table_sha256=[row["sha256"] for row in assets], skipped=skipped)


def generate(plan):
    seeds = read(SEEDS)
    assert commitment(seeds) == plan["seed_sha256"]
    generator = model_source(plan["framing"])
    keyring = make_context(READERS)
    packets, keys, offsets = {}, {}, {}
    for tag, book in plan["books"].items():
        body = Path(verify(book["body"])["path"]).read_text()
        text, offsets[tag] = generator["source"](body, seeds[tag]["source"])
        key, _ = keyring["keygen"](seeds[tag]["key"], DECK)
        cipher = keyring["encrypt"](text, key, DECK)
        assert generator["encrypt"](text, key, DECK) == cipher
        assert keyring["decrypt"](cipher, key, DECK) == text
        packets[tag] = dict(n=DECK, a=27, ciphertext=cipher, crib=reframe(text), readers=READERS)
        keys[tag] = dict(key, plaintext=text)
        assert len(replay(packets[tag], keys[tag])) == TOTAL
    packets[SHUFFLE], attempts = match_null(packets[PLANTS[0]], seeds[SHUFFLE])
    return packets, keys, offsets, attempts


def export(sealed, control):
    for folder in ("scripts", "inputs", "assets"):
        (SOLVER / folder).mkdir(parents=True, exist_ok=True)
    files, entries, jobs = [], {}, []
    freeze = read(OUT / "FREEZE.json")
    specs = [row for row in freeze["frozen_hy1497"]
             if Path(row["path"]).name not in {"hy1497_fresh.py", "hy1497_run.py", "hy1497_grade.py",
                                                   "hy1497_union.py", "hy1497_watch.py", "hy1497_checks.py"}]
    specs.append(next(row for row in freeze["source"] if row["path"] == "scripts/hy3025_engine.py"))
    for item in (*specs, *control["assets"]):
        src = Path(verify(item)["path"])
        dst = SOLVER / src.parent.name / src.name
        shutil.copyfile(src, dst)
        files.append(verify(dict(item, path=str(dst))))
    binary = Path(verify(control["root_exporter"])["path"]).resolve()
    for tag in ORDER:
        packet = sealed["packets"][tag]
        lang = "fi" if tag.startswith("fresh_fi") else "en"
        case = Case(DECK, 27, {}, {0: list(range(DECK))}, packet["ciphertext"], packet["crib"],
                    f"assets/lm_{lang}.bin", f"assets/S_{lang}.bin")
        full, prefix, root = (SOLVER / "inputs" / f"{tag}.{suffix}" for suffix in ("txt", "root.txt", "root.json"))
        native_input(case, full, SEARCH_SECONDS)
        validate(load_case(full))
        trimmed = replace(case, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                          ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
        native_input(trimmed, prefix, 90)
        jobs.append(Job("root_" + tag, 90, lambda _, p=prefix, r=root: [binary, p, r, "root"], SOLVER))
        entries[tag] = dict(clause=pin(full), root_input=pin(prefix))
    timing = batch(jobs)
    for tag, entry in entries.items():
        assert timing["root_" + tag]["watchdog"] is None
        case = load_case(entry["clause"]["path"])
        root = SOLVER / "inputs" / f"{tag}.root.json"
        data = read(root)
        assert data["status"] == "ROOT_COMPLETE"
        assert len(data["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
        entry["root"] = pin(root)
        files.extend(entry.values())
    assert {p for p in SOLVER.rglob("*") if p.is_file()} == {Path(row["path"]) for row in files}
    checkpoint("FRESH_ROOTS", status="PASS", export=files, cases=entries, timing=timing)
    return entries


def fresh(control):
    setup()
    entry = remaining()
    checkpoint("STAGE3_START", status="RUNNING", entry_remaining_seconds=entry,
               handoff_required=entry < FRESH_ENTRY_SECONDS)
    model = read(SOURCE)
    for item in model["source_model_pins"]:
        verify(item)
    books, audit = reserve(control["assets"])
    seeds = {tag: dict(source=secrets.randbits(80), key=secrets.randbits(80)) for tag in PLANTS}
    seeds[SHUFFLE] = secrets.randbits(80)
    assert not SEEDS.exists()
    write(SEEDS, seeds)
    SEEDS.chmod(0o600)
    framing = dict(model["framing"], cards=DECK, readers=READERS, known_fraction="2/5",
                   known_prefixes=PREFIXES, known_characters=sum(PREFIXES))
    plan = checkpoint("FRESH_PLAN", status="FROZEN_BEFORE_GENERATION", books=books, source_audit=audit,
                      seed_sha256=commitment(seeds), generator=pin(SOURCE), framing=framing, order=ORDER)
    publish([OUT / "STAGE3_START.json", PLAN], "Freeze new 30-card puzzle source and seed commitments")
    published(PLAN)
    packets, keys, _, attempts = generate(plan)
    sealed = checkpoint("FRESH_PACKETS", status="SEALED", packets=packets, plan=pin(PLAN),
                        packet_sha256={tag: commitment(packet) for tag, packet in packets.items()},
                        answer_sha256={tag: commitment(key) for tag, key in keys.items()}, shuffle_attempts=attempts)
    del packets, keys, seeds
    publish([PACKETS], "Seal five fresh two-fifths 30-card puzzle packets")
    published(PACKETS)
    if entry < FRESH_ENTRY_SECONDS:
        (OUT / "FRESH_HANDOFF.md").write_text(
            "# Fresh 30-card puzzle handoff\n\nThe four plants and their matched shuffle are sealed in FRESH_PACKETS.json. "
            "Resume with the frozen H59 and H14 at 1,200 awake seconds and 400 texts each. "
            "Keep the evaluator seeds in generated/hy3025_1509/answers and publish output and selection hashes before evaluation.\n")
        return checkpoint("STAGE3", status="SEALED_HANDOFF", solver_children=0, entry_remaining_seconds=entry)

    def reveal():
        packets, keys, offsets, attempts = generate(plan)
        assert packets == sealed["packets"] and attempts == sealed["shuffle_attempts"]
        assert {tag: commitment(key) for tag, key in keys.items()} == sealed["answer_sha256"]
        checkpoint("FRESH_REVEAL", status="PASS", offsets=offsets, seeds=read(SEEDS))
        return keys

    entries = export(sealed, control)
    seals = run_pairs("fresh", entries, ORDER, SEARCH_SECONDS, SOLVER)
    return checkpoint("STAGE3", **seal_and_grade("fresh", entries, seals, PLANTS, SHUFFLE, fresh_answers=reveal))
