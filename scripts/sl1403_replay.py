"""Replay the named saved synthetic certificate pools, then grade frozen rules."""
import gzip
import json
from pathlib import Path
import sys

from sl1403_common import (
    ROOT, R, G, FLOOR, MIN_CORRECT, begin, clock, read, write, pin, verify,
    pushed, extract, flat, sha, matrix, scores, np, itertools, parse_input,
    key_tuple, bankread, verify_batch, roundtrip, decrypt, readers,
)
from sl1403_rule import PARAMETERS, medoid, select

RESULTS = ROOT / "results"
BP = RESULTS / "bankport3_1400_20261118"
BF = RESULTS / "bankfinish_1396_20261118"
RB = RESULTS / "bankrebuild_1388_20261117"
FG = RESULTS / "freshgate716b_1398_20261118"
NC = RESULTS / "nodecost2_1393_20261117"
OTHER = ROOT.parent / "NoitaEyePuzzle"
ASSETS = ROOT / "generated/rb1388"
PANEL = ("EN_a", "FI0", "EN_b", "FI_c", "FI_b", "gate_null")
FRESH = ("en0", "en1", "fi0", "fi1", "null_en0")
FREQUENT_PARSER = {"P": Path}
extract("mc1383_run.py", {"parse"}, FREQUENT_PARSER)


def jsonl(path):
    with (gzip.open(path, "rb") if path.suffix == ".gz" else path.open("rb")) as stream:
        for line in stream:
            yield json.loads(line)


def packet(path, bank_line=True):
    p = parse_input(path) if bank_line else FREQUENT_PARSER["parse"](path)
    p["readers"] = readers(p["n"], p["a"])
    p["crib"] = [[None if x is None or x < 0 else x for x in row] for row in p["crib"]]
    lines = path.read_text().splitlines()
    lm, s = (lines[-5], lines[-2]) if bank_line else (lines[-6], lines[-3])
    assert "lm_" in lm and "S_" in s, path
    for field, src in (("lm_path", lm), ("S_path", s)):
        p[field] = str(ASSETS / src.split("/")[-1])
    p["language"] = "fi" if lm.endswith("lm_fi.bin") else "en"
    return p


def validate(witnesses, p, bank=None):
    if not witnesses:
        return
    # The frequent pools have no row bank. Keep the same independent physical
    # replay and fixed name/row checks without imposing another restriction.
    allowed = ([set(rows) for rows in bankread(bank)] if bank
               else [set(tuple(w["T"][i]) for w in witnesses) for i in range(p["a"])])
    records = iter(witnesses)
    while batch := list(itertools.islice(records, 256)):
        verify_batch(batch, p, allowed)


def historical_answer_sha(tag):
    if tag in ("EN_a", "FI0"):
        return read(BP / "CONTROL_REFERENCE.json")["references"][tag]["exact_text_sha256"]
    if tag == "FI_c":
        return read(BF / "GRADE_SEARCH_FI_c.json")["rules"]["R0"]["text_sha256"]
    return read(BP / f"GRADE_{tag}.json")["returned_text_sha256"]


def truth_for(tag, records, p):
    expected = historical_answer_sha(tag)
    w = next(w for w in records if sha(flat(w)) == expected)
    return roundtrip(p, w)


def local_bank(path):
    return any(path.is_relative_to(ROOT / f"generated/{folder}") for folder in ("bp1400", "bf1396", "rb1388"))


def portfolio(tag, single=None, check=True):
    seal_path = BP / f"SEAL_{tag}.json"
    seal = read(seal_path)
    pooled, pins = {}, [pin(seal_path)]
    for run in seal["runs"]:
        if single is not None and run["beam"] != single:
            continue
        inp = verify(run["input"])
        pins.append(run["input"])
        p = packet(inp)
        bank_path = ROOT / inp.read_text().splitlines()[-3]
        if local_bank(bank_path):
            pins.append(pin(bank_path))
        else:
            bank_path = None
        if not run["stream"]:
            assert seal["counts"][run["beam"]] == 0
            pins.append(pin(verify(run["output"])))
            continue
        stream = verify(run["stream"])
        pins.append(run["stream"])
        records = [r["witness"] for r in jsonl(stream) if r["seconds"] <= 1200]
        assert len(records) == seal["counts"][run["beam"]]
        if check:
            validate(records, p, bank_path)
        for w in records:
            old = pooled.setdefault(key_tuple(w), w)
            assert flat(old) == flat(w)
    if single is None:
        assert len(pooled) == seal["unique_certificate_keys"]
    return p, list(pooled.values()), pins


