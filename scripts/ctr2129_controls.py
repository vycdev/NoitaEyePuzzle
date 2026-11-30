"""Freeze and check fresh, harvested Noita practice cribs."""

from collections import Counter
import json
from random import Random
import sqlite3
from unittest.mock import patch

from ctr2129_harvest import BANK, compile_groups, id_for, row_records, source_for, specs
from ctr2129_precheck import ALT, verify_frozen
from ctr2129_protocol import (
    CAP, CHUNK, DECOY_SEED, FIRST_SAMPLE, MAX_FIRST_SURVIVORS, ORDER_SEED, OUT,
    PLANT_PLAN, PLANT_SEED, RANGES, REFUTED, ROOT, WORK, WORKERS, begin, check,
    checkpoint, measure, packed_packet, pin, read, verified, worker_pool, write,
)
from ctr2129_sources import compact_tokens, load_books
from ctr2129_tree import exact_tree, pattern, unpack

WRONG = 400
MIN_REFUTED = 395


def frozen():
    marker = read(OUT / "FROZEN.json")
    value = read(verified(marker["freeze"]))
    for spec in (*value["scripts"], value["harvest"], value["sources"], value["geometry"],
                 value["precheck"], value["bank"], value["stage1_trie_toys"],
                 value["acceleration_receipt"], value["acceleration_library"], value["bank_audit"],
                 value["transport_test"]):
        verified(spec)
    assert value["workers"] == WORKERS and value["per_variant_cpu_cap_s"] == CAP
    return value


def freeze():
    harvest = read(OUT / "HARVEST.json")
    assert harvest["status"] in {"COMPLETE", "CAPPED"}
    assert not (OUT / "FREEZE.json").exists()
    eye_pin = read(ALT / "FREEZE.json")["eye_source"]
    accelerator = read(OUT / "RANGE_ACCELERATOR.json")
    assert accelerator["status"] == "PASS"
    path = OUT / "FREEZE.json"
    write(path, dict(
        status="FROZEN_BEFORE_CONTROL_DRAWS_AND_EYE_ACCESS",
        scripts=[pin(p) for p in sorted((ROOT / "scripts").glob("ctr2129_*"))],
        acceleration_receipt=pin(OUT / "RANGE_ACCELERATOR.json"),
        acceleration_library=accelerator["compiled"], bank_audit=pin(OUT / "BANK_AUDIT.json"),
        transport_test=pin(OUT / "TRANSPORT_TEST.json"),
        sources=pin(OUT / "SOURCES.json"), harvest=pin(OUT / "HARVEST.json"),
        geometry=pin(OUT / "TREE.json"), precheck=pin(OUT / "STAGE0.json"),
        stage1_trie_toys=pin(OUT / "TRIE_TOYS.json"), bank=harvest["bank"],
        eye_pin_from_2128=eye_pin,
        prior_eye_knowledge="Published fact 106 geometry, lengths and body order. Prior stages "
                            "refuted a different recorded bank in the same intervals.",
        new_prediction="Previously ungraded range verdicts on this corpus-start bank, without "
                       "fitting keys, recovering plaintext, or using a reader.",
        order_seed=ORDER_SEED, plant_seed=PLANT_SEED, decoy_seed=DECOY_SEED,
        ordered_input="Increasing SQLite sequence from round-robin seeded source rank streams",
        normalize="NFKD lowercase, remove combining marks, explicit folds as in ctr2129_sources.py, "
                  "nonletters collapse to space, drop a whole unit for an unmapped letter",
        plans=PLANT_PLAN, four_source_sets_five_sheets="EN1 gets fresh independent size-8 and "
                  "size-5 sheets to fulfill both the four-draw and five-size requirements.",
        draw="Two distinct English patterns preferring distinct catalogues, and two distinct "
             "non-English patterns preferring distinct languages; uniform within the eligible "
             "representatives after that preference, separate seeded draw per slot.",
        suffixes="Nine disjoint windows within the middle half of a seeded public source of the "
                 "same language, preferring a different book from the opening units.",
        decoys="For each sheet draw 400 uniformly from the whole frozen bank using a separate "
               "seeded draw, removing only the planted pattern.",
        wrong=WRONG, min_wrong_refuted=MIN_REFUTED, every_true_must_survive=True,
        practice_stop="True calls first, then interleaved wrong calls. Stop if any truth is "
                      "refuted or a sheet has six wrong survivors.",
        workers=WORKERS, per_variant_cpu_cap_s=CAP, ranges=RANGES,
        eye_dispatch="In each contiguous block of the frozen order run base then V1 for every row.",
        first_sample=FIRST_SAMPLE, max_first_survivors=MAX_FIRST_SURVIVORS, checkpoint_every=CHUNK,
        union_stop="Stop after both variants on the first 2,000 rows if over 20 survive either.",
    ))
    return checkpoint("FROZEN", status="FROZEN", freeze=pin(path))


