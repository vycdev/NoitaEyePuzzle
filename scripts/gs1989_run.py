"""Run the guarded support census on synthetic puzzle decks."""

import argparse
from datetime import datetime
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from mc1986_run import CS, OUT as ARCHIVE, SB, SU
from su1981_run import COMPILE

OUT = ROOT / "results/guardsupport_1989_20261128"
WORK = OUT / "generated"
HARD = 10800
ALLOWANCE = {0: 900, 1: 3600, 2: 4800, 3: HARD}


def clock():
    now = awake()
    return dict(utc=utc(), awake_clock=now, free_bytes=free_disk(),
                elapsed_awake=round(now - read(OUT / "START.json")["start_awake"], 3))


def checkpoint(name, status, **fields):
    row = dict(status=status, checkpoint=clock(), **fields)
    write(OUT / f"{name}.json", row)
    print(name, status, row["checkpoint"]["elapsed_awake"], flush=True)
    return row


def remaining(end):
    free_disk()
    left = end - awake()
    if left <= 0:
        raise TimeoutError("Stage awake deadline reached")
    return left


def begin(stage):
    name = f"STAGE{stage}_START"
    row = read(OUT / f"{name}.json")
    if row is None:
        origin = read(OUT / "START.json")["start_awake"]
        base = origin if stage == 0 else awake()
        row = checkpoint(name, "RUNNING", deadline_awake=min(base + ALLOWANCE[stage], origin + HARD))
    return row["deadline_awake"]


def native(args, end, **kwargs):
    return subprocess.run(list(map(str, args)), cwd=ROOT, check=True, timeout=remaining(end), **kwargs)


def patched_kernel(source, wrapper):
    anchor = "    void run() {\n"
    trailer = "int main(int argc, char** argv)"
    assert source.count(anchor) == source.count(trailer) == 1
    return source.replace(anchor, wrapper + anchor).split(trailer)[0]


def intake(start):
    import mc1986_census as old
    from cs1984_pilot import practice
    from sb1982_pilot import grade_branch
    from su1981_run import case_paths, command, development, grade, prepare

    if not (OUT / "START.json").exists():
        origin = awake() - (time.time() - datetime.fromisoformat(start).timestamp())
        write(OUT / "START.json", dict(utc=start, start_awake=origin, recorded_utc=utc(),
                                     initial_free_bytes=free_disk(), hard_awake_seconds=HARD,
                                     worker_limit=2))
    end = begin(0)
    bins, cases = {}, {}
    archive = read(ARCHIVE / "STAGE0.json")
    frozen = read(ARCHIVE / "FREEZE.json")
    files = {row["path"]: row for row in frozen["sources"]}
    sb_source = read(SB / "PILOT_FREEZE.json")["source"]
    files[sb_source["path"]] = sb_source
    try:
        for name in ("cs1984", "su1981", "sb1982", "mc1986"):
            tag = f"{name}-v1"
            binary = WORK / tag
            source = ROOT / verify(files[f"scripts/{name}_v1.cpp"])["path"]
            if name == "mc1986":
                cs = ROOT / files["scripts/cs1984_v1.cpp"]["path"]
                wrapper = ROOT / verify(files["scripts/mc1986_root.inc"])["path"]
                (WORK / "mc1986_root_kernel.inc").write_text(patched_kernel(cs.read_text(), wrapper.read_text()))
            native([*COMPILE, "-I", WORK, source, "-o", binary], end)
            expected = archive["binaries"].get(tag) or next(
                row for row in frozen["binaries"] if row["path"].endswith(tag))
            bins[tag] = verify(expected, binary)

        old.BINARY, old.READER = WORK / "mc1986-v1", WORK / "su1981-v1"
        old.native, old.remaining = native, remaining
        tag = "FI1-plant-K24-pattern"
        packet, _, _ = old.make_case("FI1", "plant", 24, "pattern")
        replay = old.Census(packet, WORK / "intake" / tag, end).run(1)
        reference = read(ARCHIVE / "PILOT_SEAL.json")["cases"][tag]
        assert replay["blocks"][0]["survivors"] == reference["blocks"][0]["survivors"] == 15
        assert replay["blocks"][0]["exact_count"]
        for field in ("input", "rank", "wire"):
            verify(reference[field], ROOT / replay[field]["path"])
        verify(reference["blocks"][0]["frontier"], ROOT / replay["blocks"][0]["frontier"]["path"])
        cases[tag] = replay

        _, truth, _ = practice("FI1", 24)
        for tag, solver in (("FI1-plant-pattern", "su1981-v1"), ("FI1-s12", "sb1982-v1")):
            supplied = solver == "su1981-v1"
            if supplied:
                spec = read(SU / "FREEZE.json")["inputs"][tag]
            else:
                spec = next(row for row in read(SB / "PILOT_FREEZE.json")["cases"] if row["tag"] == tag)
            paths = case_paths(WORK / "intake" / tag)
            restored = None
            if supplied and not all((ROOT / p["path"]).exists() for p in spec["pins"].values()):
                packet = next(packet for name, packet, _ in development() if name == tag)
                restored = prepare(WORK / "intake" / "restored-wire", packet)
            for field in ("input", "wire"):
                candidate = restored[field] if restored else None
                paths[field] = ROOT / verify(spec["pins"][field], candidate)["path"]
            with paths["errors"].open("w") as errors:
                native(command(WORK / solver, paths, spec.get("cap", spec.get("cpu_cap")), end, 1),
                       end, stderr=errors)
            witness = verify(archive["cases"][tag]["witness"], paths["keys"])
            result = (grade if supplied else grade_branch)(paths, truth)
            status = read(paths["receipt"])
            assert result["best"]["correct"] == 1027 and status["nodes"] == archive["cases"][tag]["nodes"]
            cases[tag] = dict(witness=witness, nodes=status["nodes"], cpu_seconds=status["cpu_seconds"],
                              correct=1027, reencrypted_messages=9, wire_regenerated=restored is not None)
    except Exception as error:
        checkpoint("STAGE0", "FAIL", cases=cases, binaries=bins, error=repr(error))
        raise
    checkpoint("STAGE0", "PASS", cases=cases, binaries=bins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("intake", "freeze", "pilot", "full", "fresh_plan", "fresh", "close"))
    parser.add_argument("--start")
    parser.add_argument("--commit")
    args = parser.parse_args()
    free_disk()
    environment(WORK / "cache")
    if args.action == "intake":
        intake(args.start)
    else:
        import gs1989_census

        getattr(gs1989_census, args.action)(args.commit)


if __name__ == "__main__":
    main()
