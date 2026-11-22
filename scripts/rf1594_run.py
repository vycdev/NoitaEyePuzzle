"""Stage controller for the bounded FREEROT29 whole-text practice search."""
from argparse import ArgumentParser

from fm1577_common import GIB, ROOT, awake, read, replay, write
from rf1594_runtime import (LIMIT, OUT, RESERVE, WORK, Job, checkpoint, origin, pin,
                            run_job, setup)

PREVIOUS = ROOT / "results/freelean29_1591_20261122"
FREE = ROOT / "generated/fr1587/packets"
PANEL = ("fi1", "en0", "en1")
PACKETS = {"fi0": FREE / "free-fi0.json", "shuffle": FREE / "free-shuffle-fi0.json",
           **{name: ROOT / "generated/lf1591/packets" / f"free-{name}.json" for name in PANEL}}
LEAN = "M3R"
PLANT_CAP = 1800
BLOCK_CAP = 600
NULL_CAP = 120
DOMAIN_CAP = 2100
CAP = {"TIME_CAP", "MEMORY_CAP"}
UNSAT = {"UNSAT", "UNSAT_ROOT"}
WITHHELD = {"fi0": "SAT at 129.25 awake seconds", "fi1": "SAT at 189.96 awake seconds",
            "en0": "SAT at 1,233.83 awake seconds", "en1": "Two 1,800-second caps"}
EXPECTED = {"variables": 245_291, "clauses": 3_376_908, "literals": 10_170_665}
SHUFFLE_HASH = "13d51efff78147e80b88955b56b8dad6f9ac4d874467eaf6cc464be18b2d583d"


def begin(stage):
    checkpoint(f"{stage}_START", status="RUNNING")
    if awake() >= origin() + LIMIT:
        raise TimeoutError(f"{stage}: hard awake limit reached")


def stage0():
    begin("STAGE0")
    try:
        frozen = read(PREVIOUS / "FREEZE.json")
        assert {name: pin(path) for name, path in PACKETS.items()} == frozen["packets"]
        assert pin(PACKETS["shuffle"])["sha256"] == SHUFFLE_HASH
        fi0, null = (read(PACKETS[name]) for name in ("fi0", "shuffle"))
        assert fi0 | {"ciphertext": null["ciphertext"]} == null
        changes = [i for old, new in zip(fi0["ciphertext"], null["ciphertext"], strict=True)
                   for i, (x, y) in enumerate(zip(old, new, strict=True)) if x != y]
        assert len(changes) == frozen["null_changes"] == 114
        pins = {}
        for name in ("fi0", "fi1", "en0"):
            row = read(PREVIOUS / "STAGE0.json")["certificates"][name]
            cert_path = ROOT / row["certificate"]["path"]
            assert pin(cert_path) == row["certificate"]
            packet = read(PACKETS[name])
            cert = read(cert_path)
            assert replay(packet | {"sites": cert["readers"]}, cert, "W4") == 9
            pins[name] = {"certificate": pin(cert_path), "messages": 9}
        for stage, labels in (("STAGE1", ("M1", "M2", "M3")), ("STAGE1_RETURNS", ("M3R",))):
            receipt = read(PREVIOUS / f"{stage}.json")
            for label in labels:
                row = (receipt["controls"] if label == "M3R"
                       else read(PREVIOUS / f"STAGE1_{label}.json"))
                cert_pin = row["supplied"]["certificate"]
                cert_path = PREVIOUS / f"CERT_supplied-{label}.json"
                assert pin(cert_path) == cert_pin
                cert = read(cert_path)
                assert replay(fi0 | {"sites": cert["readers"]}, cert, "W4") == 9
                pins[f"supplied-{label}"] = {"certificate": cert_pin, "messages": 9}
        count = job("pin-fi0-counts", LEAN, "counts", 120, "fi0")
        assert count["status"] == "PASS" and count["solver"]["initial_cnf"] == EXPECTED, count
        assert count["solver"]["topology"]["exact_return_endpoints"] == 122
    except (AssertionError, KeyError, OSError, ValueError) as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        return 1
    checkpoint("STAGE0", status="PASS", certificates=pins, shuffle=pin(PACKETS["shuffle"]),
               suffix_changes=len(changes), lean_formula=count)
    return 0


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    toy_packet = WORK / "packets/toys.json"
    write(toy_packet, {"seed": 1587007})
    toy = run_job(Job("rotation-toys", "R1", "toys", 300, toy_packet))
    checkpoint("STAGE1_TOYS", status=toy["status"], test=toy)
    if toy["status"] != "PASS":
        return 1
    domains = job("fi0", "R1", "domains", DOMAIN_CAP, "fi0")
    checkpoint("STAGE1_DOMAINS", status=domains["status"], projection=domains)
    if domains["status"] != "PASS":
        return 1
    table = ROOT / domains["table"]["path"]
    supplied = job("supplied-r1-fi0", "R1", "supplied", 120, "fi0",
                   PREVIOUS / "CERT_supplied-M3R.json", table)
    passed = supplied["status"] == "SAT"
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", toys=toy,
               projections=domains, supplied=supplied)
    return 0 if passed else 1


