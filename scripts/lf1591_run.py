"""Stage controller for the bounded FREELEAN29 practice experiment."""
from argparse import ArgumentParser

from fm1577_common import GIB, ROOT, awake, read, replay, write
from fr1587_grade import grade as grade_planted
from lf1591_runtime import (INPUT, LIMIT, OUT, PRIOR, RESERVE, WORK, Job, checkpoint,
                            origin, pin, run_jobs, setup)
from lf1591_remedies import rotate_key

FI0 = ROOT / "generated/fr1587/packets/free-fi0.json"
CERTS = {
    "fi0": ROOT / "results/w4layout29_1585_20261122/CERT_panel-fi0.json",
    "fi1": PRIOR / "CERT_p1-fi1-floor-01-rev-R1.json",
    "en0": PRIOR / "CERT_p2-en0-stride-01-R1.json",
}
EXPECTED = {"clauses": 8_062_203, "variables": 205_964, "literals": 23_948_865}
M1 = "space-efficient"
M2 = f"{M1}+M2"
M3 = f"{M1}+M3"
M3R = f"{M1}+M3R"
PLANT_CAP = 1800
BLOCK_CAP = 600
NULL_CAP = 120
NULL = ROOT / "generated/fr1587/packets/free-shuffle-fi0.json"
PANEL = ("fi1", "en0", "en1")
UNSAT = {"UNSAT", "UNSAT_ROOT"}
WITHHELD_F = {
    "fi0": {"awake_seconds": 129.25, "status": "SAT"},
    "fi1": {"awake_seconds": 189.96, "status": "SAT"},
    "en0": {"awake_seconds": 1233.83, "status": "SAT"},
    "en1": {"awake_seconds": 1800, "status": "TIME_CAP"},
}


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        pins = {}
        for plant, path in CERTS.items():
            packet_path = INPUT / f"{plant}.json"
            cert, packet = read(path), read(packet_path)
            count = replay(packet | {"sites": cert["readers"]}, cert, "W4")
            assert count == 9
            pins[plant] = dict(certificate=pin(path), packet=pin(packet_path), replayed=count)
        seals = read(PRIOR / "FREE_PACKETS.json")["packets"]
        assert pin(FI0) == seals["fi0"]
        assert read(FI0) == read(INPUT / "fi0.json") | {"sites": None}
    except (AssertionError, OSError, ValueError) as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=repr(error))
        return 1
    row, = run_jobs([Job("fi0-baseline", "baseline", "diagnose", 120, FI0)])
    matched = (row.get("solver", {}).get("initial_cnf") == EXPECTED
               and row["status"] in {"SAT", "TIME_CAP", "MEMORY_CAP"})
    checkpoint("STAGE0", status="PASS" if matched else "STAGE0-FAIL",
               certificates=pins, expected_cnf=EXPECTED, diagnosis=row)
    return 0 if matched else 1


def qualify(arm, label, truth, toy_packet):
    rows = run_jobs([Job(f"toys-{label}", arm, "toys", 180, toy_packet),
                     Job(f"supplied-{label}", arm, "supplied", 120, FI0, truth)])
    return dict(toys=rows[0], supplied=rows[1],
                passed=rows[0]["status"] == "PASS" and rows[1]["status"] == "SAT")


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    toy_packet = WORK / "packets/toys.json"
    write(toy_packet, {"seed": 1587007})
    probe, = run_jobs([Job("fi0-domains", M2, "domains", 180, FI0)])
    if probe["status"] != "PASS":
        checkpoint("STAGE1", status="DOMAIN_CHECK_FAILED", probe=probe)
        return 1
    domains = probe["solver"]["domains"]
    checkpoint("FI0_DOMAINS", status="SEALED", reader_domains=domains, control=probe)
    truth = ROOT / "generated/wr1580/answers/fi0.json"
    key = read(truth)
    assert replay(read(FI0) | {"sites": key["readers"]}, key, "W4") == 9
    assert all(site in d for site, d in zip(key["readers"], domains["domains"], strict=True))
    checkpoint("FI0_DOMAIN_GRADE", status="PASS", planted_true_sites_survive=27, truth=pin(truth),
               sealed_domains=pin(OUT / "FI0_DOMAINS.json"))
    checks = {}
    for arm, label in ((M1, "M1"), (M2, "M2"), (M3, "M3")):
        checks[label] = qualify(arm, label, truth, toy_packet)
        checkpoint(f"STAGE1_{label}", status="PASS" if checks[label]["passed"] else "FAILED",
                   **checks[label])
        if not checks[label]["passed"]:
            checkpoint("STAGE1", status="FAILED", remedies=checks)
            return 1
    screens = run_jobs([Job("fi0-allocator-stress", M1, "diagnose", 300, FI0),
                        Job("fi0-path-screen", M3, "search", 300, FI0)])
    assert checks["M1"]["supplied"]["solver"]["initial_cnf"] == EXPECTED
    # Prioritize a replayable screen certificate; otherwise use the compact path
    # encoding if it completes the screen comfortably below the watchdog.
    selected = next((row["remedy"] for row in screens if row["status"] == "SAT"), None)
    if selected is None:
        selected = M3 if (screens[1]["status"] == "TIME_CAP"
                          and screens[1]["peak_rss_bytes"] < 3*GIB) else M1
    checkpoint("STAGE1", status="PASS", selection=selected, remedies=checks, screens=screens)
    return 0


