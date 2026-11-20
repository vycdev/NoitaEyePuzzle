"""Prepare language-neutral E+P packets and seal timed synthetic searches."""
from collections import Counter
from dataclasses import asdict, replace
from hashlib import sha256
from importlib.metadata import version
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
import unicodedata
from urllib.request import Request, urlopen

from lo1505_common import (
    ASSETS, GIB, LANGUAGES, LENGTHS, MINIMUM, OUT, ROOT, WORK, LanguageScore, awake, case_at,
    checkpoint, decoded, eligible, headroom, locate, merge, physical, pin, read, same, summary, utc, write,
)
from cl1466_engine import LayoutCase
from cn1420_run import resident
from es1487_gate import generator, passages
from ds1484_packets import graph
from sc1409_replay_io import native_input

CAP = 900
ROOT_CAP = 60
TEXT_CAP = 400
CARDS = 29
PREFIXES = (43, 45, 51, 44, 59, 54, 52, 52, 49)
READERS = [CARDS * x // 27 for x in range(27)]
ENGINE = Path("scripts/es1487_engine.py")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GATE = ROOT / "results/eagersuffix30_1487_20261120/GATE_FREEZE.json"
BOOKS = {
    "de0": (8919, "Pole Poppenspäler", "Theodor Storm", ("Paul the Puppeteer", "Pole the Puppet Player")),
    "sv0": (65131, "I rang med husets katt", "Astrid Väring", ("In Rank with the House Cat", "Astrid Glas")),
    "de1": (31309, "Der Trotzkopf", "Emmy von Rhoden", ("Emmy Friedrich", "Trotzkopf")),
    "sv1": (65580, "Carl Svenske", "Gustaf Björlin", ("Historisk berättelse från frihetstiden",)),
}
ALPHABET = "abcdefghijklmnopqrstuvwxyz "


def fold(text):
    letters = unicodedata.normalize("NFKD", text.casefold())
    without_marks = "".join(ch for ch in letters if not unicodedata.combining(ch))
    return " ".join(re.sub("[^a-z]+", " ", without_marks).split())


def plant(text, key_seed):
    model = generator()
    key, _ = model["keygen"](key_seed, CARDS)
    ciphertext = model["encrypt"](text, key, CARDS)
    crib = [row[:k] + [None] * (len(row) - k) for row, k in zip(text, PREFIXES, strict=True)]
    # The loader expects both fields. The same fixed paths are used on every packet.
    case = LayoutCase(CARDS, 27, {}, {0: list(range(CARDS))}, ciphertext, crib,
                      str(ASSETS / "lm_en.bin"), str(ASSETS / "S_en.bin"), READERS)
    answer = dict(key, plaintext=text)
    assert model["legal"](key, CARDS)
    assert model["decrypt"](ciphertext, key, CARDS) == text
    assert model["encrypt"](model["decrypt"](ciphertext, key, CARDS), key, CARDS) == ciphertext
    assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
    assert physical(case, answer) == bytes(x for row in text for x in row)
    return case, answer


def roundtrip():
    checks = [
        ("de", "Grüße aus Köln, süße Straße; Fußgänger, ÄÖÜ!", "grusse aus koln susse strasse fussganger aou"),
        ("sv", "Åsa åt blåbär, Östen åt äpplen — rödgröt.", "asa at blabar osten at applen rodgrot"),
    ]
    for _, sample, expected in checks:
        same(fold(sample), expected, "27-symbol fold")
    body = " ".join(fold(sample) for _, sample, _ in checks) * 50
    text, windows = passages(body, b"LANGOFF test", "toy", [])
    case, answer = plant(text, 15050000)
    shuffled, attempts = shuffle(case, 15050001)
    assert shuffled.ciphertext != case.ciphertext
    return dict(sample_folds=checks, exact_messages=9, characters=len(physical(case, answer)),
                disjoint_windows=len(windows), shuffle_attempts=attempts, generator_pins=engine_pins()["generator"])


def shuffle(case, seed):
    null, attempts = generator()["match_null"](case.packet(), seed)
    for old, new, k in zip(case.ciphertext, null["ciphertext"], PREFIXES, strict=True):
        assert old[:k] == new[:k] and Counter(old[k:]) == Counter(new[k:])
        assert old[k:] != new[k:] and all(x != y for x, y in zip(new[k-1:], new[k:]))
    return replace(case, ciphertext=null["ciphertext"]), attempts


def engine_pins():
    freeze = read(GATE)
    stack = {item["path"]: item for item in freeze["solver_stack"]}
    deps = [ENGINE, Path("scripts/ep1490_engine.py"), Path("scripts/w4r1482_paths.py"),
            *(Path("scripts") / f"{mod}.py" for mod in
              ("cg1426_pool", "cl1466_engine", "cs1464_engine", "dc1483_lean", "ds1484_packets",
               "sc1409_sat", "sc1409_replay_io", "sc1409_replay_sat"))]
    for path in deps:
        if str(path) in stack:
            locate(stack[str(path)], ROOT)
    same(ENGINE.read_bytes(), deps[1].read_bytes(), "1487 and 1490 engine bytes")
    historical = "b06879a83b24d2484e07ba5718fd71852a42fd75"
    for path in deps[2:]:
        archived = subprocess.check_output(["git", "show", f"{historical}:{path}"], timeout=20)
        same(sha256(path.read_bytes()).digest(), sha256(archived).digest(), str(path))
    root = pin(locate(freeze["root_export"], ROOT))
    generators = [pin(locate(stack[f"scripts/{name}.py"], ROOT)) for name in ("tq1283_common", "fg1389_run")]
    return dict(stack=[pin(path) for path in deps], generator=generators, root=root, python=sys.version.split()[0],
                python_sat=version("python-sat"), numpy=version("numpy"), historical=historical)


def source_inventory():
    """Read public work metadata by name. Keep all packet/output paths out."""
    from fg1412_sources import source_inventory as inherited
    from fg1389_sources import evidence_record, descriptors

    records, forbidden, pins = inherited()
    basenames = ("SOURCE_RESERVATION.json", "BOOK_RESERVATION.json", "SOURCES.json", "FRESH_SOURCES.json",
                 "FRESH_CHOICE.json", "USED_WORKS.json", "S_FREEZE.json", "FRESH_SOURCE_SELECTION.json",
                 "CALIBRATION_SOURCES.json", "SOURCE_REGISTRY.json", "CORPORA.json")
    patterns = [f"results/*/{name}" for name in basenames]
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", *patterns], timeout=30)
    paths = [Path(item) for item in os.fsdecode(raw).split("\0") if item and not any(
             term in item.lower() for term in ("ro25_1504", "pin1503", "longjob", "long-job"))]
    paths += [Path("results/known25_1493_20261120/FRESH_PLAN.json"), GATE]
    # Step 1487 uses pg rather than id for its source list.
    for path in dict.fromkeys(paths):
        data = read(path)
        records.extend(evidence_record(row) for row in descriptors(data))
        for row in data.get("sources", []) if isinstance(data, dict) and isinstance(data.get("sources"), list) else []:
            if isinstance(row, dict) and isinstance(row.get("pg"), int):
                records.append(evidence_record(row | {"id": f'PG:{row["pg"]}'}))
    return records, forbidden, sorted({str(p) for p in paths} | {item["path"] for item in pins})


def catalog_text(pg, language, title, author, aliases):
    directory = WORK / "sources"
    directory.mkdir(exist_ok=True)
    raw_file, body_file = (directory / f"pg{pg}.{suffix}" for suffix in ("txt", "folded"))
    digits = "/".join(str(pg)[:-1])
    mirrors = [f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
               f"https://gutenberg.pglaf.org/{digits}/{pg}/{pg}-0.txt",
               f"https://mirrors.xmission.com/gutenberg/{digits}/{pg}/{pg}-0.txt"]
    errors = []
    for url in mirrors:
        try:
            if raw_file.is_file():
                raw = raw_file.read_bytes()
                url = raw_file.with_suffix(".url").read_text().strip()
            else:
                with urlopen(Request(url, headers={"User-Agent": "Public prose puzzle research"}), timeout=20) as stream:
                    raw = stream.read(4_000_001)
                assert 1_000 < len(raw) <= 4_000_000
            text = raw.decode("utf-8-sig").replace("\r\n", "\n")
            bounds = [re.search(r"\*\*\*\s*" + marker + r" OF [^*]+\*\*\*", text, re.I)
                      for marker in ("START", "END")]
            start, end = bounds
            assert start and end and start.end() < end.start()
            header = text[:start.start()]
            fields = {key: re.search(rf"^{key}:\s*([^\n]+)", header, re.I | re.M)
                      for key in ("Title", "Author", "Language")}
            assert (fold(title) in fold(fields["Title"][1] if fields["Title"] else start[0])
                    or fold(start[0]).endswith(f"ebook {pg}"))
            assert not fields["Author"] or fold(author) in fold(fields["Author"][1])
            assert not fields["Language"] or language.lower() == fields["Language"][1].strip().lower()
            body = fold(text[start.end():end.start()])
            assert len(body) > 25_000 and set(body) <= set(ALPHABET)
            raw_file.write_bytes(raw)
            raw_file.with_suffix(".url").write_text(url + "\n")
            body_file.write_text(body)
            return dict(id=f"PG:{pg}", title=title, title_aliases=list(aliases), author=author, language=language,
                        catalog_url=f"https://www.gutenberg.org/ebooks/{pg}", fetch_url=url, fetch_errors=errors,
                        raw=pin(raw_file), body=pin(body_file), normalized_body_sha256=sha256(body.encode()).hexdigest(),
                        folded_length=len(body))
        except (AssertionError, OSError, UnicodeError) as error:
            errors.append(f"{url}: {error!r}")
    raise RuntimeError(f"Public edition PG:{pg} unavailable: {errors}")


def reserve_sources(order):
    from fg1389_sources import evidence_record
    from pf1474_panel import aliases as overlaps

    records, forbidden, paths = source_inventory()
    sources = {}
    for label in order:
        pg, title, author, aliases = BOOKS[label]
        row = catalog_text(pg, {"de": "German", "sv": "Swedish"}[label[:2]], title, author, aliases)
        probe = evidence_record(row)
        assert not probe["ids"] & forbidden
        matches = [dict(ids=sorted(old["ids"]), titles=sorted(old["titles"]))
                   for old in records if overlaps(probe, old)]
        assert not matches, (label, matches)
        records.append(probe)
        terms = [f"PG:{pg}", f"/ebooks/{pg}", f"/epub/{pg}/", title, author, *aliases]
        args = [arg for term in terms for arg in ("-e", term)]
        result = subprocess.run(["rg", "--threads", "1", "-ilF", "-g", "!lo1505_*",
                                 "-g", "!LANGOFF*", "-g", "!*1503*", "-g", "!*1504*",
                                 *args, "notes", "scripts", "data/reference_texts/README.md"],
                                capture_output=True, text=True, timeout=45)
        assert result.returncode == 1, (label, result.stdout, result.stderr)
        sources[label] = row
    return sources, dict(source_paths=paths, structured_records=len(records)-len(order), literal_hits=0)


def child(name, cap, command):
    free_before = headroom(cap + 120)
    log = WORK / "outputs" / f"{name}.log"
    log.parent.mkdir(exist_ok=True)
    began = awake()
    launched = utc()
    argv = [str(arg) for arg in command(began)]
    with log.open("wb") as stream:
        process = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
    peak = 0
    stop = None
    try:
        while True:
            peak = max(peak, resident(process.pid))
            pid, status, usage = os.wait4(process.pid, os.WNOHANG)
            if pid:
                break
            if peak >= 4 * GIB or awake() - began >= cap:
                stop = "memory" if peak >= 4 * GIB else "time"
                process.kill()
                pid, status, usage = os.wait4(process.pid, 0)
                break
            time.sleep(.5)
        process.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if process.returncode is None:
            process.kill()
            process.wait()
    return dict(command=argv, launched_utc=launched, budget_seconds=cap, reaped=True,
                returncode=process.returncode, watchdog=stop, awake_seconds=round(awake()-began, 4),
                free_bytes_before=free_before, peak_rss_bytes=max(peak, usage.ru_maxrss),
                cpu_seconds=usage.ru_utime+usage.ru_stime, log=pin(log))


def generate(plan):
    check = read(OUT / "STAGE2_PLAN.json")
    same(check, plan, "committed plant plan")
    count = len(plan["order"])
    headroom((count+1)*(CAP+ROOT_CAP)+240)
    seed_file = WORK / "evaluator" / "nonce.bin"
    seed_file.parent.mkdir(mode=0o700, exist_ok=True)
    with seed_file.open("xb") as stream:
        stream.write(secrets.token_bytes(32))
    seed_file.chmod(0o600)
    nonce = seed_file.read_bytes()

    def seed(label):
        return int.from_bytes(sha256(nonce + label.encode("ascii")).digest())

    items = {}
    past = []
    all_cases = {}
    for label in plan["order"]:
        body = locate(plan["sources"][label]["body"], ROOT).read_text()
        text, ranges = passages(body, nonce, label, past)
        past.extend(body[start:end] for start, end in ranges)
        case, answer = plant(text, seed("key:" + label))
        all_cases[label] = case
        answer_path = WORK / "evaluator" / f"{label}.json"
        write(answer_path, dict(answer, source_intervals=ranges, source_id=plan["sources"][label]["id"]))
        answer_path.chmod(0o600)
        items[label] = dict(answer=pin(answer_path))
    all_cases["shuffle"], attempts = shuffle(all_cases[plan["order"][0]], seed("shuffle"))
    items["shuffle"] = dict(answer=None, attempts=attempts)

    for label, case in all_cases.items():
        path = WORK / "inputs" / f"{label}.json"
        root_input = path.with_suffix(".prefix.txt")
        root_output = path.with_suffix(".root.json")
        write(path, asdict(case) | {"names": list(case.names.items()), "moves": list(case.moves.items())})
        prefix_case = replace(case, crib=[row[:k] for row, k in zip(case.crib, PREFIXES, strict=True)],
                              ciphertext=[row[:k] for row, k in zip(case.ciphertext, PREFIXES, strict=True)])
        native_input(prefix_case, root_input, ROOT_CAP)
        root_export = plan["engine"]["root"]["path"]
        timing = child(f"root_{label}", ROOT_CAP, lambda _: [root_export, root_input, root_output, "root"])
        assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
        root = read(root_output)
        masks = root["root_domains"]
        assert root["status"] == "ROOT_COMPLETE" and len(masks) == (graph(case.packet())[0]+27)*CARDS
        assert all(0 < mask < (1 << CARDS) for mask in masks)
        items[label].update(packet=pin(path), root_input=pin(root_input), root=pin(root_output), root_timing=timing)
    return checkpoint("STAGE2_INPUTS", status="SEALED_INPUTS", plan=pin(OUT / "STAGE2_PLAN.json"),
                      nonce=pin(seed_file), cases=items)


def solve(plan, inputs):
    results = {}
    for label in ("shuffle", *plan["order"]):
        entry = inputs["cases"][label]
        packet, root = (locate(entry[field], ROOT) for field in ("packet", "root"))
        output = WORK / "outputs" / f"{label}.json"
        timing = child(label, CAP, lambda start: [PYTHON, "-B", ENGINE, packet, root, output,
                                                 start + CAP - .8, TEXT_CAP, start, "E+P"])
        results[label] = dict(output=pin(output) if output.is_file() else None, timing=timing)
        write(WORK / "search_progress.json", results)
        print(f'{label} reaped at {timing["awake_seconds"]:.1f}s, watchdog={timing["watchdog"]}', flush=True)
    return checkpoint("STAGE2_SEAL", status="SEALED_POOLS_BEFORE_SCORING", inputs=pin(OUT / "STAGE2_INPUTS.json"),
                      cases=results)
