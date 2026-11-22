"""Input pins and staged controller for the W4 reset-prefix puzzle."""
import argparse
import json
import shutil
from random import Random
import subprocess

from fm1577_common import ROOT, draw_row, encrypt, read, replay, write
from pr1597_runtime import OUT, RESERVE, WORK, available, checkpoint, left, pin, run, setup
from pr1597_prefix import MAP_CAP, PILOT_SECONDS, TEST_SEED
from rc1596_run import EXPECTED, LEAN, PACKETS, ROT
from rf1594_domains import canonical

CORE_RUN = ROOT / "results/readercore29_1596_20261122"
BLOCKS = CORE_RUN / "BLOCKS_pilot-fi0.jsonl"


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=shutil.disk_usage(WORK).free,
               free_plus_inactive_bytes=available())
    try:
        lean = read(LEAN / "FREEZE.json")
        old = read(CORE_RUN / "STAGE0.json")
        rotation = read(ROT / "STAGE0.json")
        for name, path in PACKETS.items():
            assert pin(path) == lean["packets"][name]
            packet = read(path)
            assert (packet["n"], packet["a"], packet["sites"], packet["moves"], packet["names"]) == (29, 27, None, [], [])
            assert len(packet["crib"]) == 9 and sum(map(len, packet["crib"])) == 1027
        fi0, shuffle = (read(PACKETS[name]) for name in ("fi0", "shuffle"))
        changes = sum(x != y for body, shuffled in zip(fi0["ciphertext"], shuffle["ciphertext"], strict=True)
                      for x, y in zip(body, shuffled, strict=True))
        shuffle_pin = pin(PACKETS["shuffle"])
        assert shuffle_pin == rotation["shuffle"] == old["shuffle"]
        assert changes == rotation["suffix_changes"] == old["suffix_changes"] == 114

        certificates = []
        for row in old["certificates"]:
            item = row["certificate"]
            path = ROOT / item["path"]
            assert pin(path) == item
            packet, key = read(PACKETS[row["plant"]]), read(path)
            assert replay(packet | {"sites": key["readers"]}, key, "W4") == 9
            normalized = canonical(packet, key)
            assert replay(packet | {"sites": normalized["readers"]}, normalized, "W4") == 9
            certificates.append(row)
        assert len(certificates) == 8
        # Step 1596 itself had no SAT certificate. Its receipt pins the eight above.
        assert read(CORE_RUN / "PILOT_FI0.json")["result"]["core_blocks"] == pin(BLOCKS)
        blocks = [json.loads(line) for line in BLOCKS.read_text().splitlines()]
        assert len(blocks) == 509
        sample = [blocks[j * (len(blocks)-1) // 19] for j in range(20)]
        sample_file = WORK / "sample-cores.json"
        write(sample_file, sample)
        checked = run("verify-pins", "verify", 600, PACKETS["fi0"], sample_file)
        assert checked["status"] == "PASS", checked
        solver = checked["worker"]
        assert solver["formula"] == EXPECTED == read(ROT / "STAGE2_R0.json")["result"]["solver"]["search_cnf"]
        assert solver["topology"]["exact_return_endpoints"] == 122
        assert len(solver["cores"]) == 20 and all(row["answer"] == "UNSAT" for row in solver["cores"])
    except (AssertionError, IndexError, KeyError, OSError, ValueError) as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        return 1
    checkpoint("STAGE0", status="PASS", certificates=certificates, suffix_changes=changes, shuffle=shuffle_pin,
               predecessor_clauses=pin(BLOCKS), verification=checked)
    return 0


PANEL = ("fi0", "fi1", "en0", "en1")
PLANT_CAP = 1_800
BLOCK_CAP = 600
SHUFFLE_CAP = 300
RANDOM_CAP = 900
CONTROL_CAP = 300
TRUTHS = {name: ROOT / "generated/wr1580/answers" / f"{name}.json" for name in PANEL}


def true_control(tag, path, truth_path, cap=CONTROL_CAP):
    packet, key = read(path), read(truth_path)
    assert replay(packet | {"sites": key["readers"]}, key, "W4") == 9
    key = canonical(packet, key)
    canonical_path = WORK / f"{tag}-canonical.json"
    write(canonical_path, key)
    return run(tag, "supplied", cap, path, canonical_path)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    toys = run("exhaustive-toys", "toys", 300)
    controls = {}
    status = toys["status"]
    if status == "PASS":
        for name in PANEL:
            controls[name] = true_control(f"truth-{name}", PACKETS[name], TRUTHS[name])
            status = controls[name]["status"]
            if status != "PASS":
                break
            assert controls[name]["worker"]["checked_through"] == max(map(len, read(PACKETS[name])["crib"]))
    checkpoint("STAGE1", status=status, toys=toys, supplied_controls=controls)
    return 0 if status == "PASS" else 1


def tracked_sources():
    owned = sorted((ROOT / "scripts").glob("pr1597_*.py"))
    inherited = [ROOT / "scripts" / name for name in (
        "rc1596_loop.py", "rc1596_run.py", "rf1594_domains.py", "lf1591_worker.py",
        "lf1591_paths.py", "fr1587_free.py", "fm1577_common.py", "fm1577_worker.py",
        "ck1571_transport.py", "cg1426_pool.py", "sc1409_sat.py", "sc1409_replay_sat.py",
        "wr1580_runtime.py", "rf1594_runtime.py",
    )]
    return owned + inherited


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    checkpoint("FREEZE", status="SEALED", plan=pin(OUT / "PLAN.md"),
               sources=[pin(path) for path in tracked_sources()],
               packets={name: pin(path) for name, path in PACKETS.items()},
               truth_controls={name: pin(path) for name, path in TRUTHS.items()},
               seed=TEST_SEED,
               caps=dict(plant=PLANT_CAP, shuffle=SHUFFLE_CAP, random=RANDOM_CAP,
                         second_map=BLOCK_CAP, pilot_seconds=PILOT_SECONDS, maps=MAP_CAP))
    return 0


def grade(packet, certificate, truth):
    assert replay(packet | {"sites": certificate["readers"]}, certificate, "W4") == 9
    assert certificate == canonical(packet, certificate)
    result = dict(messages=9, characters=sum(x == y for line, source in
                  zip(certificate["plaintext"], packet["crib"], strict=True) for x, y in
                  zip(line, source, strict=True)))
    assert result["characters"] == 1_027
    if truth is not None:
        original = read(truth)
        assert replay(packet | {"sites": original["readers"]}, original, "W4") == 9
        original = canonical(packet, original)
        result.update(readers_correct=sum(x == y for x, y in zip(certificate["readers"], original["readers"], strict=True)),
                      reset_slots_correct=sum(x == y for x, y in zip(certificate["q"], original["q"], strict=True)),
                      move_cells_correct=sum(x == y for row, source in zip(certificate["T"], original["T"], strict=True)
                                             for x, y in zip(row, source, strict=True)))
        result["true_map"] = result["readers_correct"] == packet["a"]
    return result


def run_case(tag, packet_path, cap, *, truth=None, shuffle=False, blocked=None):
    mode = "pipeline" if blocked is None else "blocked"
    result = run(tag, mode, cap, packet_path, blocked)
    worker = result.get("worker", {})
    certificate = worker.pop("certificate", None)
    if certificate is not None:
        try:
            result["grade"] = grade(read(packet_path), certificate, truth)
            if blocked is not None:
                assert certificate["readers"] != read(blocked)["readers"]
            if shuffle:
                result.update(status="PREFIX-UNSOUND", alarm="Suffix shuffle certified")
        except (AssertionError, IndexError, KeyError, ValueError) as error:
            result.update(status="PREFIX-UNSOUND", alarm=f"Independent replay failed: {error!r}")
        cert_path = OUT / f"CERT_{tag}.json"
        write(cert_path, certificate)
        result["certificate"] = pin(cert_path)
    if truth is not None and (result["status"] == "UNSAT_ROOT" or
                              (blocked is None and result["status"] in {"UNSAT", "PREFIX-UNSAT"})):
        result.update(status="PREFIX-UNSOUND", alarm="The known-feasible plant was refuted")
    write(OUT / f"CASE_{tag}.json", result)
    return result


def second_map(name, first):
    certificate = ROOT / first["certificate"]["path"]
    assert pin(certificate) == first["certificate"]
    return run_case(f"second-{name}", PACKETS[name], BLOCK_CAP, truth=TRUTHS[name], blocked=certificate)


def cover_comparison(base, fresh):
    base_curve = {row["k"]: row for row in base.get("worker", {}).get("curve", [])}
    curve = []
    for new in fresh.get("worker", {}).get("curve", []):
        if new["k"] not in base_curve:
            continue
        old = base_curve[new["k"]]
        close = "UNRESOLVED"
        if new["exact"] and old["exact"]:
            close = ("WITHIN_FACTOR_TWO" if max(old["lower"], new["lower"]) <= 2*min(old["lower"], new["lower"])
                     else "OUTSIDE_FACTOR_TWO")
        curve.append(dict(k=new["k"], fi0=[old["lower"], old["upper"]],
                          random=[new["lower"], new["upper"]], comparison=close))
    return curve


def random_control():
    packet = read(PACKETS["fi0"])
    rng = Random(TEST_SEED)
    n, a, text = packet["n"], packet["a"], packet["crib"]
    q = rng.sample(range(n), n)
    readers = rng.sample(range(n), a)
    rows = [draw_row(rng, n, "W4") for _ in range(a)]
    truth = dict(q=q, readers=readers, T=rows, plaintext=text)
    plant = packet | {"ciphertext": encrypt(text, q, rows, readers)}
    plant_path, truth_path = WORK / "random-fi0.json", WORK / "random-fi0-key.json"
    write(plant_path, plant)
    write(truth_path, truth)
    assert replay(plant | {"sites": readers}, truth, "W4") == 9
    result = run_case("random-fi0", plant_path, RANDOM_CAP, truth=truth_path)
    control = true_control("truth-random-fi0", plant_path, truth_path)
    return result, control, dict(packet=pin(plant_path), truth=pin(truth_path), seed=TEST_SEED)


def seal_verified():
    frozen = read(OUT / "FREEZE.json")
    for item in [frozen["plan"], *frozen["sources"], *frozen["packets"].values(), *frozen["truth_controls"].values()]:
        assert pin(ROOT / item["path"]) == item
    paths = [frozen["plan"]["path"], str((OUT / "FREEZE.json").relative_to(ROOT)),
             *[item["path"] for item in frozen["sources"]]]
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", *paths], cwd=ROOT, check=True)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return commit


def stage2():
    commit = seal_verified()
    checkpoint("STAGE2_START", status="RUNNING", freeze_commit=commit)
    fi0 = run_case("fi0", PACKETS["fi0"], PLANT_CAP, truth=TRUTHS["fi0"])
    shuffle, random, truth, fresh, second = {}, {}, {}, {}, {}
    alarm = fi0["status"] == "PREFIX-UNSOUND"
    if not alarm:
        shuffle = run_case("shuffle-fi0", PACKETS["shuffle"], SHUFFLE_CAP, shuffle=True)
        alarm = shuffle["status"] == "PREFIX-UNSOUND"
    if not alarm and fi0["status"] == "SAT":
        reserved = RESERVE + len(PANEL[1:3])*PLANT_CAP + RANDOM_CAP + CONTROL_CAP
        if left() > reserved+BLOCK_CAP+15:
            second = second_map("fi0", fi0)
            alarm = second["status"] == "PREFIX-UNSOUND"
        else:
            second = {"status": "DEADLINE_DROP"}
    if not alarm and left() > RESERVE+RANDOM_CAP+CONTROL_CAP+15:
        random, truth, fresh = random_control()
        alarm = (random["status"] == "PREFIX-UNSOUND" or truth["status"] == "PREFIX-UNSOUND")
    status = "PREFIX-UNSOUND" if alarm else fi0["status"]
    checkpoint("STAGE2", status=status, fi0=fi0["status"], shuffle=shuffle.get("status", "UNRUN"),
               random=random.get("status", "UNRUN"), random_regeneration=fresh, random_supplied_control=truth,
               random_curve_comparison=cover_comparison(fi0, random) if random else [],
               fi0_second_map=second.get("status", "UNRUN"), first_certificate=fi0.get("certificate"))
    return 1 if alarm else 0


def stage3():
    pilot = read(OUT / "STAGE2.json")
    outcomes = {name: "UNRUN_FI0_RULE" for name in PANEL}
    grades = {}
    second = {"fi0": pilot["fi0_second_map"]}
    if pilot["status"] != "SAT":
        outcomes["fi0"] = pilot["fi0"]
        verdict = pilot["status"] if pilot["status"] in {"PREFIX-UNSOUND", "PREFIX-WIDE"} else "PREFIX-READS-0of4"
        checkpoint("STAGE3", status=verdict, panel="UNRUN_FI0_RULE", plants=outcomes,
                   recovered=0, second_maps=second, grades=grades)
        return 1 if verdict == "PREFIX-UNSOUND" else 0

    checkpoint("STAGE3_START", status="RUNNING")
    plants = {"fi0": read(OUT / "CASE_fi0.json")}
    names = PANEL[1:]
    for name in names:
        if name == "en1" and left() <= RESERVE+PLANT_CAP+BLOCK_CAP*(1+sum(
                row["status"] == "SAT" for label, row in plants.items() if label != "fi0"))+15:
            outcomes[name] = "DEADLINE_DROP"
            break
        plants[name] = run_case(name, PACKETS[name], PLANT_CAP, truth=TRUTHS[name])
        if plants[name]["status"] == "PREFIX-UNSOUND":
            break
    outcomes.update({name: row["status"] for name, row in plants.items()})
    alarm = "PREFIX-UNSOUND" in outcomes.values()
    comparisons = {name: [row["grade"]] for name, row in plants.items() if "grade" in row}
    if second["fi0"] == "SAT":
        comparisons["fi0"].append(read(OUT / "CASE_second-fi0.json")["grade"])
    for name in names:
        if alarm or outcomes[name] != "SAT":
            continue
        if left() <= RESERVE+BLOCK_CAP+15:
            second[name] = "DEADLINE_DROP"
            continue
        alternative = second_map(name, plants[name])
        second[name] = alternative["status"]
        if "grade" in alternative:
            comparisons[name].append(alternative["grade"])
        alarm = alternative["status"] == "PREFIX-UNSOUND"
    grades = comparisons
    recovered = sum(any(grade["true_map"] for grade in group) for group in grades.values())
    ambiguous = any(not grade["true_map"] for group in grades.values() for grade in group)
    verdict = "PREFIX-UNSOUND" if alarm else "PREFIX-AMBIG" if ambiguous else f"PREFIX-READS-{recovered}of4"
    checkpoint("STAGE3", status=verdict, plants=outcomes, recovered=recovered, second_maps=second, grades=grades)
    return 1 if alarm else 0


def closeout():
    files = [path for path in WORK.rglob("*") if path.is_file()]
    removed = []
    for path in files:
        if path.stat().st_size > (1 << 30):
            removed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
            path.unlink()
    scratch = sum(path.stat().st_size for path in files if path.exists())
    checkpoint("CLOSEOUT", status=read(OUT / "STAGE3.json")["status"], removed_large_scratch=removed,
               retained_ignored_bytes=scratch, free_disk_bytes=shutil.disk_usage(WORK).free,
               free_plus_inactive_bytes=available())
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["stage0", "stage1", "freeze", "stage2", "stage3", "closeout"])
    stage = parser.parse_args().stage
    setup()
    return globals()[stage]()


if __name__ == "__main__":
    raise SystemExit(main())
