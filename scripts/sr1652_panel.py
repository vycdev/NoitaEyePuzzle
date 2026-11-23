"""Build and independently check the synthetic 770-letter one-row pools."""

from hashlib import sha256
import json
import sys

from br1619_prefix import independent_positions
from cf1583_worker import prefix_packet
from fm1577_common import LENGTHS, awake, decrypt, draw_row, encrypt, read, replay, write
from ore1638_checks import legal_witness
from ore1638_search import native_records, witness
from ps1648_selector import Profile, decide
from s770_1650_panel import clear_replay, prefix_freeze, shuffle_body, weak_body
from s770_1650_run import pack
from sr1652_runtime import CUTS, HIST, OLD, OUT, ROOT, RULE, SITES, WORK, checked, child, pin, stage, worker


def crop(packet):
    cropped = prefix_packet(packet)
    assert packet["sites"] == SITES
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(map(len, cropped["crib"])) == CUTS and sum(CUTS) == 770
    return cropped


def prefix(label, packet):
    cropped = crop(packet)
    request = WORK / "tmp" / f"{label}-prefix-input.json"
    output = WORK / "tmp" / f"{label}-prefix-output.json"
    write(request, cropped)
    run = worker(label + "-prefix", "sr1652_prefix", 900, lambda stop, cap: (
        output, stop, cap, request))
    raw = read(output) if output.exists() else {}
    key, first = raw.get("certificate"), raw.get("first_verified_awake_seconds")
    if key and first is not None and first <= run["effective_cap_seconds"]:
        status = "SAT"
        verify = independent_positions(cropped, key)
        assert verify == raw["independent_replay"]
        key_path = WORK / "keys" / f"{label}-recovered-prefix.json"
        write(key_path, key)
        key_spec = pin(key_path)
    else:
        status = "UNSAT" if raw.get("status") == "UNSAT" else "TIME_CAP"
        key, verify, key_spec = None, None, None
    result = dict(solver_status=status, first_verified_awake_seconds=first, independent_replay=verify,
                  cropped=pin(request), key=key_spec, run=run, cnf=raw.get("current_cnf"), sat=raw.get("sat"))
    write(OUT / f"PREFIX_{label}.json", result)
    return result, {field: key[field] for field in ("q", "T")} if key else None


def pool(label, packet, key, fixed, weak, language):
    request = WORK / "tmp" / f"{label}-pool-input.json"
    output = WORK / "tmp" / f"{label}-pool-output.json"
    write(request, dict(packet=packet, language=language, key=key, fixed=fixed, weak=weak))
    run = worker(label + "-pool", "sr1652_pool", 300, lambda stop, _cap: (request, output, stop))
    raw = read(output) if output.exists() else {}
    if raw.get("status") != "COMPLETE" or run["status"] != "EXIT":
        raw["status"] = "TIME_CAP"
    return dict(raw, request=pin(request), run=run)


def constraints(packet, key, lang):
    text = clear_replay(packet, key)
    weak, means = weak_body(text, lang)
    fixed = [crib if body == weak or line is None else line for body, (crib, line) in
             enumerate(zip(packet["crib"], text, strict=True))]
    return fixed, weak, means


def test_panel(label, packet, key, language, seeds, roles=None):
    fixed, weak, means = constraints(packet, key, language)
    inputs = {"query": packet}
    shuffles = {}
    for role, seed in zip(roles or [f"null{j}" for j in range(len(seeds))], seeds, strict=True):
        inputs[role], shuffles[role] = shuffle_body(packet, weak, seed)
    results = {role: pool(f"{label}-{role}", target, key, fixed, weak, language)
               for role, target in inputs.items()}
    return dict(weak_body=weak+1, scores=means, shuffles=shuffles, results=results)


def stock(result, refs):
    row = result["profiles"]["5"]
    profile = Profile(**row["evidence"], winner=0 if row["best"] is not None else None)
    index, reason = decide(profile, refs, RULE)
    return (row["sha256"] if index is not None else None), reason


def refs_for(results, roles):
    return [results[role]["profiles"]["5"]["evidence"] for role in roles
            if results[role]["status"] == "COMPLETE"]


def old_inputs(label):
    item = read(OLD / "FRESH_INPUTS.json")[label]
    prefix_row = read(OLD / f"PREFIX_{label}.json")
    assert prefix_row["solver_status"] == "SAT"
    packet = read(checked(item["packet"]))
    key = read(checked(prefix_row["key"]))
    assert independent_positions(crop(packet), key) == prefix_row["verified_replay"]
    return packet, {field: key[field] for field in ("q", "T")}


def summary(result):
    base = {k: v for k, v in result.items() if k not in {"profiles", "absolute", "sweep"}}
    if "sweep" in result:
        base["coverage"] = {k: v for k, v in result["sweep"].items() if k != "row_counts"}
    if result["status"] == "COMPLETE":
        base["stock"] = result["profiles"]["5"]["evidence"]
        base["stock_top_sha256"] = result["profiles"]["5"]["sha256"]
        absolute = result["absolute"]
        eligible = absolute["eligible"]
        base["absolute"] = dict(best_score=absolute["best_score"], eligible=(
            {k: v for k, v in eligible.items() if k != "certificate"} if eligible else None))
    return base


def reading_hash(certificate):
    return sha256(b"".join(map(bytes, certificate["plaintext"]))).hexdigest()


