"""Load the saved, revealed Noita practice pools used by SELECTFI2."""
from functools import cache
from hashlib import sha256
from itertools import islice
from pathlib import Path

from sf1419_common import (
    LANE1, LANE2, SELECT, bp_score, flat, legacy_parse, load, model, normalize, np,
    records, verify,
)
from sf1419_pools import Pool, indexed, longbudget, native_pool, witness


def pinned(root, spec):
    return verify(spec, root / spec["path"])


def input_packet(path):
    lines = path.read_text().splitlines()
    langs = {Path(line).stem.removeprefix("lm_") for line in lines[-8:]
             if Path(line).name in ("lm_en.bin", "lm_fi.bin")}
    language, = langs
    assert any(Path(line).name == f"S_{language}.bin" for line in lines[-8:]), path
    return normalize(legacy_parse(path), language), float(lines[0].split()[3])


def manifest(file):
    data = load(file)
    return {pin["path"]: pin for pin in (data["files"] if isinstance(data, dict) else data)}


def stream_pool(cohort, tag, cutoff, packet, items, count, truth, *, null=False,
                source="saved full stream"):
    """Create ranked metadata from a saved stream that lacks separate native score rows."""
    from sf1419_common import Candidate

    candidates = []
    if count:
        scored_packet = dict(packet, lm_path=str(model(packet["language"], 4).filename),
                             S_path=str(model(packet["language"], 5).filename))
        items = iter(items)
        while batch := list(islice(items, 512)):
            texts = [flat(item["witness"]) for item in batch]
            matrix = np.frombuffer(b"".join(texts), np.uint8).reshape(-1, 1027)
            fours = bp_score(matrix, scored_packet, 4)
            rescore_five = any("S_unknown_mean" not in item["witness"] for item in batch)
            fives = (bp_score(matrix, scored_packet, 5) if rescore_five else
                     [item["witness"]["S_unknown_mean"] for item in batch])
            for item, text, four, five in zip(batch, texts, fours, fives, strict=True):
                rank = len(candidates) + 1
                hashed = sha256(text).hexdigest()
                assert item.get("text_sha256", hashed) == hashed
                # Native encounter ranks can be carried through an inclusive time cutoff.
                candidates.append(Candidate(item.get("rank", rank), float(five), float(four),
                                            hashed, item["witness"], item.get("seconds")))
    assert len(candidates) == count, (cohort, tag, len(candidates), count)
    assert all(left.rank < right.rank for left, right in zip(candidates, candidates[1:]))
    return Pool(cohort, tag, cutoff, packet["language"],
                sum(x is not None for body in packet["crib"] for x in body),
                "L1249", null, count, count, packet, candidates, truth, source=source)


def banks(old_missing):
    roster = {(row["cohort"], row["tag"]): row
              for row in load(SELECT / "SELECTION_FREEZE.json")["datasets"]}
    answers = {sha256(flat(w)).hexdigest(): w for w in
               (witness(LANE2 / f"generated/sl1403/opened_{tag}.json")
                for tag in ("EN_a", "EN_b", "FI0", "FI_b", "FI_c"))}
    for previous in old_missing:
        cohort, label, cutoff = previous["cohort"], previous["case"], previous["cutoff"]
        spec = roster[cohort, label]
        input_spec, = [p for p in spec["pins"] if p["path"].endswith(".txt")]
        stream_spec, = [p for p in spec["pins"]
                        if p["path"].endswith((".texts.jsonl", ".witnesses.gz"))]
        packet, _ = input_packet(pinned(LANE2, input_spec))
        pool = stream_pool(cohort, label, cutoff, packet, records(pinned(LANE2, stream_spec)),
                           spec["total"], answers[spec["reference_text_sha256"]],
                           source=stream_spec["path"])
        assert (pool.language, pool.known, pool.count) == (
            previous["language"], previous["known"], previous["certificates"])
        yield pool

    # These decode endpoints were outside SELECT38's predeclared trace roster.
    folder = LANE2 / "generated/bf1396/outputs"
    receipts = LANE2 / "results/bankfinish_1396_20261118"
    fi_truth = witness(LANE2 / "generated/sl1403/opened_FI_c.json")
    for label, plan in (
        ("TRACE_FIXED_FI_c", "TRACE_DOMAIN_FI_c"),
        ("TRACE_DOMAIN_FI_c_LOGGED", "TRACE_DOMAIN_FI_c"),
        ("TRACE_DOMAIN_FI_c_REFERENCE", "TRACE_DOMAIN_FI_c"),
        ("TRACE_DOMAIN_FI_c_REFERENCE_snapshot", "TRACE_DOMAIN_FI_c"),
        ("TRACE_FI_c_LOGGED", "TRACE_FI_c"),
        ("TRACE_FI_c_REFERENCE", "TRACE_FI_c"),
    ):
        spec = load(receipts / f"{plan}_PLAN.json")["input"]
        original = pinned(LANE2, spec)
        path = folder.parent / "inputs/TRACE_FIXED_FI_c.txt" if label == "TRACE_FIXED_FI_c" else original
        packet, _ = input_packet(path)
        source = folder / f"{label}.json"
        native = load(source)
        assert native["distinct_texts"] == 0, label
        yield stream_pool("1396 additional traces", label, "saved endpoint", packet, (), 0,
                          fi_truth, source=str(source.relative_to(LANE2)))


