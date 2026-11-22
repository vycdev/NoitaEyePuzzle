"""Pin the open W4 practice inputs and the original C1 assets."""
import hashlib
from pathlib import Path
import re
import shutil
import signal
import subprocess
import unicodedata

from cf1583_pins import mask, matched, pin, shape
from cf1583_worker import prefix_packet
from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from fm1577_plants import shuffled

WORK = ROOT / "generated/cp1589"
OUT = ROOT / "results/cribpool29_1589_20261122"
PREV = ROOT / "results/cribfirst29_1583_20261122"
RETAINED = ROOT / "generated/cf1583"
OPEN = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/gp1581/development"
RELEASE = ROOT / "results/w4gatepack_1581_20261122"
RUNGS = (899, 770, 640, 512)
PILOT = ("dev-en-899", "1577-en-899", "dev-fi-shuffle-899")
REPLAY = ("dev-fi-899-completion", "dev-en-899-completion", "dev-en-899-second",
          "1577-en-899-completion")
FREEZE = ROOT / "results/known25_1493_20261120/FREEZE.json"
ASSET_SPEC = ROOT / "results/known25_1493_20261120/CONTROL_INPUTS.json"
SCORING = ROOT / "results/proofsel_1474_20261119/FREEZE.json"
TRAIN4 = ROOT / "results/tctime_1298_20261111/LM.json"
WORKS4 = ROOT / "results/tctime_1298_20261111/SOURCES.json"
TRAIN5 = ROOT / "results/lmbest_1370_20261117/S_FREEZE.json"
SOURCE = RELEASE / "SOURCE_RESERVATION.json"
GUARDS = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
C1_CODE = ("pf1474_select.py", "lr1434_score.py", "rv1454_grade.py",
           "lf1458_grade.py", "lb1394_common.py", "kn25_1493_grade.py")


def clock():
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    return dict(utc=utc(), awake_seconds=elapsed,
                remaining_seconds=start["hard_awake_seconds"] - elapsed,
                free_disk_bytes=shutil.disk_usage(WORK).free)


def checkpoint(name, **fields):
    row = dict(**clock(), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), round(row["awake_seconds"], 2), flush=True)
    return row


def sized(expected):
    return expected["bytes"], expected["sha256"]


def checked_copy(source, target, expected):
    source_pin = pin(source)
    assert sized(source_pin) == sized(expected), source
    shutil.copyfile(source, target)
    target_pin = pin(target)
    assert sized(target_pin) == sized(expected), target
    return dict(source=source_pin, local=target_pin)


