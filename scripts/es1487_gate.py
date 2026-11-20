"""Seal the fresh 30-card puzzle panel and its answer-free solver outputs."""
import ast
from collections import Counter
import copy
from dataclasses import asdict, replace
from hashlib import sha256
from pathlib import Path
import random
import re
import secrets
import subprocess
import sys
import unicodedata

from cl1466_engine import LayoutCase, load_case
from es1487_run import CAP_TEXT, MINIMUM, PANEL, THRESHOLDS, batch, grade, output, run_job
from es1487_watch import GIB, Job, OUT, WORK, checkpoint, initialize_clock, remaining, setup
from lb1394_common import LENGTHS, PREFIXES
from sc1409_replay_io import native_input, pin, read, verify, write
from ds1484_packets import ASSETS, graph, replay

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
BOOKS = {
    "en0": (73040, "The pioneer", "Geraldine Bonner", "A tale of two states", "Bonner, Geraldine"),
    "en1": (18060, "The Good Comrade", "Una L. Silberrad", "Good Comrade", "Silberrad, Una"),
    "fi0": (73871, "Lohilahden opettaja", "Juho Hoikkanen", "Lohilahden opettaja: Romaani", "Hoikkanen, Juho"),
    "fi1": (50946, "Erämaan kansaa", "Juho Koskimaa", "Kuvauksia Pohjan periltä", "Koskimaa, Juho"),
}
PROTOCOL = OUT / "GATE_FREEZE.json"
INTAKE = OUT / "GATE_INPUTS.json"
OUT_SEAL = OUT / "GATE_OUTPUTS.json"
NONCE = WORK / "answers" / "gate_nonce.bin"
ROOT_EXPORT = Path("generated/dc1483/root_export")
ORDER = ("null", "en0", "fi0", "en1", "fi1")
CAP = 1200
ROOT_CAP = 60
GENERATOR = (Path("scripts/tq1283_common.py"), Path("scripts/fg1389_run.py"))
SOURCE_RECEIPTS = (
    "freshgate716_1389_20261117/USED_WORKS.json",
    "freshgate716_1389_20261117/FRESH_CHOICE.json",
    "freshgate716c_1412_20261118/FRESH_CHOICE.json",
    "guard38_1404_20261118/FRESH_SOURCES.json",
    "guard38_1404_20261118/CALIBRATION_SOURCES.json",
    "confsel_1356_20261117/FRESH_SOURCES.json",
    "joint43_1425_20261118/FRESH_SOURCES.json",
    "freshgate38_1438_20261118/FRESH_CHOICE.json",
    "styletrans29_1465_20261119/SOURCE_RESERVATION.json",
    "clauselean_1466_20261119/STAGE3_INPUTS.json",
    "styleen29_1468_20261119/SOURCE_RESERVATION.json",
    "frontentry_1469_20261119/PANEL_PLAN.json",
    "structgate716_1470_20261119/SOURCES.json",
    "w4clause_1471_20261119/FREEZE.json",
    "w4exact_1414_20261118/PLANT_FREEZE.json",
    "proofsel_1474_20261119/PANEL_PLAN.json",
    "readersoff_1475_20261119/SOURCES.json",
    "deckstep30_1484_20261119/INPUTS.json",
)


def committed(path):
    raw = subprocess.check_output(["git", "show", f"HEAD:{path}"], timeout=25)
    assert raw == path.read_bytes(), f"Commit {path} first"
    return pin(path)


def generator():
    namespace = dict(random=random, re=re, unicodedata=unicodedata, copy=copy)
    requested = ({"normalize", "readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt"},
                 {"match_null"})
    for path, names in zip(GENERATOR, requested, strict=True):
        nodes = [node for node in ast.parse(path.read_text()).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in nodes} == names
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


def normal_id(text):
    ascii_text = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", ascii_text))


