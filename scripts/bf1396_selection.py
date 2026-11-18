"""Replay the frozen selection rules and independently grade complete cases."""
from bf1396_common import *
import heapq

CONTROL_TAGS = {
    "DECODE_MAIN_EN_a": ("EN_a", "en"),
    "DECODE_MAIN_FI0": ("FI0", "fi"),
    "DECODE_SECOND_EN": ("EN1", "en"),
    "DECODE_MAIN_NULL": (None, "en"),
}


def selection_counts(rows):
    return {
        name: dict(returns=sum(row["rules"][name]["returned"] for row in rows),
                   false_accepts=sum(row["rules"][name]["false_accept"] for row in rows))
        for name in ("R0", "R2", "R2R0")
    }


def merge_rows(row):
    rules = {name: row["rules"][name] for name in ("R0", "R2")}
    rules["R2R0"] = dict(rules["R2"] if rules["R2"]["returned"] else rules["R0"])
    return dict(tag=row["tag"], rules=rules, certificates=row["certificates"])


def jsonlines(path):
    with Path(path).open() as stream:
        return [json.loads(line) for line in stream]


def check_1383():
    """R2R0 depends only on the two frozen, per-set decisions, including abstentions."""
    freeze = read(MC / "RULE_FREEZE.json")
    check_pin(freeze["calibration"])
    data = read(MC / "CALIBRATION.json")
    assert len(data["sets"]) == data["sets_count"] == 27
    rows = []
    parsing = {"P": Path}
    defs("mc1383_run.py", {"parse"}, parsing)
    for row in data["sets"]:
        info = merge_rows(row)
        rows.append(info)
        files = [ROOT / spec["path"] for spec in row["files"]]
        for spec, path in zip(row["files"], files):
            if path.is_file():
                check_pin(spec)
        label = row["tag"]
        if label.startswith(("el1378_", "bfb1374_")) and files[0].is_file():
            records = jsonlines(files[0])
            if records:
                plant = label.split("_")[-1]
                if "LADDER" in label:
                    plant = label.split("_")[2]
                root1383 = files[0].parents[1]
                family = root1383.parent / "el1378"
                inp = root1383 / "inputs/PILOT_fi1.txt" if plant == "fi1" else family / "inputs" / f"DECODE_{plant}.txt"
                p = parsing["parse"](inp)
                texts = np.array([list(flat(x["witness"])) for x in records], dtype=np.uint8)
                scores = np.array([x["witness"]["S_unknown_mean"] for x in records])
                old4 = scoring(texts, p, 4)
                assert np.max(np.abs(scores - scoring(texts, p, 5))) < 1e-9, label
                for name in ("R0", "R2"):
                    idx = applyrule(name, texts, scores, old4)
                    selected = hashlib.sha256(texts[idx].tobytes()).hexdigest() if idx is not None else None
                    assert selected == info["rules"][name]["text_sha256"], (label, name, selected)
                info["evidence"] = "raw certificate replay, then frozen answer grade by identical selected hash"
            else:
                assert not any(info["rules"][name]["returned"] for name in ("R0", "R2"))
                info["evidence"] = "raw empty certificate set"
        else:
            info["evidence"] = "exact composition of pinned per-set decisions and grades"
            info["missing_raw_files"] = [str(path.relative_to(ROOT)) for path in files if not path.is_file()]
    counts = selection_counts(rows)
    for rule in ("R0", "R2"):
        assert counts[rule]["returns"] == data["summary"][rule]["sets_returned"]
        assert counts[rule]["false_accepts"] == data["summary"][rule]["false_accepts"]
    return dict(rows=rows, counts=counts, calibration=pin(MC / "CALIBRATION.json"))


def check_1385():
    rows = []
    stored = read(RB / "RULE_CHOICE.json")["regrades"]
    for tag, (plant, lang) in CONTROL_TAGS.items():
        source = FB / "outputs" / (tag + "_top1000.jsonl")
        saved = next(row for row in stored if row["tag"] == tag)
        check_pin(saved["source"])
        p = parse_input(FB / "inputs" / (tag + ".txt"))
        p["language"] = lang
        answer = flat(read(BR / "outputs" / f"ROUND_{plant}.json")["certified_best"]) if plant else None
        rules, _, _ = select(jsonlines(source), p, answer, plant is None)
        for name in ("R0", "R2"):
            for field in ("returned", "correct", "false_accept", "text_sha256"):
                assert rules[name][field] == saved["rules"][name][field], (tag, name, field)
        rows.append(dict(tag=tag, rules=rules, source=pin(source)))
    return dict(rows=rows, counts=selection_counts(rows))


