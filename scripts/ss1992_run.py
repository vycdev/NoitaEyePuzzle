"""Run the frozen synthetic Separator16 opening-space checks for step 1992."""

from argparse import ArgumentParser
from datetime import datetime, timezone
import os
import shutil
import subprocess

from bc1958_run import command, wire, zero_ranks
from cc1976_run import check_witness
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/spaces12_1992_20261128"
WORK = OUT / "generated"
OLD = ROOT / "results/cribcontent_1976_20261128"
BINARY = WORK / "cc1992-v1"
HARD = 3 * 3600
CAP = 1200
RESERVE = 120


def clock():
    now = awake()
    return dict(utc=utc(), awake=now, elapsed_awake=now - read(OUT / "START.json")["awake"],
                free_bytes=free_disk())


def begin(stage, cap=None):
    stamp = clock()
    end = read(OUT / "START.json")["awake"] + HARD - RESERVE
    if cap is not None:
        end = min(end, read(OUT / "START.json")["awake"] + cap)
    stamp["deadline_awake"] = end
    if stamp["awake"] >= end:
        raise TimeoutError(f"{stage} awake deadline")
    write(OUT / f"{stage}_START.json", stamp)
    return end


def checkpoint(stage, **data):
    write(OUT / f"{stage}.json", dict(data, checkpoint=clock()))
    print(f"{utc()} {stage} {data['status']}", flush=True)


def archived(group, tag):
    receipt = read(OLD / f"{group}.json")["cases"][tag]
    paths = {role: ROOT / verify(receipt["pins"][role])["path"] for role in ("input", "wire")}
    return receipt, paths


def prepare(group, tag, case, original=None):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    paths = {role: folder / name for role, name in
             dict(input="input.json", wire="input.txt", keys="keys.jsonl",
                  receipt="status.json", progress="progress.jsonl", errors="stderr.txt",
                  pairs="pairs.txt").items()}
    if original is None:
        write(paths["input"], case)
        wire(paths["wire"], case, zero_ranks(case))
    else:
        for role in ("input", "wire"):
            shutil.copyfile(original[role], paths[role])
    return paths


def launch(paths, cap, end, pairs=False):
    free_disk()
    env = dict(os.environ)
    if pairs:
        env["SS1992_PAIR_TABLE"] = str(paths["pairs"])
    else:
        env.pop("SS1992_PAIR_TABLE", None)
    with paths["errors"].open("w") as errors:
        return subprocess.Popen(command(BINARY, paths, cap, end), cwd=ROOT, env=env, stderr=errors)


def execute(paths, cap, end, pairs=False):
    with launch(paths, cap, end, pairs) as child:
        try:
            result = child.wait(timeout=max(1, end - awake() + 5))
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            raise
        if result:
            raise RuntimeError(paths["errors"].read_text())
    return read(paths["receipt"])


def intake(started_utc):
    if not (OUT / "START.json").exists():
        started = datetime.fromisoformat(started_utc) if started_utc else datetime.now(timezone.utc)
        now = awake()
        elapsed = max(0, (datetime.now(timezone.utc) - started).total_seconds())
        write(OUT / "START.json", dict(utc=started.isoformat(), recorded_utc=utc(), awake=now - elapsed,
                   hard_awake_seconds=HARD, free_bytes=free_disk()))
    end = begin("STAGE0", 1200)
    expected = read(OLD / "FREEZE.json")["executable"]
    binary = WORK / "cc1976-v1"
    shutil.copyfile(ROOT / verify(expected)["path"], binary)
    binary.chmod(0o755)
    verify(expected, binary)
    receipt, paths = archived("K18", "EN1")
    paths.update({role: WORK / f"intake-{role}" for role in ("keys", "receipt", "progress")})
    subprocess.run(command(binary, paths, CAP, end), check=True, timeout=end - awake())
    status = read(paths["receipt"])
    if not status["exhausted"] or status["mechanical_keys"] != 1:
        raise ValueError("K18 EN1 did not reproduce the single exhausted key")
    verify(receipt["pins"]["keys"], paths["keys"])
    key = read(paths["keys"])
    check_witness(read(paths["input"]), key, set())
    checkpoint("STAGE0", status="PASS", archived_binary=pin(binary), witness=pin(paths["keys"]),
               messages_reencrypted=len(key["plaintext"]), cpu_seconds=status["cpu_seconds"],
               nodes=status["nodes"])


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("stage", choices=["intake"])
    parser.add_argument("--started-utc")
    args = parser.parse_args()
    environment(WORK / "tmp")
    intake(args.started_utc)
