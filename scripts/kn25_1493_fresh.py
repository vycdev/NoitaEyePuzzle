"""Prepare and grade the sealed fresh 2/5 puzzle panel after a development pass."""
from hashlib import sha256
from pathlib import Path
import json
import secrets
import shutil
import sys

from kn25_1493_inputs import MINIMUM, PREFIXES, TOTAL, reframe, root_exporter
from kn25_1493_run import environment, prepare_roots, publish, published, search, verify_freeze
from kn25_1493_watch import OUT, WORK, checkpoint, remaining
from lb1394_common import READERS
from sc1409_replay_io import Case, pin, read, verify, write

PLANTS = ("fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1")
NULL = "fresh_null_en"
ORDER = (NULL, PLANTS[0], PLANTS[2], PLANTS[1], PLANTS[3])
CATALOG = OUT / "SOURCE_RESERVATION.json"
CANDIDATES = WORK / "fresh_candidates.json"
PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
SAMPLER = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
SECRETS = WORK / "answers" / "fresh_seeds.json"
SOLVER = (WORK / "fresh_solver").resolve()
SOLVER_DEPS = ("cg1426_pool", "cl1466_engine", "cn1420_run", "cs1464_engine", "dc1483_lean",
               "ds1484_packets", "ds1484_watch", "lb1394_common", "nm1399_run", "sc1409_replay_io",
               "sc1409_replay_sat", "sc1409_sat", "w4r1482_paths", "kn25_1493_lazy", "kn25_1493_eager")


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def enter():
    verify_freeze()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"


def prepare():
    enter()
    entry_remaining = remaining()
    checkpoint("STAGE3_START", status="RESERVING", entry_remaining_seconds=entry_remaining,
               solver_handoff=entry_remaining < 6000)
    import pf1474_panel as sources

    sources.PANEL = WORK / "fresh"
    assert not CATALOG.exists() and not PLAN.exists()
    books = [sources.fetch(book) for book in read(CANDIDATES)["books"]]
    assert [book["language"] for book in books] == ["en", "en", "fi", "fi"]
    auditing = sources.audit(books)
    write(CATALOG, dict(books=books))
    protocol = read(SAMPLER)
    for item in protocol["source_model_pins"]:
        verify(item)
    framing = dict(protocol["framing"], known_prefixes=list(PREFIXES), known_characters=sum(PREFIXES))
    assert not SECRETS.exists()
    seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80)) for tag in PLANTS}
    seeds[NULL] = secrets.randbits(80)
    write(SECRETS, seeds)
    SECRETS.chmod(0o600)
    checkpoint("FRESH_PLAN", status="FROZEN", freeze=pin(OUT / "FREEZE.json"), generator=pin(SAMPLER),
               framing=framing, readers=READERS, alias_audit=auditing, source_reservation=pin(CATALOG),
               cases=dict(zip(PLANTS, books, strict=True)),
               seeds_sha256=digest(seeds), null_parent=PLANTS[0], rule=dict(minimum=MINIMUM,
               minimum_passes=3, messages=9, seconds_per_engine=1200, texts_per_engine=400))
    publish([OUT / "STAGE3_START.json", CATALOG, PLAN], "Freeze fresh two-fifths puzzle source and blind seed commitments")


def generate(plan):
    from ds1484_packets import replay
    from fg1389_run import match_null, model_source
    from lf1458_family import make_context

    seeds = read(SECRETS)
    assert digest(seeds) == plan["seeds_sha256"]
    model, keyring = model_source(plan["framing"]), make_context(plan["readers"])
    packets, answers, offsets = {}, {}, {}
    for label, book in plan["cases"].items():
        prose = Path(verify(book["body"])["path"]).read_text()
        text, offsets[label] = model["source"](prose, seeds[label]["source_seed"])
        key, _ = keyring["keygen"](seeds[label]["key_seed"], 29)
        ciphertext = keyring["encrypt"](text, key, 29)
        assert all(x != y for line in ciphertext for x, y in zip(line, line[1:]))
        packets[label] = dict(n=29, a=27, ciphertext=ciphertext, crib=reframe(text),
                              readers=plan["readers"], language=book["language"])
        answers[label] = dict(key, plaintext=text)
        assert len(replay(packets[label], answers[label])) == TOTAL
    packets[NULL], attempts = match_null(packets[plan["null_parent"]], seeds[NULL])
    return packets, answers, offsets, attempts


