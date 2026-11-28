"""Check the cube partition against finite and archived synthetic witnesses."""
from pathlib import Path
from random import Random
import sys
import time

from jc1962_cases import absent_letters, replay, replay_class
from jl1966_cases import at_zero
from jl1966_model import next_key
from lc2045_cubes import cube_model, key_parts, split
from lc2045_runtime import Child, LANE1, OUT, SB, WORK
from lc2045_runtime import check, checkpoint, init, install_interrupts, pin, read, verify, write
from sb2005_oracle import LAYOUTS, cnf_keys, fingerprint, independent_decode, toy
from sb2005_model import BoundJoin


def toys(output, seed):
    counts = []
    redundant = 0
    for index, layout in enumerate(LAYOUTS * 2 + (LAYOUTS[-1],)):
        case, _ = toy(seed + index, layout)
        if index == 2 * len(LAYOUTS):
            case["prefixes"][1][0] = 1
        reference, _ = cnf_keys(case, BoundJoin)
        absent = absent_letters(case)
        actual = {}
        token, bands = split(case)
        for band in bands:
            with cube_model(case, "second", token, band) as (model, proved):
                redundant += proved
                while (key := next_key(model)) is not None:
                    q, sites, move = key_parts(key)
                    assert sites[token] in band
                    assert independent_decode(case, q, sites, move) == key["plaintext"]
                    assert replay(case, key) == len(case["ciphertext"])
                    identifier = fingerprint(q, sites, move)
                    assert identifier not in actual
                    actual[identifier] = replay_class(key["plaintext"], absent)
                    model.block_joint_key(q, move, sites)
        assert reference == actual
        counts.append(dict(seed=seed + index, keys=len(actual), classes=len(set(actual.values())),
                           cubes=len(bands)))
    assert any(row["keys"] > row["classes"] > 1 for row in counts)
    assert redundant > 0
    write(output, dict(cases=counts, redundant_guards_in_toys=redundant, totals={field: sum(row[field] for row in counts)
                                             for field in ("keys", "classes", "cubes")}))


def launch(packet, work, budget=540, stop_at_key=True):
    work.mkdir(parents=True, exist_ok=True)
    return Child("lc2045_worker.py", (packet, work, budget, int(stop_at_key)),
                 work / "worker.log", int(budget) + 2)


def run_selected(root, cases):
    pending = {}
    try:
        for tag, packet in cases.items():
            pending[tag] = launch(packet, root / tag)
        receipts = {}
        while len(receipts) < len(pending):
            check()
            for tag, child in pending.items():
                if tag not in receipts and (result := child.poll()) is not None:
                    assert result["returncode"] == 0, (tag, result, child.log)
                    receipts[tag] = result
            time.sleep(.25)
        return receipts
    finally:
        for child in pending.values():
            if child.outcome is None:
                child.poll(kill=True)


def found(work):
    rows = [read(path) for path in sorted(work.glob("cube-*.json"))]
    matches = [row for row in rows if row["status"] == "KEY"]
    assert len(matches) == 1, (work, [(row["rank"], row["status"]) for row in rows])
    return matches[0], rows


def archive(root):
    archived = read(LANE1 / SB / "STAGE2.json")["cases"]
    cases, originals, reference = {}, {}, {}
    # Prefer the two fastest archived original starts for this correctness check.
    for tag in ("FI1", "FI2", "EN1", "EN2"):
        row = archived[f"js2005-v1/{tag}"]
        assert row["first_key_cpu_seconds"] < 100
        paths = [LANE1 / row[k]["path"] for k in ("input", "witnesses")]
        originals[tag] = [verify(row[k], path) for k, path in
                          zip(("input", "witnesses"), paths, strict=True)]
        packet, keys = map(read, paths)
        key = keys[0]
        assert replay(at_zero(packet), key) == 9
        cases[tag] = root / f"{tag}.json"
        write(cases[tag], packet)
        reference[tag] = key
    return cases, originals, reference