def frequent(directory, run_tag, case, pins, truth_tag=None, use_full_key=False):
    base = OTHER / f"generated/{directory}"
    inp = base / "inputs" / f"{run_tag}.txt"
    output = base / "outputs" / f"{run_tag}.json"
    stream = output.with_suffix(".json.texts.jsonl")
    metadata = output.with_suffix(".json.certificates.jsonl")
    p = packet(inp, False)
    known = read(output)["distinct_texts"]
    rows = list(jsonl(stream))
    assert len(rows) == min(1000, known)
    witness = [row["witness"] for row in rows]
    truth = None
    pins.extend(pin(x) for x in (inp, output, stream))
    if truth_tag is not None:
        if directory == "fg1398" and truth_tag in FRESH:
            answer = base / "answers" / f"{truth_tag}.json"
            spec = next(row["answer"] for row in read(FG / "SEALED_INPUTS.json")["rows"]
                        if row["case"] == truth_tag)
            verify(spec, answer)
            truth = read(answer)
            pins.append(pin(answer))
        elif truth_tag == "legacy_en0":
            grade = RESULTS / "multicert_1383_20261117/REGRADE_DECODE_en0.json"
            expected = read(grade)["returns"]["R0"]["text_sha256"]
            truth = next((w for w in witness if sha(flat(w)) == expected), None)
            if truth is None:
                raise FileNotFoundError("Opened development exact witness for 1393 fast_dev_en0 absent from its retained pool")
            pins.append(pin(grade))
        elif use_full_key:
            truth = dict(q=p["q"], T=p["T"])
            truth["plaintext"] = decrypt(p["ciphertext"], truth, p["n"])
        else:
            tracker = OTHER / "generated/nc1393/inputs" / f"truth_{truth_tag}.txt"
            data = list(map(int, tracker.read_text().split()))
            n, a = p["n"], p["a"]
            assert len(data) == (a+1)*n
            truth = dict(q=data[:n], T=[data[n*i:n*(i+1)] for i in range(1, a+1)])
            truth["plaintext"] = decrypt(p["ciphertext"], truth, n)
            pins.append(pin(tracker))
        roundtrip(p, truth)
    if known:
        meta = list(jsonl(metadata))
        pins.append(pin(metadata))
        assert len(meta) == known
        best = sorted(meta, key=lambda r: -r["S"])[:len(rows)]
        assert [r["rank"] for r in rows] == [r["rank"] for r in best]
        assert [sha(flat(w)) for w in witness] == [r["text_sha256"] for r in best]
        assert np.allclose([w["S_unknown_mean"] for w in witness], [r["S"] for r in best], rtol=0, atol=1e-10)
        validate(witness, p)
    return p, witness, truth, known


def summarize(p, records, truth, names):
    texts = matrix(records, p)
    order5 = np.array([w["S_unknown_mean"] for w in records])
    order4 = scores(texts, p, 4)
    target = np.frombuffer(flat(truth), np.uint8) if truth else None
    accuracy = np.count_nonzero(texts == target, axis=1) if truth else None
    result = {}
    for rule in names:
        index = select(rule, texts, order5, order4)
        correct = int(accuracy[index]) if index is not None and truth else None
        if index is not None:
            roundtrip(p, records[index])
        below = index is not None and (correct is None or correct < MIN_CORRECT)
        result[rule] = dict(returned=index is not None, correct=correct, false_accept=below,
                            exact=correct == 1027, equivalent=bool(index is not None and truth),
                            order4=float(order4[index]) if index is not None else None,
                            text_sha256=sha(texts[index].tobytes()) if index is not None else None)
    return dict(rules=result, at_floor=int(np.count_nonzero(order4 >= FLOOR)),
                best=int(accuracy.max()) if accuracy is not None and len(accuracy) else None,
                count=len(records))