def edition_text(text, label, book):
    pg, title, author, title_alias, author_alias = book
    start, end = (re.search(r"^\*\*\*\s*" + kind + r" OF [^\n]+\*\*\*[^\S\n]*$", text, re.M | re.I)
                  for kind in ("START", "END"))
    assert start and end and start.end() < end.start(), pg
    header = text[:start.start()]
    front_matter = text[start.end():start.end() + 3500]
    for field, choices in (("Title", (title, title_alias)), ("Author", (author, author_alias)),
                           ("Language", ("English" if label.startswith("en") else "Finnish",))):
        match = re.search(rf"^{field}:\s*([^\n]+)", header, re.M | re.I)
        # Some plain-text mirrors omit catalog headers; their front pages
        # still identify the work and author, and the catalog pins language.
        if match or field != "Language":
            identity = normal_id(match[1] if match else front_matter)
            assert any(normal_id(choice) in identity for choice in choices), (pg, field)
    marker = normal_id(start[0])
    assert normal_id(title) in marker or marker.endswith(f"ebook {pg}"), pg
    return text[start.end():end.start()]


def source_audit():
    sources = WORK / "sources"
    normalize = generator()["normalize"]
    metadata = []
    for label, book in BOOKS.items():
        pg, title, author, title_alias, author_alias = book
        raw = sources / f"pg{pg}.txt"
        body = sources / f"pg{pg}_body.txt"
        source = raw.with_suffix(".txt.url").read_text().strip()
        text = edition_text(raw.read_text(encoding="utf-8-sig"), label, book)
        normalized = normalize(text)
        assert len(normalized) >= 25_000
        body.write_text(text)
        metadata.append(dict(label=label, pg=pg, title=title, author=author,
                             titles=[title, title_alias], authors=[author, author_alias],
                             catalog=f"https://www.gutenberg.org/ebooks/{pg}", source=source,
                             raw=pin(raw), body=pin(body), normalized_size=len(normalized),
                             normalized_sha256=sha256(normalized.encode()).hexdigest()))
    assert len({row["normalized_sha256"] for row in metadata}) == len(metadata)
    # Search exact public metadata paths plus supplemental notes and code.
    # Never read prior packet contents or follow a receipt into a sealed file.
    paths = [Path("results") / path for path in SOURCE_RECEIPTS]
    available = [path for path in paths if path.is_file()]
    assert len(available) >= 14
    for row in metadata:
        pg = row["pg"]
        phrases = [f"PG:{pg}", f"/ebooks/{pg}", f"/epub/{pg}/", *row["titles"], *row["authors"]]
        args = [value for term in phrases for value in ("-e", term)]
        result = subprocess.run(["rg", "--threads", "1", "-ilF", "-g", "!es1487_*",
                                 *args, "notes", "scripts", "data/reference_texts/README.md"],
                                check=False, text=True, capture_output=True, timeout=45)
        assert result.returncode == 1, (pg, result.stdout, result.stderr)
        tags = [normal_id(name) for name in [*row["titles"], *row["authors"]]]
        for path in available:
            raw = path.read_text()
            normal = " " + normal_id(raw) + " "
            assert not re.search(rf"(?<![a-zA-Z0-9]){pg}(?![a-zA-Z0-9])", raw), (pg, path)
            assert not any(f" {tag} " in normal for tag in tags), (pg, path)
            assert row["raw"]["sha256"] not in raw and row["normalized_sha256"] not in raw, (pg, path)
    return metadata, dict(metadata=[pin(path) for path in available],
                          unavailable=[str(path) for path in paths if path not in available],
                          supplemental=("notes", "scripts", "data/reference_texts/README.md"), alias_hits=0)


