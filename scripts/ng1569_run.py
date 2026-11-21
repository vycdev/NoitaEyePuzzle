"""Orchestrate the bounded n-gram puzzle comparison and checkpoint each stage."""
from pathlib import Path
import shutil
from collections import Counter
import re
from unittest.mock import patch
import sys

from ng1569_runtime import CAP, GIB, HARD, OUT, RESERVE, WORK, awake, batch, checked, checkpoint, pin, read, start, verify, worker, write

REPO = WORK.resolve().parent.parent
LANE1 = REPO.with_name("NoitaEyePuzzle")
LANE3 = REPO.with_name("NoitaEyePuzzle-lane3")
GATE = Path("results/untiedgate330_1560_20261121")
BASE = Path("results/tiecore360_1549_20261121")
ESCAPE = Path("results/muddleescape_1566_20261121")
DEVELOPMENT = ("en0", "en1")
LISTS = OUT / "FORBIDDEN.json"


def copied(source, target, expected=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copyfile(source, target)
    if expected:
        return verify(dict(expected, path=str(target)))
    return pin(target)


def gate_case(label, evaluator=True):
    cohort = read(GATE / "COHORT.json")
    row = cohort["null"] if label == "en0-shuffle" else cohort["plants"][label]
    specs = {field: copied(LANE1 / row[field]["path"], WORK / "inputs" / label / name, row[field])
             for field, name in (("packet", "full.txt"), ("root", "root.json"))}
    if evaluator and label != "en0-shuffle":
        answer = row["answer_commitment"]
        specs["answer"] = copied(LANE1 / answer["path"], WORK / "answers" / f"{label}.json", answer)
    return specs


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    gate = read(GATE / "PINS.json")
    core = read(BASE / "PINS.json")
    escape = read(ESCAPE / "INPUTS.json")
    assert (gate["arm"], gate["selector"], gate["seed"], gate["certificate_limit"]) == ("E+P", "C1", 1409, 400)
    pins = {name: verify(record) for name, record in gate["frozen"].items()
            if name.startswith(("scripts/", "results/")) or name.endswith(".so")}
    for item in core["dependencies"]:
        if item["path"].startswith(("scripts/", "results/")):
            assert verify(item)
    assert all(name in pins for name in ("scripts/kn25_1493_eager.py", "scripts/pf1474_select.py"))
    assets = {}
    for item in core["assets"]:
        old = item["local"]
        name = Path(old["path"]).name
        assert old["sha256"] == gate["assets"][name]["sha256"]
        source = (Path("generated/me1566/assets") if "_en." in name
                  else LANE3 / "generated/ep1561/assets") / name
        assets[name] = copied(source, WORK / "assets" / name, old)
    cases = {}
    for label in DEVELOPMENT:
        archived = escape["cases"][label]
        specs = {"packet": WORK / "inputs" / label / "full.txt",
                 "root": WORK / "inputs" / label / "root.json",
                 "answer": WORK / "answers" / f"{label}.json"}
        cases[label] = {field: copied(archived[field]["path"], path, archived[field])
                        for field, path in specs.items()}
    notes = read(ESCAPE / "STAGE0.json")
    rows = checked([worker(label + "-preflight", 240, "preflight", label,
                           WORK / "outputs" / f"{label}-preflight.json") for label in DEVELOPMENT])
    toy_out = WORK / "outputs/toys.json"
    rows.update(checked([worker("toys", 180, "toys", toy_out)]))
    checkpoint("STAGE0", status="PASS", timings=rows, cases={
        label: read(WORK / "outputs" / f"{label}-preflight.json") for label in DEVELOPMENT
    }, toy=read(toy_out), inputs=cases, assets=assets, pinned_solver_selector=pins,
       baseline_receipt=pin(ESCAPE / "STAGE0.json"),
       baseline_text_counts={label: notes["cases"][label]["formula"]["counts"] for label in DEVELOPMENT})


def heldout_case():
    original = Path("results/tiecorrob360_1558_20261121")
    untied = Path("results/easyplant360_1561_20261121")
    base = read(original / "COHORT.json")["plants"]["fi0"]
    inventory = read(untied / "STAGE0_INVENTORY.json")["plants"]
    other = next(r for r in inventory if r["cohort"] == "1558" and r["tag"] == "fi0")
    assert all(base[k]["sha256"] == other[k]["sha256"] for k in ("packet", "root", "answer"))
    assert base["ciphertext_sha256"] == other["ciphertext_sha256"]
    specs = {field: copied(LANE3 / base[field]["path"], target, base[field])
             for field, target in {"packet": WORK / "inputs/1558-fi0/full.txt",
                                   "root": WORK / "inputs/1558-fi0/root.json",
                                   "answer": WORK / "answers/1558-fi0.json"}.items()}
    return specs, (original, untied)


def load_pools(heldout_paths):
    labels = ("en0", "en1", "en0-rerun-tied", "en0-rerun-untied", "en1-rerun-tied", "en1-rerun-untied")
    pools = {}
    for label in labels:
        spec = read(GATE / f"{label.upper()}_SEAL.json")["certificate_file"]
        name = f"1560-{label}"
        source = Path("generated/me1566/archive") / f"{label}.jsonl"
        if not source.exists():
            source = LANE1 / spec["path"]
        pools[name] = (label[:3], copied(source, WORK / "archive" / f"{name}.jsonl", spec))
    for spec in read(ESCAPE / "RETENTION.json")["examples"]:
        stem = Path(spec["path"]).stem
        label = re.search(r"-en[01]-", stem)[0][1:-1]
        pools[f"1566-{stem}"] = (label, copied(spec["path"], WORK / "archive" / f"{stem}.jsonl", spec))
    for step, base, seal in zip(("1558", "1561"), heldout_paths, ("FI0_SEAL.json", "STAGE1_FI0_SEAL.json"), strict=True):
        spec = read(base / seal)["fi0"]["certificate_file"]
        name = f"{step}-fi0"
        pools[name] = ("1558-fi0", copied(LANE3 / spec["path"], WORK / "archive" / f"{name}.jsonl", spec))
    return pools


def archive_power(pools, cases):
    from ag1539_grade import complete_lines
    from bg1535_run import verify_certificate
    from ng1569_worker import candidates, count_hits, language, local_case
    from sc1409_replay_io import text_hash

    distinct = {}
    receipts = {}
    inputs = {label: local_case(row["packet"]["path"]) for label, row in cases.items()}
    planted = {label: read(row["answer"]["path"])["plaintext"] for label, row in cases.items()}
    for name, (label, spec) in pools.items():
        case = inputs[label]
        forbidden = {width: set(items) for width, items in candidates(LISTS, language(case), 3).items()}
        counts = Counter()
        for item in complete_lines(Path(spec["path"])):
            verify_certificate(case, item)
            plain = item["witness"]["plaintext"]
            digest = text_hash(plain)
            hits = count_hits(plain, forbidden)
            errors = sum(a != b for row, truth_row in zip(plain, planted[label], strict=True)
                         for a, b in zip(row, truth_row, strict=True))
            row = (errors, bool(hits[2]), bool(hits[3]))
            key = label, digest
            assert distinct.get(key, row) == row
            distinct[key] = row
            tally(counts, row)
        receipts[name] = dict(case=label, pool=spec, counts=dict(counts))
    totals = {key: Counter() for key in ("development", "heldout")}
    for (label, _), row in distinct.items():
        tally(totals["development" if label in DEVELOPMENT else "heldout"], row)
    return dict(pools=receipts, unique={k: dict(v) for k, v in totals.items()})


def tally(counts, row):
    errors, bigram, trigram = row
    counts["texts"] += 1
    counts["wrong_texts"] += errors > 0
    counts["wrong_below_1007"] += errors > 20
    for name, blocked in (("bigram", bigram), ("trigram", trigram), ("combined", bigram or trigram)):
        counts[f"{name}_forbidden"] += blocked
        counts[f"{name}_wrong_forbidden"] += errors > 0 and blocked
        counts[f"{name}_below_1007_forbidden"] += errors > 20 and blocked


def freeze(order, verdict, corpus, sizes):
    labels = {0: "None approved", 2: "Bigrams", 3: "Bigrams and trigrams"}
    stamp = checkpoint("PLAN_FREEZE", status=verdict, order=order, forbidden=pin(LISTS),
                       corpus=pin(OUT / "CORPUS.json"),
                       scripts=[pin(Path("scripts") / name) for name in
                                ("ng1569_run.py", "ng1569_worker.py", "ng1569_corpus.py", "ng1569_runtime.py")])
    rows = "\n".join(f"| {lang.upper()} | {v['list_sizes']['2']} / {v['list_sizes']['3']} | "
                     f"{v['excluded']['bigram']}/{v['samples']} | {v['excluded']['trigram']}/{v['samples']} | "
                     f"{v['excluded']['combined']}/{v['samples']} |" for lang, v in corpus.items())
    (OUT / "PLAN.md").write_text(f"""# NGRAMWALL freeze

Frozen at {stamp['utc']} after the corpus and build-only preflight. **Order selected by rule: {labels[order]}.**

| Language | Zero counts, pairs / triples | Pair exclusion | Triple exclusion | Combined exclusion |
| --- | ---: | ---: | ---: | ---: |
{rows}

Choose the highest of pairs or pairs plus triples with no more than 1% exclusions in each language and EN0 build peak below 3 GiB. Count within messages, with the frozen 27-symbol normalization. The LM has no start or end marker counts. The frozen lists and sample offsets are in the linked receipts.

Compare step 1549 E+P plus its unchanged C1 against the same E+P and C1 with the added clauses. Seed 1409, 400 distinct texts, 1,200 awake seconds per arm, concurrent within pairs, one thread per worker, and 4 GiB RSS watchdog. Report reaped process CPU seconds. Grade only exact all-nine replays. A read requires at least 1,007 of 1,027 symbols, and a below-threshold C1 selection is a wrong pick. Seal both arm outputs before grading. The four 1560 cases use L1249, 29 cards, floor readers, Eye-geometry synthetic sources and untied formulas with 330 supplied letters.

Stop before development with NGRAM-UNSAFE if pair exclusion exceeds 1% or the pair build exceeds its memory threshold. Stop with NGRAM-NONE if the approved list forbids zero wrong development texts. If development rescues neither English muddle, skip transfer and run the optional wall only if time allows. Transfer measures the two Finnish no-loss cases, then the 1558 FI0 muddle and the English suffix shuffle, in that order. The 1561 FI0 pool uses the same underlying puzzle as 1558 FI0. The 1562 EN0 wall uses 270 supplied letters and goes last.

NGRAM-FIX requires English development and Finnish held-out rescue, no read loss or wrong picks, and a silent shuffle. NGRAM-DEV is development rescue without full transfer. NGRAM-HURTS is any observed paired loss. NGRAM-UNSAFE is an exclusion safety stop. NGRAM-NONE is a failed power check or no English rescue.

[Forbidden lists](FORBIDDEN.json) · [Corpus receipts](CORPUS.json) · [Build receipts](SIZE.json) · [Freeze pins](PLAN_FREEZE.json)
""")
    return stamp


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    corpus = read(OUT / "CORPUS.json")["languages"]
    assert all(row["samples"] >= 200 for row in corpus.values())
    checkpoint("SIZE_START", status="RUNNING")
    size_paths = {k: WORK / "outputs" / f"size-{k}.json" for k in (2, 3)}
    times = checked([worker(f"size-{k}", 240, "size", k, LISTS, p) for k, p in size_paths.items()])
    sizes = {k: dict(read(p), timing=times[f"size-{k}"]) for k, p in size_paths.items()}
    checkpoint("SIZE", status="COMPLETE", builds=sizes)
    qualifies = {k: all(100 * r["excluded"][name] <= r["samples"] for r in corpus.values())
                 and sizes[k]["timing"]["peak_rss_bytes"] < 3 * GIB
                 for k, name in ((2, "bigram"), (3, "combined"))}
    order = max((k for k, passed in qualifies.items() if passed), default=0)
    preliminary = "FROZEN" if order else "NGRAM-UNSAFE"
    freeze(order, preliminary, corpus, sizes)

    checkpoint("POWER_START", status="RUNNING")
    cases = read(OUT / "STAGE0.json")["inputs"]
    cases["1558-fi0"], heldout = heldout_case()
    power = archive_power(load_pools(heldout), cases)
    chosen = {2: "bigram", 3: "combined"}.get(order)
    status = preliminary
    if chosen and power["unique"]["development"][f"{chosen}_wrong_forbidden"] == 0:
        status = "NGRAM-NONE"
    checkpoint("POWER", status=status, candidate_order=order, cases=cases, **power)

    # With no order approved, the minimum-order evaluator diagnostic still
    # checks whether the original four planted keys would survive bigrams.
    keyed_order = order or 2
    for label in ("fi0", "fi1"):
        cases[label] = gate_case(label)
    checks, timing = {}, {}
    labels = ("en0", "en1", "fi0", "fi1", "1558-fi0")
    for i in range(0, len(labels), 2):
        targets = {label: WORK / "outputs" / f"{label}-keyed-{keyed_order}.json" for label in labels[i:i+2]}
        timing.update(checked([worker(label + "-keyed", 240, "keyed", label, keyed_order, LISTS, target)
                               for label, target in targets.items()]))
        checks.update({label: read(target) for label, target in targets.items()})
    checkpoint("STAGE1", status=status, order=order, keyed_order=keyed_order,
               archive_power=pin(OUT / "POWER.json"), builds=pin(OUT / "SIZE.json"),
               freeze=pin(OUT / "PLAN.md"), evaluator_checks=checks, timing=timing, cases=cases)


if __name__ == "__main__":
    action, = sys.argv[1:]
    globals()[action]()