def replay_panel():
    rows, all_pins = {}, {}
    for tag in PANEL:
        clock(f"replay 1400 {tag}", 0)
        p, records, pins = portfolio(tag)
        truth = truth_for(tag, records, p) if tag != "gate_null" else None
        if truth:
            write(G / f"opened_{tag}.json", truth)
        row = summarize(p, records, truth, ("R0", "R2", "R2R0"))
        expected = read(BP / f"GRADE_{tag}.json")
        assert row["rules"]["R2R0"]["text_sha256"] == expected["returned_text_sha256"], tag
        assert row["rules"]["R2R0"]["correct"] == expected["correct"], tag
        assert row["at_floor"] == expected["certificates_at_floor"], tag
        if expected["rule"]:
            assert row["rules"][expected["rule"]]["text_sha256"] == expected["returned_text_sha256"]
        if tag in ("EN_a", "FI0"):
            assert row["rules"]["R2R0"]["correct"] == {"EN_a": 1014, "FI0": 1026}[tag]
        rows[tag] = row
        all_pins[tag] = pins
    for tag in ("EN_a", "FI0"):
        label = "CONTROL_" + tag
        seal = read(BF / f"SEAL_{label}.json")
        p = packet(verify(seal["input"]))
        stream = verify(seal["witness_stream"])
        expected = read(BF / f"GRADE_{label}.json")
        records = [r["witness"] for r in jsonl(stream)]
        bank = ROOT / seal["bank"]["path"]
        validate(records, p, verify(seal["bank"]) if local_bank(bank) else None)
        row = summarize(p, records, read(G / f"opened_{tag}.json"), ("R0", "R2", "R2R0"))
        for rule in row["rules"]:
            for field in ("correct", "text_sha256", "returned"):
                assert row["rules"][rule][field] == expected["rules"][rule][field], (tag, rule, field)
        rows["1396_" + tag] = row
        all_pins["1396_" + tag] = [seal[key] for key in ("input", "witness_stream", "bank")]
    write(G / "stage0_panel.json", dict(rows=rows, all_pins=all_pins))
    return rows, all_pins


def stage0():
    if len(sys.argv) > 2 and sys.argv[2] == "resume-panel":
        clock("Resume verified Stage 0 panel", 0)
        prior = read(G / "stage0_panel.json")
        rows, all_pins = prior["rows"], prior["all_pins"]
        for items in all_pins.values():
            for spec in items:
                if spec["path"].startswith(("generated/ng1381/", "generated/br1376/")):
                    continue
                verify(spec)
    else:
        rows, all_pins = replay_panel()
    known = read(BF / "GRADE_CONTROL_EN_a.json")["selected_witness"]
    known_key = read(verify(known))
    roundtrip(packet(verify(read(BF / "SEAL_CONTROL_EN_a.json")["input"])), known_key)
    all_pins["1396_EN_a"].append(known)
    pins = []
    p, records, truth, total = frequent("fg1398", "en1", "en1", pins, "en1")
    ptext = matrix(records, p)
    five = np.array([w["S_unknown_mean"] for w in records])
    ranked = np.argsort(-five, kind="stable")
    near, spread = medoid(ptext, ranked)
    row = summarize(p, records, truth, ("R0", "R2", "R2R0"))
    diagnostic = FG / "READABILITY.json"
    old = read(diagnostic)
    subset = ptext[ranked[:20]]
    historical_consensus = np.array([np.bincount(column, minlength=27).argmax() for column in subset.T])
    previous_near = int(np.argmin(np.count_nonzero(subset != historical_consensus, axis=1)))
    previous_spread = int(np.count_nonzero(subset != subset[previous_near], axis=1).max())
    assert previous_spread == old["max_top20_distance"] == 27
    old4 = scores(ptext, p, 4)
    assert abs(old4[ranked[previous_near]] - old["r2_nearest_old4"]) < 1e-12
    assert not row["rules"]["R2"]["returned"] and spread > 20
    pins.append(pin(diagnostic))
    seal = read(FG / "SEAL_en1.json")
    for spec in [seal["input"], *seal["files"]]:
        if spec["path"].endswith((".txt", ".texts.jsonl", ".certificates.jsonl")):
            verify(spec, OTHER / spec["path"])
    assert total == seal["certificates"]
    assert row["best"] == 1027 and sha(flat(records[0])) == sha(flat(truth))
    rows["1398_en1"] = dict(row, total=total, r2_spread=spread, r2_near_order4=float(old4[near]),
                                 diagnostic_spread=previous_spread,
                                 discrepancy="The saved diagnostic picks the lowest letter code at tied positions. Frozen R2 picks the tied code first in rank order. Both abstain.")
    all_pins["1398_en1"] = pins
    models = [pin(ASSETS / f"{stem}_{lang}.bin") for stem in ("lm", "S") for lang in ("en", "fi")]
    prior_models = read(FG / "FREEZE.json")["tables"]
    assert {row["sha256"] for row in models} == {row["sha256"] for row in prior_models}
    write(R / "STAGE0.json", dict(status="PASS", rows=rows, pins=all_pins, models=models,
                                roundtrip=dict(case="EN_a", messages=9, characters=1027),
                                **clock("Stage 0 checkpoint", 0)))


if __name__ == "__main__" and sys.argv[1] == "stage0":
    stage0()
