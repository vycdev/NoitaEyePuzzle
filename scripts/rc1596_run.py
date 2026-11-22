"""Pins, stages and grading for the reader-core practice panel."""
import argparse
import json
import shutil

from fm1577_common import ROOT, read, replay, write
from fm1577_plants import shuffled
from rc1596_runtime import OUT, RESERVE, WORK, available, checkpoint, left, pin, run, setup
from rf1594_domains import canonical
from wr1580_plants import SHUFFLE_CUTS

ROT = ROOT / "results/freerot29_1594_20261122"
LEAN = ROOT / "results/freelean29_1591_20261122"
FIXED = ROOT / "results/w4freeread29_1587_20261122"
PACKETS = {
    "fi0": ROOT / "generated/fr1587/packets/free-fi0.json",
    "shuffle": ROOT / "generated/fr1587/packets/free-shuffle-fi0.json",
    **{key: ROOT / "generated/lf1591/packets" / f"free-{key}.json"
       for key in ("fi1", "en0", "en1")},
}
EXPECTED = dict(variables=245291, clauses=3376909, literals=10170666)
PANEL = ("fi1", "en0", "en1")
PLANT_CAP = 1800
CONTROL_CAP = 600
NULL_SEEDS = dict(zip(PANEL, (1596101, 1596102, 1596103), strict=True))
PROVED = {"EXHAUSTED", "UNSAT_ROOT", "UNSAT_FREE"}


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=shutil.disk_usage(WORK).free,
               free_plus_inactive_bytes=available())
    try:
        lean = read(LEAN / "FREEZE.json")
        archived = read(ROT / "STAGE0.json")
        supplied = read(ROT / "STAGE1.json")["supplied"]["certificate"]
        assert supplied["path"] == str((ROT / "CERT_supplied-r1-fi0.json").relative_to(ROOT))
        for key, packet in PACKETS.items():
            assert pin(packet) == lean["packets"][key]
            body = read(packet)
            assert (body["n"], body["a"], body["sites"], body["moves"], body["names"]) == (29, 27, None, [], [])
            assert len(body["crib"]) == 9 and sum(map(len, body["crib"])) == 1027
        assert pin(PACKETS["shuffle"]) == archived["shuffle"]
        fi0, shuffle = (read(PACKETS[name]) for name in ("fi0", "shuffle"))
        changes = sum(old != new for line, mixed in zip(fi0["ciphertext"], shuffle["ciphertext"], strict=True)
                      for old, new in zip(line, mixed, strict=True))
        assert changes == archived["suffix_changes"] == 114
        checks = [(name if name in ("fi1", "en0") else "fi0", row["certificate"])
                  for name, row in archived["certificates"].items()]
        checks.append(("fi0", supplied))
        assert sum((ROOT / item["path"]).parent == FIXED for _, item in checks) == 2
        certs = []
        for name, item in checks:
            path = ROOT / item["path"]
            assert pin(path) == item
            cert = read(path)
            packet = read(PACKETS[name])
            assert replay(packet | {"sites": cert["readers"]}, cert, "W4") == 9
            normalized = canonical(packet, cert)
            assert replay(packet | {"sites": normalized["readers"]}, normalized, "W4") == 9
            if item == supplied:
                assert cert == normalized
            certs.append(dict(plant=name, certificate=item, messages=9, normalized_messages=9))
        load = run("fi0-pinned-count", "counts", 120, PACKETS["fi0"])
        historical = read(ROT / "STAGE2_R0.json")["result"]["solver"]
        assert load["status"] == "PASS", load
        assert load["worker"]["formula"] == historical["search_cnf"] == EXPECTED
        assert load["worker"]["topology"]["exact_return_endpoints"] == 122
    except (AssertionError, KeyError, OSError, ValueError) as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        return 1
    checkpoint("STAGE0", status="PASS", certificates=certs, suffix_changes=changes,
               shuffle=pin(PACKETS["shuffle"]), load=load)
    return 0


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    result = run("toys", "toys", 300)
    checkpoint("STAGE1", status=result["status"], run=result)
    return 0 if result["status"] == "PASS" else 1


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    shuffle_pins = {}
    for name, seed in NULL_SEEDS.items():
        plant = read(PACKETS[name])
        path = WORK / f"shuffle-{name}.json"
        write(path, plant | {"ciphertext": shuffled(plant["ciphertext"], SHUFFLE_CUTS, seed)})
        shuffle_pins[name] = pin(path)
    code = [ROOT / "scripts" / f"rc1596_{part}.py" for part in ("runtime", "worker", "loop", "run", "toys")]
    inherited = read(LEAN / "FREEZE.json")["code"]
    recorded = [name for name in inherited if name["path"] in {
        "scripts/lf1591_paths.py", "scripts/lf1591_worker.py", "scripts/fr1587_free.py",
        "scripts/lf1591_remedies.py", "scripts/ck1571_transport.py"}]
    for item in recorded:
        assert pin(ROOT / item["path"]) == item
    checkpoint("FREEZE", status="SEALED", plan=pin(OUT / "PLAN.md"),
               code=[pin(path) for path in code], inherited_code=recorded,
               packets={key: pin(path) for key, path in PACKETS.items()},
               extra_shuffles=shuffle_pins, extra_shuffle_seeds=NULL_SEEDS,
               shuffle_cuts=SHUFFLE_CUTS)
    return 0


