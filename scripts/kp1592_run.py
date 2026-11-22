"""Single-child KEYPART33 controller with stage and search receipts."""
from pathlib import Path
import subprocess
import sys

from cl1466_engine import load_case
from fm1577_common import ROOT, awake, read, utc, write
from gp1581_runtime import pin, same_bytes
from kp1592_arms import ARMS, K3_SEED, clues, grade, matches, supplied_letters
from kp1592_pins import OUT, ROLES, WORK
import wt1586_runtime as runtime

LIMIT = 12_600
CLOSEOUT = 180
PLANT_CAP = 1_200
SHUFFLE_CAP = 600
LADDER = ((43, 1_200), (57, 1_800), (83, 2_400))
ALARM = "SOUNDNESS_ALARM"


def setup():
    runtime.WORK = WORK
    runtime.setup()
    (WORK / "plants").mkdir(exist_ok=True)


def checkpoint(name, **fields):
    left = start_awake() + LIMIT - awake()
    row = dict(utc=utc(), elapsed_awake_seconds=LIMIT - left,
               remaining_awake_seconds=left, **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), f"{LIMIT - left:.2f} awake s", flush=True)
    return row


def start_awake():
    return read(OUT / "START.json")["start_awake"]


def begin(number, target):
    now = awake()
    deadline = start_awake() + LIMIT - CLOSEOUT
    checkpoint(f"STAGE{number}_START", status="RUNNING", start_awake=now,
               deadline_awake=deadline, target_seconds=target, resources=runtime.resources())
    return deadline


def attempt(tag, script, cap, deadline, *args):
    path = WORK / "runs" / f"{tag}.json"
    receipt = OUT / f"RUN_{tag}.json"
    if receipt.exists():
        row = read(receipt)
        raw = read(path) if path.exists() else {}
        return row, raw
    if awake() + cap + 1 >= deadline:
        return dict(status="TIME_BLOCK", launched=False, cap_seconds=cap), {}
    argv = [ROOT / "scripts" / script, *args, path, "{start}", "{cap}"]
    row = runtime.run_child(argv, path, cap, deadline)
    raw = read(path) if path.exists() else {}
    if row["status"] == "ERROR" and path.with_suffix(".log").exists():
        row["diagnostic"] = path.with_suffix(".log").read_text()[-4000:]
    return row, raw


def stage0():
    deadline = min(begin(0, 900), start_awake() + 900)
    row, raw = attempt("pins", "kp1592_pins.py", min(840, int(deadline - awake()) - 2), deadline)
    checkpoint("STAGE0", **(raw | dict(status="PASS" if row["status"] == "PASS" else "STAGE0-FAIL",
                                       child=row)))
    return row["status"] == "PASS"


def input_paths(records):
    paths = {}
    for role, record in records.items():
        path = ROOT / record["path"]
        assert pin(path) == record, (role, path)
        paths[role] = path
    return paths


def stage1():
    deadline = begin(1, 2_100)
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    paths = input_paths(preflight["inputs"])
    runs = {}
    for tag, args in [("toys", ("toys", "-", "-", "-")),
                      *((f"keyed-{arm}", ("keyed", arm, paths["plant"], paths["key"])) for arm in ARMS)]:
        row, raw = attempt(tag, "kp1592_worker.py", 180, deadline, *args)
        runs[tag] = row | {field: raw[field] for field in
                           ("original_key_satisfies", "canonical_key_satisfies", "replay",
                            "clues", "final_cnf", "tests", "sat") if field in raw}
        write(OUT / f"RUN_{tag}.json", runs[tag])
        if row["status"] != "PASS":
            checkpoint("STAGE1", status="INCOMPLETE", runs={tag: row["status"]}, blocked_at=tag)
            return False
    assert [runs[f"keyed-{arm}"]["original_key_satisfies"] for arm in ARMS] == [False, True, True, True]
    checkpoint("STAGE1", status="PASS",
               runs={tag: row["status"] for tag, row in runs.items()},
               toy_cases=sum(len(size["cases"]) for size in runs["toys"]["tests"]),
               k3_seed=K3_SEED, k3_letters=supplied_letters(27))
    return True


def freeze_check():
    plan = OUT / "PLAN.md"
    committed = subprocess.check_output(["git", "show", f"HEAD:{plan.relative_to(ROOT)}"], cwd=ROOT)
    assert committed == plan.read_bytes()
    receipt = read(OUT / "FREEZE.json")
    for item in receipt["source"]:
        path = ROOT / item["path"]
        assert pin(path) == item, path
        checked = subprocess.check_output(["git", "show", f"HEAD:{item['path']}"], cwd=ROOT)
        assert checked == path.read_bytes(), path


