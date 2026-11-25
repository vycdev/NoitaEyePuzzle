"""Verify only the named opened practice cases and protect the queued job."""

from datetime import datetime
from pathlib import Path
import shutil

from c83_1754_model import infer, physical
from c83_1754_runtime import OUT, WORK, checkpoint, sync_write
from cl1466_engine import load_case
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc
from jl1751_run import protected
from jp1746_checks import geometry
from nj1606_common import replay

LANE1 = ROOT.with_name("NoitaEyePuzzle")
BRACKET = LANE1 / "results/bracket83_1749_20261125"
LABELS = (("open-en", 630), ("open-fi", 630), ("open-en", 720))


def protection_snapshot():
    records = protected()
    # Solver-side synthetic packets have no answers. The evaluator directory
    # stays locked and only its published answer pins and metadata are checked.
    records["hashed"].update({path: pin(Path(path)) for path, info in records["unopened"].items()
                              if info["metadata"] == "file"})
    return records


def copy_pin(spec):
    original = LANE1 / spec["path"]
    parents = [LANE1 / "generated/bracket83_1749" / subdir for subdir in ("opened", "workers")]
    assert original.parent in parents
    assert original.name.startswith(("open-en", "open-fi"))
    assert pin(original) == spec | {"path": str(original)}
    local = WORK / "inputs" / original.name
    local.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(original, local)
    pin_here = pin(local)
    assert pin_here == spec | {"path": str(local)}
    return dict(source=spec, copy=pin_here)


def intake(start=None):
    assert not (OUT / "START.json").exists()
    start = start or utc()
    measured = awake() - (datetime.fromisoformat(utc()) - datetime.fromisoformat(start)).total_seconds()
    sync_write(OUT / "START.json", dict(utc=start, awake_start=measured, awake_deadline=measured + 12_600,
                                      disk_bytes=free_disk(), workers=1))
    sync_write(OUT / "PROTECTED_START.json", protection_snapshot())
    manifest = read(BRACKET / "OPENED_INPUTS.json")
    archived = read(BRACKET / "BRACKET.json")
    g = geometry()
    audited = {}
    for language, supplied in LABELS:
        tag = f"{language}{supplied}"
        decision = archived["rungs"][str(supplied)]["cases"][language.removeprefix("open-")]
        selected = read(BRACKET / f"PROPOSALS_{tag}.json")["selection"]
        files = {name: spec for name, spec in manifest["inputs"][language][str(supplied)].items()
                 if name != "proposal_signature"}
        assert files["packet"] == decision["packet"]
        files.update(answer=manifest["answers"][language], proposal=selected["proposal"], soft=selected["soft"])
        copies = {kind: copy_pin(spec) for kind, spec in files.items()}
        packet = Path(copies["packet"]["copy"]["path"])
        key = read(copies["answer"]["copy"]["path"])
        branches, rejected = infer(load_case(packet), g["windows"], g["edits"])
        audit = physical(read(packet), key, branches)
        if audit:
            assert audit["windows"] == 18 and audit["messages"] == 9
        replay(read(packet), key, "L1249")
        audited[tag] = dict(files=copies, copy_audit=audit, surviving_branches=len(branches), excluded=rejected)
    sync_write(OUT / "OPENED_INTAKE.json", audited)


def close():
    """Check the original pins and record the retained replay material."""
    original = read(OUT / "PROTECTED_START.json")
    final = protection_snapshot()
    differences = {}
    for kind in ("hashed", "unopened"):
        differences[kind] = sorted(path for path in original[kind].keys() | final[kind].keys()
                                   if original[kind].get(path) != final[kind].get(path))
    sync_write(OUT / "PROTECTED_END.json", final)
    retained = list(map(pin, sorted(path for path in WORK.rglob("*") if path.is_file())))
    return checkpoint("CLOSEOUT", status="PASS" if not any(differences.values()) else "PROTECTION_CHANGED",
                      changed=differences, protected_count=len(final["hashed"]), sealed_metadata_count=len(final["unopened"]),
                      retained_bytes=sum(item["bytes"] for item in retained), retained=retained,
                      closed_answer_policy="Published SHA-256 pins and locked directory metadata verified.")


if __name__ == "__main__":
    import sys

    environment((WORK / "tmp").resolve())
    mode, *args = sys.argv[1:]
    if mode == "copy":
        intake(*args)
    elif mode == "close":
        close()
    else:
        raise ValueError(mode)