def source_inputs(stop):
    specs_saved = read(OUT / "SOURCES.json")
    files = {book["file"]["path"]: book["file"] for book in specs_saved["books"]}
    for spec in files.values():
        verified(spec)
    geometry = read(OUT / "TREE.json")
    books, manifest, _ = load_books(stop)
    groups, eligibility = compile_groups(geometry["tree"], books, stop)
    assert spec_identity(specs(groups, eligibility)) == spec_identity(specs_saved["census"])
    assert manifest == specs_saved["books"]
    return geometry, books, groups


def spec_identity(rows):
    return [(r["label"], r["language"], r["scope"], r["positional_assignments"],
             r["literal_assignments"], r["rank_space"], r["pooled_books"]) for r in rows]


def draw_records(connection, groups):
    start = connection.execute("SELECT max(seq) FROM bank").fetchone()[0]
    by_source = dict(connection.execute("SELECT source_index,count(*) FROM bank GROUP BY source_index"))
    selections = {}
    selected_source = set()
    selected_other_language = set()
    for label, language, _, _ in PLANT_PLAN:
        if label in selections:
            continue
        possible = [i for i in by_source if (groups[i].language == "EN") == (language == "EN")]
        preferred = [i for i in possible if i not in selected_source
                     and (language == "EN" or groups[i].language not in selected_other_language)]
        allowed = preferred or possible
        if not allowed:
            raise ValueError(f"Harvest has no {language} pattern representatives")
        rng = Random(f"{PLANT_SEED}/draw/{label}")
        drawn = [r[0] for r in selections.values()]
        if sum(by_source[i] for i in allowed) > 50_000:
            while True:
                seq = rng.randrange(1, start+1)
                record, = row_records(connection, seq, seq)
                if seq not in drawn and record[2] in allowed:
                    break
        else:
            allowed_marks = ",".join("?" for _ in allowed)
            records = [seq for (seq,) in connection.execute(
                f"SELECT seq FROM bank WHERE source_index IN ({allowed_marks}) ORDER BY seq", allowed)
                if seq not in drawn]
            if not records:
                raise ValueError(f"Harvest lacks four distinct control draws ({label})")
            seq = rng.choice(records)
            record, = row_records(connection, seq, seq)
        selected_source.add(record[2])
        if language != "EN":
            selected_other_language.add(groups[record[2]].language)
        selections[label] = record
    return selections


