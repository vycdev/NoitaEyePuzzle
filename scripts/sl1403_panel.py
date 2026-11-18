"""Freeze the evaluation cohorts and score the four frozen SELECT38 rules."""
from collections import Counter
from pathlib import Path
import sys

from sl1403_replay import (
    ROOT, G, R, BP, BF, RB, FG, NC, OTHER, PANEL, FRESH, begin, clock, read, write,
    pin, verify, pushed, flat, sha, np, matrix, packet, jsonl, portfolio, frequent,
    validate, local_bank, summarize, roundtrip, MIN_CORRECT, PARAMETERS, scores, select,
)


def loaded_answer(tag):
    path = G / f"opened_{tag}.json"
    return read(path) if path.is_file() else None


def from_stream(input_path, stream, output=None):
    p = packet(input_path)
    records = [row["witness"] for row in jsonl(stream)] if stream else []
    pins = [pin(x) for x in (input_path, stream, output) if x is not None]
    bank = Path(input_path.read_text().splitlines()[-3])
    if records:
        validate(records, p, bank if local_bank(bank) else None)
        if local_bank(bank):
            pins.append(pin(bank))
    return p, records, pins


def make_row(cohort, tag, p, records, pins, truth, *, null=False, control=False,
             total=None):
    assert sum(map(len, p["ciphertext"])) == 1027
    known = sum(x is not None for r in p["crib"] for x in r)
    if truth:
        roundtrip(p, truth)
        exact = np.frombuffer(flat(truth), np.uint8)
        values = np.count_nonzero(matrix(records, p) == exact, axis=1)
        best = int(values.max()) if len(values) else None
    else:
        assert not records or null, (cohort, tag)
        best = None
    if not (null or best is not None and best >= MIN_CORRECT):
        assert total in (None, len(records)), (cohort, tag, "Incomplete pool for role")
    role = "null" if null else "wrong-only" if best is None or best < MIN_CORRECT else "control" if control else "target"
    assert not control or role == "control", (cohort, tag)
    public = dict(cohort=cohort, tag=tag, line="3/8" if known == 385 else "7/16" if known == 449
                  else "fully supplied control" if known == 1027 else f"{known}/1027",
                  known=known, role=role, best=best, retained=len(records),
                  total=len(records) if total is None else total,
                  exact_present=best == 1027, reference_text_sha256=sha(flat(truth)) if truth else None,
                  pins=pins)
    return public, p, records, truth