def freeze():
    dev = read(OUT / "STAGE2.json")
    assert dev["status"] == "PASS" and not PROTOCOL.exists()
    assert remaining() > 3700
    checkpoint("STAGE3_START", status="FREEZING", arm=dev["arm"])
    sources, alias_receipt = source_audit()
    assert not NONCE.exists()
    with NONCE.open("xb") as stream:
        stream.write(secrets.token_bytes(32))
    NONCE.chmod(0o600)
    files = [Path(f"scripts/es1487_{name}.py") for name in ("gate", "run", "engine", "watch")]
    older = read(OUT / "PINS.json")
    pins = [verify(row) for row in older["files"] if row["path"].startswith("scripts/")]
    checkpoint("GATE_FREEZE", status="FROZEN_BEFORE_GENERATION", arm=dev["arm"],
               law="L1249", cards=30, known_characters=sum(PREFIXES), known_prefixes=PREFIXES,
               message_lengths=LENGTHS, readers=[30 * x // 27 for x in range(27)],
               source_rule="Draw nine disjoint, unedited normalized prose windows per work. Check each against all opened 1484 message bodies. Do not use the historical copy-and-edit projection.",
               source_draw_attempts_per_message=10_000, seed_recipe="SHA-256 of the committed private nonce and a distinct ASCII label",
               nonce=pin(NONCE), sources=sources, alias_audit=alias_receipt,
               development=pin(OUT / "STAGE2.json"), solver_stack=[*map(pin, files), *pins, *map(pin, GENERATOR)],
               root_export=pin(ROOT_EXPORT), C1_thresholds=pin(THRESHOLDS),
               score_assets=[row for row in older["files"] if row["path"].endswith(".bin")],
               cap_seconds=CAP, root_cap_seconds=ROOT_CAP, text_cap=CAP_TEXT, order=ORDER,
               workers=2, child_rss_limit=4 * GIB, disk_floor=6 * GIB,
               null_recipe="Pinned 1484 prefix-preserving suffix shuffle of en0, with ciphertext suffix multisets preserved and no adjacent equal labels.",
               pass_rule=dict(passing_plants=3, total_plants=4, correct=MINIMUM, exact_messages=9,
                              every_residual_equivalent=True, C1_abstention_and_no_readable_null=True),
               seals="Commit this freeze before generation. Commit input and opaque answer hashes before solver launch. Commit all answer-free outputs before grade.")


def seed(nonce, label):
    return int.from_bytes(sha256(nonce + label.encode("ascii")).digest())


def passages(body, nonce, label, past):
    rng = random.Random(seed(nonce, "source:" + label))
    drawn = []
    text = []
    for size in LENGTHS:
        for _ in range(10_000):
            offset = rng.randrange(len(body) - size + 1)
            end = offset + size
            if any(left < end and offset < right for left, right in drawn):
                continue
            window = body[offset:end]
            if any(window in old for old in past):
                continue
            drawn.append((offset, end))
            text.append([ALPHABET.index(letter) for letter in window])
            break
        else:
            raise RuntimeError(f"No disjoint source window for {label}")
    return text, drawn


def packet_file(packet, label, n=30):
    readers = [n * x // 27 for x in range(27)]
    assert packet["readers"] == readers
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(crib.index(None) for crib in packet["crib"]) == PREFIXES
    lang = packet["language"]
    case = LayoutCase(n, 27, {}, {0: list(range(n))}, packet["ciphertext"], packet["crib"],
                      str(ASSETS / f"lm_{lang}.bin"), str(ASSETS / f"S_{lang}.bin"), readers)
    path = WORK / "inputs" / f"{label}.json"
    write(path, asdict(case) | {"moves": list(case.moves.items()), "names": list(case.names.items())})
    return pin(path)


def root_files(entries, prefix):
    start_jobs = []
    for label, entry in entries.items():
        name = f"{prefix}_{label}"
        case = load_case(verify(entry["clause"])["path"])
        prefix_case = replace(case, crib=[row[:k] for row, k in zip(case.crib, PREFIXES, strict=True)],
                              ciphertext=[row[:k] for row, k in zip(case.ciphertext, PREFIXES, strict=True)])
        path = WORK / "inputs" / f"{name}.root.txt"
        destination = WORK / "inputs" / f"{name}.root.json"
        native_input(prefix_case, path, ROOT_CAP)
        start_jobs.append(Job("root_" + name, ROOT_CAP,
                              lambda _, path=path, destination=destination: [ROOT_EXPORT, path, destination, "root"]))
    timing = batch(start_jobs)
    for label, entry in entries.items():
        name = f"{prefix}_{label}"
        root = WORK / "inputs" / f"{name}.root.json"
        case = load_case(entry["clause"]["path"])
        payload = read(root)
        assert payload["status"] == "ROOT_COMPLETE" and timing["root_"+name]["watchdog"] is None, label
        masks = payload["root_domains"]
        assert len(masks) == (graph(case.packet())[0] + case.a)*case.n
        assert all(0 < mask < 1 << case.n for mask in masks)
        entry["root"] = pin(root)
    return timing


def generate():
    committed(PROTOCOL)
    plan = read(PROTOCOL)
    assert not INTAKE.exists() and remaining() > 3700
    for item in plan["solver_stack"] + plan["score_assets"] + [plan["root_export"], plan["C1_thresholds"]]:
        verify(item)
    nonce = Path(verify(plan["nonce"])["path"]).read_bytes()
    archive = read(OUT / "PINS.json")["cases"]
    past = ["".join(ALPHABET[x] for x in line)
            for label in PANEL[:-1] for line in read(verify(archive[label]["answer"])["path"])["plaintext"]]
    entries, packet_data = {}, {}
    model = generator()
    for source in plan["sources"]:
        label = source["label"]
        normalized = model["normalize"](Path(verify(source["body"])["path"]).read_text())
        assert sha256(normalized.encode()).hexdigest() == source["normalized_sha256"]
        text, intervals = passages(normalized, nonce, label, past)
        past.extend(normalized[left:right] for left, right in intervals)
        key, rejections = model["keygen"](seed(nonce, "key:" + label), 30)
        cipher = model["encrypt"](text, key, 30)
        packet = dict(n=30, a=27, readers=plan["readers"], language=label[:2], ciphertext=cipher,
                      crib=[row[:k] + [None] * (len(row) - k) for row, k in zip(text, PREFIXES, strict=True)])
        answer = dict(key, plaintext=text, source_id=f'PG:{source["pg"]}', source_intervals=intervals,
                      key_rejections=rejections)
        assert model["decrypt"](cipher, key, 30) == text and len(replay(packet, answer)) == 1027
        assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
        dest = WORK / "answers" / f"gate_{label}.json"
        write(dest, answer)
        dest.chmod(0o600)
        entries[label] = dict(clause=packet_file(packet, f"gate_{label}"), answer=pin(dest))
        packet_data[label] = packet
    parent = packet_data["en0"]
    null, attempts = model["match_null"](parent, seed(nonce, "null"))
    for old, new, k in zip(parent["ciphertext"], null["ciphertext"], PREFIXES, strict=True):
        assert old[:k] == new[:k] and Counter(old[k:]) == Counter(new[k:])
        assert old[k:] != new[k:] and all(x != y for x, y in zip(new[k-1:], new[k:]))
    entries["null"] = dict(clause=packet_file(null, "gate_null"), answer=None)
    timing = root_files(entries, "gate")
    checkpoint("GATE_INPUTS", status="SEALED_BEFORE_SEARCH", protocol=pin(PROTOCOL), cases=entries,
               prior_opened_messages_compared=36, disjoint_windows=36, physical_replays=36,
               null_shuffles=len(attempts), root_timing=timing)


def solve_gate():
    committed(PROTOCOL)
    committed(INTAKE)
    assert not OUT_SEAL.exists() and remaining() > 3700
    plan, manifest = read(PROTOCOL), read(INTAKE)
    entries = manifest["cases"]
    assert manifest["protocol"] == pin(PROTOCOL)
    for label in ORDER:
        verify(entries[label]["clause"])
        verify(entries[label]["root"])
    jobs = [run_job("gate", label, plan["arm"], CAP, entries) for label in ORDER]
    checkpoint("GATE_SEARCH_START", status="RUNNING", arm=plan["arm"], order=ORDER)
    timing = batch(jobs)
    hashes = {job.name: pin(output(job.name)) if output(job.name).is_file() else None for job in jobs}
    checkpoint("GATE_OUTPUTS", status="SEALED_BEFORE_GRADE", timing=timing, outputs=hashes,
               protocol=pin(PROTOCOL), inputs=pin(INTAKE))


def grade_gate():
    committed(OUT_SEAL)
    sealed = read(OUT_SEAL)
    assert sealed["inputs"] == pin(INTAKE) and sealed["protocol"] == pin(PROTOCOL)
    for row in sealed["outputs"].values():
        if row:
            verify(row)
    entries = read(INTAKE)["cases"]
    for label in PANEL[:-1]:
        verify(entries[label]["answer"])
    grades = {label: grade("gate_" + label, sealed["timing"]["gate_" + label], entry)
              for label, entry in entries.items()}
    passed = sum(grades[label]["pass_98"] for label in PANEL[:-1])
    success = passed >= 3 and grades["null"]["null_clean"]
    checkpoint("STAGE3", status="PASS" if success else "FAIL", arm=read(PROTOCOL)["arm"],
               cases=grades, pass_count=passed, null_clean=grades["null"]["null_clean"],
               outputs=pin(OUT_SEAL))
    if not success:
        checkpoint("STAGE4", status="SKIPPED", reason="No passing Stage 3 gate", long_job_requested=False)


if __name__ == "__main__":
    setup()
    initialize_clock()
    {"freeze": freeze, "generate": generate, "solve": solve_gate, "grade": grade_gate}[sys.argv[1]]()
