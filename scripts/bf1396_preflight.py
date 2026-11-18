"""Check the recorded pins, exact finite control and fixed-prefix trace."""
from bf1396_common import *
from concurrent.futures import ThreadPoolExecutor


def pin_rows(origin, obj):
    if isinstance(obj, list):
        return [spec for item in obj for spec in pin_rows(origin, item)]
    if not isinstance(obj, dict):
        return []
    if {"path", "bytes", "sha256"} <= obj.keys() and obj["path"].startswith("scripts/"):
        return [(origin, obj)]
    return [spec for item in obj.values() for spec in pin_rows(origin, item)]


def toy(binary, label):
    source = OLD / "inputs/TOY7_FINAL.txt"
    inp = inputcopy(source, G / "inputs" / (label + ".txt"), 30, keepall=True, width=0)
    output = G / "outputs" / (label + ".json")
    dom = OLD / "outputs/TOY7.domains"
    result = native(binary, inp, output, 30, "--freq-order", "--domains", dom)
    brute_source = NG / "inputs/TOY7_N0P0.txt"
    texts, keys, tried = brute_toy(brute_source)
    records = list(witnesses(output))
    assert result["status"] == "ALL" and result["beam_pruned"] == 0
    assert {flat(entry["witness"]) for entry in records} == texts
    assert len(result["solutions"]) == keys == len(records) == 15 and tried == 102966
    packet = parse_input(inp)
    allowed = [set(bank) for bank in bankread(inp.read_text().splitlines()[-3])]
    found = set()
    for entry in records:
        w = entry["witness"]
        key = dict(q=w["q"], T=w["T"])
        assert legal(key, 7, 3) and all(tuple(row) in allowed[i] for i, row in enumerate(w["T"]))
        assert physical(w["plaintext"], key, 7) == packet["ciphertext"]
        found.add(tuple(w["q"] + sum(w["T"], [])))
    assert len(found) == keys
    return dict(status="PASS", brute_keys_tried=tried, valid_keys=keys, distinct_texts=len(texts),
                binary=pin(binary), input=pin(inp), domains=pin(dom), receipt=pin(output))


def stage0():
    start = clock("STAGE0_BEGIN")
    pinfiles = [
        RB / "FROZEN_BUILDER_PINS.json", RB / "DEPENDENCIES.json",
        BANK2 / "FRESH_HANDOFF.json", FR / "FREEZE.json",
        ROOT / "results/bankrepair_1376_20261117/PINS.json",
        ROOT / "results/nogoodbank_1381_20261117/FREEZE.json",
        MC / "RULE_FREEZE.json", ROOT / "results/portfolio_1360_20261117/FREEZE.json",
    ]
    # FINAL_FREEZE also records old non-probing audit helpers. The actual
    # probing driver, source and support header are pinned in FREEZE.
    frozen_sources = {}
    for path in pinfiles:
        for origin, row in pin_rows(path.name, read(path)["accept_rule_source"] if path.parent.name.startswith("portfolio_1360") else read(path)):
            if row["path"] not in frozen_sources:
                frozen_sources[row["path"]] = dict(pin=check_pin(row), receipts=[str(path.relative_to(ROOT))])
            else:
                existing = frozen_sources[row["path"]]
                assert existing["pin"]["sha256"] == row["sha256"], (origin, row)
                existing["receipts"].append(str(path.relative_to(ROOT)))
    # The repair policy script itself has a preserved Git blob in the 1376 commit.
    for source, rev in (("scripts/br1376_run.py", "50d8ad4f8"),
                        ("scripts/pf1360_common.py", "9e965a020")):
        historical = subprocess.check_output(["git", "show", f"{rev}:{source}"], cwd=ROOT, timeout=10)
        assert (ROOT / source).read_bytes() == historical, ("PIN_MISMATCH", source)
        frozen_sources[source] = dict(pin=pin(ROOT / source), git_ref=rev)
    manifest = read(RB / "BULK_MANIFEST.json")
    for spec in manifest["files"]:
        path = ROOT / spec["path"]
        assert path.resolve().is_relative_to(OLD.resolve())
        check_pin(spec)
    for spec in read(RB / "INPUT_PINS.json")["rows"]:
        check_pin(spec["copy"])
    for spec in read(RB / "DEPENDENCIES.json")["pins"]:
        check_pin(spec)
    for tag in ("DECODE_MAIN_EN_a", "DECODE_MAIN_FI0"):
        seal = read(FR / ("SEAL_" + tag + ".json"))
        check_pin(seal["input"])
    checkpoint("PINS", status="PASS", manifest=pin(RB / "BULK_MANIFEST.json"),
               verified_files=len(manifest["files"]), verified_bytes=sum(x["bytes"] for x in manifest["files"]),
               source_pins=frozen_sources, pin_receipts=[pin(p) for p in pinfiles])
    ans = opened_answer("FI_c")
    p = read(OLD / "inputs/FI_c.json")
    k = ans["key"]
    assert legal(k, 29) and encrypt(ans["plaintext"], k, 29) == p["ciphertext"]
    assert physical(ans["plaintext"], k, 29) == p["ciphertext"]
    assert decrypt(p["ciphertext"], k, 29) == ans["plaintext"]
    truth_file("FI_c", k)
    w = read(BR / "outputs/ROUND_FI0.json")["certified_best"]
    truth_file("FI0", dict(q=w["q"], T=w["T"]))
    binary = G / "trace"
    timed(["clang++", "-std=c++17", "-O3", "-DNDEBUG", "scripts/bf1396_trace.cpp", "-o", binary], "COMPILE_TRACE", 90)
    finite = toy(binary, "TOY_TRACE")
    end = clock("STAGE0_END")
    assert end < 1200
    checkpoint("STAGE0", status="PASS", stage_seconds=end-start, toy=finite,
               round_trip=dict(case="FI_c", messages=9, characters=1027, independent=True))