def joined(skip):
    for tag in PANEL + ("EN_c",):
        clock(f"Inventory 1400 {tag}")
        try:
            p, records, pins = portfolio(tag, check=tag not in PANEL)
            truth = loaded_answer(tag)
            yield make_row("1400 portfolio", tag, p, records, pins, truth,
                           null=tag == "gate_null", control=tag in ("EN_a", "FI0"))
            for beam in ("original", "wider"):
                p, records, pins = portfolio(tag, beam, check=False)
                yield make_row("1400 individual beams", f"{tag}/{beam}", p, records, pins, truth,
                               null=tag == "gate_null", control=tag in ("EN_a", "FI0"))
        except FileNotFoundError as error:
            if tag in PANEL:
                raise
            skip.append(f"1400 {tag}: {error}")
    for label in ("PREFIX_original", "PREFIX_wider", "PREFIX_WIDER_REBUILT"):
        base = ROOT / "generated/bp1400"
        p, records, pins = from_stream(base / f"inputs/{label}.txt",
                                       base / f"outputs/{label}.json.texts.jsonl")
        yield make_row("1400 fixed prefixes", label, p, records, pins, loaded_answer("FI0"), control=True)
    for path in sorted(BF.glob("GRADE_*.json")):
        label = path.stem.removeprefix("GRADE_")
        saved = read(path)
        tag = saved["tag"]
        seal = read(BF / f"SEAL_{label}.json")
        pins = [pin(path), pin(BF / f"SEAL_{label}.json")]
        inp = verify(seal["input"])
        stream = verify(seal["witness_stream"]) if seal["witness_stream"] else None
        p, records, artifacts = from_stream(inp, stream, verify(seal["output"]))
        assert len(records) == saved["certificates"]
        yield make_row("1396 development and controls", label, p, records, pins + artifacts,
                       loaded_answer(tag), null=tag == "gate_null", control=label.startswith("CONTROL_"))
    base = ROOT / "generated/bf1396"
    for variant in ("LOGGED", "REFERENCE"):
        label = "TRACE_DOMAIN_FI0_" + variant
        p, records, pins = from_stream(base / "inputs/TRACE_DOMAIN_FI0.txt",
                                       base / f"outputs/{label}.json.texts.jsonl")
        yield make_row("1396 fixed prefixes", label, p, records, pins, loaded_answer("FI0"), control=True)
    for path in sorted(RB.glob("SEAL_*.json")):
        saved = read(path)
        label = path.stem.removeprefix("SEAL_")
        if "count" not in saved or label.startswith("TOY"):
            continue
        if not (ROOT / saved["input"]["path"]).is_file():
            if saved["count"]:
                skip.append(f"1388 {label}: missing input with {saved['count']} certificates")
                continue
            inp = None
        else:
            inp = verify(saved["input"])
        raw = saved.get("witness_stream") or saved["top"]
        try:
            stream = verify(raw)
        except FileNotFoundError as error:
            skip.append(f"1388 {label}: {error}")
            continue
        tag = next((x for x in ("EN_b", "FI_c", "EN_a", "FI0", "gate_null") if x in label), None)
        truth = loaded_answer(tag)
        if not saved["count"] and inp is None:
            assert not list(jsonl(stream))
            yield dict(cohort="1388 bank rebuild", tag=label, line="3/8", known=385,
                       role="null" if tag == "gate_null" else "wrong-only", best=None, retained=0,
                       total=0, exact_present=False, reference_text_sha256=None,
                       pins=[pin(path), raw]), None, [], None
            continue
        p, records, pins = from_stream(inp, stream)
        assert len(records) == saved["count"], (label, len(records), saved["count"])
        yield make_row("1388 bank rebuild", label, p, records, pins + [pin(path)], truth,
                       null=tag == "gate_null", control=label.startswith("ROUND_"))
    partial = RB / "PARTIAL_DECODE_gate_null.json"
    item = read(partial)
    spec = item["recovered_complete_lines"]
    assert not list(jsonl(verify(spec))) and not item["observed_certificates"]
    yield dict(cohort="1388 bank rebuild", tag="DECODE_gate_null_interrupted", line="3/8", known=385,
               role="null", best=None, retained=0, total=0, exact_present=False, reference_text_sha256=None,
               diagnostic_interrupted=True, pins=[pin(partial), spec]), None, [], None

    for directory, roster in (
        ("fg1398", [(tag, None if tag.startswith("null") else tag) for tag in FRESH]
         + [("dev_en0", "en0"), ("dev_roundtrip_en0", "en0")]),
        ("nc1393", [(f"decode_{tag}_{cap}", tag) for tag, cap in
                    (("en0",1200),("en1",1200),("fi1",1200),("null_en0",1200),("en0",3600),("en1",3600))]
         + [(f"trace_{tag}", tag) for tag in ("en0","en1","fi0","fi1")]
         + [("trace_reference", "en0")]
         + [(f"fast_{tag}", truth) for tag, truth in (("dev_en0","en0"),("en1","en1"),("fi0","fi0"))]
         + [("frozen_en1", "en1")]
         + [(f"oracle_{tag}_k{k}", tag) for tag in ("en0","en1") for k in (1,2,4,8)]),
    ):
        for label, tag in roster:
            pins = []
            null = bool(tag and tag.startswith("null"))
            truth_tag = None if null else tag
            if label in ("dev_en0", "trace_reference"):
                truth_tag = None
            elif label == "dev_roundtrip_en0":
                truth_tag = "dev"
            elif label == "fast_dev_en0":
                truth_tag = "legacy_en0"
            try:
                p, records, truth, total = frequent(directory, label, tag, pins, truth_tag,
                                                    use_full_key=label == "dev_roundtrip_en0")
            except FileNotFoundError as error:
                if label in FRESH:
                    raise
                skip.append(f"{directory}/{label}: {error}")
                continue
            yield make_row("1398 fresh" if directory == "fg1398" and label in FRESH else
                           "1398 preflight" if directory == "fg1398" else "1393 development",
                           label, p, records, pins, truth, null=null, total=total,
                           control=label in ("dev_roundtrip_en0","trace_fi0","fast_fi0"))


