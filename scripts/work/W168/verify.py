"""Audit W168 receipts, source disjointness and deterministic primary regeneration."""

import ast
import itertools
import subprocess
import time
from collections import Counter, defaultdict

from common import BOOK, GENERATED, HERE, RESULTS, ROOT, digest, dump, load, utc
from grade import independent_runes

BASELINE = ("primary", "dose1", "dose2", "dose3")
DETAILED = ("dense", "lexicon", "annotation", "skew", "pooled", "combined")
AUXILIARY = ("oracle", "invariants", "role_mix", "certificate", "phase")
SOURCES = ("primary", "dose3", "dense", "lexicon", "annotation_base", "pool_base", "combined_base")
EXPERIMENTS = ("primary", "ladder", "dense", "role", "lexicon", "annotation", "skew", "certificate", "phase", "pool", "combined")
SCRIPTS = (
    "common.py", "generate.py", "infer.py", "replay.py", "grade.py", "oracle.py", "ladder.py",
    "continuity.py", "context_score.py", "dense.py", "role_mix.py", "lexicon.py", "annotation.py",
    "skew.py", "certificate.py", "phase.py", "pooled.py", "combined.py", "verify.py",
)


def recorded(name, expected):
    actual = digest(GENERATED / name)
    assert actual == expected, name


def verify_seals(receipts):
    checks = Counter()
    for prefix in BASELINE:
        receipt = receipts[prefix]
        assert receipt["seal_time"] <= receipt["answer_reveal"]
        for part, stamp in receipt["inputs"].items():
            recorded(f"{prefix}_{part}.json", stamp)
            checks["bulk_hashes"] += 1
        assert receipt["book"] == digest(BOOK)
    for prefix in DETAILED:
        receipt = receipts[prefix]
        work_prefix = "pool" if prefix == "pooled" else prefix
        seal_path = GENERATED / f"{work_prefix}_sealed.json"
        recorded(seal_path.name, receipt["sealed"] if prefix == "dense" else receipt["seal"])
        primary = load(seal_path)
        for part, stamp in primary["inputs"].items():
            recorded(f"{work_prefix}_{part}.json", stamp)
            checks["bulk_hashes"] += 1
        reveal = receipt["reveal"] if prefix == "dense" else receipt["answer_reveal"]
        assert receipt["seal_time"] == primary["end"] <= reveal
        checks["bulk_hashes"] += 1
        if "answer" in receipt:
            recorded(f"{work_prefix}_answers.json", receipt["answer"])
            checks["bulk_hashes"] += 1
    for report, prefix in (("role_mix", "role"), ("phase", "phase")):
        receipt = receipts[report]
        seal = "phase_sealed.json" if prefix == "phase" else "role_seal.json"
        recorded(seal, receipt["seal"])
        recorded(f"{prefix}_answers.json", receipt["answers" if prefix == "phase" else "truth"])
        assert receipt["seal_time"] <= receipt["answer_reveal"]
        checks["bulk_hashes"] += 2
    for prefix, stamp in receipts["invariants"]["seals"].items():
        recorded(f"{prefix}_invariants_seal.json", stamp)
        checks["bulk_hashes"] += 1
    for prefix, parts in receipts["certificate"]["inputs"].items():
        for part, stamp in parts.items():
            recorded(f"{prefix}_{part}.json", stamp)
            checks["bulk_hashes"] += 1
    assert receipts["oracle"]["primary"] == digest(RESULTS / "primary.json")
    return checks


def verify_regeneration():
    tally = Counter()

    def identifier(name):
        return name.rsplit("-", 1)[-1]

    def normalized(field, value):
        if field == "packets":
            return [{**record, "id": identifier(record["id"])} for record in value]
        if field in ("ids", "decisions"):
            return {identifier(name): row for name, row in value.items()}
        return value

    same_fields = {
        "training": ("contexts", "packets", "book", "seed", "failures", "windows"),
        "holdout": ("packets", "book", "seed", "failures", "windows"),
        "answers": ("ids", "pairs", "book", "seed", "failures", "windows"),
        "sealed": ("decisions",),
    }
    for part, keys in same_fields.items():
        first = load(GENERATED / f"primary_{part}.json")
        repeat = load(GENERATED / f"verify_primary_{part}.json")
        assert all(normalized(key, first[key]) == normalized(key, repeat[key]) for key in keys), part
        tally["artifact_sections"] += len(keys)
    first = load(GENERATED / "primary_fits.json")["fits"]
    repeat = load(GENERATED / "verify_primary_fits.json")["fits"]
    old_audit = load(GENERATED / "primary_replay.json")["packets"]
    new_audit = load(GENERATED / "verify_primary_replay.json")["packets"]
    for ident, fit in first.items():
        repeat_id = f"verify_primary-{identifier(ident)}"
        assert {k: v for k, v in fit.items() if k != "cpu_seconds"} == {
            k: v for k, v in repeat[repeat_id].items() if k != "cpu_seconds"
        }
        assert {k: v for k, v in old_audit[ident].items() if k != "cpu_seconds"} == {
            k: v for k, v in new_audit[repeat_id].items() if k != "cpu_seconds"
        }
        tally["deterministic_classifications"] += 1
    return tally