def restart_check(packet, baseline_dir, restart_dir):
    # A dead controller can leave an in-flight cube unfinished. Close the
    # worker with SIGKILL only after it journals the next cube's launch.
    child = launch(packet, restart_dir, stop_at_key=False)
    try:
        while True:
            check()
            progress = read(restart_dir / "PROGRESS.json") or {}
            closed, active = progress.get("closed_ranks", []), progress.get("active_rank")
            if closed and active is not None:
                break
            assert child.poll() is None, child.outcome
            time.sleep(.05)
        killed = child.poll(kill=True)
    finally:
        if child.outcome is None:
            child.poll(kill=True)
    assert killed["returncode"] == -9
    before = {rank: pin(restart_dir / f"cube-{rank:02d}.json")
              for rank in progress["closed_ranks"]}
    attempts = {rank: read(restart_dir / f"attempts-{rank:02d}.json") for rank in before}
    resumed = launch(packet, restart_dir, stop_at_key=False).wait()
    assert resumed["returncode"] == 0
    for rank in before:
        verify(before[rank])
        assert read(restart_dir / f"attempts-{rank:02d}.json") == attempts[rank]
    resumed_key = found(restart_dir)[0]
    baseline_key = found(baseline_dir)[0]
    assert resumed_key["rank"] == baseline_key["rank"]
    assert resumed_key["witness"] == baseline_key["witness"]
    active_attempts = len(read(restart_dir / f"attempts-{active:02d}.json"))
    assert active_attempts == 2 or active in before
    return dict(killed=killed, resumed=resumed, closed_ranks_unchanged=list(before),
                interrupted_rank=active, interrupted_rank_attempts=active_attempts,
                repeated_closed_cubes=0, identical_key_and_text=True,
                final_ranks=[path.name for path in sorted(restart_dir.glob("cube-*.json"))])


def compare_full_restart():
    init()
    check()
    corrected = WORK / "correctness-v2"
    root = corrected / "baseline-full"
    if not (root / "PROCESS.json").exists():
        child = launch(corrected / "FI1.json", root, stop_at_key=False)
        outcome = child.wait()
        assert outcome["returncode"] == 0
        write(root / "PROCESS.json", outcome)
    baseline, resumed = [found(folder)[1] for folder in (root, corrected / "restart")]
    def results(rows):
        return [(r["rank"], r["status"], r["witness"]) for r in rows]
    assert results(baseline) == results(resumed) and len(baseline) == 8
    checkpoint("STAGE1_RESTART_FULL", "PASS", final_cube_results_identical=True,
               baseline_process=read(root / "PROCESS.json"),
               final_statuses=[r["status"] for r in baseline])


def main():
    init()
    install_interrupts()
    check()
    checkpoint("STAGE1_START", "RUNNING")
    root = WORK / "correctness-v2"
    root.mkdir(exist_ok=True)
    toy_receipt = root / "TOYS.json"
    child = Child("lc2045_check.py", ("toys", toy_receipt, 2045200), root / "toy.log", 90)
    toy_process = child.wait()
    assert toy_process["returncode"] == 0, (toy_process, child.log)
    checkpoint("STAGE1_TOYS", "PASS", **read(toy_receipt), process=toy_process)
    packets, sources, expected = archive(root)
    matched, records = [], {}
    for cohort in (("FI1", "FI2"), ("EN1", "EN2")):
        results = run_selected(root, {tag: packets[tag] for tag in cohort})
        for tag in cohort:
            work = root / tag
            try:
                candidate, cubes = found(work)
            except AssertionError:
                records[tag] = dict(archive=sources[tag], process=results[tag], exact_key=False,
                                    cubes=[(r["rank"], r["status"], r["cpu_seconds"]) for r in
                                           map(read, sorted(work.glob("cube-*.json")))])
                continue
            expected_parts = key_parts(expected[tag])
            got = key_parts(candidate["witness"])
            record = dict(archive=sources[tag], process=results[tag], exact_key=got == expected_parts,
                          same_deck=got[0] == expected_parts[0], same_move=got[2] == expected_parts[2],
                          reader_sites_equal=sum(a == b for a, b in zip(got[1], expected_parts[1], strict=True)),
                          reader_sites_total=len(got[1]),
                          same_text=candidate["witness"]["plaintext"] == expected[tag]["plaintext"],
                          rank=candidate["rank"], bodies=9,
                          cubes=[(r["rank"], r["status"], r["cpu_seconds"]) for r in cubes])
            record["winning_guard_proved_redundant"] = candidate.get("complement_refuted", False)
            records[tag] = record
            if record["exact_key"]:
                matched.append(tag)
        checkpoint("STAGE1_ARCHIVE", "CHECKING", archived=records, exact=matched)
        if len(matched) >= 2:
            break
    if len(matched) < 2:
        checkpoint("STAGE1", "FAIL", archived=records, archived_exact=matched,
                   reason="The corrected cube split did not recover two raw archived keys")
        raise AssertionError("The corrected cube split failed the archived key identity test")
    result = restart_check(packets[matched[0]], root / matched[0], root / "restart")
    checkpoint("STAGE1", "PASS", archived=records, archived_exact=matched, restart=result,
               toys=pin(root / "TOYS.json"), initial_attempt=pin(OUT / "STAGE1_INITIAL_ARCHIVE.json"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "toys":
        from lc2045_runtime import BUILD
        import mf1956_worker as guard

        guard.WORK = BUILD
        guard.check_limit()
        toys(Path(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1:] == ["restart-audit"]:
        compare_full_restart()
    else:
        main()