def finite_sets():
    pairs = []
    for label in ("TOY_original", "TOY_wider", "TOY_SEARCH", "TOY_TRACE"):
        base = ROOT / ("generated/bp1400" if label in ("TOY_original", "TOY_wider") else "generated/bf1396")
        pairs.append((label, base / f"inputs/{label}.txt", base / f"outputs/{label}.json.texts.jsonl"))
    for path in sorted(RB.glob("SEAL_TOY*.json")):
        spec = read(path)
        if "count" in spec:
            pairs.append((path.stem.removeprefix("SEAL_"), verify(spec["input"]),
                          verify(spec["witness_stream"] or spec["top"])))
    for label, inp, stream in pairs:
        p, records, pins = from_stream(inp, stream)
        assert p["n"] == 7
        yield dict(tag=label, count=len(records), cards=p["n"], pins=pins), p, records


def stage1():
    begin(1, 1200)
    precheck = read(R / "STAGE0.json")
    assert precheck["status"] == "PASS"
    for spec in precheck["models"]:
        verify(spec)
    skipped = []
    rows = [record for record, *_ in joined(skipped)]
    old = read(BF / "STAGE3.json")
    historical = {}
    for name in ("saved_1383", "saved_1385"):
        cohort = old["cohorts"][name]
        historical[name] = {
            "rows": [dict(tag=x["tag"], decisions=x["rules"], role_scope="prior decision-only")
                     for x in cohort["rows"]],
            "counts": cohort["counts"],
        }
    path = R / "SELECTION_FREEZE.json"
    write(path, dict(status="FROZEN", datasets=rows, unavailable=skipped,
                     finite_controls=[row for row, *_ in finite_sets()],
                     legacy_decision_only=historical, replay_105=pin(BF / "STAGE3.json"),
                     scope="All saved 1027-character pools in the named input scope. Retained top 1000 as historically available on 7/16. The finite seven-card checks have separate scope. Shared input lineage means repeats are not independent.",
                     rules={"R0": "Frozen top-score gap and order-four floor.",
                            "R2R0": "Frozen R2 first, then R0.",
                            "R2R0_TOP": "Keep R0 if it passes. If frozen R2 passes, prefer the top-scored certificate above the same floor, else its medoid. Otherwise abstain.",
                            "R2R0_TOP_WIDE": "Same as R2R0_TOP, plus when both baselines abstain, return the top score if the original top-20 medoid clears the readability floor, all top-20 are within 3% of that medoid, and the top certificate clears the floor by at least .10."},
                     constants=dict(floor=-2.46, R0_gap_strict=.00533242767891994, R2_top=20,
                                    R2_radius=.02, wide_radius=.03, wide_floor_cushion=.10),
                     parameter_counts=PARAMETERS,
                     model_tables=precheck["models"],
                     prior_protocols=[pin(BP / "PORTFOLIO_FREEZE.json"), pin(FG / "FREEZE.json")],
                     pick_order=["fewest false accepts on null and wrong-only pools, with zero required for success",
                                 "most target pools returned at at least 1007/1027",
                                 "most exact returns where exact present, across targets and controls",
                                 "fewest parameters", "declaration order for any remaining tie"],
                     success="Zero false accepts across scored pools and five of five named pooled 3/8 plants pass the control criterion.",
                     control_rule="At least 1007/1027 characters, every residual certified ciphertext-equivalent by two legal keys, and exact all-nine re-encryption. Report exact reproduction separately because the owner gate accepts proven equivalent alternatives at 98%.",
                     pins=[pin(ROOT / f"scripts/{name}.py") for name in
                           ("sl1403_rule","sl1403_replay","sl1403_common","sl1403_panel","mc1383_run")],
                     **clock("Stage 1 checkpoint", 1)))