def truth_file(tag, key):
    dest = G / "inputs" / (tag + ".logging-key")
    dest.write_text(" ".join(map(str, key["q"] + sum(key["T"], []))) + "\n")
    return dest


def trace_case(tag, nodes, deadline):
    old_binary = OLD / "refill"
    annotated = G / "trace"
    if tag == "FI_c":
        source = OLD / "inputs/DECODE_FI_c.txt"
    else:
        source = FB / "inputs/DECODE_MAIN_FI0.txt"
    dom = (OLD / "outputs/FI_c_CONT_PROBE.domains" if tag == "FI_c"
           else NG / "outputs/MAIN_FI0.domains")
    label = "TRACE_DOMAIN_" + tag
    seconds = min(1200, int(deadline - awake() - 30))
    assert seconds > 0
    inp = inputcopy(source, G / "inputs" / (label + ".txt"), seconds)
    checkpoint(label + "_PLAN", input=pin(inp), node_prefix=nodes, cap_ceiling=seconds, domains=pin(dom))
    plain = G / "outputs" / (label + "_REFERENCE.json")
    logged = G / "outputs" / (label + "_LOGGED.json")
    with ThreadPoolExecutor(max_workers=1) as one:
        future = one.submit(native, old_binary, inp, plain, seconds, "--freq-order", "--nodes", nodes, "--domains", dom)
        measured = native(annotated, inp, logged, seconds, "--freq-order", "--nodes", nodes,
                          "--domains", dom, "--truth-log", G / "inputs" / (tag + ".logging-key"))
        original = future.result()
    fields = ("expansion_hash", "nodes", "enqueued", "expanded", "beam_pruned",
              "trace_queries", "distinct_texts", "frontier_cap", "invalid_suffixes")
    assert measured["status"] == original["status"] == "NODE_SLICE"
    assert measured["nodes"] == nodes
    assert all(measured[key] == original[key] for key in fields), "TRACE_CHANGED_STATE_ORDER"
    trace_receipt(tag, logged, original, measured, fields, deadline)


