"""Pin six opened, synthetic inputs and derive their archived 300-second slices."""
from importlib.metadata import version
from pathlib import Path
from random import Random
import subprocess

from cl1466_engine import load_case
from ds1484_packets import replay
from lb1394_common import LENGTHS, PREFIXES
from sg1470_packets import normalized_hash
from st1500_common import OUT, WORK, pin, read, verify, write

R1487 = Path("results/eagersuffix30_1487_20261120")
R1495 = Path("results/epfin30_1495_20261120")
LANE1 = Path.home() / "code/NoitaEyePuzzle"
R1496 = Path("results/readersoff30b_1496_20261120")
FAMILY = Path("results/readersoff30_1492_20261120/FAMILY.json")
REVISION = "b06879a83"
ARCHIVE_REVISION = "6ebb942a7"
BASELINE_SOURCES = ("es1487_engine", "w4r1482_paths", "cl1466_engine", "dc1483_lean",
                    "cs1464_engine", "cg1426_pool", "sc1409_replay_sat", "sc1409_sat",
                    "sc1409_replay_io", "ds1484_packets", "nm1399_run", "es1487_checks",
                    "cl1466_checks", "ds1484_checks", "lr1434_score", "es1487_gate",
                    "tq1283_common", "fg1389_run")


def git_pin(name, revision):
    path = Path("scripts") / f"{name}.py"
    data = subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=30)
    assert data == path.read_bytes(), path
    return pin(path) | {"revision": revision}


def lane1_answer(tag, layout, sources, seal, archive_packet):
    """Regenerate only the two released step-1496 development answers."""
    from ro30_1492_plants import pack, public_model

    protocol = read(LANE1 / R1496 / "FREEZE.json")
    seeds = protocol["seeds"]["development"]
    family = read(LANE1 / FAMILY)
    rng = Random(seeds["layout"])
    chosen = [*family["legal"], rng.choice(family["legal"])]
    rng.shuffle(chosen)
    menu = {row["id"]: row["readers"] for row in family["layouts"]}
    draws = Random(seeds["draws"])
    for name, drawn in zip(("en0", "en1", "fi0", "fi1"), chosen, strict=True):
        source_seed, key_seed = draws.getrandbits(64), draws.getrandbits(64)
        if name == tag:
            assert drawn == layout
            break
    book = next(row for row in sources["books"]["dev"] if row["case"] == tag)
    body = verify(book["body"], LANE1)
    plaintext, offsets = public_model()["source"](body.read_text(), source_seed)
    packet, key, tries = pack(30, tag, menu[layout], plaintext, key_seed)
    for field in ("lm", "source_model"):
        packet[field] = Path(packet[field]).name
    assert normalized_hash(packet) == seal["input_hashes"][tag]
    assert normalized_hash(archive_packet) == seal["input_hashes"][tag]
    answer = dict(layout=layout, answer=key, offsets=offsets, row_rejections=tries)
    assert normalized_hash(answer) == seal["answer_hashes"][tag]
    path = WORK / "evaluator" / f"1496_{tag}.json"
    write(path, key)
    path.chmod(0o600)
    return pin(path), pin(body), seal["answer_hashes"][tag]


def pilot_baseline(snapshot, packet, truth):
    first = snapshot["first_model_seconds"]
    startup = snapshot["solver_startup_seconds"]
    candidates = [row for row in snapshot["certificates"] if row["seconds"] + startup <= 300]
    reference = replay(packet, truth)
    scores = [sum(a == b for a, b in zip(replay(packet, row["witness"]), reference, strict=True))
              for row in candidates]
    return dict(first_model_seconds=first if first is not None and first <= 300 else None,
                status="MODEL" if first is not None and first <= 300 else "CAPPED",
                certificates=len(candidates), best_correct=max(scores, default=None),
                found_98=any(score >= 1007 for score in scores), original_solver_seed=1409,
                archived_finish_seconds=snapshot["elapsed"] + startup,
                rss_scope="archive end, not a 300-second RSS measurement")


def prepare():
    sources = [git_pin(name, REVISION) for name in BASELINE_SOURCES]
    sources += [git_pin("ro30_1492_engine", ARCHIVE_REVISION)]
    copies = read(R1495 / "PINS.json")
    for name in ("epf1495_engine_frozen", "epf1495_paths_frozen"):
        item = next(row["local"] for row in copies["copies"] if row["local"]["path"] == f"scripts/{name}.py")
        sources.append(pin(verify(item)))
    prior = copies["cases"]
    split = read(R1495 / "STAGE2_SEAL.json")["outputs"]
    baseline = read(R1495 / "STAGE1_BASELINES.json")["cases"]
    optional = read(R1487 / "OPTIONAL.json")["cases"]["en1"]
    sealed = read(R1487 / "STAGE3.json")["cases"]["fi1"]
    old_native = {
        "M1": (prior["pilot_fi0"], baseline["pilot_fi0"]["E+P"]["timing"]["output"]),
        "M4": (prior["deck31_fi0"], split["deck31_fi0"][0]["output"]),
        "C1": (prior["pilot_en1"], optional["output"]),
        "C2": (prior["sealed_fi1"], sealed["output"]),
    }
    entries = {}
    for label, (case, snapshot) in old_native.items():
        files = {name: pin(verify(item)) for name, item in case.items()}
        source = pin(verify(snapshot))
        entries[label] = files | dict(archive=source, archive_engine="epf1495_engine_frozen"
                                       if label in {"M1", "M4"} else "es1487_engine")
    source_books = read(LANE1 / R1496 / "SOURCES.json")
    published = read(LANE1 / R1496 / "DEV_INPUTS.json")
    seal = read(LANE1 / R1496 / "DEV_INPUT_SEAL.json")
    search = read(LANE1 / R1496 / "DEV_OUTPUT_SEAL.json")["cases"]
    for label, tag, layout in (("M2", "en1", "floor-00"), ("M3", "fi0", "floor-03-rev")):
        winner = search[tag]["searches"][layout]
        native = pin(verify(winner["native"], LANE1))
        root = pin(verify(winner["root_file"], LANE1))
        packet = Path(winner["timing"]["command"][3])
        assert packet.parent == Path(native["path"]).parent
        answer, source, commitment = lane1_answer(tag, layout, source_books, seal, published[tag])
        entries[label] = dict(clause=pin(packet), root=root, answer=answer, archive=native,
                              archive_engine="ro30_1492_engine", regenerated_answer_sha256=commitment,
                              source=source, layout=layout)

    for label, entry in entries.items():
        case = load_case(verify(entry["clause"]))
        truth = read(verify(entry["answer"]))
        assert case.n == (31 if label == "M4" else 30) and case.a == 27
        assert tuple(map(len, case.ciphertext)) == LENGTHS
        assert tuple(line.index(None) for line in case.crib) == PREFIXES
        native = read(verify(entry["archive"]))
        assert native["arm"] == "E+P"
        entry.update(archive_cnf=native["initial_cnf"], archive_families=native["initial_families"],
                     archive_topology={k: v for k, v in native["topology"].items()
                                       if k not in {"text_blocking_clauses", "deferred_match_literals"}},
                     baseline_300=pilot_baseline(native, case.packet(), truth))
    write(OUT / "INPUTS.json", dict(cases=entries, code=sources, python_sat=version("python-sat")))
    return entries