def stage2():
    begin(2, 2100)
    path = R / "SELECTION_FREEZE.json"
    commit = pushed(path)
    freeze = read(path)
    for spec in freeze["pins"] + freeze["model_tables"] + freeze["prior_protocols"]:
        verify(spec)
    choices = tuple(PARAMETERS)
    records = []
    skipped = []
    for expected, (public, p, pool, truth) in zip(freeze["datasets"], joined(skipped), strict=True):
        assert public == expected, (public, expected)
        rows = summarize(p, pool, truth, choices) if p is not None else {
            "rules": {name: dict(returned=False, correct=None, false_accept=False, exact=False,
                                 equivalent=False, order4=None, text_sha256=None) for name in choices},
            "at_floor": 0,
        }
        records.append(dict({key: value for key, value in public.items() if key != "pins"}, **rows))
    assert skipped == freeze["unavailable"]
    toy = []
    for expected, (item, p, pool) in zip(freeze["finite_controls"], finite_sets(), strict=True):
        assert expected == item
        texts = matrix(pool, p)
        s5 = np.array([w["S_unknown_mean"] for w in pool])
        s4 = scores(texts, p, 4)
        picks = {name: select(name, texts, s5, s4) for name in choices}
        toy.append(dict({k: v for k, v in item.items() if k != "pins"},
                        returns={k: sha(texts[v].tobytes()) if v is not None else None for k, v in picks.items()}))
    groups = sorted({record["cohort"] for record in records})
    table = {}
    for name in choices:
        panel = {row["tag"]: row["rules"][name] for row in records if row["cohort"] == "1400 portfolio"}
        totals = Counter()
        by_group = {}
        for group in groups:
            counts = Counter()
            for row in records:
                if row["cohort"] != group:
                    continue
                result = row["rules"][name]
                role = row["role"]
                counts["sets"] += 1
                counts["returns"] += result["returned"]
                counts["false_accepts"] += result["false_accept"]
                counts["null_or_wrong_false_accepts"] += result["false_accept"] and role in ("null","wrong-only")
                counts["target_passes"] += role == "target" and (result["correct"] or 0) >= MIN_CORRECT
                counts["exact_if_present"] += row["exact_present"] and result["exact"]
                counts["control_passes"] += role == "control" and (result["correct"] or 0) >= MIN_CORRECT
            totals.update(counts)
            by_group[group] = dict(counts)
        totals["panel_passes"] = sum((panel[tag]["correct"] or 0) >= MIN_CORRECT for tag in PANEL[:-1])
        table[name] = dict(total=dict(totals), cohorts=by_group)
    def order(name):
        row = table[name]["total"]
        return (row["null_or_wrong_false_accepts"], -row["target_passes"],
                -row["exact_if_present"], PARAMETERS[name], choices.index(name))
    chosen = min(choices, key=order)
    ok = table[chosen]["total"]["false_accepts"] == 0 and table[chosen]["total"]["panel_passes"] == 5
    write(R / "STAGE2.json", dict(status="PASS" if ok else "FAIL", chosen=chosen,
                                 ranking=sorted(choices, key=order), table=table,
                                 stage1_origin_commit=commit, rows=records, finite_controls=toy,
                                 **clock("Stage 2 checkpoint", 2)))
    write(R / "CHOSEN_RULE.json", dict(status="FROZEN" if ok else "FAILED", rule=chosen,
                                      implementation=pin(ROOT / "scripts/sl1403_rule.py"),
                                      evaluation=pin(R / "STAGE2.json")))


if __name__ == "__main__":
    {"freeze": stage1, "score": stage2}[sys.argv[1]]()