def native_endpoint(cohort, label, packet, truth, native, metadata, witnesses, cap,
                    *, family="L1249", endpoint=False, source):
    total = native["distinct_texts"]
    meta = list(records(metadata)) if total else []
    assert len(meta) == total
    assert [row["rank"] for row in meta] == list(range(1, total + 1))
    saved = ({row["rank"]: dict(item, seconds=row["seconds"])
              for row, item in zip(meta, records(witnesses), strict=True)} if meta else {})
    pool = native_pool(cohort, label, float("inf") if endpoint else cap, packet, meta, saved, truth,
                       family=family)
    pool.cutoff = cap
    pool.source = source
    return pool


@cache
def archive_cases():
    # Only the two explicitly revealed development cases are used as references.
    return {pool.tag: (pool.packet, pool.truth) for pool in longbudget()
            if pool.cutoff == 1200 and pool.tag == "1389_en0"}


def bankexact():
    folder = LANE2 / "generated/bx1415"
    receipts = LANE2 / "results/bankexact_1415_20261118"
    stage0 = load(receipts / "STAGE0.json")
    en_c = witness(pinned(LANE2, stage0["cases"]["EN_c"]["answer"]))
    for label in ("EN_c_banked", "EN_c_unrestricted"):
        row = load(receipts / f"CASE_{label}.json")
        packet, cap = input_packet(pinned(LANE2, row["input"]))
        meta = pinned(LANE2, row["score_stream"]) if row["score_stream"] else None
        all_text = pinned(LANE2, row["distinct_text_stream"]) if row["distinct_text_stream"] else None
        source = pinned(LANE2, row["native_output"])
        pool = native_endpoint("1415 bankexact", label, packet, en_c, load(source), meta, all_text, cap,
                               source=str(source.relative_to(LANE2)))
        assert pool.count == row["certificates"]
        yield pool
    singleton = load(receipts / "SINGLETON.json")
    for key, label in (("correct", "singleton_EN_c"), ("wrong", "singleton_EN_c_wrong")):
        packet, cap = input_packet(folder / "inputs" / f"{label}.txt")
        source = pinned(LANE2, singleton[key]["output"])
        yield native_endpoint("1415 bankexact controls", label, packet, en_c, load(source),
                              source.with_suffix(".json.certificates.jsonl"),
                              source.with_suffix(".json.alltexts.jsonl"), cap, endpoint=True,
                              source=str(source.relative_to(LANE2)))
    _, anchor = archive_cases()["1389_en0"]
    controls = (("stage0_reference", stage0["reference"]), ("stage0_rebuilt", stage0["rebuilt"]),
                ("stage1_full_domains", load(receipts / "STAGE1.json")["prefix"]))
    for label, row in controls:
        packet, _ = input_packet(pinned(LANE2, row["input"]))
        source = pinned(LANE2, row["output"])
        native = load(source)
        assert native["distinct_texts"] == 0
        yield stream_pool("1415 bankexact controls", label, "saved endpoint", packet, (), 0,
                          anchor, source=str(source.relative_to(LANE2)))