def check_sources():
    runes, starts = independent_runes()
    boundaries = defaultdict(list)
    per_group = {}
    for prefix in SOURCES:
        data = load(GENERATED / f"{prefix}_answers.json")
        stats = Counter()
        for packet in data["pairs"]:
            for body in packet["bodies"]:
                rune, left, right = body["location"]
                assert 11 <= rune <= 41 and left in starts[rune]
                assert runes[rune][left:right] == body["text"] and (right == len(runes[rune]) or runes[rune][right] == " ")
                assert 120 <= right - left <= 128
                boundaries[rune].append((left, right, prefix))
                stats["windows"] += 1
                stats["opportunities"] += len(body["text"]) - 1
                stats["insertion_events"] += len(body["gaps"])
                stats["source_proposals"] += body["attempt"]
                stats["redrawn_bodies"] += body["attempt"] > 1
        per_group[prefix] = dict(stats)
    for spans in boundaries.values():
        spans.sort()
        assert all(left[1] <= right[0] for left, right in zip(spans, spans[1:]))
    return per_group


def discover_word_examples():
    from role_mix import pair_menu
    baseline = load(GENERATED / "dense_sealed.json")["rows"]
    source = load(GENERATED / "dense_answers.json")
    runes, _ = independent_runes()
    dictionary = {word for rune in range(1, 11) for word in runes[rune].split()}
    pairs = {case["pair"]: case for case in source["pairs"]}
    examples = []
    for ident, (pair, arm) in source["ids"].items():
        if arm != "insertion":
            continue
        packet = pairs[pair]
        possibilities, _ = pair_menu(packet, set(baseline[ident]["forced"]), dictionary)
        for row in itertools.chain.from_iterable(possibilities["cycle_preserving"].values()):
            if row["in_dictionary"]:
                before = packet["bodies"][row["body"]]["text"]
                after = list(before)
                left, right = row["left"], row["right"]
                after[left], after[right] = after[right], after[left]
                examples.append({"pair": pair, "body": row["body"], "positions": [left, right],
                                 "source": before, "alternative": "".join(after),
                                 "changed_from": row["prior_words"], "changed_to": row["words"]})
    return examples


def cpu_ledger(receipts):
    ledger = {}
    for name in BASELINE + DETAILED + AUXILIARY:
        result = receipts[name]
        seconds = result["seconds"] if name in BASELINE else result["cpu_seconds"]
        if isinstance(seconds, dict):
            ledger[name] = sum(seconds.values())
            if name in ("dose2", "dose3"):
                ledger[name] -= seconds["generate_cpu"]
        else:
            ledger[name] = seconds
    for name in ("tiny", "dense_tiny", "annotation_tiny", "phase_tiny", "pool_tiny"):
        ledger[name] = load(GENERATED / f"{name}.json")["cpu_seconds"]
    for prefix in BASELINE[1:]:
        for strategy in ("forward", "reverse"):
            ledger[f"{prefix}_certificate_{strategy}"] = load(
                GENERATED / f"{prefix}_certificate_{strategy}.json")["cpu_seconds"]
    for part in ("training", "fits", "sealed", "replay"):
        artifact = load(GENERATED / f"verify_primary_{part}.json")
        ledger[f"verify_primary_{part}"] = artifact.get("generation_cpu_seconds", artifact.get("cpu_seconds"))
    return ledger


def main():
    start = utc()
    began = time.process_time()
    readings = {result: load(RESULTS / f"{result}.json") for result in BASELINE + DETAILED + AUXILIARY}
    checks = verify_seals(readings) + verify_regeneration()
    sources = check_sources()
    examples = discover_word_examples()
    assert len(examples) == readings["role_mix"]["summary"]["cycle_preserving"]["eligible_dictionary_pairs"]
    time_by_dose = cpu_ledger(readings)
    script_pins = {}
    for name in SCRIPTS:
        path = HERE / name
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        script_pins[str(path.relative_to(ROOT))] = digest(path)
    freezes = []
    for stem in EXPERIMENTS:
        path = GENERATED / f"{stem}_freeze.txt"
        lines = path.read_text(encoding="utf-8").splitlines()
        freezes.append({"path": str(path.relative_to(ROOT)), "utc": lines[0], "hash_lines": lines[1:]})
    generated_file = GENERATED / "primary_answers.json"
    assert subprocess.run(["git", "check-ignore", "--quiet", str(generated_file)], cwd=ROOT, check=False).returncode == 0
    receipt_pins = {f"{name}.json": digest(RESULTS / f"{name}.json") for name in readings}
    assert max(details["bytes"] for details in receipt_pins.values()) < 2 ** 20
    assert sum(details["bytes"] for details in receipt_pins.values()) < 5 * 2 ** 20
    elapsed = time.process_time() - began
    assert sum(time_by_dose.values()) + elapsed < 1800
    results = {
        "start": start, "end": utc(), "source": digest(BOOK), "checks": dict(checks), "fresh_sources": sources,
        "dictionary_examples": examples, "receipts": receipt_pins, "scripts": script_pins, "freezes": freezes,
        "cpu_ledger": time_by_dose, "measured_cpu_seconds": sum(time_by_dose.values()) + elapsed,
        "closeout_cpu_seconds": elapsed,
    }
    dump(RESULTS / "verification.json", results)
    print("verified", checks, "fresh windows", sum(row["windows"] for row in sources.values()),
          "recorded CPU seconds", results["measured_cpu_seconds"])
    for row in examples:
        print(f"synthetic dictionary alternative {row['pair']}/{row['body']}: {row['source']} | {row['alternative']}")


if __name__ == "__main__":
    main()