def check_1388():
    rows = []
    toy = None
    for seal in sorted(RB.glob("SEAL_*.json")):
        data = read(seal)
        if "count" not in data:
            continue  # Probe receipts have no candidate stream.
        ck = check_pin(data["top"])
        records = jsonlines(ROOT / ck["path"])
        tag = seal.stem.removeprefix("SEAL_")
        assert len(records) == min(1000, data["count"]), (tag, len(records), data["count"])
        if tag == "TOY7_FINAL":
            p = parse_input(ROOT / data["input"]["path"])
            texts = np.array([list(flat(x["witness"])) for x in records], dtype=np.uint8)
            order5 = scoring(texts, p, 5)
            order4 = scoring(texts, p, 4)
            picks = {r: applyrule(r, texts, order5, order4) for r in ("R0", "R2")}
            toy = dict(certificates=len(records), R0_returned=picks["R0"] is not None,
                       R2_returned=picks["R2"] is not None,
                       R2R0_returned=any(i is not None for i in picks.values()),
                       scope="Finite 7-card enumeration; no 1027-character false-accept classification.")
            continue
        label = next((label for label in ("EN_b", "FI_c", "gate_null", "EN_a", "FI0") if label in tag), None)
        assert label or not records, tag
        answer = None
        if records and label in ("EN_b", "FI_c"):
            answer = flat(opened_answer(label))
        if records and label in ("EN_a", "FI0"):
            answer = flat(read(BR / "outputs" / f"ROUND_{label}.json")["certified_best"])
        p = parse_input(ROOT / data["input"]["path"]) if records else {"crib": [], "language": "en"}
        p["language"] = "fi" if label and label.startswith("FI") else "en"
        rules, _, _ = select(records, p, answer, label == "gate_null")
        rows.append(dict(tag=tag, certificates=data["count"], rules=rules, source=ck))
    partial = read(RB / "PARTIAL_DECODE_gate_null.json")
    check_pin(partial["recovered_complete_lines"])
    assert partial["observed_certificates"] == 0
    rules, _, _ = select([], {"crib": [], "language": "en"}, None, True)
    rows.append(dict(tag="DECODE_gate_null_interrupted", certificates=0, rules=rules,
                     source=partial["recovered_complete_lines"], cap_completed=False))
    return dict(rows=rows, counts=selection_counts(rows), toy=toy)


def freeze_selection():
    clock("STAGE3_BEGIN")
    assert (R / "STAGE2.json").is_file()
    cohorts = dict(saved_1383=check_1383(), saved_1385=check_1385(), saved_1388=check_1388())
    total = selection_counts([row for group in cohorts.values() for row in group["rows"]])
    chosen = "R2R0" if not total["R2R0"]["false_accepts"] else "R2"
    checkpoint("STAGE3", status="FROZEN_BEFORE_STAGE4", chosen=chosen, counts=total, cohorts=cohorts,
               rule="Return frozen R2 if it returns. Otherwise return frozen R0 if it returns. Otherwise abstain.",
               false_accept="Return on a null, or fewer than 1007 of 1027 correct on a plant.",
               selection_source=pin(Path(__file__)), frozen_rule_source=pin(ROOT / "scripts/mc1383_run.py"),
               tables={lang: pin(OLD / f"lm_{lang}.bin") for lang in ("en", "fi")},
               thresholds=dict(order4_floor=FLOOR, R0_gap_strict=MARGIN,
                               R2_medoid_top=20, R2_cluster_fraction=.02))


def validate_selected(record, p, bank):
    k = {field: record[field] for field in ("q", "T")}
    pt = record["plaintext"]
    assert certificate(p, k, pt) and legal(k, p["n"], p["a"])
    assert encrypt(pt, k, p["n"]) == p["ciphertext"]
    assert physical(pt, k, p["n"]) == p["ciphertext"]
    assert decrypt(p["ciphertext"], k, p["n"]) == pt
    if bank:
        allowed = [set(rows) for rows in bankread(bank)]
        assert all(tuple(row) in allowed[i] for i, row in enumerate(k["T"]))


