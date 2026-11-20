"""Open only the named synthetic answers, after a seal or for control filtering."""
import json
from pathlib import Path
from random import Random
import sys

from cl1466_engine import load_case
from ds1484_packets import replay
from lr1517_run import MINIMUM, OLD29, OLD30, file_pool, write_pool
from lr1517_runtime import OUT, ROOT, WORK, checked, checkpoint, pin, read, setup
from ro25_inputs import LAYOUTS, frame, from_data, menu, solver_data
from sg1470_packets import materialize, normalized_hash, scope


def answer29(label):
    protocol = read(OLD29 / "FRESH_PROTOCOL.json")
    seal = read(OLD29 / "FRESH_INPUT_SEAL.json")
    saved = ROOT / "generated/ro25b_1506/evaluator/seed.json"
    assert pin(saved)["sha256"] == protocol["seed_sha256"]
    seeds = read(saved)
    rng = Random(seeds["layout"])
    chosen = protocol["layout_candidates"]["stride"] + rng.sample(protocol["layout_candidates"]["floor"], 2)
    rng.shuffle(chosen)
    index = list(LAYOUTS).index(label)
    name = chosen[index]
    readers = next(row["readers"] for row in menu() if row["id"] == name)
    rng = Random(seeds["draws"])
    source_seed, key_seed = [(rng.getrandbits(64), rng.getrandbits(64))
                             for _ in range(index+1)][-1]
    books = read(checked(protocol["sources"]))["books"]
    book = books[index]
    assert book["case"] == label
    source, _ = scope()
    row = dict(case=label, readers=readers, source_seed=source_seed, key_seed=key_seed)
    _, raw, key, offsets, tries, _ = materialize(row, book, source)
    assert raw.pop("sites") == readers
    case = frame(from_data(raw))
    packet = dict(case.packet(), readers=readers)
    regenerated = solver_data(case)
    regenerated.update(lm=f"lm_{label[:2]}.bin", source_model=f"S_{label[:2]}.bin")
    public = read(checked(seal["packet"]))[label]
    assert json.loads(json.dumps(regenerated)) == public
    assert normalized_hash(dict(layout=name, key=key, packet=packet, offsets=offsets,
                                row_rejections=tries)) == seal["answer_sha256"][label]
    return name, replay(packet, key)


def answer30(case):
    spec = read(OLD30 / "CONTROL_INPUTS.json")["cases"]["fi1"]["archived_answer"]
    sibling = ROOT.with_name("NoitaEyePuzzle-lane3") / spec["path"]
    raw = read(checked(dict(spec, path=str(sibling))))
    key = {field: raw[field] if field in raw else raw["key"][field]
           for field in ("q", "T", "plaintext")}
    return "floor-00", replay(case.packet(), key)


