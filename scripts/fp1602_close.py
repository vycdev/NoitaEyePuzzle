"""Verify retained certificates and summarize the completed development trials."""
from fm1577_common import GIB, ROOT, read, replay
from cf1583_worker import prefix_packet
from fp1602_runtime import OUT, WORK, checkpoint, pin

OLD = {899: {"dev-fi", "1577-en"}, 960: {"dev-fi", "1577-en", "dev-en"}}


def close():
    baseline = read(OUT / "STAGE1.json")
    panel = read(OUT / "STAGE3.json")
    checkpoint("CLOSEOUT_START", status="RUNNING")
    rows = []
    shuffles = []
    carries = {rung: names.copy() for rung, names in OLD.items()}
    focal_reads, read_sizes = set(), []
    keys = []
    outcomes = {row["phase_a"]["alias"]: row for row in panel["pilots"]}
    outcomes.update({row["phase_a"]["alias"]: row for row in panel["cases"]})

    for case in outcomes.values():
        a = case["phase_a"]
        tag = a["tag"]
        plant, rung = tag.rsplit("-", 1)
        rung = int(rung)
        run, b = a["run"], case.get("phase_b")
        shuffle = case.get("shuffle")
        passed = shuffle is None or shuffle["status"] == "ZERO_LEGAL_TEXTS"
        if shuffle:
            shuffles.append(dict(tag=shuffle["tag"], remedy=a["remedy"], status=shuffle["status"],
                                 phase_a_status=shuffle["phase_a"]["status"],
                                 phase_b_status=shuffle["phase_b"]["search"]["status"],
                                 phase_a_legal_full=int(bool(shuffle["phase_a"]["full_witness"])),
                                 phase_b_legal_texts=shuffle["phase_b"]["sealed"]))
        if a["key"]:
            spec = a["key"]
            key = ROOT / spec["path"]
            packet = read(ROOT / a["packet"]["path"])
            assert pin(key) == spec and replay(prefix_packet(packet), read(key)["certificate"], "W4") == 9
            keys.append(spec)
        if b:
            if b["readable"]:
                read_sizes.append(b["readable"])
            if b["grade"]["qualifies"] and passed:
                for target, names in carries.items():
                    if target >= rung:
                        names.add(plant)
                if plant == "1577-fi":
                    focal_reads.add(rung)
        rows.append(dict(plant=plant, known=rung, remedy=a["remedy"], status=a["status"],
                         awake=run.get("elapsed_awake_seconds"), cpu=run.get("cpu_seconds"),
                         peak_rss_bytes=run.get("peak_rss_bytes"),
                         clauses=(a["measures"]["initial_cnf"] or {}).get("clauses"),
                         phase_b_status=b["search"]["status"] if b else None,
                         readable=b["readable"] if b else 0,
                         pick_correct=b["grade"]["pick_correct"] if b else None,
                         phase_a_full_grade=case.get("phase_a_full_grade"),
                         qualified=bool(b and b["grade"]["qualifies"] and passed)))

    verdict = "FIPREFIX-CAPS"
    if any(row["plant"] == "1577-fi" and row["status"] == "SAT" for row in rows):
        verdict = "FIPREFIX-KEY-ONLY"
    if 960 in focal_reads and len(carries[960]) == 4:
        verdict = "FIPREFIX-READS-960"
    if 899 in focal_reads and len(carries[899]) >= 3:
        verdict = "FIPREFIX-READS-899"
    if panel["status"] == "UNSOUND":
        verdict = "FIPREFIX-UNSOUND"
    removed = []
    for folder in ("cache", "tmp", "outputs"):
        for path in sorted((WORK / folder).rglob("*")):
            if path.is_file() and path.stat().st_size > GIB:
                removed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
                path.unlink()
    retained = [path for path in WORK.rglob("*") if path.is_file()]
    timing = [read(path) for path in sorted(OUT.glob("RUN_*.json"))]
    children = [row for row in timing if row.get("reaped")]
    checkpoint("RETENTION", status="CHECKED", total_ignored_bytes=sum(path.stat().st_size for path in retained),
               ignored_files=len(retained), removed_large_scratch=removed, new_prefix_keys=keys,
               retained_pins="Open inputs, answer replays, score tables and solver snapshots for reproduction.")
    checkpoint("RESULT", status=verdict, remedies=rows, shuffles=shuffles,
               cumulative_panel={rung: sorted(names) for rung, names in carries.items()},
               fresh_focal_reads=sorted(focal_reads),
               any_readable_pool=bool(read_sizes), skipped=panel["skipped"], gate_credit=0,
               baseline=pin(OUT / "STAGE1.json"), panel=pin(OUT / "STAGE3.json"),
               aggregate=dict(reaped_children=len(children), cpu_seconds=sum(r["cpu_seconds"] for r in children),
                              peak_rss_bytes=max(r["peak_rss_bytes"] for r in children)))
    assert len(baseline["rows"]) == 4


if __name__ == "__main__":
    close()