def exact_in_pool(result, answer):
    """Replay the pinned hit stream after reveal to check exact membership."""
    if result["status"] != "COMPLETE":
        return None
    request = read(checked(result["request"]))
    fixed, weak, packet, key = (request[name] for name in ("fixed", "weak", "packet", "key"))
    if any(x is not None and x != y for needs, planted in zip(fixed, answer, strict=True)
           for x, y in zip(needs, planted, strict=True)):
        return False
    stream = checked(result["streams"][0])
    for letter, row, text in native_records(stream, packet["n"]):
        if text != answer[weak]:
            continue
        candidate = witness(key, fixed, weak, letter, row, text)
        decoded = decrypt(packet["ciphertext"], candidate["q"], candidate["T"], packet["sites"])
        if decoded == answer:
            assert replay(packet, candidate | dict(plaintext=decoded), "W4") == 9
            return True
    return False


def check_historical(label, historical):
    prior = read(OLD / f"POOL_{historical}.json")
    packet, key = old_inputs(label)
    roles = list(prior["null_shuffles"])
    panel = test_panel("replay-" + label, packet, key, label[:2],
                       [prior["null_shuffles"][r]["seed"] for r in roles], roles)
    assert panel["weak_body"] == prior["body_one_based"]
    assert json.loads(json.dumps(panel["shuffles"])) == prior["null_shuffles"]
    results = panel["results"]
    for role, result in results.items():
        expected = prior["pools"][role]
        assert result["status"] == expected["status"] == "COMPLETE"
        assert result["sweep"] == expected["sweep"]
        assert result["profiles"]["5"]["evidence"] == expected["evidence"]
        assert result["profiles"]["5"]["sha256"] == expected["highest_sha256"]
        for actual, original in zip(result["streams"], expected["streams"], strict=True):
            assert (actual["bytes"], actual["sha256"]) == (original["bytes"], original["sha256"])
    write(WORK / "tmp" / f"replay-{label}-panel.json", panel)
    return results, prior["pools"]


def checks():
    frozen = read(HIST / "FREEZE.json")
    checked(read(OLD / "FRESH_FREEZE.json")["model_freeze"])
    specs = [*frozen["models"], *frozen["code"], *(frozen[k] for k in (
        "sources", "protocol", "stock_commitment", "development", "checks"))]
    for spec in specs:
        checked(spec)
    assert RULE == dict(order=5, null_margin=1.0, min_lift=3.5, min_lead=0.03,
                        min_nulls=2, min_variable=4)
    assert frozen["per_pool_awake_cap_seconds"] == 300 and frozen["workers"] == 1
    native = []
    for spec, source in zip(frozen["native"], ("ore1638_search", "ps1648_replay"), strict=True):
        library = WORK / "tmp" / Path(spec["path"]).name
        if not library.exists():
            child("build-" + library.stem, ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic",
                  "-dynamiclib", ROOT / f"scripts/{source}.cpp", "-install_name", ROOT / spec["path"],
                  "-o", library], 60)
        checked(spec, library)
        native.append(pin(library))
    restored = {}
    for label, historical, targets in (("en1", "en1-b5", ("query", "null1")),
                                       ("fi1", "fi1-b2", ("query",))):
        results, prior = check_historical(label, historical)
        for role in targets:
            expected = prior[role]
            reading, reason = stock(results[role], refs_for(results, expected["references"]))
            assert reason == expected["reason"]
            if expected["selection"]:
                assert reading == reading_hash(read(checked(expected["selection"])))
            else:
                assert reading is None
            restored[f"{label}-{role}"] = dict(candidates=results[role]["sweep"]["distinct_texts"],
                                                selected_sha256=reading, reason=reason)
    from random import Random

    rng = Random(1652007)
    text = [[rng.randrange(27) for _ in range(size)] for size in LENGTHS]
    key = dict(q=rng.sample(range(29), 29), T=[draw_row(rng, 29, "W4") for _ in SITES], plaintext=text)
    packet = pack(text) | dict(ciphertext=encrypt(text, key["q"], key["T"], SITES))
    cropped = crop(packet)
    assert legal_witness(packet, key) == replay(packet, key, "W4") == 9
    known = independent_positions(cropped, key | dict(plaintext=cropped["crib"]))
    assert known["letters"] == 770
    write(OUT / "CHECKS.json", dict(status="PASS", freeze=pin(HIST / "FREEZE.json"),
                                    matched_pins=len(specs)+len(native), stock=RULE,
                                    native=native, decisions=restored, prefix=prefix_freeze(),
                                    toy=dict(known=known, full_messages=9, full_letters=sum(LENGTHS))))


def multiple_body_parity():
    request_path = WORK / "tmp" / "dev-en0-new0-pool-input.json"
    original_path = WORK / "tmp" / "dev-en0-new0-pool-output.json"
    original = read(original_path)
    case = read(request_path)
    assert original["status"] == "COMPLETE"
    assert sum(None in line for line in case["fixed"]) > 1
    new = pool("multi-parity", case["packet"], case["key"], case["fixed"], case["weak"], case["language"])
    for field in ("status", "sweep", "profiles", "absolute", "independent_body_replays"):
        assert new[field] == original[field], field
    for actual, prior in zip(new["streams"], original["streams"], strict=True):
        assert (actual["bytes"], actual["sha256"]) == (prior["bytes"], prior["sha256"])
    write(OUT / "POOL_PARITY.json", dict(status="PASS", original=pin(original_path),
                                         request=pin(request_path), new=summary(new)))


if __name__ == "__main__":
    if sys.argv[1:] == ["checks"]:
        with stage("Stage 1 frozen selector parity and known-key round trip"):
            checks()
    else:
        assert sys.argv[1:] == ["pool-parity"]
        with stage("Stage 2 faster multi-body replay parity"):
            multiple_body_parity()