def trace_receipt(tag, logged, original, measured, fields, deadline):
    events = Path(str(logged) + ".truth")
    pops, losses = [], []
    integers = {"node", "serial", "depth", "beam_rank", "decided", "cut_decided",
                "cut_depth", "cut_serial", "best_decided", "higher_priority", "same_priority", "sum_decided"}
    for line in events.read_text().splitlines():
        label, *values = line.split()
        if label == "POP":
            pops.append(dict(node=int(values[0]), serial=int(values[1]), depth=int(values[2]),
                             priority=float(values[3]), decided=int(values[4])))
        elif label == "LOSS":
            names = ("node", "serial", "depth", "beam_rank", "priority", "decided", "cut_priority",
                     "cut_decided", "cut_depth", "cut_serial", "best_priority", "best_decided",
                     "higher_priority", "same_priority", "sum_decided")
            loss = {key: int(v) if key in integers else float(v) for key, v in zip(names, values, strict=True)}
            loss["score_gap_to_cut"] = loss["cut_priority"] - loss["priority"]
            loss["mean_dominator_decided"] = loss.pop("sum_decided") / (loss["beam_rank"] - 1)
            losses.append(loss)
    assert pops and len(losses) <= 1
    cert_match = None
    if tag == "FI0":
        truth = flat(read(BR / "outputs/ROUND_FI0.json")["certified_best"])
        cert_match = any(flat(entry["witness"]) == truth for entry in witnesses(logged))
    assert awake() < deadline
    checkpoint("TRACE_" + tag, status="PASS", state_order_equal=True,
               counters={k: measured[k] for k in fields}, reference_seconds=original["elapsed_seconds"],
               logged_seconds=measured["elapsed_seconds"], truth_pops=len(pops),
               last_truth_pop=pops[-1], loss=losses[0] if losses else None,
               truth_certificate_in_prefix=cert_match, log=pin(events))


def recovered_trace():
    entries = [json.loads(line) for line in (R / "CLOCK.jsonl").read_text().splitlines()]
    start = next(entry["awake_seconds"] for entry in entries if entry["stage"] == "STAGE1_BEGIN")
    deadline = read(R / "START.json")["start_awake"] + start + 1800
    snapshot = G / "outputs/TRACE_DOMAIN_FI_c_REFERENCE_snapshot.json"
    original = read(snapshot)
    nodes = original["nodes"]
    checkpoint("TRACE_FIXED_PREFIX", reference=pin(snapshot), nodes=nodes,
               comparison="Same nodes and full rolling domain/order hash. The periodic reference has "
               "already expanded the last popped state's children; the node-stop replay has not.")
    # The initial controller owns its reference subprocess. Let it reap it
    # before another numerical child uses that slot.
    while True:
        events = [json.loads(line) for line in (R / "CHILDREN.jsonl").read_text().splitlines()]
        if any(ev["label"] == "TRACE_FI_c_REFERENCE" and ev["event"] == "reap" for ev in events):
            break
        if awake() >= deadline:
            raise TimeoutError("No available trace worker before Stage 1 cap")
        time.sleep(3)
    seconds = int(deadline - awake() - 90)
    assert seconds > 0
    inp = inputcopy(OLD / "inputs/DECODE_FI_c.txt", G / "inputs/TRACE_FIXED_FI_c.txt", seconds)
    logged = G / "outputs/TRACE_FIXED_FI_c.json"
    measured = native(G / "trace", inp, logged, seconds, "--freq-order", "--nodes", nodes,
                      "--domains", OLD / "outputs/FI_c_CONT_PROBE.domains", "--truth-log",
                      G / "inputs/FI_c.logging-key")
    fields = ("expansion_hash", "nodes", "expanded", "frontier_cap")
    assert measured["status"] == "NODE_SLICE"
    assert all(measured[key] == original[key] for key in fields), "TRACE_CHANGED_STATE_ORDER"
    trace_receipt("FI_c", logged, original, measured, fields, deadline)
    # Both original controllers have reaped their children by this point.
    trace_case("FI0", 10000, deadline)
    end = clock("STAGE1_END")
    checkpoint("STAGE1", status="PASS", stage_seconds=end-start,
               traces=["TRACE_FI_c.json", "TRACE_FI0.json"])


def stage1():
    assert read(R / "STAGE0.json")["status"] == "PASS"
    entries = [json.loads(line) for line in (R / "CLOCK.jsonl").read_text().splitlines()]
    start = next((entry["awake_seconds"] for entry in entries if entry["stage"] == "STAGE1_BEGIN"), None)
    if start is None:
        start = clock("STAGE1_BEGIN")
    deadline = read(R / "START.json")["start_awake"] + start + 1800
    trace_case("FI_c", 83146, deadline)
    trace_case("FI0", 10000, deadline)
    end = clock("STAGE1_END")
    checkpoint("STAGE1", status="PASS", stage_seconds=end-start,
               traces=["TRACE_FI_c.json", "TRACE_FI0.json"])


if __name__ == "__main__":
    {"stage0": stage0, "stage1": stage1, "recover": recovered_trace}[sys.argv[1]]()