def search(n, arm, role, cap, deadline, paths):
    tag = f"{n}-{arm}-{role}"
    saved = OUT / f"RUN_{tag}.json"
    if saved.exists():
        return read(saved)
    hint_path = None
    hint = None
    if arm != "S":
        answer = read(paths["key"])
        hint = clues(arm, answer["q"], answer["T"])
        hint_path = WORK / "plants" / f"{n}-{arm}-clues.json"
        if hint_path.exists():
            assert read(hint_path) == hint
        else:
            write(hint_path, hint)
    row, raw = attempt(tag, "kp1592_worker.py", cap, deadline, "search", arm,
                       paths[role], hint_path or "-")
    stats = raw.get("sat", {})
    row.update(cards=n, arm=arm, role=role, input=pin(paths[role]),
               clue_file=pin(hint_path) if hint_path else None,
               final_cnf=raw.get("final_cnf"), build_seconds=raw.get("build_seconds"),
               load_rss_bytes=raw.get("load_rss_bytes"),
               decisions=stats.get("decisions"), conflicts=stats.get("conflicts"),
               counters_are_lower_bounds=row["status"] in {"TIME_CAP", "MEMORY_CAP"} and bool(stats),
               last_counter_awake_seconds=raw.get("elapsed"))
    if row["status"] == "SAT":
        try:
            key = raw["certificate"]
            assert matches(load_case(paths[role]), arm, hint, key["q"], key["T"])
            row["grade"] = grade(read(paths[role]), read(paths["key"]), key)
            if role == "shuffle":
                row["status"] = ALARM
        except (AssertionError, KeyError, TypeError, ValueError) as error:
            row.update(status=ALARM, diagnostic=repr(error))
    if raw.get("diagnostic"):
        row["diagnostic"] = raw["diagnostic"]
    write(saved, row)
    print(tag, row["status"], f"{row.get('cpu_seconds', 0):.2f} CPU s", flush=True)
    return row


def status_table(rows):
    return {str(tag): {role: row["status"] for role, row in roles.items()} for tag, roles in rows.items()}


def search33():
    deadline = begin(2, 4_800)
    preflight = read(OUT / "STAGE0.json")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    paths = input_paths(preflight["inputs"])
    results = {}
    alarm = False
    for arm in ARMS:
        if arm == "K3" and awake() + PLANT_CAP + 2*SHUFFLE_CAP + LADDER[0][1] + 10 > deadline:
            results[arm] = {"plant": dict(status="TIME_BLOCK", reason="Reserved time for 43 and shuffles")}
            break
        plant = search(33, arm, "plant", PLANT_CAP, deadline - SHUFFLE_CAP - 2, paths)
        results[arm] = {"plant": plant}
        if plant["status"] == "SAT":
            results[arm]["shuffle"] = search(33, arm, "shuffle", SHUFFLE_CAP, deadline, paths)
        if any(row["status"] == ALARM for row in results[arm].values()):
            alarm = True
            break
    certified = [arm for arm, rows in results.items() if rows["plant"]["status"] == "SAT"]
    selected = min(certified, key=preflight["oracle_bits"].get) if certified and not alarm else None
    blocked = any(row["status"] in {"TIME_BLOCK", "RESOURCE_BLOCK", "ERROR"}
                  for rows in results.values() for row in rows.values())
    status = ALARM if alarm else "INCOMPLETE" if blocked else "COMPLETE"
    checkpoint("STAGE2", status=status, results=status_table(results),
               certified=certified, selected=selected)
    return selected, alarm


def transfer_paths(n, deadline):
    records = read(OUT / "STAGE0.json")["transfer_pins"][str(n)]
    if all((ROOT / record["path"]).exists() for record in records.values()):
        return input_paths(records)
    tag = f"regenerate-{n}"
    row, raw = attempt(tag, "kp1592_pins.py", 120, deadline, "regen", n)
    write(OUT / f"RUN_{tag}.json", row)
    if row["status"] != "PASS":
        raise RuntimeError(f"Missing open transfer input, regeneration {row['status']}")
    rebuilt = raw["inputs"]
    assert all(same_bytes(rebuilt[role], records[role]) for role in ROLES)
    return input_paths(rebuilt)


def transfer(arm, alarm):
    deadline = begin(3, sum(cap for _, cap in LADDER) + SHUFFLE_CAP)
    if alarm or arm is None:
        checkpoint("STAGE3", status="SKIPPED", reason="Soundness alarm" if alarm else "No 33-card certificate",
                   verdict=ALARM if alarm else "PART-NONE-33", largest_cards=None)
        return
    largest, largest_paths, stop, results = 33, None, None, {}
    for n, cap in LADDER:
        if awake() + cap + SHUFFLE_CAP + 10 >= deadline:
            stop = f"{n} cards did not have its full budget plus the shuffle reserve"
            break
        try:
            paths = transfer_paths(n, deadline - cap - SHUFFLE_CAP - 2)
        except (AssertionError, OSError, RuntimeError) as error:
            stop = f"{n} cards: {error!r}"
            break
        plant = search(n, arm, "plant", cap, deadline - SHUFFLE_CAP - 2, paths)
        results[n] = {"plant": plant}
        if plant["status"] != "SAT":
            stop = f"{n} cards: {plant['status']}"
            alarm = plant["status"] == ALARM
            break
        largest, largest_paths = n, paths
    if largest_paths and not alarm:
        shuffle = search(largest, arm, "shuffle", SHUFFLE_CAP, deadline, largest_paths)
        results[largest]["shuffle"] = shuffle
        alarm = shuffle["status"] == ALARM
    verdict = f"SYM-READS-{largest}" if arm == "S" else f"PART-{arm}-READS-{largest}"
    checkpoint("STAGE3", status=ALARM if alarm else "COMPLETE", results=status_table(results),
               selected=arm, largest_cards=largest, stop=stop, verdict=ALARM if alarm else verdict)


if __name__ == "__main__":
    setup()
    command, = sys.argv[1:]
    if command == "pins":
        sys.exit(not stage0())
    if command == "validate":
        sys.exit(not stage1())
    if command == "search":
        freeze_check()
        selected, alarm = search33()
        transfer(selected, alarm)
    else:
        raise ValueError(command)
