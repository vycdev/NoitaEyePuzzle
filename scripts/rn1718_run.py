"""Controller for the one-worker reset-name practice run."""
from datetime import datetime, timezone
from time import sleep
import sys

from ft1578_runtime import Child, GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

WORK = ROOT / "generated/rename57_1718"
OUT = ROOT / "results/rename57_1718_20261124"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
START = "2026-11-24T04:21:56+00:00"
LIMIT = 14400
OLD = ROOT / "results/handoff57_1715_20261124"
BASE = ROOT / "results/hidden57_1712_20261124"
OLD_EN = ("57-en0-960", "57-en1-960")
OLD_FI = ("57-fi0-960", "57-fi1-960")


def initialize():
    environment(TMP)
    interruptible()
    for path in (OUT, RUNS):
        path.mkdir(parents=True, exist_ok=True)
    if read(OUT / "START.json") is None:
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START, start_awake=awake()-elapsed,
                                     clock="CLOCK_UPTIME_RAW", hard_awake_seconds=LIMIT))


def hard_end():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def checkpoint(label, **fields):
    remaining = hard_end() - awake()
    receipt = dict(utc=utc(), awake_seconds=round(LIMIT-remaining, 3),
                   remaining_awake_seconds=round(remaining, 3), **fields)
    write(OUT / f"{label}.json", receipt)
    print(label, receipt["awake_seconds"], receipt.get("status"), flush=True)
    return receipt


def begin(stage, seconds, *, anchored=False):
    label = f"STAGE{stage}_START"
    prior = read(OUT / f"{label}.json")
    if prior is None:
        start = hard_end()-LIMIT if anchored else awake()
        prior = checkpoint(label, status="RUNNING", deadline_awake=min(start+seconds, hard_end()),
                           free_bytes=free_disk())
    free_disk()
    if awake() >= prior["deadline_awake"]:
        raise TimeoutError(f"Stage {stage} deadline")
    return prior["deadline_awake"]


def file_of(spec):
    return ROOT / verify(spec)["path"]


def pair_of(row):
    return tuple(file_of(row[field]) for field in ("packet", "root"))


def stage0():
    import hf1715_run as old
    from nj1606_common import decode, replay
    from ss1686_moves import prefix_hits

    end = begin(0, 900, anchored=True)
    old.verify_baseline()
    old.match_commit("1e391774d", OLD / "SEALED_DECISIONS.json")
    old.match_commit("b244e673a", OLD / "STAGE2.json")
    intake = read(BASE / "SEALED_INPUTS.json")
    decisions = read(OLD / "SEALED_DECISIONS.json")["cases"]
    grades = read(OLD / "STAGE2.json")["plants"]
    checks = {}
    for tag in OLD_EN:
        selection = decisions[tag]["selection"]
        proposal = read(file_of(selection["proposal"]))
        original = read(file_of(selection["original_proposal"]))
        truth = read(file_of(intake["commitments"][tag]))
        packet_path, _ = pair_of(intake["inputs"][tag])
        packet = read(packet_path)
        before, after = (prefix_hits(packet, guess) for guess in (original, proposal))
        names = sum(x == y for x, y in zip(proposal["q"], truth["q"], strict=True))
        row = grades[tag]
        assert (before, after, names) == (
            row["before_handoff_hits"], row["proposal_hits"], row["reset_names_right"])
        assert selection["prefix_hits"] == proposal["prefix_hits"] == after
        checks[tag] = dict(before=before, after=after, names=names, proposal=selection["proposal"])
    assert decode(packet, truth) == truth["plaintext"]
    known = replay(packet, truth, "L1249")
    assert awake() < end
    checkpoint("STAGE0", status="PASS", cases=checks, known_key_case=tag, known_key=known)


def output(label):
    return RUNS / f"{label}.json"


def launch(entry, args, label, cap, end):
    available = min(cap, end-awake())
    if available < 2:
        raise TimeoutError(label)
    if entry == "sp1710_worker.py":
        entry = "rn1718_worker.py"
    log = TMP / f"{label}.log"
    attempt = 1
    while log.exists():
        attempt += 1
        log = TMP / f"{label}-attempt{attempt}.log"
    worker = Child(entry, args, log, available)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.2)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | dict(label=label, entry=entry, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"],
              round(timing["awake_seconds"], 2), flush=True)
    return timing


def bind():
    import hf1715_run as old
    import sp1710_fresh as frozen
    import sp1710_run as historical

    caps = read(BASE / "FREEZE.json")["caps"]
    start_spec = BASE / "FREEZE.json"
    old.previous.bind(start_spec, proposal_cap=caps["proposal"], engine_cap=caps["engine"])
    old.launch = frozen.launch = historical.launch = launch
    old.output = frozen.output = historical.output = output
    return caps


