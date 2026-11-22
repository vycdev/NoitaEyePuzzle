"""Check the open step 1581 English packet and repeat its step 1577 run."""
import signal
import sys

from fm1577_common import LENGTHS, ROOT, awake, encrypt, read, replay, write
from fm1577_common import seen_entries
from gp1581_pack import DEV, copy_checks, distinct_adjacent, masks, materialize, packet_payload
from gp1581_pack import read_geometry
from gp1581_pilot import RUNS, SOLVER, verify_worker
from gp1581_runtime import OUT as PREVIOUS
from gp1581_runtime import pin, require_time
from ws1584_runtime import checkpoint, run_child

WORK = ROOT / "generated/ws1584"
OUT = ROOT / "results/w4scale2_1584_20261122"
TAG = "W4-29-ENdev-floor"
CAP = 900
STAGE_CAP = 900
HARD_LIMIT = 10800


def checked(path, record):
    assert pin(path) == record, path
    return read(path)


def grade(material, key, answer):
    observed = seen_entries(answer, material["sites"])
    agreed = sum(key["T"][letter][slot] == answer["T"][letter][slot] for letter, slot in observed)
    assert agreed == len(observed)
    assert key["plaintext"] == answer["plaintext"]
    return dict(messages=replay(material, key, "W4"), letters=sum(LENGTHS),
                observed_entries=len(observed), agreed_entries=agreed,
                reset_slots_equal=sum(x == y for x, y in zip(key["q"], answer["q"], strict=True)))


def stage0(start):
    checkpoint("STAGE0_START", start, status="RUNNING", stage_cap_seconds=STAGE_CAP)
    details = {}
    try:
        generator = read(PREVIOUS / "GENERATOR.json")
        for record in generator["inputs"]:
            assert pin(ROOT / record["path"]) == record, record["path"]
        details["generator"] = pin(PREVIOUS / "GENERATOR.json")
        details["worker"] = verify_worker()
        manifest = read(PREVIOUS / "STAGE1.json")
        packet = checked(DEV / f"{TAG}.json", manifest["packets"][TAG])
        answer = checked(DEV / f"{TAG}.answer.json", manifest["answers"][TAG])
        prior = read(PREVIOUS / f"PILOT_{TAG}.json")
        prior_raw = checked(RUNS / f"{TAG}.json", prior["output"])
        material = materialize(packet, answer["plaintext"], packet["sites"])
        query = RUNS / f"{TAG}.input.json"
        assert read(query) == material
        details["open_input"] = pin(query)
        details["existing_certificate"] = grade(material, prior_raw["certificate"], answer)
        assert details["existing_certificate"]["messages"] == 9

        # This rebuild starts with the open planted key, so it checks the
        # packet serialization and geometry but cannot verify the seed draw.
        detector = generator["detector"]["build"]
        assert pin(ROOT / detector["path"]) == detector
        geo, branches = read_geometry()
        holes = set(map(tuple, branches[answer["source_draw"]["branch_index"]]))
        text, q, rows, readers = (answer[name] for name in ("plaintext", "q", "T", "sites"))
        cipher = encrypt(text, q, rows, readers)
        assert distinct_adjacent(cipher)
        rebuilt = packet_payload(TAG, "plant", cipher, geo, 29, "floor", masks())
        rebuilt_path = WORK / "open-en-rebuilt.json"
        write(rebuilt_path, rebuilt)
        assert rebuilt_path.read_bytes() == (DEV / f"{TAG}.json").read_bytes()
        details["open_key_rebuild"] = dict(byte_identical=True, opening_pairs=len(rebuilt["openings"]),
                                            rebuilt=pin(rebuilt_path),
                                            **copy_checks(geo, holes, text, cipher, q, rows))

        from gp1581_pack import root_key, root_text
        from ws1584_plants import books

        deadline = start + STAGE_CAP
        trial_master = bytes(range(32))
        book = books()["ENdev"]
        plain, trial_holes, _ = root_text("WS1584-pin/ENdev", book, geo, branches,
                                         trial_master, deadline)
        ct, q, rows, sites, _ = root_key("WS1584-pin/ENdev", "floor", 33, plain,
                                        geo, trial_master, deadline)
        assert replay(materialize({"n": 33, "a": 27, "ciphertext": ct}, plain, sites),
                      dict(q=q, T=rows, plaintext=plain), "W4") == 9
        assert copy_checks(geo, trial_holes, plain, ct, q, rows)["nominal_windows"] == 18
        details["external_master_smoke"] = dict(status="PASS", cards=33, messages=9,
                                                callbacks=["root_text", "root_key"])
        require_time(deadline)
        output = WORK / "open-en-replay.json"
        details["worker_replay"] = run_child(
            [SOLVER, "W4", query, output, "{start}", "{cap}", "-", "-"],
            output, min(CAP, deadline - awake()), deadline)
        raw = read(output) if output.exists() else {}
        assert details["worker_replay"]["status"] == "SAT"
        assert details["worker_replay"]["exit_code"] == 0
        assert raw["initial_cnf"] == prior["initial_cnf"]
        details["new_certificate"] = grade(material, raw["certificate"], answer)
        assert details["new_certificate"]["messages"] == 9
    except (AssertionError, KeyError, OSError, RuntimeError, ValueError) as error:
        details["check_error"] = f"{type(error).__name__}: {error}"
    status = "STAGE0-FAIL" if "check_error" in details else "PASS"
    checkpoint("STAGE0", start, status=status, **details)
    return status


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)
    sys.exit(stage0(float(sys.argv[1])) != "PASS")
