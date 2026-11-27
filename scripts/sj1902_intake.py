"""Audit public sources and prepare synthetic W4 practice packets for step 1902."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
from secrets import randbits
from subprocess import PIPE, Popen, run
from tempfile import TemporaryFile
from time import process_time
from unittest.mock import patch

import cp1876_allocate as allocation
import cp1876_pilot as ties
import cr1413_prepare
import ctw1873_practice as geometry
import fl1887_intake as ladder
import fp1885_intake as panel
import lw1780_data
import sw1791_floor
from el1774_model import Practice
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from jm1896_toys import checks
from lw1780_layout import physical
from nj1775_model import bank
from nj1775_run import parse_body
from se1731_panel import confirm_pushed, git

OUT = ROOT / "results/sealjm_1902_20261127"
WORK = ROOT / "generated/sealjm_1902"
INPUTS = WORK / "packets"
VAULT = WORK / "evaluator/answers.json"
ENGLISH_VAULT = WORK / "evaluator/english-answers.json"
DETECTOR = WORK / "assets/copy-detector.dylib"
FINNISH = ("S1", "S2", "S3", "S4")
ENGLISH = ("EN-480", "EN-600")
REVISION = "fa60e4bae07488418fdb6e05aa9f76c60c42556d"
ARCHIVE = ROOT / "results/jointmenu_1896_20261127"
PRIOR_FREEZE = ARCHIVE / "jm1896_FREEZE.json"
CANDIDATES = {
    "Finnish": (
        (77732, "Tulta ja tuhkaa", "Iris Uurto"),
        (65468, "Zanoni", "Edward Bulwer Lytton"),
        (53760, "Orlowit", "Maksim Gorki"),
        (50754, "Tuhat ja yksi yötä", "Valfrid Hedman"),
        (15908, "Johdanto Suomen kirjallishistoriaan", "Rietrik Polén"),
        (53047, "Suomenkielinen Runollisuus Ruotsinvallan aikana", "Julius Krohn"),
        (77578, "Kansojen historia 1", "Carl Gustaf Grimberg"),
        (43521, "Niitä näitä runouden alalta", "E. J. Blom"),
        (62889, "Urpuja", "Alpo Noponen"),
        *tuple((number, title, author) for number, title, author in panel.CANDIDATES
               if number in {73935, 76230, 74752, 74760, 78667, 79167, 79199, 79289, 79301}),
    ),
    "English": ((46019, "Capitals of the Northlands", "Ian C. Hannah"),),
}
RESERVATION = panel.CATALOGUE_1083
FORBIDDEN = re.compile(
    r"private|(?:^|[/_.-])(?:scratch|raw|answer|answers|truth|evaluator|generated|vault)(?:[/_.-]|$)",
    re.I,
)
METADATA = re.compile(
    r"source|book|corpus|protocol|freeze|frozen|reserv|allowlist|manifest|precheck|"
    r"stage[0-4]|intake|inputs|language|register|reproduce|audit|usage|catalog|handoff|report|grade|seal",
    re.I,
)


def receipt(label):
    return OUT / f"{label}.json"


def elapsed():
    return awake() - read(receipt("START"))["start_awake"]


def remaining():
    return 12600 - elapsed()


def cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return process_time() + usage.ru_utime + usage.ru_stime


def checkpoint(label, status, **fields):
    entry = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                 awake_remaining=round(remaining(), 3), status=status, **fields)
    write(receipt(label), entry)
    print(label, status, entry["awake_seconds"], flush=True)
    return entry


def begin(label, reserve=180):
    if remaining() <= reserve or (label == "STAGE0" and elapsed() >= 2400):
        raise TimeoutError(f"Awake allowance reached before {label}")
    return checkpoint(label + "_START", "RUNNING", free_bytes=free_disk())


def source_paths(revision):
    paths = git("ls-tree", "-r", "--name-only", revision, "--",
                "notes", "scripts", "results", "data/reference_texts", check=True).stdout.decode().splitlines()
    return [path for path in paths
            if not FORBIDDEN.search(path) and path.endswith((".md", ".py", ".json", ".tsv", ".csv", ".txt"))
            and (not path.startswith("results/") or METADATA.search(Path(path).name))]


def compare(revision, paths, sources):
    """Read only the selected committed provenance records as one streamed Git batch."""
    ids = "|".join(map(str, sources))
    id_query = re.compile(
        rf"(?:\bpg[\s_-]*|/(?:ebooks|epub|files)/|\bpg\s*\|\s*|"
        rf'"(?:id|ebook|book|book_id|edition|gutenberg_id|work)"\s*:\s*"?|'
        rf"(?<!\w)\(\s*)({ids})(?!\d)"
    )
    terms = {number: (book["title"].casefold(), book["raw"]["sha256"], book["normalized_sha256"])
             for number, book in sources.items()}
    matches = {number: [] for number in sources}
    with TemporaryFile(dir=WORK / "tmp") as request:
        request.write("".join(f"{revision}:{path}\n" for path in paths).encode())
        request.seek(0)
        args = ["git", "-c", "pack.threads=1", "cat-file", "--batch"]
        with Popen(args, cwd=ROOT, stdin=request, stdout=PIPE) as blobs:
            try:
                for path in paths:
                    _, kind, size = blobs.stdout.readline().split()
                    assert kind == b"blob"
                    payload = blobs.stdout.read(int(size))
                    assert blobs.stdout.read(1) == b"\n"
                    text = payload.decode("utf-8", errors="replace").casefold()
                    # JSON may encode Finnish letters as ASCII escape sequences.
                    text = re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), text).casefold()
                    found = {int(match) for match in id_query.findall(text)}
                    found.update(n for n, query in terms.items() if any(item in text for item in query))
                    for number in found:
                        matches[number].append(path)
            except BaseException:
                blobs.terminate()
                raise
            assert blobs.wait() == 0
    return matches


def audit(revision):
    records = source_paths(revision)
    sources, unavailable = {}, {}
    reserved = read(ROOT / RESERVATION)
    used = set(read(ROOT / panel.USAGE_1083)["used_ids"])
    (WORK / "sources").mkdir(exist_ok=True)
    with patch.object(sw1791_floor, "WORK", WORK):
        for language, candidates in CANDIDATES.items():
            for number, title, author in candidates:
                if elapsed() > 1750:
                    break
                if number in used:
                    unavailable[number] = "Listed as allocated by step 1083"
                    continue
                try:
                    sources[number] = sw1791_floor.fetch_book((number, title, author, language))
                except OSError as error:
                    unavailable[number] = str(error)
    hits = compare(revision, records, sources)
    # The catalogue reserved editions before plants were drawn. Other provenance hits exclude a source.
    eligible = [source for number, source in sources.items() if set(hits[number]) <= {RESERVATION}]
    fi = [source for source in eligible if source["language"] == "Finnish"]
    en = next((source for source in eligible if source["language"] == "English"), None)
    selected = dict(zip(FINNISH, fi[:4], strict=False))
    if en:
        selected["EN"] = en
    assert len({source["normalized_sha256"] for source in selected.values()}) == len(selected)
    fixed = {
        step: sum(f"_{step}_" in path for path in records)
        for step in (1791, 1820, 1876, 1885, 1887, 1890, 1894, 1896)
    }
    assert all(fixed.values()), fixed
    checkpoint("SOURCES", "AUDITED" if len(fi) >= 4 else "INSUFFICIENT",
               revision=revision, paths_examined=len(records), required_step_receipts=fixed,
               fields=["Gutenberg edition ID", "title", "raw SHA-256", "normalized SHA-256"],
               reservation=pin(ROOT / RESERVATION), reservations_checked=len(reserved["books"]),
               usage=pin(ROOT / panel.USAGE_1083), path_manifest_sha256=sha256(
                   "\n".join(records).encode()).hexdigest(), candidates=sources, prior_hits=hits,
               unavailable=unavailable, selected=selected,
               invocation_cpu_seconds=round(cpu(), 6),
               in_flight="1901 could not be audited and tunes a different solver. 1900 uses FA/FB/EN1.",
               scope="Committed public source provenance. Prior use with no recorded provenance cannot be checked.")
    if len(fi) < 4:
        raise RuntimeError("Fewer than four eligible Finnish editions")
    return selected


def frozen_assets():
    old = read(PRIOR_FREEZE)
    for spec in [*old["code"], *old["assets"].values()]:
        verify(spec)
    assert old["arms"] == ["A"] and not read(ARCHIVE / "jm1896_STAGE0.json")["capacity_toy"]["admits_B"]
    assert old["budget"]["arm_cpu"] == 1500 and old["budget"]["proposal_cpu"] == 1100
    assert sha256(git("show", f"{REVISION}:{PRIOR_FREEZE.relative_to(ROOT)}", check=True).stdout
                  ).hexdigest() == pin(PRIOR_FREEZE)["sha256"]
    return old


def draw(model, book, master):
    with patch.object(lw1780_data, "bank", lambda _, seed: bank("floor", seed)):
        packet, truth, details = lw1780_data.draw(model, book, master, [1] * 9)
    assert packet["sites"] == list(bank("floor", master)) and details["stats"]["doubles"] == 0
    assert physical(packet, truth, frozen_law=False) == details["physical"]
    assert details["physical"]["letters"] == 1027
    return packet, truth, details


def with_supply(model, packet, truth, windows, quota):
    offered, cuts = allocation.allocate(model.lengths, windows["trimmed"], quota)
    assert sum(cuts) == quota
    original, tied, stats = allocation.apply(truth["plaintext"], windows["trimmed"], cuts)
    codes = [[0 if x is None else 1 if y is not None else 2
              for x, y in zip(row, old, strict=True)] for row, old in zip(tied, original, strict=True)]
    assert stats["added"] <= offered and not stats["wrong"] and not stats["supplied_conflicts"]
    supplied = packet | {"crib": tied}
    assert physical(supplied, truth, frozen_law=False)["letters"] == 1027
    counts = dict(original=quota, effective=quota + stats["added"],
                  contiguous=sum(ties.cuts(tied)), offered=offered, copy=stats)
    return supplied, dict(cuts=cuts, mask=codes), counts


def packet_files(tag, packet, mask, counts, **extra):
    spec = dict(supply=counts, **extra)
    for name, value in (("packet", packet), ("mask", mask)):
        path = INPUTS / f"{tag}.{name}.json"
        write(path, value)
        spec[name] = pin(path)
    return spec


def generate(books, *, masters=None):
    bodies = {book["id"]: parse_body((ROOT / verify(book["raw"])["path"]).read_text(
        encoding="utf-8-sig"))[1] for book in books.values()}
    frame = read(geometry.FRAME)["framing"]
    model = Practice(frame, bodies)
    packets, answers = {}, {}
    for tag, book in books.items():
        master, shuffle_seed = masters[tag] if masters else (randbits(160), randbits(160))
        packet, truth, details = draw(model, book, master)
        with patch.object(geometry, "DETECTOR", DETECTOR):
            maximal, trimmed = geometry.detect(packet["ciphertext"])
        windows = dict(maximal=maximal, trimmed=trimmed)
        answers[tag] = dict(key=truth, draw=details, master=master, shuffle_seed=shuffle_seed,
                            book=book["id"], windows=windows)
        supplies = ((tag, 480),) if tag != "EN" else tuple(zip(ENGLISH, (480, 600), strict=True))
        for case, quota in supplies:
            supplied, mask, counts = with_supply(model, packet, truth, windows, quota)
            packets[case] = packet_files(case, supplied, mask, counts,
                                         source=book["id"], windows=len(maximal),
                                         known_key_roundtrip=details["physical"])
            if tag == "EN":
                continue
            with patch.object(geometry, "DETECTOR", DETECTOR), patch.object(
                cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages
            ):
                shuffled, audit_record = ties.shuffle(supplied, windows, shuffle_seed)
            assert all(shuffled[k] == v for k, v in supplied.items() if k != "ciphertext")
            assert all(Counter(a) == Counter(b) for a, b in zip(
                supplied["ciphertext"], shuffled["ciphertext"], strict=True))
            assert all(a == b for orig, shuf, crib in zip(
                supplied["ciphertext"], shuffled["ciphertext"], supplied["crib"], strict=True)
                       for a, b, c in zip(orig, shuf, crib, strict=True) if c is not None)
            # The seed is sealed with the draw, while the preservation audit is public.
            audit_record.pop("seed")
            control = f"{tag}-shuffle"
            packets[control] = packet_files(control, shuffled, mask, counts, source=book["id"],
                                            matched=tag, shuffle=audit_record)
    assert len({answer["master"] for answer in answers.values()}) == len(answers)
    assert len({p["packet"]["sha256"] for p in packets.values()}) == len(packets)
    assert all(len(packets[f"{tag}-shuffle"]["shuffle"]["by_message"]) == 9 for tag in FINNISH)
    return packets, answers


def preflight():
    old = frozen_assets()
    toy = checks()
    assert toy["singleton"]["letters"] == 115 and toy["singleton"]["plaintext_match"]
    # A synthetic corpus independent of the source panel exercises the unchanged generator.
    rng = Random(190200)
    corpus = " ".join("".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=7)) for _ in range(10000))
    control = dict(id=0, language="Finnish")
    frame = read(geometry.FRAME)["framing"]
    _, _, evidence = draw(Practice(frame, {0: corpus}), control, 190200001)
    DETECTOR.parent.mkdir(exist_ok=True)
    run(["clang++", "-O3", "-std=c++17", "-dynamiclib", "-o", DETECTOR,
         ROOT / "scripts/eg1279_detect.cpp"], cwd=ROOT, check=True, timeout=60)
    return dict(toy=toy, known_key_roundtrip=evidence["physical"], frozen_code_count=len(old["code"]),
                frozen_assets_count=len(old["assets"]), detector=pin(DETECTOR))


def stage0():
    environment(WORK / "tmp")
    if not receipt("STAGE0_START").exists():
        begin("STAGE0")
    else:
        free_disk()
        assert elapsed() < 2400
    if not receipt("PREFLIGHT").exists():
        checkpoint("PREFLIGHT", "PASS", **preflight())
    audited = read(receipt("SOURCES"))
    earlier_cpu = 0
    if audited is not None and audited["status"] == "AUDITED":
        selected = audited["selected"]
        previous = read(receipt("INTAKE")) or {}
        earlier_cpu = previous.get("cpu_seconds", audited.get("invocation_cpu_seconds", 0))
    else:
        git("fetch", "origin", "main", check=True)
        revision = git("rev-parse", "origin/main", check=True).stdout.decode().strip()
        selected = audit(revision)
    design = read(receipt("DESIGN_PUSH"))
    assert design and confirm_pushed(receipt("DESIGN")) == design["commit"]
    assert read(receipt("DESIGN"))["source_audit"] == pin(receipt("SOURCES"))
    INPUTS.mkdir(exist_ok=True)
    VAULT.parent.mkdir(mode=0o700, exist_ok=True)
    packets, answers = generate(selected)
    english = answers.pop("EN", None)
    vaults = {}
    for panel, path, payload in (("finnish", VAULT, answers), ("english", ENGLISH_VAULT, english)):
        if payload is not None:
            write(path, payload)
            vaults[panel] = pin(path)
            path.chmod(0)
            assert path.stat().st_mode & 0o444 == 0
    checkpoint("INTAKE", "GENERATED_AND_LOCKED", packets=packets, vaults=vaults,
               source_audit=pin(receipt("SOURCES")), design_commit=design["commit"],
               cpu_seconds=round(cpu() + earlier_cpu, 6))


if __name__ == "__main__":
    stage0()
