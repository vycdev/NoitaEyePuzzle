"""Report only the union with the exact archived step 1426 certificates."""
from cl1466_engine import load_case
from lb1394_common import rows
from lr1434_score import Model
from pf1474_common import LANE2, verify_key, verify_pin
from pf1474_select import Pool, choose_c1, ranked, summarize_pick
from sc1409_replay_io import parse, text_hash
from tf1485_run import DEV, OUT, ROOT, WORK, baseline, checkpoint, inputs, load, path, pin, planted_answer, stream

TAIL = ROOT / "results/tailenc_1444_20261119/FREEZE.json"
ARCHIVE_NAMES = {"EN_a": "EN_a", "EN_c": "EN_c", "en1": "cr_en1", "fi0": "cr_fi0"}


def archived(spec):
    local = ROOT / spec["path"]
    location = local if local.is_file() else LANE2 / spec["path"]
    verify_pin(spec, location)
    return location


def collect():
    panel = load(OUT / "STAGE2.json")
    archive = load(TAIL)["cases"]
    intake = inputs()
    results = {}
    for tag in DEV:
        if tag not in panel["cases"]:
            continue
        row = intake[tag]
        source = archive[ARCHIVE_NAMES[tag.removeprefix("dev_")]]
        case = load_case(path(row["clause"]))
        other = parse(archived(source["solver_input"]))
        assert case.crib == other.crib and case.ciphertext == other.ciphertext
        native = WORK / "panel" / tag / "frontier/native.json"
        records = rows(stream(native, "alltexts.jsonl"))
        metadata = rows(stream(native, "certificates.jsonl"))
        own = [record["witness"] for meta, record in zip(metadata, records, strict=True)
               if meta["seconds"] <= 1200]
        pool_input = archived(source["pool"])
        previous = [record["witness"] for record in load(pool_input)["certificates"]]
        model = Model(case)
        unique = {}
        for group in (own, previous):
            for key in group:
                flat = verify_key(case, key)
                if flat not in unique:
                    text = key["plaintext"]
                    unique[flat] = dict(rank=len(unique)+1, flat=flat, text_sha256=text_hash(text),
                                        old4=model.score(text, 4), S=model.score(text), witness=key)
        pool = Pool(path(row["clause"]), case, list(unique.values()), {})
        selected, rule = choose_c1(pool, ranked(pool))
        directory = WORK / "union" / tag
        directory.mkdir(parents=True, exist_ok=True)
        blind = summarize_pick(selected, "C1", directory)
        baseline.write(directory / "decision.json", dict(C1=blind, rule=rule))
        truth = verify_key(case, planted_answer(tag, row)[0])
        grade = baseline.grade_pick(blind, case, truth)
        best = max(sum(x == y for x, y in zip(text, truth, strict=True)) for text in unique) if unique else None
        results[tag] = dict(arm_T=len(own), clause_1426=len(previous), distinct=len(unique), best_correct=best,
                            C1=grade, C1_rule=rule, archive=pin(pool_input),
                            decision=pin(directory / "decision.json"))
    return checkpoint("UNION_1426", status="REPORT_ONLY", cases=results,
                      C1_passes=sum(baseline.passes(row, "C1") for row in results.values()), manifest=pin(TAIL))