def stage1_returns():
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] == "PASS"
    checkpoint("STAGE1_RETURNS_START", status="RUNNING")
    truth = ROOT / "generated/wr1580/answers/fi0.json"
    controls = qualify(M3R, "M3R", truth, WORK / "packets/toys.json")
    if not controls["passed"]:
        checkpoint("STAGE1_RETURNS", status="FAILED", controls=controls)
        return 1
    screen, = run_jobs([Job("fi0-returns-screen", M3R, "search", 300, FI0)])
    selected = stage["selection"]
    if not any(row["status"] == "SAT" for row in stage["screens"]):
        if screen["status"] == "SAT":
            selected = M3R
        elif screen["status"] == "TIME_CAP" and screen["peak_rss_bytes"] < 3*GIB:
            # Direct returns are stronger key constraints than default-only
            # paths. Use them when their extra watch memory stays below 3 GiB.
            selected = M3R
    checkpoint("STAGE1_RETURNS", status="PASS", controls=controls, screen=screen,
               selection=selected)
    return 0


def freeze():
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] == "PASS"
    seals = read(PRIOR / "FREE_PACKETS.json")["packets"]
    assert pin(NULL) == seals["shuffle-fi0"]
    fi0, null = read(FI0), read(NULL)
    assert {k: v for k, v in fi0.items() if k != "ciphertext"} == {
        k: v for k, v in null.items() if k != "ciphertext"
    }
    changes = sum(x != y for old, new in zip(fi0["ciphertext"], null["ciphertext"], strict=True)
                  for x, y in zip(old, new, strict=True))
    assert changes == 114
    packets = {"fi0": pin(FI0), "shuffle": pin(NULL)}
    for name in PANEL:
        packet = read(INPUT / f"{name}.json")
        assert "sites" not in packet and not packet["moves"] and not packet["names"]
        assert all(None not in text for text in packet["crib"])
        path = WORK / "packets" / f"free-{name}.json"
        write(path, packet | {"sites": None})
        if name in seals:
            assert pin(path)["sha256"] == seals[name]["sha256"]
        packets[name] = pin(path)
    returns_path = OUT / "STAGE1_RETURNS.json"
    returns = read(returns_path) if returns_path.exists() else {}
    extras = [M3R] if returns.get("status") == "PASS" else []
    first = returns["selection"] if extras else stage["selection"]
    order = list(dict.fromkeys((first, M3, *extras, M1, M2)))
    scripts = sorted((ROOT / "scripts").glob("lf1591_*.py"))
    shared = ("fr1587_free", "fm1577_common", "ck1571_transport", "wl1585_coordinates",
              "fm1577_encoding", "cg1426_pool", "sc1409_sat", "sc1409_replay_sat")
    scripts += [ROOT / "scripts" / f"{name}.py" for name in shared]
    checkpoint("FREEZE", status="SEALED", plan=pin(OUT / "PLAN.md"), code=[pin(p) for p in scripts],
               packets=packets, null_changes=changes, remedy_order=order, plant_cap=PLANT_CAP,
               block_cap=BLOCK_CAP, null_cap=NULL_CAP)
    return 0


def frozen():
    locked = read(OUT / "FREEZE.json")
    for item in [locked["plan"], *locked["code"], *locked["packets"].values()]:
        assert pin(ROOT / item["path"]) == item
    return locked, {name: ROOT / item["path"] for name, item in locked["packets"].items()}


def compare_maps(first, other):
    n = len(first["q"])
    a, b = first["readers"], other["readers"]
    assert first["plaintext"] == other["plaintext"]
    distances = [sum((x+shift) % n != y for x, y in zip(a, b, strict=True)) for shift in range(n)]
    shift = min(range(n), key=distances.__getitem__)
    rotated = rotate_key(first, shift)
    return dict(absolute_hamming=distances[0], minimum_rotated_hamming=distances[shift],
                best_rotation=shift, whole_key_conjugate=all(other[k] == rotated[k]
                                                            for k in ("q", "T", "readers")),
                same_plaintext_and_all_nine_ciphertexts=True)


def replay_rotation(plant, row, packet):
    cert = read(ROOT / row["certificate"]["path"])
    assert not read(packet)["moves"] and not read(packet)["names"]
    alt = rotate_key(cert, 1)
    assert replay(read(packet) | {"sites": alt["readers"]}, alt, "W4") == 9
    path = OUT / f"ROTATION_{plant}.json"
    write(path, alt)
    return dict(certificate=pin(path), replayed_messages=9, **compare_maps(cert, alt))


