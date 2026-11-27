"""Use the finished optional receipt for the step 1876 untied archive arms."""

from cw1891_intake import CP, FL, LANGUAGE, OUT, ROOT, clock, cpu, pin, read, report
from cw1891_metrics import METRICS, concordance


def compare(rows):
    return {
        "all": {field: concordance(rows, field) for field in METRICS},
        "finnish": {field: concordance([row for row in rows if LANGUAGE[row["tag"]] == "Finnish"], field)
                    for field in METRICS},
    }


def audit():
    path = OUT / "cw1891_STAGE1.json"
    stage = read(path)
    if "archive_audit" in stage:
        return
    assert read(OUT / "cw1891_STAGE2.json")["status"] == "MEASURED"
    preliminary = stage["archives"]
    primary = ROOT / CP / "cp1876_STAGE1.json"
    optional = ROOT / CP / "cp1876_STAGE1_OPTIONAL.json"
    cp, optional_cp = read(primary)["grades"], read(optional)["grades"]
    ladder = {quota: ROOT / FL / f"fl1887_RUNG_{quota}.json" for quota in (480, 600)}
    fl = {quota: read(path)["grades"] for quota, path in ladder.items()}
    arms, corrections = [], []
    for row in preliminary["arms"]:
        tag, arm, quota = (row[k] for k in ("tag", "allocation", "quota"))
        if tag in ("FA", "FB"):
            did_read = fl[quota][tag]["read"]
        else:
            grade = optional_cp[tag.lower()] if arm == "untied" else cp[tag.lower()][arm]
            certificate = grade["certificate"]
            did_read = bool(certificate and 100 * certificate["correct"] >= 98 * 1027)
        if did_read != row["read"]:
            corrections.append(dict(tag=tag, arm=arm, preliminary=row["read"], final=did_read))
        arms.append(row | {"read": did_read})
    assert corrections == [dict(tag="FI0", arm="untied", preliminary=False, final=True)]
    assert sum(row["read"] for row in arms) == 5
    scored = compare(arms)
    receipt = report("ARCHIVE_AUDIT", dict(
        **clock(), cpu_seconds=round(cpu(), 6), status="FINAL_ARCHIVED_DECISIONS_REPLAYED",
        reason="The primary step 1876 receipt included the untied proposals. The optional receipt "
               "recorded the completed untied reads afterward.",
        corrections=corrections, original_stage1=pin(path),
        sources=[pin(p) for p in (primary, optional, *ladder.values())],
        preliminary={key: preliminary[key] for key in ("all", "finnish")}, final=scored))
    stage["archives"] = dict(arms=arms, **scored)
    stage["archive_audit"] = pin(receipt)
    report("STAGE1", stage)


if __name__ == "__main__":
    audit()