def grade_decode(tag, label, inp, output, outcome, cap, rule):
    """Seal solver artifacts before reading truth, even for opened controls."""
    packets = {"EN_a": ("EN_a", "en"), "FI0": ("FI0", "fi")}
    null = tag == "gate_null"
    bank = Path(inp.read_text().splitlines()[-3])
    stream = Path(str(output) + ".texts.jsonl")
    checkpoint("SEAL_" + label, output=pin(output), input=pin(inp), bank=pin(bank),
               witness_stream=pin(stream) if stream.exists() else None, seconds=cap)
    p = parse_input(inp)
    p["language"] = "fi" if tag.startswith("FI") else "en"
    if null:
        answer = None
    elif tag in packets:
        answer = read(BR / "outputs" / f"ROUND_{tag}.json")["certified_best"]
        answer = dict(plaintext=answer["plaintext"], key=dict(q=answer["q"], T=answer["T"]))
    else:
        answer = opened_answer(tag)
    truth = flat(answer) if answer else None
    if answer:
        k = answer["key"]
        assert legal(k, p["n"], p["a"]) and physical(answer["plaintext"], k, p["n"]) == p["ciphertext"]
    top = []
    hist = collections.Counter()
    readable = 0
    best_order4 = -math.inf
    count = 0
    tr = np.frombuffer(truth, dtype=np.uint8) if truth else None
    entries = iter(witnesses(output))
    while batch := list(itertools.islice(entries, 512)):
        texts = np.array([list(flat(entry["witness"])) for entry in batch], dtype=np.uint8)
        order4 = scoring(texts, p, 4)
        order5 = scoring(texts, p, 5)
        readable += int(np.count_nonzero(order4 >= FLOOR))
        best_order4 = max(best_order4, float(order4.max()))
        if tr is not None:
            hist.update(map(int, np.count_nonzero(texts == tr, axis=1)))
        for i, entry in enumerate(batch):
            score = entry["witness"]["S_unknown_mean"]
            assert abs(score - order5[i]) < 1e-9
            item = (score, -count, entry)
            if len(top) < 20:
                heapq.heappush(top, item)
            elif item[:2] > top[0][:2]:
                heapq.heapreplace(top, item)
            count += 1
    assert count == outcome["distinct_texts"]
    records = [entry for _, _, entry in sorted(top, reverse=True)]
    rules, _, _ = select(records, p, truth, null)
    returned = rules[rule]
    output_pin = None
    residuals = None
    if returned["returned"]:
        selected = next(entry["witness"] for entry in records
                        if hashlib.sha256(flat(entry["witness"])).hexdigest() == returned["text_sha256"])
        validate_selected(selected, p, bank)
        destination = G / "outputs" / (label + "_RETURNED.json")
        write(destination, selected)
        output_pin = pin(destination)
        if truth:
            residuals = [i for i, (x, y) in enumerate(zip(flat(selected), truth, strict=True)) if x != y]
            assert len(residuals) == 1027 - returned["correct"]
    best_correct = max(hist, default=None)
    key_present = None
    if answer:
        allowed = [set(rows) for rows in bankread(bank)]
        key_present = sum(tuple(row) in allowed[i] for i, row in enumerate(answer["key"]["T"]))
    summary = dict(tag=tag, label=label, cap_seconds=cap, elapsed_seconds=outcome["elapsed_seconds"],
                   status=outcome["status"], certificates=count, cert_floor_or_above=readable,
                   max_order4=best_order4 if count else None, best_correct=best_correct, correct_histogram=dict(hist),
                   rules=rules, chosen=rule, returned_correct=returned["correct"], returned=returned["returned"],
                   independent_all_nine_round_trip=bool(output_pin), selected_witness=output_pin,
                   pass98=bool(residuals is not None and returned["correct"] >= MIN_CORRECT),
                   residuals_ciphertext_equivalent=(residuals is not None) if returned["returned"] else None,
                   residual_positions=residuals, planted_rows_present=key_present,
                   clean_null=bool(not readable and not returned["returned"]) if null else None,
                   first_certificate_seconds=outcome.get("first_certificate_seconds"),
                   nodes=outcome["nodes"], max_depth=outcome["maximum_depth"],
                   beam_pruned=outcome["beam_pruned"], frontier_cap=outcome["frontier_cap"],
                   root_variable_masks=outcome.get("root_variable_masks"),
                   state_domain_masks=outcome.get("state_domain_masks"),
                   peak_rss_bytes=outcome["peak_rss_bytes"], expansion_hash=outcome["expansion_hash"])
    checkpoint("GRADE_" + label, **summary)
    return summary


if __name__ == "__main__":
    freeze_selection()
