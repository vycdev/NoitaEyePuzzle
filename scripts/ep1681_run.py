"""Time and validate the one-row fallback on opened practice puzzles."""

from hashlib import sha256
import json
from pathlib import Path
from random import Random
from shutil import copyfile, disk_usage
import sys
from unittest.mock import patch

from br1619_prefix import independent_positions
from cf1583_worker import prefix_packet
from fm1577_common import GIB, LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, replay, utc, write
from lg1603_runtime import verify_commit
import lf1672_panel as panel
import lf1672_run as selector
from ore1638_checks import legal_witness
from rg1678_freeze import eligibility
import rg1676_run as generator
import s770_1650_panel as shape
from se1669_run import cuts
import sr1652_panel as stack
import sr1652_runtime as runtime

WORK = ROOT / "generated/emptypool780_1681"
OUT = ROOT / "results/emptypool780_1681_20261123"
OLD_1678 = ROOT / "results/rung800b_1678_20261123"
OLD_1676 = ROOT / "results/rung800_1676_20261123"
OLD_1672 = selector.OUT
FREEZE, INPUTS = OUT / "FREEZE.json", OUT / "INPUT_SEAL.json"
DECISIONS, OUTPUT_SEAL = OUT / "DECISIONS.json", OUT / "OUTPUT_SEAL.json"
RULE = OUT / "FALLBACK_RULE.json"
CUTS = cuts(780)
PLANTS = panel.PLANTS
SHUFFLES = tuple(f"{name}-shuffle" for name in PLANTS)
ROLES = ("null0", "null1", "null0-repeat", "null1-repeat")
SITES = generator.SITES
checked, pin = runtime.checked, runtime.pin


def crop(packet):
    cropped = prefix_packet(packet)
    assert (packet["n"], packet["a"], packet["sites"]) == (29, 27, SITES)
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(map(len, cropped["crib"])) == CUTS
    return cropped


def stock_worker(label, script, cap, arguments):
    mode = {"sr1652_prefix": "prefix", "sr1652_pool": "pool"}[script]
    return runtime.child(label, lambda stop, budget: [
        sys.executable, "-B", "scripts/ep1681_stock.py", mode, *arguments(stop, budget)
    ], cap, uses_deadline=True, allowed_cap=True)


