"""Pin the named open W4 practice inputs without reading their answers."""
from datetime import datetime
from pathlib import Path
import shutil
import sys

from cf1583_pins import cuts_of, matched, pin, shape
from cf1583_worker import prefix_packet
from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from lr1434_score import Model
from cl1466_engine import load_case

WORK = ROOT / "generated/cs1590"
OUT = ROOT / "results/cribsteer29_1590_20261122"
OLD = ROOT / "generated/cp1589"
OLD_REPORT = ROOT / "results/cribpool29_1589_20261122"
FIRST = ROOT / "results/cribfirst29_1583_20261122"
PREFIX_TAGS = ("dev-en-899", "1577-en-899", "dev-fi-shuffle-899")
POOL_TAGS = ("dev-en-899-pool", "dev-en-899-pool-plain", "1577-en-899-pool")
ENV = {name: "1" for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}
ENV.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONDONTWRITEBYTECODE="1",
           PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"),
           CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=12600-elapsed, **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), round(elapsed, 2), flush=True)
    return row


def verify(path, spec):
    current = pin(path)
    assert (current["bytes"], current["sha256"]) == (spec["bytes"], spec["sha256"]), path
    return current


def copy(path, target, spec):
    verify(path, spec)
    shutil.copyfile(path, target)
    return verify(target, spec)


def by_name(rows):
    return {Path(row["path"]).name: row for row in rows}


