"""Normalize opened 330–360-letter practice receipts without inventing old timings."""
from pathlib import Path

from ep1561_run import LANE1, old, read, copy, pin


def normalize(path, arm, row, timing=None):
    search = timing or row.get("timing", {})
    native = row.get("sat", {})
    end_conflicts = native.get("conflicts", row.get("solver_conflicts"))
    first = row.get("first_certificate_seconds")
    snapshot = row.get("solver_snapshot")
    if snapshot and end_conflicts is None:
        raw = Path(snapshot["path"])
        if raw.parts[:2] in {("generated", "ct1544"), ("generated", "eg1547")}:
            raw = LANE1 / raw
        allowed = raw.parent in {Path("generated") / d / "outputs" for d in ("cr1558", "tt1554", "tb1553", "tc1549")}
        if allowed and raw.is_file():
            local = copy(raw, "snapshots/" + raw.parent.parent.name, snapshot)
            end_conflicts = read(local)["sat"]["conflicts"]
    count = row.get("certificates", row.get("distinct_legal_texts"))
    return dict(artifact=str(path), arm=arm, known=360, status=row["status"],
                certificate_found=(count > 0) if count is not None else None,
                legal_texts=count, C1_correct=row.get("C1_correct"),
                budget_seconds=search.get("budget_seconds"), awake_seconds=search.get("awake_seconds"),
                first_certificate_awake_seconds=first, first_certificate_cpu_seconds=None,
                first_certificate_conflicts=None, cpu_seconds_end=search.get("cpu_seconds"),
                conflicts_end=end_conflicts, capped=row["status"] == "CAPPED")


def historical(plants):
    for plant in plants:
        tag, cohort = plant["tag"], plant["cohort"]
        items = []

        def add(step, file, arm, key=None, extra=None):
            path = old(step, file)
            if not path.is_file():
                return
            row = read(path)
            if key is not None:
                row = row.get("runs", {}).get(key)
            if row is not None:
                items.append(normalize(path, arm, dict(row, **(extra or {}))))

        if cohort == "1544":
            for arm in ("tied", "untied"):
                add(1544, "STAGE1", f"1544 pilot {arm}", f"pilot-{tag}-360-{arm}")
                add(1544, "STAGE2", f"1544 main {arm}", f"main-{tag}-360-{arm}")
            add(1549, "STAGE1", "1549 core", tag)
            add(1553, "STAGE2", "1553 untrimmed blind", f"{tag}-360")
        elif cohort.startswith("1547"):
            base = "" if cohort == "1547-original" else "replacement/"
            seal = read(old(1547, base + "STAGE1_SEAL"))["runs"][tag]
            grade = read(old(1547, base + "STAGE1"))["runs"][tag]
            items.append(normalize(old(1547, base + "STAGE1_SEAL"), "1547 oracle", seal | grade))
            if base:
                for stage, key in (("STAGE1", "full"), ("STAGE2", "core"),
                                   ("STAGE3", "core"), ("PILOT", "full")):
                    add(1550, stage, f"1550 {key}", f"{key}-{tag}")
        elif cohort == "1554":
            add(1554, f"{tag.upper()}_DECODE", "1554 blind trimmed")
            for arm in ("HARD", "BACKGROUND"):
                path = old(1557, f"{tag.upper()}_{arm}")
                bag = read(path)
                [search] = bag["bags"]
                items.append(normalize(path, f"1557 {arm.lower()}", bag | search))
            path = old(1557, tag.upper())
            bag = read(path)
            aggregate = normalize(path, "1557 bag union", bag)
            if bag["first_certificate"]:
                aggregate["first_certificate_awake_seconds"] = bag["first_certificate"]["total_seconds"]
            aggregate["cpu_seconds_end"] = sum(row["timing"]["cpu_seconds"] for row in bag["bags"])
            aggregate["conflicts_end"] = sum(row["sat"]["conflicts"] for row in bag["bags"])
            aggregate["budget_seconds"] = sum(row["timing"]["budget_seconds"] for row in bag["bags"])
            aggregate["arms"] = [normalize(path, f"bag {row['arm']}", row) for row in bag["bags"]]
            items.append(aggregate)
        else:
            add(1558, f"{tag.upper()}_DECODE", "1558 trim/C2b")
        assert items, (cohort, tag)
        plant["historical_decodes"] = items

    # These inputs are aliases of already enumerated plants, not new draws.
    for plant in plants:
        tag, cohort = plant["tag"], plant["cohort"]
        if cohort == "1544":
            trace = read(old(1553, "STAGE1"))["plants"][tag]
            assert trace["ciphertext_sha256"] == plant["ciphertext_sha256"]
        if cohort == "1554":
            # The bag controls use the unmodified 1554 packet.
            bag = read(old(1557, f"{tag.upper()}_BACKGROUND"))
            assert bag["bags"][0]["timing"]["command"][4].endswith(f"/{tag}.txt")