def endpoints():
    # This timed development probe may overlap the original projection.
    tag = "fi0-endpoints"
    projection = run_job(Job(tag, "R1-endpoints", "domains", 900, PACKETS["fi0"],
                             min_free_memory=10*GIB))
    checkpoint("STAGE1_ENDPOINTS", status=projection["status"], projection=projection)
    return 0 if projection["status"] == "PASS" else 1


def job(tag, arm, mode, budget, name, extra=None, domains=None):
    return run_job(Job(tag, arm, mode, budget, PACKETS[name], extra, domains))


def block(name, arm, plant, domains):
    cap = min(BLOCK_CAP, int(remaining()-2))
    if cap < 1:
        return dict(status="DEADLINE_NOT_LAUNCHED")
    path = ROOT / plant["certificate"]["path"]
    row = job(f"block-{name}", arm, "block", cap, name, path, domains)
    if row["status"] == "SAT":
        first = read(path)["readers"]
        alternative = read(ROOT / row["certificate"]["path"])["readers"]
        n = read(PACKETS[name])["n"]
        offsets = [(right-left) % n for left, right in zip(first, alternative, strict=True)]
        row.update(changed_readers=sum(offset != 0 for offset in offsets),
                   min_changed_mod_rotation=min(sum(offset != shift for offset in offsets)
                                                for shift in range(n)),
                   offsets=offsets)
        assert row["min_changed_mod_rotation"] > 0
    return row


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    frozen = read(OUT / "FREEZE.json")
    for expected in [frozen["plan"], frozen["domains"], *frozen["code"], *frozen["packets"].values()]:
        assert pin(ROOT / expected["path"]) == expected
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["projections"]["table"] == frozen["domains"]
    begin("STAGE2")
    attempts = []
    domains = ROOT / frozen["domains"]["path"]
    for arm in ("R0", "R1"):
        table = domains if arm == "R1" else None
        plant = job(f"pilot-{arm.lower()}-fi0", arm, "search", PLANT_CAP, "fi0", domains=table)
        attempts.append(plant)
        checkpoint(f"STAGE2_{arm}", status=plant["status"], result=plant)
        if plant["status"] == "SAT":
            null = job("null-fi0", arm, "search", NULL_CAP, "shuffle")
            checkpoint("STAGE2_NULL", status=null["status"], result=null)
            blocked = block("fi0", arm, plant, table)
            checkpoint("STAGE2", status="PASS" if null["status"] in UNSAT else "UNRESOLVED_NULL",
                       winning_arm=arm, attempts=attempts, null=null, block=blocked, recovered=1)
            return 0
        if plant["status"] not in CAP:
            checkpoint("STAGE2", status="PILOT_BLOCKED", attempts=attempts, recovered=0)
            return 1
    checkpoint("STAGE2", status="ROT-CAPS", attempts=attempts, recovered=0)
    return 0


