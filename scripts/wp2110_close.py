"""Summarize the recorded verdicts and retain only compact replay artifacts."""

import shutil

from ft1578_runtime import environment, pin, read, verify, write
from wp2110_base import BUILD, OUT, ROOT, WORK, begin, checkpoint, remaining
from wp2110_engine import CHECKER, SAT
from wp2110_recheck import recheck


def close():
    begin("CLOSEOUT")
    stage1 = read(OUT / "STAGE1.json")
    stage2 = read(OUT / "STAGE2.json")
    assert stage1 and stage2
    outcomes = stage1["outcomes"]
    groups = list(outcomes.values())
    if longer := read(OUT / "LONGER_CRIBS.json"):
        groups.append(longer["results"])
    keep = {SAT, CHECKER, BUILD / "lrat-trim.c", BUILD / "cadical-rel-2.1.3.tar.gz",
            BUILD / "drat-trim", BUILD / "drat-trim.c"}
    raw_traces = []
    witnesses = []
    for rows in groups:
        for row in rows:
            if certificate := row.get("certificate"):
                keep.add(ROOT / verify(certificate["checker_log"])["path"])
                if row["retained_trace"]:
                    proof = ROOT / verify(certificate["lrat"])["path"]
                    keep.add(proof)
                    raw_traces.append(proof)
            if witness := row.get("witness"):
                original = ROOT / verify(witness)["path"]
                spec = f'{row.get("cells", 30)}cells-{original.parent.parent.name}-{row["width"]}'
                deliverable = OUT / f"WITNESS-{spec}.json"
                shutil.copyfile(original, deliverable)
                witnesses.append(verify(witness, deliverable))
    replay = []
    for name, rows in outcomes.items():
        retained = [row for row in rows if row.get("retained_trace")]
        if retained:
            replay.append(recheck(name, max(row["width"] for row in retained),
                                  awake_cap=min(360, remaining() - 180)))
    if stage2["p37_sealed"]:
        sealed = read(OUT / "P37_PACKETS.json")
        for record in [*sealed["packets"].values(), sealed["evaluator"]]:
            keep.add(ROOT / verify(record)["path"])
        for book in read(OUT / "P37_FREEZE.json")["books"].values():
            keep.add(ROOT / verify(book["file"])["path"])
    discarded_bytes = 0
    for path in WORK.rglob("*"):
        if path.is_symlink():
            path.unlink()
        elif path.is_file() and path not in keep:
            discarded_bytes += path.stat().st_size
            path.unlink()
    for path in sorted((x for x in WORK.rglob("*") if x.is_dir()), key=lambda x: len(x.parts), reverse=True):
        if not any(path.iterdir()):
            path.rmdir()
    manifest = [pin(path) for path in sorted(keep)]
    retained_bytes = sum(item["bytes"] for item in manifest)
    assert retained_bytes < 1 << 30
    checkpoint("RETAINED", status="PASS", artifact_pins=manifest, local_bytes=retained_bytes,
               retained_checked_traces=len(raw_traces),
               discarded_checked_large_traces=sum(bool(row.get("certificate")) and not row["retained_trace"]
                                     for rows in groups for row in rows),
               witnesses=witnesses, reconstructed_proof_rechecks=replay,
               closeout_discarded_bytes=discarded_bytes,
               reason="Keep frozen tools, checked small LRAT proofs and verifier logs. "
               "If sealed, keep only P37 books, solver packets and the separate evaluator file.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()
