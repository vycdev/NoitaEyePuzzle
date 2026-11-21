"""Audit sealed practice picks and record retained replay material."""
from collections import Counter
import json
from pathlib import Path

from ep1561_run import OUT, WORK, checkpoint, local_case, old, pin, read, replay, text_hash
from ct1544_worker import matches
from nm1399_run import physical


def audit():
    first = read(OUT / "STAGE0_INVENTORY.json")
    plants = {r["tag"]: r for r in first["plants"] if r["cohort"] == "1558"}
    stage1 = read(OUT / "STAGE1.json")
    seal = read(OUT / "STAGE1_SEALED.json")["cases"]
    groups = read(WORK / "inputs/background.json")["nonsingleton_classes"]
    assert groups == read(old(1557, "MASKS"))["background"]
    background_cells = {tuple(cell) for group in groups for cell in group}
    parent = local_case(plants["en0"]["packet"]["path"])
    shuffled = local_case(first["null"]["path"])
    assert parent.crib == shuffled.crib
    for body, (before, after, prefix) in enumerate(zip(parent.ciphertext, shuffled.ciphertext,
                                                        parent.crib, strict=True)):
        assert before != after and Counter(before) == Counter(after)
        assert all(x != y for x, y in zip(after, after[1:]))
        assert all(before[t] == after[t] for t, value in enumerate(prefix)
                   if value is not None or (body, t) in background_cells)
    verified = {}
    for tag, row in stage1["runs"].items():
        null = tag.endswith("-shuffle")
        inputs = plants[tag.removesuffix("-shuffle")]
        case = local_case(first["null"]["path"] if null else inputs["packet"]["path"])
        packet = case.packet()
        assert pin(row["certificate_file"]["path"]) == row["certificate_file"]
        assert seal[tag]["C1_pick_sha256"] == row["C1_pick_sha256"]
        pool, picked = set(), None
        with Path(row["certificate_file"]["path"]).open() as stream:
            for line in stream:
                entry = json.loads(line)
                key = entry["witness"]
                flat = replay(packet, key)
                physical(packet, key, key["plaintext"], case.names, case.moves)
                assert matches(key["plaintext"], groups)
                assert text_hash(key["plaintext"]) == entry["text_sha256"]
                assert flat not in pool
                pool.add(flat)
                if row["C1_pick_sha256"] == entry["text_sha256"]:
                    assert picked is None
                    picked = flat
        assert row["certificates"] == len(pool)
        assert (picked is None) == (row["C1_pick_sha256"] is None)
        if picked is not None and not null:
            truth = replay(packet, read(inputs["answer"]["path"]))
            assert [i for i, (a, b) in enumerate(zip(truth, picked, strict=True)) if a != b] == row["residual_positions"]
            assert 1027 - len(row["residual_positions"]) == row["C1_correct"]
        verified[tag] = dict(distinct_legal_texts=len(pool), exact_nine_message_pick=picked is not None,
                             C1_correct=row["C1_correct"], wrong_pick=row["wrong_pick"])

    features = read(OUT / "STAGE2.json")
    rates = {(r["cohort"], r["tag"]): r["features"] for r in features["rows"]}
    exact_archive_checks = []
    for cohort, stage in (("1554", "STAGE2"), ("1558", "STAGE2")):
        archived = read(old(int(cohort), stage))["plants"]
        for tag in plants:
            actual = rates[cohort, tag]
            details = next(row["details"] for row in features["rows"] if (row["cohort"], row["tag"]) == (cohort, tag))
            baseline = archived[tag]
            historical_fully_enumerated = baseline["pipeline"]["enumeration"] == "COMPLETE"
            if not historical_fully_enumerated or details["repair_status"] != "COMPLETE":
                continue
            raw = baseline["arms"]["untrimmed"] if cohort == "1558" else {"pairs": baseline["untrimmed_pairs"]}
            trim = baseline["arms"]["trimmed"] if cohort == "1558" else baseline
            assert (actual["core_pairs"], actual["trim_pairs"], actual["trim_classes"],
                    actual["propagated_letters"]) == (raw["pairs"], trim["pairs"], trim["classes"], trim["implied"])
            exact_archive_checks.append(f"{cohort}-{tag}")
    stage4 = read(OUT / "STAGE4.json")
    assert stage4["eye"]["details"]["replayed_archived_repairs"] and stage4["no_eye_decodes"]
    if stage4["control_counts"]["29"] and stage4["control_counts"]["83"]:
        arms = [read(OUT / f"STAGE4_CONTROLS_{size}.json")["rows"] for size in (29, 83)]
        for left, right in zip(*arms):
            assert all(left[k] == right[k] for k in ("draw", "source", "seeds", "branch"))
            assert left["ciphertext_sha256"] != right["ciphertext_sha256"]
    checkpoint("AUDIT", status="PASS", new_decodes=verified, exact_historical_feature_checks=exact_archive_checks,
               null_preserves_prefix_background_and_body_histograms=True,
               same_source_draws_paired_at_both_sizes=True)


def retention():
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    assert all(Path(row["path"]).is_relative_to(WORK) for row in files)
    checkpoint("RETENTION", status="RETAINED", files=files,
               retained_bytes=sum(row["bytes"] for row in files),
               purposes="Pinned source and model copies, exact practice replay, sealed selections, timing logs, and regenerable ciphertext features.",
               commands=[
                   "PYTHONHASHSEED=0 ~/eyeloop/venv/bin/python -B scripts/ep1561_run.py stage0",
                   "PYTHONHASHSEED=0 ~/eyeloop/venv/bin/python -B scripts/ep1561_run.py stage1",
                   "PYTHONHASHSEED=0 ~/eyeloop/venv/bin/python -B scripts/ep1561_features.py stage2",
                   "PYTHONHASHSEED=0 ~/eyeloop/venv/bin/python -B scripts/ep1561_stats.py",
                   "PYTHONHASHSEED=0 ~/eyeloop/venv/bin/python -B scripts/ep1561_features.py stage4",
               ],
               dependencies=["macOS Python 3.12 with python-sat and NumPy", "Apple clang++",
                             "Only the specifically pinned opened inputs, listed in Stage 0"],
               clock_replay="Use a new local START.json clock anchor when rerunning under a new awake budget.")


if __name__ == "__main__":
    audit()
    retention()