def remaining():
    return origin()+LIMIT-RESERVE-awake()


def stage3():
    pilot = read(OUT / "STAGE2.json")
    assert pilot["status"] == "PASS"
    begin("STAGE3")
    arm = pilot["winning_arm"]
    projection_arm = read(OUT / "FREEZE.json")["projection_arm"]
    results, tables, blocks = {}, {}, {}
    outstanding = []

    def run_plant(name, reserved=0):
        domains = None
        if arm == "R1":
            cap = min(DOMAIN_CAP, int(remaining()-PLANT_CAP-reserved-2))
            if cap < 1:
                return dict(status="DEADLINE_NOT_LAUNCHED")
            projection = job(name, projection_arm, "domains", cap, name)
            tables[name] = projection
            if projection["status"] != "PASS":
                return dict(status="DOMAIN_PROJECTION_UNRESOLVED", projection=projection["status"])
            domains = ROOT / projection["table"]["path"]
        plant = job(f"panel-{name}", arm, "search", PLANT_CAP, name, domains=domains)
        if plant["status"] == "SAT":
            outstanding.append((name, plant, domains))
        return plant

    def record_plant(name, reserved=0):
        results[name] = run_plant(name, reserved)
        results[name]["withheld_F"] = WITHHELD[name]
        checkpoint(f"STAGE3_{name.upper()}", status=results[name]["status"], result=results[name],
                   projection=tables.get(name))

    def run_blocks():
        for name, plant, domains in outstanding:
            blocks[name] = block(name, arm, plant, domains)
            checkpoint(f"STAGE3_BLOCK_{name.upper()}", status=blocks[name]["status"],
                       result=blocks[name])
        outstanding.clear()

    record_plant("fi1", PLANT_CAP)
    record_plant("en0")
    # If the reserve and the EN1 cap do not both fit, run earned blocks first.
    reserved = BLOCK_CAP*len(outstanding)
    if remaining() < PLANT_CAP + reserved + 5:
        run_blocks()
        reserved = 0
    record_plant("en1", reserved)
    run_blocks()
    recovered = 1 + sum(row["status"] == "SAT" for row in results.values())
    ambiguous = pilot["block"]["status"] == "SAT" or any(
        row["status"] == "SAT" for row in blocks.values())
    verdict = "ROT-AMBIG" if ambiguous else f"ROT-READS-{recovered}of4"
    checkpoint("STAGE3", status=verdict, winning_arm=arm, recovered=recovered,
               plants=results, blocks=blocks, projections=tables)
    return 0


def search_stages():
    result = stage2()
    pilot = read(OUT / "STAGE2.json")
    if pilot["status"] == "PASS":
        return stage3()
    status = "ROT-READS-1of4" if pilot["status"] == "UNRESOLVED_NULL" else pilot["status"]
    checkpoint("STAGE3", status=status, recovered=pilot["recovered"],
               plants={name: dict(status="UNRUN_PILOT_RULE", withheld_F=WITHHELD[name])
                       for name in PANEL}, blocks={})
    return result


def freeze():
    stage = read(OUT / "STAGE1.json")
    assert stage["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    table = stage["projections"]["table"]
    assert pin(ROOT / table["path"]) == table
    checkpoint("FREEZE", status="SEALED", plan=pin(OUT / "PLAN.md"),
               code=[pin(ROOT / "scripts" / f"rf1594_{name}.py")
                     for name in ("domains", "run", "runtime", "toys", "worker")],
               packets={name: pin(path) for name, path in PACKETS.items()},
               domains=table, projection_arm=stage["projections"]["remedy"])


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=["stage0", "stage1", "endpoints", "search_stages", "freeze"])
    args = parser.parse_args()
    setup()
    return globals()[args.stage]()


if __name__ == "__main__":
    raise SystemExit(main())