def make_sheets(connection, stop, geometry, books, groups):
    from cd2089_run import draw_cipher
    import cd2089_run as generator
    from dr2012_model import legal, replay, support, trace
    from itertools import pairwise

    receipts, sheets = {}, {}
    drawn = draw_records(connection, groups)
    reserved = {}
    pairs = geometry["opening_pairs"]
    size_total = connection.execute("SELECT max(seq) FROM bank").fetchone()[0]
    for label, _, size, variant in PLANT_PLAN:
        check(stop)
        name = f"{variant}-{size}"
        record = drawn[label]
        provenance, heads = source_for(groups, record)
        assert exact_tree(heads, pairs)
        open_books = {r["book"] for r in provenance["units"]}
        available = [b for b in books.values() if b.language == provenance["language"]]
        rng = Random(f"{PLANT_SEED}/{name}/suffix")
        suffix_book = rng.choice([b for b in available if b.id not in open_books] or available)
        # Use full body text with the same alphabet folding. Reused books still
        # yield distinct non-overlapping synthetic suffix windows.
        text = compact_tokens(suffix_book.contents, strict=False)
        windows = reserved.setdefault(suffix_book.id, [])
        aligned = []
        offsets = []
        for head, length in zip(heads, geometry["lengths"], strict=True):
            size_needed = length - len(head)
            for _ in range(2000):
                pos = rng.randrange(len(text)//4, 3*len(text)//4 - size_needed)
                if all(pos + size_needed <= lo or hi <= pos for lo, hi in windows):
                    break
            else:
                raise ValueError(f"No distinct suffix window for {name}")
            windows.append((pos, pos + size_needed))
            offsets.append(pos)
            aligned.append(list(head + text[pos:pos+size_needed]))
        with patch.object(generator, "check", lambda: check(stop)):
            key, glyphs, attempts = draw_cipher(aligned, PLANT_SEED, name, size)
        assert legal(key) and key["advance"] == 1 and support(key) == size
        assert trace(key, glyphs) == aligned and exact_tree(glyphs, pairs)
        sizes = replay(key, aligned, glyphs)
        assert sizes == geometry["lengths"] and sum(sizes) == 1027
        assert all(a != b for sheet in glyphs for a, b in pairwise(sheet))
        true = pattern(heads)
        assert true == pattern([bytes(body[:30]) for body in aligned])
        assert record[1] in (true, b"".join(heads))
        decoy_rng = Random(f"{DECOY_SEED}/{name}")
        if size_total <= WRONG:
            raise ValueError(f"Only {size_total-1} wrong distinct harvested patterns for {name}")
        truth_seq = record[0]
        decoys = [i + (i >= truth_seq) for i in decoy_rng.sample(range(1, size_total), WRONG)]
        material = WORK / f"plant_{name}.json"
        write(material, dict(key=key, plaintext=aligned, ciphertext=glyphs, pattern=unpack(true)))
        receipts[name] = dict(label=label, move_size=size, variant=variant, **provenance,
                              suffix_source=suffix_book.id, suffix_offsets=offsets,
                              round_trip=sum(sizes), doubles=0, key_draws=attempts,
                              wrong_sequences=decoys, packet=pin(material))
        sheets[name] = (glyphs, true, variant, decoys)
    return receipts, sheets


def controls():
    stop = begin("STAGE1_CONTROLS")
    started = measure()
    archive, _ = verify_frozen()
    if not (OUT / "FROZEN.json").exists():
        freeze()
    frozen()
    mode = read_mode()
    geometry, books, groups = source_inputs(stop)
    write(OUT / "CONTROL_INPUTS_START.json", dict(freeze=pin(OUT / "FREEZE.json"), guarded=True))
    with sqlite3.connect(f"file:{BANK}?mode=ro", uri=True) as connection:
        receipts, sheets = make_sheets(connection, stop, geometry, books, groups)
        write(OUT / "PLANTS.json", receipts)
        jobs = [(dict(sheet=name, type="true", id=receipts[name]["id"]),
                 packed_packet(glyphs, true, variant))
                for name, (glyphs, true, variant, _) in sheets.items()]
        for position in range(WRONG):
            for name, (glyphs, _, variant, choices) in sheets.items():
                seq = choices[position]
                record, = row_records(connection, seq, seq)
                key = record[1]
                crib = key if mode == "joint-pattern" else pattern(
                    [key[i:i+30] for i in range(0, len(key), 30)])
                jobs.append((dict(sheet=name, type="wrong", id=id_for(key), sequence=seq),
                             packed_packet(glyphs, crib, variant)))
    all_rows = []
    wrong_survivors = Counter()
    early_failure = None
    journal = WORK / "controls.jsonl"
    with worker_pool(archive, "stage1-controls", accelerate=True) as workers, journal.open("w") as stream:
        for row in workers.run(jobs, stop):
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            all_rows.append(row)
            if row["type"] == "true" and row["status"] == REFUTED:
                early_failure = dict(sheet=row["sheet"], reason="true crib refuted")
                break
            if row["type"] == "wrong" and row["status"] != REFUTED:
                wrong_survivors[row["sheet"]] += 1
                if wrong_survivors[row["sheet"]] > WRONG-MIN_REFUTED:
                    early_failure = dict(sheet=row["sheet"], reason="six wrong cribs survived")
                    break
            if len(all_rows) % 200 == 0:
                stream.flush()
                details = summarize_controls(all_rows, receipts)
                checkpoint("CONTROL_PROGRESS", status="RUNNING", completed=len(all_rows), groups=details)
        resources = workers.stats()
    details = summarize_controls(all_rows, receipts)
    complete = len(all_rows) == len(jobs)
    passed = complete and all(group["pass"] for group in details.values())
    status = "PASS" if passed else ("FAILED_CONTROL" if complete or early_failure else "TIME_LIMIT")
    checkpoint("STAGE1", status=status, groups=details, early_failure=early_failure,
               total_calls=len(all_rows), required_calls=len(jobs),
               worker_cpu_s=sum(row["cpu_s"] for row in all_rows), controller_cpu_s=measure()-started,
               control_journal=pin(journal), plants=pin(OUT / "PLANTS.json"), resources=resources)
    return passed


def read_mode():
    return read(OUT / "HARVEST.json")["deduplication"]


def summarize_controls(rows, receipts):
    results = {}
    for name, plant in receipts.items():
        cohort = [r for r in rows if r["sheet"] == name]
        wrong = Counter(row["status"] for row in cohort if row["type"] == "wrong")
        [true,] = [r["status"] for r in cohort if r["type"] == "true"] or [None]
        passed = true not in (None, REFUTED) and wrong[REFUTED] >= MIN_REFUTED and sum(wrong.values()) == WRONG
        results[name] = dict(move_size=plant["move_size"], language=plant["language"],
                             true_status=true, wrong_statuses=dict(wrong),
                             worker_cpu_s=sum(r["cpu_s"] for r in cohort))
        results[name]["pass"] = passed
    return results


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    try:
        controls()
    except Exception as exc:
        checkpoint("STAGE1", status="ERROR", error=repr(exc))
        raise