def configure():
    import ctypes
    import os

    runtime.WORK, runtime.OUT = WORK, OUT
    runtime.START = read(OUT / "START.json")
    runtime.STOP = runtime.START["start_awake"] + runtime.START["cap_seconds"]
    runtime.ENV.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    runtime.ENV.update(PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"), XDG_CACHE_HOME=str(WORK / "cache"))
    os.environ.update(runtime.ENV)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    stack.WORK, stack.OUT, stack.worker, stack.crop = WORK, OUT, stock_worker, crop


def dispatch(mode, name, case, seconds, inner_guard=1):
    request = WORK / "tmp" / f"{name}-{mode}-input.json"
    output = WORK / "tmp" / f"{name}-{mode}-output.json"
    assert not output.exists(), output.name
    write(request, case)
    timing = runtime.child(name+"-"+mode, lambda stop, _cap: [
        sys.executable, "-B", "scripts/ep1681_worker.py", mode, request, output, stop-inner_guard
    ], seconds, uses_deadline=True, allowed_cap=True)
    raw = read(output) if output.exists() else {}
    return raw, dict(run=timing, raw=pin(output) if raw else None)


def fallback(name, request, stock, rule):
    if stock["status"] != "COMPLETE" or selector.metrics(stock)["legal_readings"] != 0:
        return stock, None
    packet, key = request["packet"], request["key"]
    per_row = rule["backbone_per_row_seconds"]
    source = dict(packet=prefix_packet(packet), key=key, per_row_seconds=per_row)
    prefix_id = sha256(json.dumps(source, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    cache = WORK / "tmp" / f"backbone-{prefix_id}.json"
    if cache.exists():
        backbone, proof = read(cache)
        proof["reused"] = True
    else:
        cap = per_row * len({x for line in source["packet"]["crib"] for x in line}) + 90
        backbone, proof = dispatch("backbone", name, source, cap)
        proof["reused"] = False
        if backbone.get("complete") and proof["run"]["status"] == "EXIT":
            assert set(map(int, backbone["rows"])) == set(backbone["expected_rows"])
            write(cache, (backbone, proof))
    report = dict(backbone=backbone, backbone_receipt=proof)
    if not backbone.get("complete") or proof["run"]["status"] != "EXIT":
        return dict(status="BACKBONE_TIME_CAP"), report
    raw, union = dispatch("union", name, request | dict(
        backbone=backbone, row_limit=rule["row_limit"], row_seconds=rule["row_seconds"]), rule["total_reopen_seconds"])
    if union["run"]["status"] != "EXIT":
        raw["status"] = "TIME_CAP"
    return raw, report | dict(union_receipt=union)


def precheck(deadline):
    from ep1681_checks import toy_checks

    free = disk_usage(WORK).free
    assert free >= 6 * GIB
    parents = {}
    for step, folder, commit in [(1672, OLD_1672, "3e6325fd3"), (1678, OLD_1678, "f501df506")]:
        spec = verify_commit(folder / "FREEZE.json", commit)
        prior = read(checked(spec))
        panel.assert_software(prior)
        checked(prior["versions"]["native"])
        if step == 1672:
            models = prior["models"]
        else:
            assert prior["models"] == models
            for native in prior["native"]:
                src = checked(native)
                copyfile(src, WORK / "tmp" / src.name)
                checked(native, WORK / "tmp" / src.name)
        parents[step] = dict(freeze=spec, code_pins=len(prior["code"]), models=prior["models"],
                             native=prior["native"])
    rng = Random(1681007)
    text = [[rng.randrange(27) for _ in range(size)] for size in LENGTHS]
    truth = dict(q=rng.sample(range(29), 29), T=[draw_row(rng, 29, "W4") for _ in SITES], plaintext=text)
    with patch.object(generator, "CUTS", CUTS):
        packet = generator.pack(text) | dict(ciphertext=encrypt(text, truth["q"], truth["T"], SITES))
    assert decrypt(packet["ciphertext"], truth["q"], truth["T"], SITES) == text
    assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
    prefix = crop(packet)
    proof = independent_positions(prefix, truth | dict(plaintext=prefix["crib"]))
    assert proof == dict(messages=9, letters=780, readable_boundaries=0)
    toys = toy_checks(deadline)
    assert awake() < deadline and not RULE.exists()
    write(OUT / "CHECKS.json", dict(utc=utc(), status="PASS", free_bytes=free, inherited=parents,
                                  known_key=proof, full_replay_messages=9, cuts=CUTS, tiny=toys))
    write(RULE, dict(utc=utc(), row_limit=8, row_seconds=300, backbone_per_row_seconds=60,
          total_reopen_seconds=1800, overflow_distinct_readings=200000,
          trigger="Stock pool completed with exactly zero distinct readings.",
          backbone="For every row in the supplied prefix, use the stock W4 prefix formula with "
          "the row blocked as one complete value, retaining an unrestricted reset and all other "
          "rows. Reuse results for identical crops and recovered keys. Timeout is unforced.",
          ranking="Rank unforced rows by the count of hidden glyphs strictly after their first "
          "application in each recovered body trace, descending. Ties use ascending row index. "
          "A trace ends at the first unreadable glyph.",
          reopen="For each chosen row, free those downstream hidden positions in the stock "
          "constraints. Keep all supplied letters and any already-open positions. Exhaust one "
          "replacement row only, holding the reset, readers and remaining rows fixed.",
          union="Deduplicate complete nine-body readings and preserve one exact key per reading. "
          "Apply the pinned selector with the union of reopened body masks, the inherited "
          "references, the same absolute mean floor and unchanged absolute lift cutoff. "
          "An overflowing or incomplete reopening yields a case abstention, with caps separate.",
          development_only_mutable=["row_limit", "row_seconds"], development_changes=[]))


def opened_cases():
    dev1678 = read(OLD_1678 / "DECISIONS.json")["cases"]
    dev1676 = read(OLD_1676 / "DEVELOPMENT.json")["nulls"]
    names = ["en1", *SHUFFLES]
    for name in names + [name for name in dev1678 if "-null" in name and
                        dev1678[name]["metrics"]["legal_readings"] == 0]:
        row = dev1678[name]
        yield f"1678-{name}", row["pool"]["request"], row["raw"], row["references"], "1678", name
    for name, row in dev1676.items():
        if row["metrics"]["legal_readings"] == 0:
            yield f"1676-{name}", row["pool"]["request"], row["raw"], row["references"], "1676", name
    folder = ROOT / "results/singleton770_1652_20261123"
    rows = read(folder / "DEV_PANEL_dev-en0.json")["pools"]
    stock = WORK.parent / "singleton770_1652/tmp/dev-en0-query-pool-output.json"
    yield "1652-en0", rows["query"]["request"], pin(stock), [], "1652", "dev-en0"
    folder = ROOT / "results/fallback770_1660_20261123"
    rows = read(folder / "POOLS_trial-en0.json")["pools"]
    stock = WORK.parent / "fallback770_1660/tmp/trial-en0-query-pool.json"
    yield "1660-en0", rows["query"]["request"], pin(stock), [
        rows[name]["stock"] for name in ("null0", "null1")], "1660", "trial-en0"


def opened_truth(source, name):
    parent = name.partition("-")[0]
    if source == "1678":
        spec = read(OLD_1678 / "INPUT_SEAL.json")["packets"][parent]["answer"]
    elif source == "1676":
        spec = read(OLD_1676 / "DEV_INPUTS.json")["inputs"][parent]["opened_answer"]
    else:
        path = WORK.parent / "singleton770_1652" / "keys" / f"{name}.answer.json"
        spec = pin(path)
    return read(checked(spec))


def select_record(name, packet, raw, refs, frozen):
    raw_path = WORK / "tmp" / f"{name}-effective.json"
    write(raw_path, raw)
    row = dict(status=raw["status"], metrics=selector.metrics(raw), raw=pin(raw_path), references=refs)
    if raw["status"] != "COMPLETE":
        return row | dict(decision=dict(selection=None, reason=raw["status"]))
    candidate, reason = panel.decide(raw, refs, frozen)
    cert = None
    if candidate is not None:
        assert legal_witness(packet, candidate) == replay(packet, candidate, "W4") == 9
        path = WORK / "keys" / f"{name}-selection.json"
        write(path, candidate)
        cert = pin(path)
    return row | dict(guard_check=eligibility(raw, refs, frozen),
                      decision=dict(selection=cert, reason=reason,
                                    lift_branch=bool(cert and row["metrics"]["legal_readings"] > 1)))


def development(deadline):
    frozen = read(OLD_1678 / "FREEZE.json")
    rule = read(RULE)
    cases = list(opened_cases())
    receipt = OUT / "DEVELOPMENT.json"
    rows = read(receipt)["cases"] if receipt.exists() else {}
    for name, request_spec, raw_spec, refs, source, label in cases:
        if awake() >= deadline:
            break
        if name in rows:
            continue
        request = read(checked(request_spec))
        stock = read(checked(raw_spec))
        assert stock["status"] == "COMPLETE" and selector.metrics(stock)["legal_readings"] == 0
        raw, applied = fallback(name, request, stock, rule)
        row = select_record(name, request["packet"], raw, refs, frozen)
        truth = opened_truth(source, label)
        differs = sorted({x for body in truth["plaintext"] for x in body
                          if request["key"]["T"][x] != truth["T"][x]})
        backbone = (applied or {}).get("backbone", {}).get("rows", {})
        unforced = [int(x) for x, info in backbone.items() if info["status"] != "FORCED"]
        decision = row["decision"]["selection"]
        row |= dict(request=request_spec, original_pool=raw_spec, fallback=applied,
                    union_size=raw.get("union_size"), attempts=raw.get("attempts"),
                    ranked=raw.get("ranked"), unforced_rows=unforced,
                    planted_used_rows_differing=differs,
                    planted_rows_among_unforced=sorted(set(differs) & set(unforced)),
                    planted_rows_reopened=sorted(set(differs) & set(raw.get("ranked", []))))
        if name == "1678-en1":
            row["evaluation"] = shape.grade(request["packet"], truth, read(checked(decision)) if decision else None)
        rows[name] = row
        write(receipt, dict(status="RUNNING", cases=rows, planned=[case[0] for case in cases]))
        print(name, row["status"], len(unforced), row["union_size"], row["decision"]["reason"], flush=True)
    plant = rows.get("1678-en1", {})
    controls = {name: row for name, row in rows.items() if name != "1678-en1"}
    accepted = [name for name, row in controls.items() if row["decision"]["selection"]]
    caps = [name for name, row in controls.items() if row["status"] not in {"COMPLETE", "OVERFLOW"}]
    overflows = [name for name, row in controls.items() if row["status"] == "OVERFLOW"]
    passed = (plant.get("evaluation", {}).get("qualified") and not accepted and not caps
              and not overflows and len(rows) == len(cases))
    write(receipt, dict(status="PASS" if passed else "STOP", utc=utc(), cases=rows, accepted_controls=accepted,
                        capped_controls=caps, overflow_controls=overflows,
                        unrun=[case[0] for case in cases if case[0] not in rows]))


def main():
    configure()
    action, title, cap = {
        "check": (precheck, "Stage 0 checks", 900),
        "develop": (development, "Stage 1 opened development", 4500),
    }[sys.argv[1]]
    if sys.argv[1] == "check":
        cap -= awake() - runtime.START["start_awake"]
    elif (OUT / "DEVELOPMENT.json").exists():
        started = next(json.loads(line)["awake_seconds"] for line in (OUT / "STAGES.jsonl").read_text().splitlines()
                       if "Stage 1 opened development" in line and '"status": "START"' in line)
        cap -= awake() - (runtime.START["start_awake"] + started)
    assert cap > 0
    with selector.stages(title, cap) as deadline:
        action(deadline)


if __name__ == "__main__":
    main()
