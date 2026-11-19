"""Physically verify every retained certificate and select under frozen C1."""
from hashlib import sha256
from itertools import zip_longest
import json
from math import isclose
import mmap
from pathlib import Path
import sys

from lb1394_common import FLOOR, parse_packet
from ld1460_common import ANSWERS, ASSETS, PACKETS, check_child, load, write
from lf1458_grade import select
from rv1454_grade import GUARDS, gram_score, verify


def complete_lines(path, watchdog):
    if path.exists():
        with path.open() as stream:
            for line in stream:
                if line.endswith("\n"):
                    yield json.loads(line)
                elif not watchdog:
                    raise ValueError(f"Incomplete certificate stream {path}")


def fg_entries(native, watchdog):
    scores = complete_lines(Path(str(native) + ".certificates.jsonl"), watchdog)
    witnesses = complete_lines(Path(str(native) + ".alltexts.jsonl"), watchdog)
    for rank, (meta, record) in enumerate(zip_longest(scores, witnesses), 1):
        if meta is None and record is not None and watchdog:
            assert next(witnesses, None) is None
            break
        assert meta is not None and record is not None and meta["rank"] == rank
        assert meta["S"] == record["witness"]["S_unknown_mean"]
        yield meta, record["witness"]


def sat_entries(raw):
    for rank, record in enumerate(raw.get("certificates", []), 1):
        yield {k: record[k] for k in ("seconds", "text_sha256")} | {"rank": rank}, record["witness"]


def pick(index, threshold):
    planted_hex = index[0]["planted"]
    assert all(engine["planted"] == planted_hex for engine in index)
    planted = bytes.fromhex(planted_hex) if planted_hex is not None else None
    unique = {}
    rank = 0
    for engine in index:
        for record in engine["records"]:
            rank += 1
            digest = record["text_sha256"]
            item = dict(record, rank=rank, flat=bytes.fromhex(record["text"]))
            prior = unique.setdefault(digest, item)
            assert prior["flat"] == item["flat"]
            assert isclose(prior["S"], item["S"], rel_tol=0, abs_tol=1e-12)
            assert isclose(prior["old4"], item["old4"], rel_tol=0, abs_tol=1e-12)
    best = max((r for r in unique.values() if r["correct"] is not None),
               key=lambda r: r["correct"], default=None)
    sel, rule = select(unique.values(), threshold)
    selected = ({k: v for k, v in sel.items() if k not in ("flat", "text", "rank")}
                if sel is not None else None)
    if selected is not None and planted is not None:
        selected["residuals"] = [i for i, (a, b) in enumerate(zip(planted, sel["flat"], strict=True)) if a != b]
        assert len(selected["residuals"]) == 1027-selected["correct"]
    return dict(C1=rule, selected=selected, correct=sel["correct"] if sel else None,
                equivalent=sel["equivalent"] if sel else False,
                passes=bool(sel and sel["equivalent"] and sel["correct"] >= 1007),
                distinct=len(unique), total_keys=sum(len(e["records"]) for e in index),
                floor_clear=sum(r["old4"] >= FLOOR for r in unique.values()),
                best_certified_correct=best["correct"] if best else None)


def grade(case, engine, native, readers, cap, saved):
    packet = parse_packet(PACKETS / f"{case}.txt")
    answer = ANSWERS / f"{case}.json"
    planted = None
    if answer.exists():
        key = load(answer)
        assert key.get("readers", readers) == readers
        planted = verify(dict(key, readers=readers), packet, "clamped")
    child = check_child(load(native.parent / "child.json"))
    raw = load(native) if native.exists() else {}
    records = []
    language = packet["language"]
    with (ASSETS / f"lm_{language}.bin").open("rb") as old_file, (ASSETS / f"S_{language}.bin").open("rb") as s_file:
        with mmap.mmap(old_file.fileno(), 0, access=mmap.ACCESS_READ) as old, mmap.mmap(
                s_file.fileno(), 0, access=mmap.ACCESS_READ) as score:
            entries = fg_entries(native, child["watchdog"]) if engine == "fg" else sat_entries(raw)
            for meta, key in entries:
                if meta["seconds"] > cap:
                    continue
                assert key.get("readers", readers) == readers
                flat = verify(dict(key, readers=readers), packet, "clamped")
                assert len(flat) == 1027 and sha256(flat).hexdigest() == meta["text_sha256"]
                lm, worst = gram_score(key["plaintext"], packet, old, 4)
                if engine == "fg":
                    assert isclose(lm, meta["old4"], rel_tol=0, abs_tol=1e-12)
                    lm, s = meta["old4"], meta["S"]
                else:
                    s, _ = gram_score(key["plaintext"], packet, score, 5)
                correct = (sum(a == b for a, b in zip(planted, flat, strict=True))
                           if planted is not None else None)
                records.append(dict(engine=engine, local_rank=meta["rank"], seconds=meta["seconds"],
                                    text_sha256=meta["text_sha256"], text=flat.hex(),
                                    old4=lm, S=s, worst=worst,
                                    correct=correct, equivalent=planted is not None, exact_messages=9))
    threshold = load(GUARDS)["cutoffs"]["worst_message"][language]
    metrics = ("status", "elapsed_seconds", "root_seconds", "root_consistent", "root_fixed",
               "expanded", "beam_pruned", "invalid_suffixes", "first_certificate_seconds",
               "first_prune_seconds", "complete_sat_models", "rejected_partial_models", "sat")
    index = dict(records=records, planted=planted.hex() if planted is not None else None)
    summary = pick([index], threshold)
    write(saved, dict(index, summary=summary, threshold=threshold,
                      native={k: raw[k] for k in metrics if k in raw}))


if __name__ == "__main__":
    case, engine, native, sites, cap, saved = sys.argv[1:]
    grade(case, engine, Path(native), load(Path(sites)), int(cap), Path(saved))