def prepare():
    assert shutil.disk_usage(WORK).free >= 6*GIB
    prior = read(OLD_REPORT / "STAGE0.json")
    assert prior["status"] == "PASS" and not prior["c1"]["proposal_only"]
    old_files = by_name([row["local"] for row in prior["copies"]])
    inputs, prefixes, pools = [], {}, {}
    mask_file = WORK / "pins/open_masks.json"
    verify(OLD / "pins/open_masks.json", prior["masks"])
    masks = read(OLD / "pins/open_masks.json")
    inputs.append(copy(OLD / "pins/open_masks.json", mask_file, prior["masks"]))
    for tag in (*PREFIX_TAGS, "dev-fi-899"):
        path = WORK / "inputs" / f"{tag}.json"
        inputs.append(copy(OLD / "inputs" / path.name, path, old_files[path.name]))
        packet = read(path)
        shape(packet)
        assert cuts_of(packet["crib"]) == masks["899"]
        if tag in PREFIX_TAGS:
            name = f"CERT_{tag}-prefix.json"
            target = WORK / "pins" / name
            spec = copy(OLD / "pins" / name, target, old_files[name])
            assert pin(FIRST / name)["sha256"] == spec["sha256"]
            key = read(target)["certificate"]
            prefixes[tag] = dict(file=spec, messages=replay(prefix_packet(packet), key, "W4"))
            assert prefixes[tag]["messages"] == 9
    matched(read(WORK / "inputs/dev-fi-899.json"), read(WORK / "inputs/dev-fi-shuffle-899.json"),
            masks["899"])
    for split in prior["splits"]:
        if split["cuts"] not in (masks["770"], masks["640"]):
            continue
        paths = []
        for kind in ("plant", "shuffle"):
            source = ROOT / split[kind]["path"]
            target = WORK / "inputs" / source.name
            inputs.append(copy(source, target, split[kind]))
            paths.append(read(target))
        matched(*paths, split["cuts"])

    old_model_files = by_name([row["local"] for row in prior["c1"]["model_files"]])
    step1498 = ROOT / "results/fresh25_1498_20261120/STAGE0.json"
    step1520 = ROOT / "results/known718_1520_20261120/STAGE0.json"
    step1370 = ROOT / "results/lmbest_1370_20261117/S_FREEZE.json"
    ref1498 = by_name(read(step1498)["score_tables"])
    recipe = by_name(read(step1520)["commitments"])["FREEZE.json"]
    freeze = ROOT / recipe["path"]
    verify(freeze, recipe)
    verify(freeze, prior["c1"]["freeze"])
    ref1520 = by_name(read(freeze)["deps"] + read(freeze)["sources"])
    # The selector's freeze pins model input metadata, whose table entries are
    # also independently listed in the 1498 and 1370 receipts.
    control = ROOT / "results/known25_1493_20261120/CONTROL_INPUTS.json"
    verify(control, next(row for row in prior["c1"]["provenance"] if row["path"] == str(control.relative_to(ROOT))))
    score_spec = by_name(read(control)["assets"])
    ref1370 = by_name(read(step1370)["tables"])
    model_files = []
    for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"):
        source = OLD / "assets" / name
        for spec in (ref1498[name], score_spec[name], old_model_files[name]):
            verify(source, spec)
        if name in ref1520:
            verify(source, ref1520[name])
        if name.startswith("S_"):
            verify(source, ref1370[name])
        model_files.append(copy(source, WORK / "assets" / name, old_model_files[name]))
    for spec in [*prior["c1"]["code"], prior["c1"]["guards"]]:
        current = ROOT / spec["path"]
        verify(current, spec)
        verify(current, ref1520[current.name])

    certified = {}
    for label in POOL_TAGS:
        tag = "1577-en-899" if label.startswith("1577") else "dev-en-899"
        packet_path = WORK / "inputs" / f"{tag}.json"
        packet, case = read(packet_path), load_case(packet_path)
        case.lm, case.source_model = (WORK / "assets" / name for name in ("lm_en.bin", "S_en.bin"))
        model = Model(case)
        seal = read(OLD_REPORT / f"SEAL_{label}.json")
        scores = {row["rank"]: row for row in seal["scores"]}
        pool_path = WORK / "pins" / f"{label}.json"
        spec = copy(ROOT / seal["pool"]["path"], pool_path, seal["pool"])
        records = read(pool_path)["certificates"]
        certified[label] = records
        for record in records:
            key = record["certificate"]
            assert replay(packet, key, "W4") == 9
            row = scores[record["rank"]]
            assert model.score(key["plaintext"]) == row["S"]
            assert model.score(key["plaintext"], 4) == row["old4"]
        assert len(records) == seal["pool_size"]
        pools[label] = dict(file=spec, keys=len(records), replayed_messages=9*len(records))

    forced_file = OLD_REPORT / "FORCED.json"
    forced = read(forced_file)
    run_path = ROOT / forced["run"]["path"]
    verify(run_path, forced["run"])
    raw_spec = read(run_path)["output"]
    forced_raw = WORK / "pins/forced_1589.json"
    copy(ROOT / raw_spec["path"], forced_raw, raw_spec)
    audit = read(forced_raw)
    assert forced["status"] == audit["status"] == "RESOLVED"
    assert [len(audit[field]) for field in ("forced", "ambiguous", "unresolved")] == [72, 56, 0]
    packet = read(WORK / "inputs/dev-en-899.json")
    hidden = {(m, t) for m, row in enumerate(packet["crib"]) for t, letter in enumerate(row) if letter is None}
    fixed, varying = (set(map(tuple, audit[field])) for field in ("forced", "ambiguous"))
    assert fixed.isdisjoint(varying) and fixed | varying == hidden
    anchors = [r["certificate"] for label in POOL_TAGS[:2] for r in certified[label]]
    anchors += audit["witnesses"]
    extra = []
    for mode in ("completion", "second"):
        name = f"CERT_dev-en-899-{mode}.json"
        source = OLD / "pins" / name
        extra.append(verify(source, old_files[name]))
        anchors.append(read(source)["certificate"])
    for key in anchors:
        assert replay(packet, key, "W4") == 9
    reference = anchors[0]["plaintext"]
    assert all(all(key["plaintext"][m][t] == reference[m][t] for m,t in fixed) for key in anchors)
    assert all(any(key["plaintext"][m][t] != reference[m][t] for key in anchors)
               for m,t in varying)
    # The forced values follow from the proved agreement plus one replayed witness.
    fixed_path = WORK / "pins/dev-en-forced-values.json"
    write(fixed_path, [[m, t, reference[m][t]] for m, t in sorted(fixed)])
    return dict(inputs=inputs, replays=prefixes, pools=pools, forced=pin(forced_file),
                forced_raw=pin(forced_raw), forced_values=pin(fixed_path), ambiguity_witnesses=extra,
                scores=model_files, references=[pin(p) for p in (step1498, step1520, step1370, freeze, control)])


def main():
    stamp = sys.argv[1]
    elapsed = max(0.0, (datetime.fromisoformat(utc()) - datetime.fromisoformat(stamp)).total_seconds())
    write(OUT / "START.json", dict(start_utc=stamp, start_awake=awake()-elapsed, hard_awake_seconds=12600))
    checkpoint("STAGE0_START", status="RUNNING", cap_seconds=1200)
    try:
        result = prepare()
        assert read(OUT / "START.json")["start_awake"] + 1200 > awake()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", **result)


if __name__ == "__main__":
    main()
