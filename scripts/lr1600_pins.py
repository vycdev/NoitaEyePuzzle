"""Verify only the named, open W4 practice inputs and witnesses."""

from hashlib import sha256

from fm1577_common import ROOT, awake, encrypt, read, utc, write
from kp1592_arms import physical
import wt1586_runtime as watchdog

WORK = ROOT / "generated/lr1600"
OUT = ROOT / "results/longrun33_1600_20261122"
SLOT = ROOT / "results/w4slot33_1588_20261122"
KP = ROOT / "results/keypart33_1592_20261122"
FM = ROOT / "results/freemove29_1577_20261122"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
ARCHIVE = ROOT / "generated/ws1584/plants"
BUDGET = 12600
CLOSEOUT = 300


def setup():
    watchdog.WORK = WORK
    watchdog.setup()


def pin(path, expected=None):
    data = path.read_bytes()
    record = dict(path=str(path.relative_to(ROOT.parent)), bytes=len(data),
                  sha256=sha256(data).hexdigest())
    if expected is not None:
        assert all(record[k] == expected[k] for k in ("bytes", "sha256")), path
    return record


def path_of(record):
    return ROOT.parent / record["path"]


def start():
    return read(OUT / "START.json")["start_awake"]


def checkpoint(name, **data):
    spent = awake() - start()
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=spent,
                                    remaining_seconds=BUDGET - spent, **data))
    print(name, data.get("status", ""), round(spent, 3), flush=True)


def pinned_33(tag, roles, expected, preferred=None):
    records = {}
    for role, suffix in roles.items():
        name = tag + suffix
        candidates = [ROOT / "generated" / folder / "plants" / name
                      for folder in ("kp1592", "sl1588")]
        candidates.append(ARCHIVE / name)
        candidates = [path for path in candidates if path.is_file()]
        if not candidates and preferred == "optional":
            return None
        assert candidates, f"Missing pinned open input {name}"
        records[role] = pin(candidates[0], expected[role])
    return records


def stage0():
    deadline = start() + 1200
    checkpoint("STAGE0_START", status="RUNNING", deadline_awake=deadline,
               resources=watchdog.resources())
    try:
        slot_pins = read(SLOT / "STAGE0.json")["pins"]
        kp_pins = read(KP / "STAGE0.json")["inputs"]
        english = slot_pins["W4-33-EN"]
        roles = dict(plant=".json", key=".key.json", shuffle="-shuffle.json")
        assert all(english[k]["sha256"] == kp_pins[k]["sha256"] for k in roles)
        en33 = pinned_33("W4-33-EN", roles, english)
        fi33 = pinned_33("W4-33-FI", dict(plant=".json"),
                         slot_pins["W4-33-FI"], "optional")
        if fi33:
            fi33 |= pinned_33("W4-33-FI", dict(key=".key.json"), slot_pins["W4-33-FI"])

        k1_run = read(KP / "RUN_33-K1-plant.json")
        k1_path = ROOT / "generated/kp1592/runs/33-K1-plant.json"
        assert k1_run["status"] == "SAT" and k1_run["input"] == kp_pins["plant"]
        k1 = pin(k1_path, k1_run["output"])
        plant, key, shuffle = (read(path_of(en33[role])) for role in roles)
        k1_replay = physical(plant, read(k1_path)["certificate"])
        assert shuffle == dict(plant, ciphertext=shuffle["ciphertext"])
        assert shuffle["ciphertext"] != plant["ciphertext"]
        key_replay = physical(plant, key)
        if fi33:
            physical(read(path_of(fi33["plant"])), read(path_of(fi33["key"])))

        fm_path = "generated/fm1577/inputs/W4-en-full.json"
        fm_manifest = read(FM / "STAGE0.json")["pins"]
        fm_expected = next(row["local"] for row in fm_manifest
                           if row.get("local", {}).get("path") == fm_path)
        fm_packet = pin(LANE1 / fm_path, fm_expected)
        fm_cert_rel = "results/freemove29_1577_20261122/CERT_W4-en-full.json"
        fm_run = read(FM / "RUN_W4-en-full.json")
        assert fm_run["status"] == "SAT" and fm_run["certificate"]["path"] == fm_cert_rel
        fm_cert = pin(ROOT / fm_cert_rel, fm_run["certificate"])
        fm_replay = physical(read(path_of(fm_packet)), read(path_of(fm_cert)))

        route_path = ROOT / "generated/sl1588/runs/s2-29-EN-route.json"
        route_run = read(SLOT / "RUN_s2-29-EN-route.json")
        route_pin = pin(route_path, route_run["output"])
        assert route_run["status"] == "SAT" and route_run["input"] == slot_pins["W4-29-EN"]["plant"]
        answer = read(route_path)["certificate"]
        sites = [29 * letter // 27 for letter in range(27)]
        cipher = encrypt(answer["plaintext"], answer["q"], answer["T"], sites)
        reb = dict(n=29, a=27, sites=sites, names=[], moves=[], ciphertext=cipher,
                   crib=answer["plaintext"], lm="-", source_model="-")
        en29_path = WORK / "W4-29-EN.json"
        write(en29_path, reb)
        en29 = pin(en29_path, route_run["input"])
        route_replay = physical(reb, answer)
        assert awake() < deadline, "Stage 0 exceeded 1,200 awake seconds"
    except (AssertionError, KeyError, OSError, ValueError, StopIteration) as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", en33=en33, fi33=fi33, en29=en29,
               replays={"1592_K1": dict(certificate=k1, **k1_replay),
                        "1577_29_EN": dict(input=fm_packet, certificate=fm_cert, **fm_replay),
                        "1588_29_EN": dict(certificate=route_pin, **route_replay),
                        "planted_33_EN": key_replay})


if __name__ == "__main__":
    setup()
    stage0()
