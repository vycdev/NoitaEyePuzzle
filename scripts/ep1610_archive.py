"""Verify the opened synthetic archives and export only masked solver inputs."""
import ctypes
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from cf1583_worker import prefix_packet
from ep1610_runtime import LANE1, OUT, WORK, before, checkpoint, start, timed
from fm1577_common import LENGTHS, ROOT, read, replay, write
from hr1604_runtime import checked, pin

FROZEN = LANE1 / "results/freshgate960_1605_20261122"
FRESH = LANE1 / "generated/fg1605"
OLD = ROOT / "generated/wr1580"
HIDDEN = ROOT / "generated/hr1604"
HISTORY = ROOT / "results/hiddenread29_1604_20261122"
OLD_REF = ROOT / "results/w4readers29_1580_20261122"
OLD_LAYOUTS = {"en0": "stride-01", "en1": "stride-11", "fi1": "floor-01-rev"}
PANEL = ("1580-en0-960", "1580-en1-960", "1605-en0-770", "1605-en1-770", "1580-fi1-960")
EXTRA = ("1605-en0-640", "1605-en1-640")


def committed(path, clone):
    rel = str(path.relative_to(clone))
    blob = subprocess.check_output(["git", "show", f"HEAD:{rel}"], cwd=clone, timeout=15)
    assert blob == path.read_bytes(), rel
    return pin(path)


def by_receipt(root, spec):
    return root / spec["path"]


def verify_frozen():
    bases = sorted(LANE1.glob("scripts/fg1605_*.py"))
    old = sorted(ROOT.glob("scripts/hr1604_*.py"))
    sources = [committed(path, LANE1) for path in bases]
    sources += [committed(path, ROOT) for path in old]
    books = [committed(FROZEN / name, LANE1) for name in
             ("PLAN.md", "PINS.json", "STAGE1.json", "SEAL_960.json", "RUN_remedy-toys.json")]
    books += [committed(HISTORY / name, ROOT) for name in ("PLAN.md", "STAGE1.json", "STAGE3.json")]
    books += [committed(OLD_REF / name, ROOT) for name in ("PLANTS.json", "LAYOUTS.json")]
    archive = read(FROZEN / "PINS.json")
    for spec in archive["files"]:
        relative = Path(spec["path"])
        if relative.parts[0] == "scripts":
            path = ROOT / relative
            sources.append(checked(path, spec))
            assert checked(LANE1 / relative, spec)
        elif relative.is_absolute():
            sources.append(checked(relative, spec))
    assert {path.name for path in bases} >= {"fg1605_panel.py", "fg1605_grade.py"}
    assert len(old) == 8
    return sources, books, dict(python=sys.version.split()[0], numpy=version("numpy"),
                                sat=version("python-sat"))


def ratio_cuts(known):
    numerator, denominator = {770: (3, 4), 640: (640, 1027)}[known]
    portions = [divmod(length*numerator, denominator) for length in LENGTHS]
    cuts = [whole for whole, _ in portions]
    order = sorted(range(len(cuts)), key=lambda i: (-portions[i][1], i))
    for i in order[:known-sum(cuts)]:
        cuts[i] += 1
    return cuts


def old_packet(tag, known, hidden=False):
    assert tag in OLD_LAYOUTS and known == 960
    spec = read(OLD_REF / "PLANTS.json")["cases"][tag]
    answer_path = OLD / "answers" / f"{tag}.json"
    checked(answer_path, spec["answer"])
    checks = read(HISTORY / "STAGE3.json")
    generated = HIDDEN / "runs/export.json"
    export = read(generated)["sources"][tag]["packets"]
    root, null = (HIDDEN / f"packets/960-{tag}{suffix}.json" for suffix in ("", "-shuffle"))
    proofs = [checked(root, export["960"]), checked(null, export["960-shuffle"]),
              pin(answer_path), pin(generated)]
    lookup = {row["id"]: row["readers"] for row in read(OLD_REF / "LAYOUTS.json")}
    assert checks["status"]
    layout = OLD_LAYOUTS[tag]
    sites = lookup[layout]
    parent, shuffle = read(root), read(null)
    if not hidden:
        reference = HIDDEN / f"packets/960-{tag}-{layout}.json"
        assert read(reference) == parent | {"sites": sites}
        parent, shuffle = parent | {"sites": sites}, shuffle | {"sites": sites}
        proofs.append(pin(reference))
    return parent, shuffle, answer_path, "family-F", proofs


