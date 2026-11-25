"""Prepare hidden synthetic inputs after an eligible opened zero-letter climb."""
from math import log10
from secrets import randbits

import zr1750_data as d

LARGER = (43, 57, 83)


def prepare(panel, fit, plan):
    stage = d.read(d.OUT / "STAGE3.json")
    assert stage["cases"] == panel
    sizes = [group[0]["cards"] for group in panel if group[0]["cards"] >= 13 and all(
        row["qualifies"] for row in group)]
    if not sizes:
        return d.record("DECISION", status="BELOW_SEAL", sealed_commitments=False, long_job_draft=False)
    n = max(sizes)
    folder = d.WORK / "sealed"
    assert not (d.OUT / "SEALED_FREEZE.json").exists()
    d.record("SEALED_FREEZE", status="FROZEN", cards=n, opened_plan=d.pin(d.OUT / "FREEZE.json"),
             solver=plan["solver"], cases=["en0", "en1", "fi0", "fi1"],
             nulls=["en0", "fi0"], letters_supplied=0, success="3 of 4, at least 1007/1027 "
             "tokens with all residuals in a legal ciphertext-equivalence class, every message "
             "re-encrypted exactly, and both matched controls without a key. A unique plaintext "
             "requires exact recovery. Seal outputs before opening the answer key.",
             cpu_seconds=min(480, 150 + 10*n) - 0.15, draws="Independent opaque random seeds.",
             next="Commitments only. Run after a fresh lane 2 instruction.")
    cases = []
    for lang in ("en", "fi"):
        for i in (0, 1):
            label = f"seal-{n}-{lang}{i}"
            row = d.generate(n, lang, label, folder, shuffle=(i == 0), seed_override=randbits(64))
            d.write(folder / f"{label}.draw.json", row["provenance"])
            cases.append({k: row[k] for k in ("label", "packet", "answer", "shuffle") if k in row}
                         | {"private_draw": d.pin(folder / f"{label}.draw.json")})
    d.record("SEALED_COMMITMENTS", status="UNRUN", panels=cases, cards=n,
             freeze=d.pin(d.OUT / "SEALED_FREEZE.json"), answers_opened=False)
    runs = []
    for target in LARGER:
        predictions = [model.get(str(target), model.get(target, {})) for model in fit["fits"].values()]
        intervals = [entry.get("range_log10_cpu_seconds") for entry in predictions]
        if all(interval is not None and max(interval) <= log10(48 * 3600) for interval in intervals):
            runs.append(target)
    if runs:
        d.record("LONG_JOB_DRAFT", status="DRAFT_UNSUBMITTED", cards=max(runs), workers=1,
                 max_cpu_seconds=48*3600, inputs="Fresh synthetic only. Carry forward the frozen "
                 "zero-letter model and require exact forward, backward and nine-message replay.",
                 description="Confirm catalogue memory and certify a key or report the bounded cap.")
    return d.record("DECISION", status="COMMITTED_PANEL", largest_opened=n, sealed_commitments=True,
                    long_job_draft=bool(runs))