def clause38(proposal_audit, old_en1):
    folder = LANE2 / "results/clause38_1416_20261118"
    prepared = load(folder / "STAGE1.json")["prepared"]
    output_pins = manifest(folder / "BULK_MANIFEST.json")
    for name, tag in (("PILOT_EN_a", "EN_a"), ("PILOT_EN_c", "EN_c"),
                      ("MAIN1_EN_a", "EN_a"), ("MAIN1_EN_c", "EN_c"),
                      ("MAIN2_Q25_EN", "Q25_EN"), ("MAIN2_Q25_FI", "Q25_FI"),
                      ("NULL1_gate_null", "gate_null"), ("NULL1_Q25_null", "Q25_null"),
                      ("WATCHDOG_CHECKPOINTS", "EN_c")):
        receipt = load(folder / f"{name}.json")
        snapshot = name == "WATCHDOG_CHECKPOINTS"
        spec = prepared[tag]
        answer = spec["historical"]["answer"]
        packet, _ = input_packet(pinned(LANE2, spec["solver_input"]))
        truth = witness(pinned(LANE2, answer)) if answer else None
        assert spec["known"] == sum(x is not None for body in packet["crib"] for x in body)
        assert packet["language"] == spec["language"], (name, spec["language"])
        if snapshot:
            cap = "saved checkpoint"
            path = pinned(LANE2, output_pins["generated/cl1416/outputs/main1_EN_c_in_budget_snapshot.json"])
        else:
            cap = receipt["timings"]["cap_seconds"]
            path = pinned(LANE2, receipt["raw_output"])
        raw = load(path)
        saved = raw["certificates"]
        items = [dict(item, rank=i, seconds=item["seconds"] + raw["solver_startup_seconds"])
                 for i, item in enumerate(saved, 1)]
        if not snapshot:
            items = [item for item in items if item["seconds"] <= cap]
        proposal_audit[name] = dict(raw=raw["complete_sat_models"], rejected=raw["rejected_partial_models"],
                                    certified=len(saved), eligible=len(items), source=str(path.relative_to(LANE2)))
        # Where a watchdog stopped the process this is the saved certificate prefix.
        # The independent time cutoff still applies to that prefix.
        label = path.stem
        if name == "MAIN1_EN_c":
            checked = load(folder / "WATCHDOG_CHECKPOINTS.json")["cases"][tag]
            assert checked["checkpoint"]["sha256"] == receipt["raw_output"]["sha256"]
            assert checked["grading"]["certificates"] == len(items)
        yield stream_pool("1416 clause38", label, cap, packet, items, len(items), truth,
                          null=answer is None, source=str(path.relative_to(LANE2)))

    prior = load(folder / "EMPTY_POOL.json")["en1"]
    for label, pin in (("en1_empty_pool", prior["output"]),
                       ("en1_stock", load(folder / "STAGE0.json")["en1"]["output"])):
        path = pinned(LANE2, pin)
        raw = load(path)
        row, = raw["certificates"]
        proposal_audit[label] = dict(raw=raw["complete_sat_models"], rejected=raw["rejected_partial_models"],
                                     certified=1, eligible=1, source=str(path.relative_to(LANE2)))
        yield stream_pool("1416 clause controls", label, "first certificate", old_en1.packet, [row],
                          1, old_en1.truth, source=str(path.relative_to(LANE2)))


def w4index():
    folder = LANE1 / "results/w4index_1418_20261118"
    entries = manifest(folder / "BULK_MANIFEST.json")
    stage0 = load(folder / "STAGE0.json")

    def output(name):
        return pinned(LANE1, entries[f"generated/wi1418/outputs/{name}"])

    for label, case, cap in (
        ("baseline_en0_prefix", "en0", "saved endpoint"),
        ("en0_scan_prefix", "en0", "saved endpoint"),
        ("en0_index_prefix", "en0", "saved endpoint"),
        ("fi0_scan_prefix", "fi0", "saved endpoint"),
        ("fi0_index_prefix", "fi0", "saved endpoint"),
        ("profile_en1_50_300", "en1", 300),
        ("profile_fi0_50_300", "fi0", 300),
        ("pilot_en1_50_600", "en1", 600),
        ("pilot_fi0_50_600", "fi0", 600),
        ("true_rows", "en0", "saved endpoint"),
        ("wrong_row", "en0", "saved endpoint"),
    ):
        row = stage0["inputs"][case]
        packet = normalize(load(pinned(LANE1, row["packet"])))
        truth = witness(pinned(LANE1, row["answer"]))
        source = output(f"{label}.json")
        native = load(source)
        count = native["distinct_texts"]
        if label in ("true_rows", "wrong_row"):
            runtime = f"{label}.txt"
        elif label == "baseline_en0_prefix":
            runtime = "en0_50_300_5200.txt"
        elif label.endswith("_prefix"):
            runtime = f"{case}_50_900_5200.txt"
        else:
            runtime = f"{case}_50_{cap}_0.txt"
        supplied, _ = input_packet(pinned(LANE1, entries[f"generated/wi1418/inputs/{runtime}"]))
        assert all(packet[key] == supplied[key] for key in ("language", "ciphertext", "crib"))
        packet = supplied
        meta = output(f"{label}.json.certificates.jsonl") if count else None
        texts = output(f"{label}.json.alltexts.jsonl") if count else None
        yield native_endpoint("1418 W4 indexed", label, packet, truth, native, meta, texts, cap,
                              family="W4", endpoint=isinstance(cap, str),
                              source=str(source.relative_to(LANE1)))