def new_packet(tag, known):
    label = f"W4-29-{tag.upper()}-floor"
    history = read(FROZEN / "STAGE1.json")
    seal = read(FROZEN / "SEAL_960.json")
    assert seal["status"] == "SEALED"
    proofs = []
    parents = []
    for suffix in ("", "-shuffle"):
        public = FRESH / f"public/{label}{suffix}.json"
        proofs.append(checked(public, history["packets"][label+suffix]))
        packet = read(public)
        archived = FRESH / f"inputs/960-{label}{suffix}.json"
        record = FROZEN / f"RUN_960-{label}{suffix}.json"
        proofs.append(committed(record, LANE1))
        outcome_spec = seal["outcomes"][label+suffix]
        outcome = by_receipt(LANE1, outcome_spec)
        proofs.append(checked(outcome, outcome_spec))
        proofs.append(checked(archived, read(outcome)["packet"]))
        data = read(archived)
        assert data["ciphertext"] == packet["ciphertext"]
        cuts = ratio_cuts(known)
        assert cuts == packet["known_letter_masks"][str(known)]
        data["crib"] = [line[:cut]+[None]*(len(line)-cut)
                        for line, cut in zip(data["crib"], cuts, strict=True)]
        assert all(x is not None for line, cut in zip(data["crib"], cuts) for x in line[:cut])
        parents.append(data)
    answer_path = FRESH / f"sealed/{label}.answer.json"
    proofs.append(checked(answer_path, history["answers"][label]))
    return *parents, answer_path, "floor", proofs


def export(label):
    generation, tag, known = label.split("-")
    known = int(known)
    parent, shuffle, answer_path, condition, proofs = (
        old_packet(tag, known) if generation == "1580" else new_packet(tag, known))
    assert parent["crib"] == shuffle["crib"]
    assert parent["names"] == parent["moves"] == shuffle["names"] == shuffle["moves"] == []
    children = {}
    for suffix, packet in (("", parent), ("-shuffle", shuffle)):
        fname = WORK / f"inputs/{label}{suffix}.json"
        write(fname, packet)
        cropped = prefix_packet(packet)
        assert sum(map(len, cropped["crib"])) == known
        mini = WORK / f"inputs/{label}{suffix}.prefix.json"
        write(mini, cropped)
        children[label+suffix] = dict(full=pin(fname), prefix=pin(mini))
    return dict(label=label, known=known, condition=condition, answer=str(answer_path),
                cuts=list(map(len, prefix_packet(parent)["crib"])), inputs=children, origins=proofs)


def stage0():
    start()
    before("STAGE0")
    code, provenance, versions = verify_frozen()
    name = "960-W4-29-EN0-floor"
    pinset = read(FROZEN / "SEAL_960.json")
    out_spec = pinset["outputs"]["W4-29-EN0-floor"]
    archive = by_receipt(LANE1, out_spec)
    checked(archive, out_spec)
    packet = FRESH / f"inputs/{name}.json"
    certificate = read(archive)["certificate"]
    assert replay(read(packet), certificate, "W4") == 9
    toy_run, toy = timed("archive-toys", 300, "ep1610_archive.py", "toys")
    assert toy_run["status"] == "PASS" and toy["cases"] == 84
    checkpoint("STAGE0", status="PASS", code=code, provenance=provenance, versions=versions,
               replay=dict(packet=pin(packet), archived_certificate=out_spec, messages=9),
               toys=toy_run | {k: toy[k] for k in ("cases", "impossible", "keys", "endings", "seeds")})


def toys(output):
    from lg1603_toys import restrict, run
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    restrict([output, output.with_suffix(".json.tmp")])
    run(output)


if __name__ == "__main__":
    if sys.argv[-1] == "toys":
        toys(Path(sys.argv[1]))
    else:
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", status="STAGE0-FAIL", reason=repr(error))
            raise