def norm(value):
    clean = unicodedata.normalize("NFKD", value.casefold()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", clean))


def aliases(work):
    known = work.get("aliases", {})
    titles = [work["title"], *known.get("title", ())]
    # A leading article and a subtitle can differ across editions.
    names = {re.sub(r"^(the|an|a) ", "", norm(part))
             for title in titles for part in (title, title.split(":", 1)[0])}
    ids = {norm(work["id"]), *(norm(str(x)) for x in known.get("ids", ())),
           *(norm(x) for x in known.get("edition_ids", ()))}
    if work["id"].startswith("PG:"):
        ids.add(work["id"].split(":")[1])
    hashes = {work.get("normalized_body_sha256")}
    hashes.update(work[field]["sha256"] for field in ("raw", "body", "normalized")
                  if isinstance(work.get(field), dict) and "sha256" in work[field])
    return dict(ids=sorted(ids), titles=sorted(names), hashes=sorted(hashes - {None}))


def score_pins():
    freeze = read(FREEZE)
    assert freeze["c1"]["old4_floor"] == -2.46 and freeze["c1"]["min_correct"] == 1007
    assert read(GUARDS)["cutoffs"]["worst_message"] == freeze["c1"]["worst_message_floors"]
    committed = {Path(row["path"]).name: row for row in freeze["deps"] + freeze["sources"]}
    code = []
    for name in C1_CODE:
        path = ROOT / "scripts" / name
        spec = committed[name]
        historical = subprocess.check_output(["git", "show", f"67c0e5b66:{spec['path']}"], cwd=ROOT)
        assert hashlib.sha256(historical).hexdigest() == spec["sha256"], name
        current = pin(path)
        assert sized(current) == sized(spec), name
        code.append(current)

    four, five = read(TRAIN4), read(TRAIN5)
    training_hashes = {Path(row["native_table"]["path"]).name: row["native_table"] for row in four["models"]}
    training_hashes.update({Path(row["path"]).name: row for row in five["tables"]
                            if row["path"].endswith(".bin")})
    copies = []
    for row in read(SCORING)["scoring"]:
        name = Path(row["path"]).name
        expected = next(x for x in read(ASSET_SPEC)["assets"] if Path(x["path"]).name == name)
        assert sized(row) == sized(expected) == sized(training_hashes[name]), name
        copies.append(checked_copy(ROOT / row["path"], WORK / "assets" / name, expected))
    assert len(copies) == 4
    assert pin(GUARDS) == committed[GUARDS.name]
    books4 = {row["id"]: row for row in read(WORKS4)["books"]}
    training = {4: [books4[key] for row in four["models"] for key in row["training"]], 5: five["training"]}
    books = read(SOURCE)["books"]
    plants = {tag: aliases(books[tag]) for tag in ("ENdev", "FIdev")}
    comparisons = []
    for tag, plant in plants.items():
        for order, works in training.items():
            for work in works:
                alias = aliases(work)
                common = {field: sorted(set(plant[field]) & set(alias[field])) for field in plant}
                comparisons.append(dict(plant=tag, order=order, work=work["id"], title=work["title"],
                                        aliases=alias, matches=common))
    overlaps = [row for row in comparisons if any(row["matches"].values())]
    return dict(code=code, freeze=pin(FREEZE), guards=pin(GUARDS), model_files=copies,
                provenance=[pin(p) for p in (ASSET_SPEC, SCORING, TRAIN4, WORKS4, TRAIN5, SOURCE)],
                plant_aliases=plants, comparisons=comparisons, overlaps=overlaps,
                proposal_only=bool(overlaps), rules=freeze["c1"])


def prepare():
    assert shutil.disk_usage(WORK).free >= 6 * GIB
    release = read(RELEASE / "STAGE1.json")
    old = read(PREV / "STAGE0.json")
    assert release["status"] == old["status"] == "PASS"
    masks = release["masks"]
    assert masks == old["masks"] == read(RETAINED / "pins/open_masks.json")
    write(WORK / "pins/open_masks.json", masks)
    inputs = {Path(row["path"]).name: row for row in old["splits"] if "/inputs/" in row["path"]}
    copies, splits, prefix_rows, replays = [], [], {}, []

    def retained(name):
        source = RETAINED / "inputs" / f"{name}.json"
        local = WORK / "inputs" / source.name
        copies.append(checked_copy(source, local, inputs[source.name]))
        return read(local)

    for language in ("en", "fi"):
        name = f"dev-{language}"
        tag = f"W4-29-{language.upper()}dev-floor"
        full = OPEN / f"{tag}.json"
        copies.append(checked_copy(full, WORK / "pins" / full.name, release["packets"][tag]))
        opened = read(WORK / "pins" / full.name)
        base = retained(name + "-899")
        shape(base)
        assert opened["ciphertext"] == base["ciphertext"] and opened["sites"] == base["sites"]
        assert opened["known_letter_masks"] == masks and not opened["copy_ties"] and opened["law"] == "W4"
        assert all(sum(x is not None for x in line) == cut
                   for line, cut in zip(base["crib"], masks["899"], strict=True))
        for rung in RUNGS[1:]:
            cuts = masks[str(rung)]
            assert sum(cuts) == rung
            packet = base | {"crib": mask(base["crib"], cuts)}
            assert sum(x is not None for line in packet["crib"] for x in line) == rung
            path = WORK / "inputs" / f"{name}-{rung}.json"
            write(path, packet)
            assert sized(pin(path)) == sized(inputs[path.name]), path
            seed = 1589000 + 2*rung + int(language == "fi")
            control = packet | {"ciphertext": shuffled(packet["ciphertext"], cuts, seed)}
            matched(packet, control, cuts)
            null = WORK / "inputs" / f"{name}-shuffle-{rung}.json"
            write(null, control)
            splits.append(dict(plant=pin(path), shuffle=pin(null), shuffle_seed=seed, cuts=cuts))

    for tag in ("1577-en-899", "1577-fi-899", "dev-fi-shuffle-899"):
        retained(tag)
    tag = "W4-29-FIdev-floor-shuffle"
    source = OPEN / f"{tag}.json"
    copies.append(checked_copy(source, WORK / "pins" / source.name, release["packets"][tag]))
    assert read(WORK / "pins" / source.name)["ciphertext"] == read(
        WORK / "inputs/dev-fi-shuffle-899.json")["ciphertext"]
    matched(read(WORK / "inputs/dev-fi-899.json"), read(WORK / "inputs/dev-fi-shuffle-899.json"), masks["899"])

    for tag in REPLAY + tuple(p + "-prefix" for p in PILOT):
        receipt = PREV / f"CERT_{tag}.json"
        frozen = read(receipt)
        mode = tag.rsplit("-", 1)[1]
        base_tag = tag.rsplit("-", 1)[0]
        packet = read(WORK / "inputs" / f"{base_tag}.json")
        if mode == "prefix":
            packet = prefix_packet(packet)
        assert pin(ROOT / frozen["packet"]["path"]) == frozen["packet"]
        assert packet == read(ROOT / frozen["packet"]["path"])
        raw = read(RETAINED / "outputs" / f"{tag}.json")
        assert raw["certificate"] == frozen["certificate"] and frozen["status"] == "SAT"
        assert replay(packet, frozen["certificate"], "W4") == 9
        target = WORK / "pins" / receipt.name
        copies.append(checked_copy(receipt, target, pin(receipt)))
        replays.append(dict(tag=tag, mode=mode, messages=9, certificate=pin(target)))
        if mode == "prefix":
            history = read(PREV / f"RUN_{tag}.json")
            prefix_rows[base_tag] = {k: history[k] for k in
                                     ("elapsed_awake_seconds", "cpu_seconds", "peak_rss_bytes", "status")}
    result = dict(copies=copies, splits=splits, masks=pin(WORK / "pins/open_masks.json"),
                  replay=replays, retained_prefix_runs=prefix_rows, c1=score_pins())
    checkpoint("STAGE0", status="PASS", **result)


def stage0():
    start = read(OUT / "START.json")
    checkpoint("STAGE0_START", status="RUNNING", limit_seconds=900)

    def expired(*_):
        raise TimeoutError("Stage 0 reached 900 awake seconds from the recorded start")

    signal.signal(signal.SIGALRM, expired)
    try:
        left = start["start_awake"] + 900 - awake()
        if left <= 0:
            expired()
        signal.setitimer(signal.ITIMER_REAL, left)
        prepare()
    except Exception as exc:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=repr(exc))
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    stage0()