def distance(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def filter_controls(stage, path):
    assert stage == "DEV"
    assert read(OUT / "STAGE1.json")["status"] == "CONTINUE"
    result, counts = {}, {}
    for label, layouts in read(path).items():
        _, truth = answer29(label.removesuffix("_removed"))
        result[label], counts[label] = {}, {}
        for layout, filename in layouts.items():
            request = Path(filename)
            atom = read(request)
            case = load_case(checked(atom["packet"]))
            rows = file_pool(case, checked(atom["original"]))
            kept = [row for row in rows if distance(row["flat"], truth) > 20]
            target = request.parent / "filtered.jsonl"
            write_pool(target, kept)
            result[label][layout] = pin(target)
            counts[label][layout] = dict(kept=len(kept), deleted=len(rows)-len(kept))
    checkpoint("DEV_FILTER", status="SEALED", controls=result, counts=counts)


def grade(stage):
    output = OUT / f"{stage}_OUTPUTS.json"
    sealed = read(output)
    assert sealed["status"] == "SEALED"
    checkpoint(f"{stage}_GRADE_START", status="OPENING_SYNTHETIC_ANSWERS", sealed=pin(output))
    results = {}
    for label, record in sealed["cases"].items():
        truth_layout, truth = (None, None) if label in ("null_en0", "fi1_30") else answer29(
            label.removesuffix("_removed"))
        by_layout = {}
        reference = {}
        for layout, data in record["layouts"].items():
            request = read(checked(data["request"]))
            case = load_case(checked(request["packet"]))
            if label == "fi1_30":
                truth_layout, truth = answer30(case)
            original = file_pool(case, checked(request["original"]))
            repaired = file_pool(case, checked(data["alternatives"]), repaired=True) if data["alternatives"] else []
            assert len(original) == data["original_count"] and len(repaired) == data["repair_count"]
            if truth is not None:
                def correct(row):
                    return len(truth) - distance(row["flat"], truth)

                all_rows = {row["text_sha256"]: row for row in (*original, *repaired)}
                reference[layout] = (case, all_rows)
                accepts = [] if data["repair_receipt"] is None else read(checked(data["repair_receipt"]))["accepted"]
                accepted_delta = [correct(all_rows[row["after"]]) - correct(all_rows[row["before"]])
                                  for row in accepts
                                  if row["after"] in all_rows and row["before"] in all_rows]
                better_neighbors = [row for row in repaired
                                    if row["seed_sha256"] in all_rows and
                                    correct(row) > correct(all_rows[row["seed_sha256"]])]
                diagnostics = dict(
                    seed_best=max((correct(all_rows[d]) for d in data["seeds"]), default=None),
                    original_best=max(map(correct, original), default=None),
                    new_best=max(map(correct, repaired), default=None),
                    accepted_accuracy_gain=sum(x > 0 for x in accepted_delta),
                    accepted_accuracy_loss=sum(x < 0 for x in accepted_delta),
                    better_neighbors=len(better_neighbors),
                    better_neighbors_with_lower_S=sum(
                        row["S"] < all_rows[row["seed_sha256"]]["S"] for row in better_neighbors))
            else:
                diagnostics = {}
            by_layout[layout] = dict(diagnostics, original=len(original), repaired=len(repaired),
                                     status=data["status"])

        observed = {}
        for stage_name in ("baseline", "decision"):
            pick = record[stage_name]["C1"]
            if pick and truth is not None:
                case, rows = reference[pick["layout"]]
                witness = read(checked(pick["witness"]))
                flat = replay(case.packet(), witness)
                assert flat == rows[pick["text_sha256"]]["flat"]
                residuals = [i for i, (a, b) in enumerate(zip(flat, truth, strict=True)) if a != b]
                observed[stage_name] = dict(correct=len(truth)-len(residuals), layout=pick["layout"],
                                            residuals=residuals, exact_messages=9, ciphertext_equivalent=(
                                                pick["layout"] == truth_layout))
            else:
                observed[stage_name] = pick
        original_best = max((r["original_best"] for r in by_layout.values()
                             if r.get("original_best") is not None), default=None)
        new_best = max((r["new_best"] for r in by_layout.values() if r.get("new_best") is not None), default=None)
        best = max((v for v in (original_best, new_best) if v is not None), default=None)
        final = observed["decision"]
        passed = bool(final and truth is not None and final["layout"] == truth_layout and final["correct"] >= MINIMUM)
        wrong = bool(final and truth is not None and not passed)
        climbed = bool(best is not None and original_best is not None and best > original_best)
        outcome = ("climbed-to-pass" if climbed and passed else "climbed-short" if climbed else "no climb")
        results[label] = dict(original_best=original_best, new_best=new_best, best=best, passed=passed,
                              wrong_pick=wrong, true_layout=truth_layout, C1_rule=record["decision"]["rule"],
                              readable=record["decision"]["readable"], outcome=outcome, layouts=by_layout,
                              baseline_pick=observed["baseline"], pick=final)

    if stage == "PILOT":
        assert results["en1"]["original_best"] == 1000 and results["en1"]["baseline_pick"] is None
        summary = {}
    else:
        results["en1"] = read(OUT / "PILOT_GRADE.json")["cases"]["en1"]
        passes = sum(results[name]["passed"] for name in LAYOUTS)
        wrong = sum(row["wrong_pick"] for row in results.values())
        null = results["null_en0"]
        silent = null["pick"] is None and not null["readable"]
        no_harm = all(results[name]["passed"] for name in ("fi0", "fi1"))
        summary = dict(passes=passes, wrong_picks=wrong, shuffle_silent=silent, no_harm=no_harm,
                       dev_pass=passes >= 3 and wrong == 0 and silent and no_harm)
    checkpoint(f"{stage}_GRADE", status="GRADED", cases=results, **summary)


if __name__ == "__main__":
    setup()
    action, stage, *args = sys.argv[1:]
    if action == "filter":
        filter_controls(stage, Path(args[0]))
    else:
        grade(stage)
