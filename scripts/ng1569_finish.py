"""Record known-witness exclusions and retain a compact replay sample."""
from collections import Counter
import json
from pathlib import Path

from bg1535_run import verify_certificate
from ng1569_run import GATE, LANE1, LISTS, copied
from ng1569_runtime import OUT, WORK, checkpoint, pin, read, verify, write
from ng1569_worker import candidates, count_hits, language, local_case
from sc1409_replay_io import text_hash


def record(case, key):
    plain = key["plaintext"]
    verify_certificate(case, dict(witness=key, text_sha256=text_hash(plain)))
    grams = {k: set(g) for k, g in candidates(LISTS, language(case), 3).items()}
    bad_known = Counter()
    for k in grams:
        for letters in case.crib:
            bad_known[k] += sum(tuple(letters[i:i+k]) in grams[k] for i in range(len(letters)-k+1))
    return dict(text_sha256=text_hash(plain), exact_messages=9, hits=count_hits(plain, grams),
                hits_fully_in_supplied_crib=dict(bad_known))


def main():
    summary = read(OUT / "STAGE1.json")
    assert summary["status"] == "NGRAM-UNSAFE" and summary["order"] == 0
    checkpoint("CLOSEOUT_START", status="RUNNING")
    for item in read(OUT / "PLAN_FREEZE.json")["scripts"]:
        verify(item)
    cases = {label: local_case(verify(row["packet"])["path"]) for label, row in summary["cases"].items()}
    witnesses = {}
    for label, row in summary["cases"].items():
        key = read(verify(row["answer"])["path"])
        info = record(cases[label], key)
        check = summary["evaluator_checks"][label]
        assert info["hits"][2] == check["hits"]["2"]
        assert (info["hits"][2] == 0) == (check["planted_key"] == "SAT")
        witnesses[label] = info

    reads = {}
    old_grade = read(GATE / "STAGE4.json")["plants"]
    for label in ("fi0", "fi1"):
        old = old_grade[label]
        assert old["read"] and old["C1_correct"] >= 1007
        spec = old["pick"]
        copy = copied(LANE1 / spec["path"], WORK / "certificates" / f"1560-{label}-pick.json", spec)
        info = record(cases[label], read(copy["path"]))
        reads[label] = dict(info, archived_C1_correct=old["C1_correct"], certificate=copy)

    checkpoint("WITNESSES", status="COMPLETE", planted=witnesses, archived_finnish_reads=reads,
               method="Evaluator only. Replayed each certificate and counted its forbidden windows directly.")

    samples = ("1560-en0", "1560-en1", "1558-fi0", "1561-fi0")
    power = read(OUT / "POWER.json")
    examples, removed = [], []
    for label, row in power["pools"].items():
        spec = row["pool"]
        original = Path(verify(spec)["path"])
        assert original.parent == WORK / "archive"
        if label in samples:
            target = WORK / "certificates" / f"{label}-example.jsonl"
            with original.open() as stream:
                first = stream.readline()
                json.loads(first)
            target.write_text(first)
            examples.append(pin(target))
        original.unlink()
        removed.append(spec)
    retained = sorted(p for p in WORK.rglob("*") if p.is_file())
    checkpoint("RETENTION", status="COMPLETE", bytes=sum(p.stat().st_size for p in retained),
               local_files=len(retained), examples=[*examples, *(r["certificate"] for r in reads.values())],
               removed_archive_copies=removed, original_archives_preserved=True,
               reason="Keep inputs, frozen assets, source captures and six replayable examples. Full pool copies are regenerable.",
               regeneration=dict(
                   commands=["/Users/vycdev/eyeloop/venv/bin/python -B scripts/ng1569_run.py stage0",
                             "/Users/vycdev/eyeloop/venv/bin/python -B scripts/ng1569_corpus.py",
                             "/Users/vycdev/eyeloop/venv/bin/python -B scripts/ng1569_run.py stage1",
                             "/Users/vycdev/eyeloop/venv/bin/python -B scripts/ng1569_finish.py"],
                   clock="For a new run, initialize START.json with CLOCK_UPTIME_RAW and current UTC. Create the generated/ng1569 scratch subdirectories tmp, cache, assets, sources, outputs, archive, answers, inputs, certificates.",
                   environment="Run at the repository root. Archived synthetic inputs in the named lane clones and installed pinned Python 3.12 PySAT/NumPy are required.",
                   cadical_seed=1409, toy_seed=1544007, heldout_sampling="Fixed 50 disjoint evenly spaced passages per work."))
    checkpoint("STAGES", status=summary["status"], stage0="PASS", stage1=summary["status"],
               stage2="SKIPPED_BOTH_LANGUAGES_EXCEED_1_PERCENT",
               stage3="SKIPPED_NO_APPROVED_LAYER", stage4="SKIPPED_NO_APPROVED_LAYER",
               unknown_key_searches=0, new_readable_texts=0, recovery_gate_credit=0)


if __name__ == "__main__":
    main()
