"""Pin the archived synthetic W4 inputs and record awake-time checkpoints."""
from pathlib import Path
import shutil

from cf1583_pins import cuts_of, matched, shape
from cf1583_worker import prefix_packet
from cl1466_engine import load_case
from cs1590_pins import pin, verify
from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from lr1434_score import Model

WORK = ROOT / "generated/sf1593"
OUT = ROOT / "results/steerfour29_1593_20261122"
OLD = ROOT / "generated/cs1590"
PREVIOUS = ROOT / "results/cribsteer29_1590_20261122"
POOL = ROOT / "results/cribpool29_1589_20261122"
FIRST = ROOT / "results/cribfirst29_1583_20261122"
PLANTS = ("dev-en", "dev-fi", "1577-en", "1577-fi")
GUIDES = tuple(WORK / "pins" / f"dev-en-899-pool{suffix}.json" for suffix in ("", "-plain"))
FACTS = WORK / "pins/dev-en-forced-values.json"
CLOSEOUT = 300


def start():
    return read(OUT / "START.json")


def deadline():
    return start()["start_awake"] + start()["hard_awake_seconds"]


def checkpoint(name, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=now-start()["start_awake"],
               remaining_seconds=deadline()-now, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), round(row["awake_seconds"], 2), flush=True)
    return row


def input_path(tag):
    return WORK / "inputs" / f"{tag}.json"


def key_path(tag):
    return WORK / "pins" / f"CERT_{tag}-prefix.json"


def table(language, order=5):
    return WORK / "assets" / f"{'S' if order == 5 else 'lm'}_{language}.bin"


def hash_index(rows):
    return {Path(row["path"]).name: row for row in rows}


def prior_location(relative):
    return WORK / ("archive1590" if relative.parts[0] == "outputs" else "") / relative


def prepare():
    assert shutil.disk_usage(WORK).free >= 6*GIB
    previous = read(PREVIOUS / "STAGE0.json")
    retained = read(PREVIOUS / "RETENTION.json")
    assert previous["status"] == "PASS" and retained["status"] == "PINNED"
    copies = {}
    for spec in retained["files"]:
        source = ROOT / spec["path"]
        rel = source.relative_to(OLD)
        # Answers stay in the evaluator's source location until sealing.
        if source.name.endswith(".answer.json") or rel == Path("outputs/toys.json"):
            continue
        if rel.parts[0] == "outputs" and not source.name.endswith(
                ("-c1-pool.json", "-pick.json", "-coupling.json")):
            continue
        target = prior_location(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        verify(source, spec)
        shutil.copyfile(source, target)
        copies[str(rel)] = verify(target, spec)

    scorer = read(PREVIOUS / "SCORER_1520.json")
    assert scorer["status"] == "PASS"
    scores = hash_index(previous["scores"])
    for spec in scorer["score_tables"]:
        name = Path(spec["path"]).name
        verify(WORK / "assets" / name, spec)
        verify(WORK / "assets" / name, scores[name])
    c1 = read(POOL / "STAGE0.json")["c1"]
    assert not c1["proposal_only"]
    c1_pins = [verify(ROOT / spec["path"], spec) for spec in (*c1["code"], c1["guards"], c1["freeze"])]

    path = ROOT / "generated/fm1577/inputs/W4-fi-partial.json"
    spec = read(FIRST / "CASE_1577-fi-899.json")["packet"]
    verify(path, spec)
    shutil.copyfile(path, input_path("1577-fi-899"))
    copies["inputs/1577-fi-899.json"] = verify(input_path("1577-fi-899"), spec)

    masks = read(WORK / "pins/open_masks.json")
    prior = {}
    for path in sorted((WORK / "pins").glob("CERT_*-prefix.json")):
        tag = path.name.removeprefix("CERT_").removesuffix("-prefix.json")
        packet = read(input_path(tag))
        shape(packet)
        assert cuts_of(packet["crib"]) == (masks["899"] if tag.endswith("-899") else
                                           read(PREVIOUS / "MASK_960.json")["cuts"])
        assert replay(prefix_packet(packet), read(path)["certificate"], "W4") == 9
        prior[tag] = dict(key=pin(path), packet=pin(input_path(tag)), messages=9)
    for plant in PLANTS:
        packet = read(input_path(f"{plant}-899"))
        shape(packet)
        assert cuts_of(packet["crib"]) == masks["899"]
    matched(read(input_path("dev-fi-899")), read(input_path("dev-fi-shuffle-899")), masks["899"])

    pool_messages = 0
    for rel in copies:
        name = Path(rel).name
        if not name.endswith("-pool.json") and name != "dev-en-899-pool-plain.json":
            continue
        path = prior_location(Path(rel))
        collection = read(path)
        if name.endswith("-c1-pool.json"):
            trial = name.removesuffix("-c1-pool.json")
            tag = trial.rsplit("-steer-", 1)[0]
            witness_rows = collection
            seal = read(PREVIOUS / f"SEAL_{trial}.json")
        else:
            trial = name.removesuffix(".json")
            tag = ("1577-en" if trial.startswith("1577") else "dev-en") + "-899"
            witness_rows = collection["certificates"]
            seal = read(POOL / f"SEAL_{trial}.json")
        verify(path, seal["pool"])
        case = load_case(input_path(tag))
        language = "fi" if "-fi-" in tag else "en"
        case.lm, case.source_model = table(language, 4), table(language)
        model = Model(case)
        by_rank = {row["rank"]: row for row in seal["scores"]}
        assert len(witness_rows) == len(by_rank)
        for record in witness_rows:
            key = record["certificate"]
            pool_messages += replay(read(input_path(tag)), key, "W4")
            score = by_rank[record["rank"]]
            assert model.score(key["plaintext"]) == score["S"]
            assert model.score(key["plaintext"], 4) == score["old4"]

    coupling = {}
    for rel in copies:
        if not rel.endswith("-coupling.json"):
            continue
        trial = Path(rel).name.removesuffix("-coupling.json")
        spec = read(PREVIOUS / f"COUPLING_{trial}.json")["map"]
        path = prior_location(Path(rel))
        data = read(path)
        assert len(data["positions"]) == len(data["structural_domains"])
        coupling[trial] = verify(path, spec)

    audit = read(WORK / "pins/forced_1589.json")
    fixed = read(FACTS)
    assert len(fixed) == 72 and len(audit["ambiguous"]) == 56 and not audit["unresolved"]
    assert [row[:2] for row in fixed] == audit["forced"]
    english = read(input_path("dev-en-899"))
    for witness in audit["witnesses"]:
        assert replay(english, witness, "W4") == 9
        assert all(witness["plaintext"][m][t] == letter for m, t, letter in fixed)
    return dict(copies=list(copies.values()), prefix_replay=prior,
                retained_899={p: f"{p}-899" in prior for p in PLANTS},
                pool_replayed_messages=pool_messages, coupling=coupling, c1_pins=c1_pins)
