"""Stage step 1694's exact puzzle inputs in lane 3 and freeze the job wrapper."""

from pathlib import Path
import shutil
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/wholetextlong_1700"
INPUTS = WORK / "inputs"
RECEIPTS = ROOT / "results/wholetextlong_1700_20261123"
ARCHIVE = "4bdafecc6"
ARCHIVE_RESULTS = Path("results/wholetext57_1694_20261123")
ARCHIVE_ASSETS = ROOT.with_name("NoitaEyePuzzle") / "generated/wholetext57_1694"
LOCAL_LONG = Path("results/fulltextlong_1578_20261122")
PLANTS = ("43-en-full", "57-fi-full", "57-en-full")
NULL = "57-fi-null"


def git_bytes(path):
    return subprocess.check_output(["git", "show", f"{ARCHIVE}:{path}"], cwd=ROOT)


def save_archived_code(path, spec=None):
    data = git_bytes(path)
    if (ROOT / path).read_bytes() != data:
        raise ValueError(f"Working source differs from step 1694: {path}")
    dst = INPUTS / path
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    if spec:
        verify(spec, dst)
    return pin(dst)


def checkpoint(stage, **fields):
    start = read(WORK / "START.json")
    elapsed = awake() - start["start_awake"]
    left = start["hard_awake_seconds"] - elapsed
    if left <= 0:
        raise TimeoutError(f"Step 1700 awake limit reached before {stage}")
    record = dict(utc=utc(), awake_seconds=elapsed, remaining_awake_seconds=left,
                  free_disk_bytes=free_disk(), **fields)
    write(RECEIPTS / f"{stage}.json", record)
    return record


def stage_inputs():
    import json
    import numpy as np
    import scipy
    import pysolvers
    import wt1694_solver as engine

    checkpoint("STAGE0_START", status="RUNNING", **read(WORK / "START.json"))
    archive = {}
    for name in ("FREEZE", "RETENTION"):
        path = ARCHIVE_RESULTS / f"{name}.json"
        data = git_bytes(path)
        if data != (ROOT / path).read_bytes():
            raise ValueError(f"Working archive differs from step 1694: {path}")
        archive[name] = json.loads(data)
    frozen, retention = archive["FREEZE"], archive["RETENTION"]
    archived_ranked = {}
    for label in ("43-en-full", "57-fi-full", NULL):
        path = ARCHIVE_RESULTS / f"SEAL_{label}_ranked.json"
        data = git_bytes(path)
        assert data == (ROOT / path).read_bytes()
        snapshot = json.loads(data)["snapshot"]
        archived_ranked[label] = {field: snapshot[field] for field in (
            "base_cnf", "restricted_cnf", "initial_pins", "ranked_prefix_hits")} | {
                "seal": pin(ROOT / path)}
    retained = {Path(f["path"]).relative_to("generated/wholetext57_1694"): f
                for group in retention["retained"] for f in group["files"]}
    assert (np.__version__, scipy.__version__, sys.version.split()[0]) == (
        frozen["numpy"], frozen["scipy"], frozen["python"])
    native = verify(frozen["native_sat"], Path(pysolvers.__file__))
    code_specs = {Path(f["path"]): f for f in frozen["inputs"]["source_code"] + frozen["code"]
                  if f["path"].startswith("scripts/")}
    live_modules = {Path(module.__file__).resolve().relative_to(ROOT)
                    for module in tuple(sys.modules.values())
                    if getattr(module, "__file__", None)
                    and Path(module.__file__).resolve().is_relative_to(ROOT / "scripts")}
    sources = [save_archived_code(path, code_specs.get(path))
               for path in sorted((code_specs.keys() | live_modules) - {Path(__file__).relative_to(ROOT)})]
    assets = []

    def stage(rel, freeze_spec=None):
        rel = Path(rel)
        spec = retained[rel]
        if freeze_spec is not None:
            assert spec == freeze_spec, rel
        src, dst = ARCHIVE_ASSETS / rel, INPUTS / rel
        verify(spec, src)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        assets.append(verify(spec, dst))
        return dst

    stage("rank.dylib", frozen["native_rank"])
    local = read(ROOT / LOCAL_LONG / "INPUTS.json")["units"]
    known = {}
    for label in (*PLANTS, NULL):
        specs = frozen["inputs"]["units"][label]
        paths = {field: stage(Path(spec["path"]).relative_to("generated/wholetext57_1694"), spec)
                 for field, spec in specs.items()}
        packet = read(paths["packet"])
        root = read(paths["root"])
        assert len(packet["ciphertext"]) == 9 and sum(map(len, packet["ciphertext"])) == 1027
        assert packet["sites"] == [packet["n"] * x // packet["a"] for x in range(packet["a"])]
        assert packet["n"] == int(label[:2]) and packet["a"] == 27
        assert packet["names"] == [] and packet["moves"] == [[0, list(range(packet["n"]))]]
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        if label != "57-en-full":
            stage(f"run/{label}.soft.npz")
        if label == NULL:
            assert [body.index(None) for body in packet["crib"]] == frozen["regenerate_suffix"]["cuts"]
            assert specs["root"]["sha256"] == frozen["regenerate_suffix"]["generated_root_sha256"]
            from collections import Counter
            plant = read(INPUTS / "inputs/57-fi-full.json")
            cuts = frozen["regenerate_suffix"]["cuts"]
            changed = 0
            for a, b, cut in zip(plant["ciphertext"], packet["ciphertext"], cuts, strict=True):
                assert a[:cut] == b[:cut] and Counter(a[cut:]) == Counter(b[cut:])
                changed += sum(x != y for x, y in zip(a, b, strict=True))
            assert changed == 112
            known[label] = dict(packet=pin(paths["packet"]), root=pin(paths["root"]),
                                retained_letters=sum(cuts), changed_suffix_cells=changed)
            continue
        for spec in local[label].values():
            verify(spec)
        assert all(local[label][key]["sha256"] == specs[key]["sha256"] for key in specs)
        control = label.removesuffix("-full")
        check = frozen["inputs"]["controls"][control]
        stage(f"inputs/{control}.keyed-pin.json", check)
        verify(check, ROOT / f"generated/ft1578/pins/{control}.json")
        case, truth = engine.stock.load_case(paths["packet"]), read(paths["answer"])
        assert len(engine.stock.replay(case.packet(), truth)) == 1027
        assert truth["plaintext"] == case.crib
        known[label] = dict(messages_replayed=9, letters_replayed=1027,
                            names=len(truth["q"]), moves=len(truth["T"]))
    return checkpoint("STAGE0", status="PASS", archive_commit=ARCHIVE, checks=known,
                      assets=assets, sources=sources, native_sat=native,
                      archive_receipts={name: pin(ROOT / ARCHIVE_RESULTS / f"{name}.json")
                                        for name in archive},
                      initial_cnf={c: frozen["inputs"]["initial_cnf"][c] for c in PLANTS}
                                  | {NULL: archived_ranked[NULL]["base_cnf"]},
                      archived_ranked=archived_ranked,
                      runtime={"numpy": np.__version__, "scipy": scipy.__version__,
                               "python": sys.version.split()[0]})


if __name__ == "__main__":
    environment(WORK / "tmp")
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    if not (WORK / ".gitignore").exists():
        (WORK / ".gitignore").write_text("*\n")
    if not (WORK / "START.json").exists():
        write(WORK / "START.json", dict(start_utc=utc(), start_awake=awake(),
                                      hard_awake_seconds=3 * 3600))
    stage_inputs()