def seal():
    enter()
    published(PLAN)
    packets, keys, _, attempts = generate(read(PLAN))
    checkpoint("FRESH_PACKETS", status="SEALED", plan=pin(PLAN), cases=packets,
               answer_sha256={tag: digest(key) for tag, key in keys.items()}, null_attempts=attempts)
    publish([PACKETS], "Seal the two-fifths fresh puzzle packets")


def export_solver(entries, control):
    for name in ("scripts", "inputs", "assets"):
        (SOLVER / name).mkdir(parents=True, exist_ok=True)
    frozen = read(OUT / "FREEZE.json")
    pins = {Path(row["path"]): row for row in (*frozen["sources"], *frozen["deps"])}
    files = []
    for module in SOLVER_DEPS:
        src = Path("scripts") / f"{module}.py"
        verify(pins[src])
        copy = SOLVER / src
        shutil.copyfile(src, copy)
        files.append(verify(dict(pins[src], path=str(copy))))
    for spec in (*control["assets"], *(row[field] for row in entries.values() for field in ("packet", "root"))):
        src = Path(verify(spec)["path"])
        copy = SOLVER / src.parent.name / src.name
        if not copy.is_file():
            shutil.copyfile(src, copy)
        files.append(verify(dict(spec, path=str(copy))))
    return files


def open_cases(sealed):
    cases, entries = {}, {}
    for tag in ORDER:
        packet = sealed["cases"][tag]
        lang = packet["language"]
        cases[tag] = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                          str(SOLVER / "assets" / f"lm_{lang}.bin"), str(SOLVER / "assets" / f"S_{lang}.bin"))
        assert list(READERS) == packet["readers"]
        entries[tag] = dict(language=lang)
    return cases, entries


def solve():
    enter()
    published(PACKETS)
    if read(OUT / "STAGE3_START.json")["solver_handoff"]:
        checkpoint("STAGE3", status="SEALED_HANDOFF", packets=5, solver_calls=0)
        publish([OUT / "STAGE3.json"], "Hand off the sealed fresh two-fifths puzzle packets")
        return
    from kn25_1493_grade import select_all

    sealed = read(PACKETS)
    checkpoint("FRESH_RUN_START", status="RUNNING", order=ORDER)
    cases, entries = open_cases(sealed)
    binary, exporter = root_exporter()
    control = read(OUT / "CONTROL_INPUTS.json")
    # The native root reader can open model file paths specified by the packet.
    (SOLVER / "assets").mkdir(parents=True, exist_ok=True)
    for asset in control["assets"]:
        source = Path(verify(asset)["path"])
        shutil.copyfile(source, SOLVER / "assets" / source.name)
    timing = prepare_roots(cases, entries, binary)
    exported = export_solver(entries, control)
    checkpoint("FRESH_ROOTS", status="PASS", cases=entries, timing=timing, root_exporter=exporter,
               answer_free_solver_export=exported)
    environment()
    seals = search("fresh", entries, ORDER, 1200, solver_workspace=SOLVER)
    select_all("fresh", entries, seals)
    publish([OUT / f"{name}.json" for name in
             ("FRESH_RUN_START", "FRESH_ROOTS", "FRESH_SEAL", "FRESH_DECISIONS")],
            "Seal fresh two-fifths puzzle outputs and C1 decisions before grading")


def grade():
    enter()
    for name in ("FRESH_SEAL", "FRESH_DECISIONS"):
        published(OUT / f"{name}.json")
    from kn25_1493_grade import grade_all, solution_pool

    checkpoint("FRESH_GRADE_START", status="REPLAY")
    sealed = read(PACKETS)
    packets, keys, offsets, attempts = generate(read(verify(sealed["plan"])["path"]))
    assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
    assert {tag: digest(key) for tag, key in keys.items()} == sealed["answer_sha256"]
    entries = read(OUT / "FRESH_ROOTS.json")["cases"]
    seals = read(OUT / "FRESH_SEAL.json")["cases"]
    decisions = read(OUT / "FRESH_DECISIONS.json")["cases"]
    grades = grade_all({tag: solution_pool(entries[tag], item) for tag, item in seals.items()},
                       decisions, keys, MINIMUM)
    count = sum(grades[tag]["passed"] for tag in PLANTS)
    silent = grades[NULL]["null_silent"]
    checkpoint("STAGE3", status="PASS" if count >= 3 and silent else "FAIL", cases=grades,
               c1_passes=count, null_silent=silent, answer_replay_offsets=offsets,
               revealed_seeds=read(SECRETS))


if __name__ == "__main__":
    environment()
    action, = sys.argv[1:]
    try:
        {"prepare": prepare, "seal": seal, "solve": solve, "grade": grade}[action]()
    except Exception as error:
        checkpoint("FRESH_" + action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