def save_log(tag, label, rows):
    path = OUT / f"{label}_{tag}.jsonl"
    with path.open("w") as stream:
        for row in rows:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    return pin(path)


def run_case(tag, mode, packet, cap, extra=None):
    result = run(tag, mode, cap, packet, extra)
    worker = result.get("worker", {})
    proposals = worker.pop("proposals", [])
    cores = worker.pop("learned_cores", [])
    certificates = worker.pop("certificates", [])
    if "worker" in result:
        result["proposals"] = save_log(tag, "PROPOSALS", proposals)
        result["core_blocks"] = save_log(tag, "BLOCKS", cores)
    result["tallies"] = dict(proposals=len(proposals), refutations=sum(row["outcome"] == "UNSAT" for row in proposals),
                             unresolved_attempts=sum(row["outcome"] == "UNRESOLVED" for row in proposals),
                             blocks=len(cores), certificates=len(certificates))
    if certificates:
        assert len(certificates) == 1
        path = OUT / f"CERT_{tag}.json"
        try:
            key = certificates[0]
            body = read(packet)
            assert replay(body | {"sites": key["readers"]}, key, "W4") == 9
            write(path, key)
            result["certificate"] = pin(path)
        except (AssertionError, ValueError, IndexError) as error:
            result.update(status="SOUNDNESS_ALARM", alarm=f"Controller replay failed: {error!r}")
        if mode == "shuffle":
            result.update(status="SOUNDNESS_ALARM", alarm="A suffix shuffle yielded an exact certificate")
    if mode in {"pilot", "plant"} and result["status"] in PROVED:
        result.update(status="SOUNDNESS_ALARM", alarm="Reader loop refuted a known-feasible practice plant")
    checkpoint(tag.upper().replace("-", "_"), status=result["status"], result=result)
    return result


def phase3(pilot, null, first_block, frozen):
    checkpoint("STAGE3_START", status="RUNNING")
    plants = {"fi0": pilot}
    blocks = {"fi0": first_block}
    nulls = {"fi0": null}
    alarm = None
    for name in PANEL:
        if name == "en1":
            future_blocks = CONTROL_CAP * sum("certificate" in plants.get(plant, {}) for plant in PANEL)
            future_nulls = CONTROL_CAP * len(PANEL)
            # Drop EN1 first and retain the time for higher-priority controls.
            if left() < RESERVE + PLANT_CAP + future_blocks + future_nulls + CONTROL_CAP + 15:
                plants[name] = dict(status="UNRUN_DEADLINE_DROP")
                break
        plants[name] = run_case(f"panel-{name}", "plant", PACKETS[name], PLANT_CAP)
        if fatal(plants[name]):
            alarm = plants[name]["status"]
            break

    # The second-map queries are dropped ahead of the extra nulls.
    available_nulls = [name for name in PANEL if "worker" in plants.get(name, {})]
    for name in PANEL:
        if alarm:
            break
        if "certificate" in plants.get(name, {}):
            if left() < RESERVE + CONTROL_CAP*(1+len(available_nulls)) + 10:
                blocks[name] = dict(status="UNRUN_DEADLINE_DROP")
            else:
                blocks[name] = second_map(name, plants[name])
                if fatal(blocks[name]):
                    alarm = blocks[name]["status"]
    for name in available_nulls:
        if alarm:
            break
        path = ROOT / frozen["extra_shuffles"][name]["path"]
        nulls[name] = run_case(f"null-{name}", "shuffle", path, CONTROL_CAP)
        if fatal(nulls[name]):
            alarm = nulls[name]["status"]

    graded = {}
    if not alarm:
        for name, first in plants.items():
            if "certificate" in first:
                try:
                    graded[name] = grade(name, first, blocks.get(name, {}))
                except (AssertionError, ValueError, IndexError) as error:
                    alarm = "SOUNDNESS_ALARM"
                    graded[name] = dict(error=repr(error))
                    break
    recovered = sum(row.get("true_reader_map", False) for row in graded.values())
    ambiguous = any(row.get("alternate_legal_reader_map", False) for row in graded.values())
    verdict = alarm or ("CORE-AMBIG" if ambiguous else f"CORE-READS-{recovered}of4")
    checkpoint("STAGE3", status=verdict, recovered=recovered, grades=graded,
               plants={name: plants.get(name, {"status": "UNRUN_AFTER_ALARM"})["status"] for name in PACKETS
                       if name != "shuffle"},
               second_maps={name: row["status"] for name, row in blocks.items()},
               nulls={name: row["status"] for name, row in nulls.items()})
    return 1 if alarm else 0


