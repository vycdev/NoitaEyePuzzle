"""Copy and replay only the named open development inputs."""
from pathlib import Path
import shutil

from cf1583_pins import cuts_of, DEV_TAGS, shape
from cf1583_worker import prefix_packet
from fm1577_common import ROOT, read, replay, seen_entries, write
from fp1602_runtime import OUT, WORK, checkpoint, pin, resources

LANE1 = ROOT.parent / "NoitaEyePuzzle"
DEVS = ROOT.parent / "NoitaEyePuzzle-lane3/generated/gp1581/development"
SF = ROOT / "results/steerfour29_1593_20261122"
FM = ROOT / "results/freemove29_1577_20261122"
CF = ROOT / "results/cribfirst29_1583_20261122"


def compact_pin(spec):
    return spec["bytes"], spec["sha256"]


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", **resources())
    manifest = []
    precheck = {row["path"]: row for row in read(SF / "STAGE0_PRECHECK.json")["copies"]}
    fm_pins = {row["local"]["path"]: row["local"] for row in read(FM / "STAGE0.json")["pins"]}
    dev_pins = {Path(row["source"]["path"]).name: row["source"]
                for row in read(CF / "STAGE0.json")["copied"]}

    def copy(source, dest, expectation=None):
        if expectation is not None:
            assert compact_pin(pin(source)) == compact_pin(expectation), source
        local = WORK / dest
        shutil.copyfile(source, local)
        source_pin = pin(source)
        assert compact_pin(pin(local)) == compact_pin(source_pin)
        manifest.append(dict(source=source_pin, local=pin(local)))
        return read(local) if local.suffix == ".json" else None

    def sf(name, expected=None):
        lane_path = "generated/sf1593/" + name
        return copy(LANE1 / lane_path, name, expected or precheck[lane_path])

    archived = LANE1 / "generated/cs1590"
    archive_status = "exists" if archived.is_dir() else "retired by 1593 after verified relocation"
    archive_base = "generated/sf1593/archive1590/"
    relocated = {row["path"]: row for row in read(SF / "RETENTION.json")["files"]
                 if row["path"].startswith(archive_base)}
    one_archive = "pins/dev-en.answer.json"
    copy((archived if archived.is_dir() else LANE1 / archive_base) / one_archive,
         "pins/cs1590-dev-en.answer.json", relocated[archive_base + one_archive])

    plan = pin(SF / "PLAN.md")
    assert plan == read(SF / "STAGE1.json")["plan"]
    whole_path = "generated/fm1577/inputs/W4-fi-full.json"
    whole = copy(LANE1 / whole_path, "inputs/1577-fi-1027.json", fm_pins[whole_path])
    full_run = read(FM / "RUN_W4-fi-full.json")
    cert = copy(LANE1 / full_run["sealed_output"]["path"], "pins/1577-fi-1027.json",
                full_run["sealed_output"])
    assert cert["initial_cnf"] == full_run["solver"]["initial_cnf"]
    whole_replay = replay(whole, cert["certificate"], "W4")
    retained = sf("pins/CERT_dev-fi-899-prefix.json")["certificate"]
    assert retained == read(CF / "CERT_dev-fi-899-prefix.json")["certificate"]
    for language in ("en", "fi"):
        for prefix in ("lm", "S"):
            sf(f"assets/{prefix}_{language}.bin")
    sf("pins/dev-en-forced-values.json")
    expected_960 = read(SF / "MASK_1577-fi-960.json")["packet"]
    sf("inputs/1577-fi-960.json", expected_960)
    structure = []
    for plant in ("1577-fi", "dev-fi", "1577-en", "dev-en"):
        packet = sf(f"inputs/{plant}-899.json")
        shape(packet)
        if plant.startswith("dev-"):
            name = DEV_TAGS[plant]
            src = copy(DEVS / f"{name}.json", f"pins/{name}.json", dev_pins[f"{name}.json"])
            assert all(src[key] == packet[key] for key in ("n", "a", "sites", "ciphertext"))
            answer_name = f"{name}.answer.json"
            answer = copy(DEVS / answer_name, f"answers/{plant}.json", dev_pins[answer_name])
        else:
            path = f"generated/fm1577/answers/W4-{plant[-2:]}.json"
            answer = copy(LANE1 / path, f"answers/{plant}.json", fm_pins[path])
        assert replay(packet, answer, "W4") == 9
        cuts = cuts_of(packet["crib"])
        for rung in (899, 960, 1027):
            sizes = (cuts if rung == 899 else
                     [cut+(len(line)-cut)//2 if rung == 960 else len(line)
                      for cut, line in zip(cuts, packet["ciphertext"], strict=True)])
            assert sum(sizes) == rung
            prefix = [line[:cut] for line, cut in zip(answer["plaintext"], sizes, strict=True)]
            tail = [x for line, cut in zip(answer["plaintext"], sizes, strict=True) for x in line[cut:]]
            observed = [x for line in prefix for x in line]
            transport = [x for line in prefix for x in line[:-1]]
            counts = [observed.count(x) for x in range(packet["a"])]
            move_counts = [transport.count(x) for x in range(packet["a"])]
            seen = seen_entries(answer | {"plaintext": prefix}, packet["sites"])
            structure.append(dict(plant=plant, known=rung, cuts=sizes, emitted_counts=counts,
                                  move_counts=move_counts,
                                  rows_seen_fewer_than={k: sum(c < k for c in move_counts)
                                                       for k in (1, 2, 3, 4, 5, 10, 20)},
                                  unseen_move_entries=packet["a"]*packet["n"]-len(seen),
                                  suffix_only_letters=sorted(set(tail)-set(observed))))
    prefix_replay = replay(prefix_packet(read(WORK / "inputs/dev-fi-899.json")), retained, "W4")
    assert whole_replay == prefix_replay == 9
    formula_paths = {
        "1577-fi-1027": FM / "RUN_W4-fi-full.json",
        "1577-fi-899-full-packet": FM / "RUN_W4-fi-partial.json",
        "1577-fi-899": SF / "RUN_1577-fi-899-prefix.json",
        "1577-fi-960": SF / "RUN_1577-fi-960-prefix.json",
        "dev-fi-899": CF / "RUN_dev-fi-899-prefix.json",
    }
    formulas = {name: dict(receipt=pin(path), initial=read(path)["solver"]["initial_cnf"])
                for name, path in formula_paths.items()}
    checkpoint("STAGE0", status="PASS", messages=dict(whole_finnish=whole_replay,
               retained_dev_finnish_prefix=prefix_replay), plan=plan, archived_cs1590=archive_status,
               formulas=formulas, input_pins=manifest, structure=structure)


if __name__ == "__main__":
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