def diagnose():
    import hf1715_run as old
    from hl1712_run import grade_case
    from sp1710_fresh import primary
    import sp1710_run as historical

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1, 4500)
    caps = bind()
    intake = read(BASE / "SEALED_INPUTS.json")
    archived = read(OLD / "SEALED_DECISIONS.json")["cases"]
    results = {}
    for tag in OLD_EN:
        packet, root = pair_of(intake["inputs"][tag])
        answer = file_of(intake["commitments"][tag])
        proposal = file_of(archived[tag]["selection"]["proposal"])
        soft = file_of(archived[tag]["selection"]["original_proposal"]).with_suffix(".npz")
        prepared = RUNS / f"{tag}-oracle"
        prepared.mkdir(exist_ok=True)
        raw = output(tag + ".oracle")
        args = (packet, root, proposal, answer, raw, prepared)
        timing = launch("rn1718_worker.py", ("diagnose", *args), f"oracle-{tag}-evidence", 15, end)
        assert historical.good(timing)
        row = results[tag] = read(raw) | dict(runs={})
        for fixed in ("names", "rows"):
            label = f"oracle-{tag}-{fixed}"
            path, masks = (prepared / f"{fixed}.{kind}.json" for kind in ("proposal", "root"))
            case = dict(primary=primary(label, (packet, masks), dict(proposal=pin(path)), end))
            if case["primary"]["status"] != "REPLAY" and fixed == "names":
                first = historical.make_first(read(path), soft, output(f"{label}.first"))
                case["repair"] = historical.run_proof(label, "repair", f"{label}.repair",
                                                       caps["repair"], end, pair=(packet, masks),
                                                       first=first)
            row["runs"][fixed] = dict(case=case, grade=grade_case(case, read(packet), read(answer)))
            checkpoint("ORACLE_PROGRESS", status="OPENED_ONLY", cases=results)
    checkpoint("DIAGNOSIS", status="OPENED_ONLY", cases=results)


def rename(tag, pair, selection, end):
    import sp1710_run as historical
    from rn1718_names import NAME_CAP, STARTS

    width = sum(x is not None for row in read(pair[0])["crib"] for x in row)
    before = selection["prefix_hits"]
    if before == width:
        return selection | dict(name_step=dict(status="FULL_PREFIX", before=before, after=before))
    chosen = file_of(selection["proposal"])
    raw = file_of(selection.get("original_proposal", selection["proposal"]))
    starts = [(chosen, raw, selection["index"])]
    others = sorted((row for row in selection["scores"]
                     if "loss" in row and row["index"] != selection["index"]),
                    key=lambda row: (-row["prefix_hits"], row["loss"], row["index"]))
    for row in others[:STARTS-1]:
        index = row["index"]
        path = raw.with_name(raw.name.rsplit(".start-", 1)[0] + f".start-{index:02d}.json")
        assert path.is_file() and path.with_suffix(".npz").is_file()
        starts.append((path, path, index))
    changed, receipt = output(f"{tag}.renamed"), output(f"{tag}.name-step")
    files = tuple(path for choice, soft, _ in starts for path in (choice, soft))
    timing = launch("rn1718_worker.py", ("rename", *pair, historical.ASSETS / "rank.dylib",
                    changed, receipt, *files), f"{tag}-rename", NAME_CAP, end)
    if not historical.good(timing):
        status = "TIME_CAP" if timing["watchdog"] == "time" else "ERROR"
        return selection | dict(name_step=dict(status=status, before=before, after=before, timing=timing))
    info = read(receipt)
    assert info["before"] == before and info["after"] == read(changed)["prefix_hits"]
    result = selection | dict(name_step=info | dict(timing=timing, receipt=pin(receipt),
                                                    starts=[dict(index=i, proposal=pin(choice),
                                                                 soft=pin(soft.with_suffix(".npz")))
                                                            for choice, soft, i in starts]))
    if info["status"] == "IMPROVED":
        _, soft, index = starts[info["best_arm"]]
        first = historical.make_first(read(changed), soft.with_suffix(".npz"),
                                      output(f"{tag}.renamed-first"), selected_start=index)
        result.update(index=index, proposal=pin(changed), first=pin(first), prefix_hits=info["after"],
                      pre_name_proposal=selection["proposal"])
    return result


def main(command):
    initialize()
    if command == "precheck":
        try:
            stage0()
        except Exception as exc:
            checkpoint("STAGE0", status="FAILED", reason=repr(exc))
            raise
    elif command == "diagnose":
        diagnose()
    elif command == "develop":
        from rn1718_develop import develop

        develop()
    elif command in ("preregister", "generate", "solve", "grade"):
        import rn1718_panel as panel

        getattr(panel, command)()
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(*sys.argv[1:])