def blocked_job(plant, arm, row, packet):
    return Job(f"block-{plant}", arm, "block", BLOCK_CAP, packet,
               ROOT / row["certificate"]["path"])


def blocked_grade(first, blocked):
    if blocked["status"] == "SAT":
        cert = read(ROOT / first["certificate"]["path"])
        other = read(ROOT / blocked["certificate"]["path"])
        return compare_maps(cert, other)
    if blocked["status"] in UNSAT:
        raise AssertionError("Blocking verdict contradicts a certified rotation")
    return None


def stage2():
    locked, packets = frozen()
    checkpoint("STAGE2_START", status="RUNNING", freeze=pin(OUT / "FREEZE.json"))
    history = []
    for index, arm in enumerate(locked["remedy_order"]):
        jobs = [Job(f"pilot-fi0-{index+1}", arm, "search", PLANT_CAP, packets["fi0"]),
                Job(f"null-fi0-{index+1}", arm, "search", NULL_CAP, packets["shuffle"])]
        row, null = run_jobs(jobs)
        history.append(dict(plant=row, null=null))
        checkpoint(f"PILOT_ATTEMPT_{index+1}", status=row["status"], **history[-1])
        if null["status"] not in UNSAT or row["status"] in UNSAT | {"ERROR"}:
            checkpoint("STAGE2", status="VALIDATION_FAILED", attempts=history)
            return 1
        if row["status"] == "MEMORY_CAP":
            continue
        if row["status"] == "SAT":
            rotation = replay_rotation("fi0", row, packets["fi0"])
            blocked, = run_jobs([blocked_job("fi0", arm, row, packets["fi0"])])
            ambiguity = blocked_grade(row, blocked)
            checkpoint("STAGE2", status="PILOT_CERTIFIED", arm=arm, attempts=history,
                       reader_block=blocked, block_comparison=ambiguity, rotation=rotation,
                       **history[-1])
            return 0
        verdict = "FREELEAN-CAPS" if row["status"] == "TIME_CAP" else row["status"]
        checkpoint("STAGE2", status=verdict, attempts=history, **history[-1])
        return 0
    checkpoint("STAGE2", status="FREELEAN-MEMORY", attempts=history, **history[-1])
    return 0


def stage3():
    pilot = read(OUT / "STAGE2.json")
    checkpoint("STAGE3_START", status="CHECKED", pilot=pilot["status"])
    if pilot["status"] != "PILOT_CERTIFIED":
        checkpoint("STAGE3", status="NOT_RUN", reason=pilot["status"])
        return 0
    _, packets = frozen()
    arm = pilot["arm"]
    runs = {"fi0": pilot["plant"]}
    rotations = {"fi0": pilot["rotation"]}
    blocking = {"fi0": {"query": pilot["reader_block"], "comparison": pilot["block_comparison"]}}
    jobs = [Job(f"panel-{name}", arm, "search", PLANT_CAP, packets[name]) for name in PANEL[:2]]
    for job, row in zip(jobs, run_jobs(jobs), strict=True):
        runs[job.tag.removeprefix("panel-")] = row
    checkpoint("PANEL_PAIR", status="SEALED", runs=runs)
    if origin()+LIMIT-RESERVE-awake() >= PLANT_CAP+2:
        runs["en1"], = run_jobs([Job("panel-en1", arm, "search", PLANT_CAP, packets["en1"])])
    else:
        runs["en1"] = dict(status="DEADLINE_NOT_LAUNCHED")
    checkpoint("PANEL_SEAL", status="SEALED", runs=runs)
    for name in PANEL:
        row = runs[name]
        if row["status"] in UNSAT | {"ERROR"}:
            checkpoint("STAGE3", status="VALIDATION_FAILED", runs=runs)
            return 1
        if row["status"] == "SAT":
            rotations[name] = replay_rotation(name, row, packets[name])
            if origin()+LIMIT-RESERVE-awake() >= BLOCK_CAP+2:
                blocked, = run_jobs([blocked_job(name, arm, row, packets[name])])
                blocking[name] = dict(query=blocked, comparison=blocked_grade(row, blocked))
    planted_grades = {}
    for name in rotations:
        cert = read(ROOT / runs[name]["certificate"]["path"])
        truth = read(ROOT / "generated/wr1580/answers" / f"{name}.json")
        planted_grades[name] = grade_planted(cert, truth, read(packets[name]))
    recovered = len(rotations)
    checkpoint("STAGE3", status=f"FREELEAN-READS-{recovered}of4", ambiguity="FREELEAN-AMBIG",
               recovered=recovered, runs=runs, rotations=rotations, blocking=blocking,
               planted_grades=planted_grades, withheld_family_F=WITHHELD_F)
    return 0


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    stages = {f.__name__: f for f in (stage0, stage1, stage1_returns, freeze, stage2, stage3)}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    setup()
    raise SystemExit(stages[args.stage]())
