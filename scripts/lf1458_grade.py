"""Pool certificates across layouts and apply the original C1 selector."""
from collections import Counter
from hashlib import sha256
from itertools import zip_longest
from math import isclose
from pathlib import Path
import sys

from lb1394_common import FLOOR, parse_packet, rows, select_r2
from lf1458_common import ANSWERS, ASSETS, PACKETS, ROOT, load, pin, write
from rv1454_grade import GUARDS, R0_MARGIN, gram_score, verify


def select(candidates, threshold):
    ordered = sorted(candidates, key=lambda m: (-m["S"], m["rank"]))[:20]
    r2 = select_r2([(m, m["flat"]) for m in ordered])
    r0 = None
    if ordered:
        top = ordered[0]
        if ((len(ordered) == 1 or top["S"]-ordered[1]["S"] > R0_MARGIN) and
                top["old4"] >= FLOOR and top["worst"] >= threshold):
            r0 = top
    return r2 or r0, "R2" if r2 else "guarded R0" if r0 else "abstain"


def grade(label, jobs, directory):
    packet = parse_packet(PACKETS / f"{label}.txt")
    answer = ANSWERS / f"{label}.json"
    planted = verify(load(answer), packet, "clamped") if answer.is_file() else None
    lm = (ASSETS / f"lm_{packet['language']}.bin").read_bytes()
    threshold = load(GUARDS)["cutoffs"]["worst_message"][packet["language"]]
    distinct = {}
    streamed = 0
    ungraded_watchdog = []
    per_layout = {}
    for job in jobs:
        name = job["id"]
        native = ROOT / job["output"]
        metadata = rows(native.with_suffix(".json.certificates.jsonl"))
        records = rows(native.with_suffix(".json.alltexts.jsonl"))
        counts = Counter()
        checked = []
        for i, (meta, record) in enumerate(zip_longest(metadata, records), 1):
            # The process writes the witness before the metadata. A watchdog
            # can leave at most one in-flight witness without a score record.
            if meta is None and record is not None and job["child"]["watchdog"]:
                ungraded_watchdog.append(name)
                break
            assert meta is not None and record is not None and meta["rank"] == i
            counts["streamed"] += 1
            if meta["seconds"] > job["budget"]:
                continue
            counts["within_cutoff"] += 1
            witness = dict(record["witness"], readers=job["readers"])
            flat = verify(witness, packet, "clamped")
            assert len(flat) == 1027
            assert meta["S"] == witness["S_unknown_mean"]
            assert sha256(flat).hexdigest() == meta["text_sha256"]
            four, worst = gram_score(witness["plaintext"], packet, lm, 4)
            assert isclose(four, meta["old4"], rel_tol=0, abs_tol=1e-12)
            counts["readable"] += meta["old4"] >= FLOOR
            correct = sum(a == b for a, b in zip(planted, flat, strict=True)) if planted is not None else None
            if correct is not None:
                checked.append(correct)
            streamed += 1
            entry = dict(meta, rank=streamed, layout=name, local_rank=i,
                         flat=flat, worst=worst, witness=witness, correct=correct)
            prior = distinct.setdefault(flat, entry)
            assert prior["S"] == meta["S"] and prior["old4"] == meta["old4"]
        per_layout[name] = dict(counts, best_correct=max(checked, default=None))
    selected, selector = select(list(distinct.values()), threshold)
    selected_details, residuals, witness_pin = None, [], None
    if selected:
        chosen = directory / "selected.json"
        write(chosen, selected["witness"])
        witness_pin = pin(chosen)
        selected_details = {k: v for k, v in selected.items() if k not in {"witness", "flat"}}
        if planted is not None:
            residuals = [i for i, (a, b) in enumerate(zip(planted, selected["flat"], strict=True)) if a != b]
    correct = selected["correct"] if selected else None
    return dict(C1=selector, correct=correct, residuals=residuals,
                exact_nine=selected is not None,
                residual_equivalence_certified=(selected is not None and planted is not None),
                selected=selected_details, selected_witness=witness_pin, streamed=streamed,
                distinct=len(distinct), readable=sum(m["old4"] >= FLOOR for m in distinct.values()),
                per_layout=per_layout, watchdog_orphans=ungraded_watchdog,
                passes=correct is not None and correct >= 1007)


if __name__ == "__main__":
    label, manifest, destination = sys.argv[1:]
    target = Path(destination)
    write(target, grade(label, load(Path(manifest)), target.parent))