def fatal(result):
    return result["status"] in {"SOUNDNESS_ALARM", "ERROR"}


def second_map(name, first):
    cert = read(ROOT / first["certificate"]["path"])
    table = ROOT / first["core_blocks"]["path"]
    assert pin(table) == first["core_blocks"]
    extra = WORK / f"block-{name}.json"
    write(extra, dict(readers=cert["readers"], cores=[json.loads(line)["learned"] for line in table.read_text().splitlines()]))
    return run_case(f"block-{name}", "alternative", PACKETS[name], CONTROL_CAP, extra)


def grade(name, first, alternative):
    packet = read(PACKETS[name])
    truth_path = ROOT / "generated/wr1580/answers" / f"{name}.json"
    truth = read(truth_path)
    assert replay(packet | {"sites": truth["readers"]}, truth, "W4") == 9
    truth = canonical(packet, truth)
    rows = []
    for result in (first, alternative):
        if "certificate" not in result:
            continue
        source = result["certificate"]
        path = ROOT / source["path"]
        assert pin(path) == source
        key = read(path)
        assert replay(packet | {"sites": key["readers"]}, key, "W4") == 9
        assert key == canonical(packet, key)
        chars = sum(x == y for body, real in zip(key["plaintext"], truth["plaintext"], strict=True)
                    for x, y in zip(body, real, strict=True))
        assert chars == 1027
        readers = sum(x == y for x, y in zip(key["readers"], truth["readers"], strict=True))
        rows.append(dict(certificate=source, replayed_messages=9, characters_correct=chars,
                         readers_correct_modulo_rotation=readers,
                         reset_slots_matching=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)),
                         move_entries_matching=sum(x == y for row, real in zip(key["T"], truth["T"], strict=True)
                                                   for x, y in zip(row, real, strict=True))))
    return dict(truth=pin(truth_path), certificates=rows,
                true_reader_map=any(row["readers_correct_modulo_rotation"] == 27 for row in rows),
                alternate_legal_reader_map=any(row["readers_correct_modulo_rotation"] != 27 for row in rows))


def stage2():
    frozen = read(OUT / "FREEZE.json")
    for item in [frozen["plan"], *frozen["code"], *frozen["inherited_code"], *frozen["packets"].values(),
                 *frozen["extra_shuffles"].values()]:
        assert pin(ROOT / item["path"]) == item
    checkpoint("STAGE2_START", status="RUNNING")
    pilot = run_case("pilot-fi0", "pilot", PACKETS["fi0"], PLANT_CAP)
    null = {"status": "UNRUN_AFTER_ALARM"}
    alternative = {"status": "UNRUN_PILOT_RULE"}
    if not fatal(pilot):
        null = run_case("null-fi0", "shuffle", PACKETS["shuffle"], CONTROL_CAP)
    alarm = next((result["status"] for result in (pilot, null) if fatal(result)), None)
    if not alarm and pilot["status"] == "SAT":
        # Keep the FI0 uniqueness query if it and the FI1/EN0 plant budgets fit.
        if left() >= RESERVE + 2*PLANT_CAP + CONTROL_CAP + 10:
            alternative = second_map("fi0", pilot)
            if fatal(alternative):
                alarm = alternative["status"]
        else:
            alternative = {"status": "UNRUN_DEADLINE_DROP"}
    status = alarm or ("PASS" if pilot["status"] == "SAT" else "CORE-CAPS")
    checkpoint("STAGE2", status=status, pilot=pilot["status"], null=null["status"],
               second_map=alternative["status"], power_check=pilot.get("worker", {}).get("power_check"))
    if status == "PASS":
        return phase3(pilot, null, alternative, frozen)
    checkpoint("STAGE3", status=status, recovered=0,
               plants={name: "UNRUN_AFTER_ALARM" if alarm else "UNRUN_PILOT_RULE" for name in PANEL})
    return 1 if alarm else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["stage0", "stage1", "freeze", "stage2"])
    stage = parser.parse_args().stage
    setup()
    return globals()[stage]()


if __name__ == "__main__":
    raise SystemExit(main())
