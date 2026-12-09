"""Regenerate the pinned W415 cohort and replay its archived chart inputs."""

import sys
import tempfile
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "scripts/work/W435"
GEN = ROOT / "generated/work_W435"
OUT = ROOT / "results/work/W435"
OLD = ROOT / "results/work/W415"
OLD_GEN = ROOT.with_name("NoitaEyePuzzle-work2") / "generated/work_W415"
sys.path.insert(0, str(ROOT / "scripts/work/W415"))

import euler_orbit
import packets
import pinned
import support
from calibrate import as_packet
from summarize import make_physical
from support import ANCHOR, complete_witness, cpu, load, reference, rows, save, sha


def read_later(physical):
    pin = load(OLD / "packets.json")["packet_sha256"]
    later = load(OLD / "later.json")
    assert pin == later["packet_sha256"]
    manifest = load(OLD / "manifest.json")
    indexed = {Path(item["path"]).name: item for item in manifest["generated"]}
    output = {}
    counts = {}
    for trial in later["records"]:
        if trial["status"] != "SAT":
            continue
        name, phase, cutoff = (trial[k] for k in ("packet", "phase", "cutoff"))
        filename = trial["witness"]
        assert filename == f"later_{name}_c{cutoff}_p{phase}_witness.json"
        path = OLD_GEN / filename
        digest = sha(path)
        assert digest == trial["witness_sha256"] == indexed[filename]["sha256"]
        assert path.stat().st_size == indexed[filename]["bytes"]
        witness = load(path)
        assert complete_witness(rows(physical[name], phase, cutoff), witness) == trial["replay"]
        output.setdefault(name, []).append({
            "phase": phase, "cutoff": cutoff, "sha256": digest, "witness": witness,
        })
        counts[cutoff] = counts.get(cutoff, 0) + 1
    assert counts == {78: 32, 74: 32, 70: 29}
    for alternatives in output.values():
        alternatives.sort(key=lambda item: (item["cutoff"], item["phase"]))
    return output, counts


def eye_pins(primary, physical, hashes):
    w392 = ROOT / "results/work/W392"
    frontier = load(w392 / "frontier.json")
    inherited = load(OLD / "eye_replay.json")
    path = w392 / "accepted_upper.json"
    assert hashes == frontier["inputs"] == inherited["input_sha256"]
    assert sha(path) == frontier["accepted_upper"]["sha256"] == inherited["witness_sha256"]
    witness = load(path)
    assert (witness["cutoff"], witness["phase"]) == (62, 0)
    upper = complete_witness(rows(physical, 0, 62), witness)
    assert upper == inherited["positive"]
    proofs = []
    for phase, lower in enumerate(inherited["proofs"]):
        source = frontier["cases"]["61"][str(phase)]["source"]
        archived = load(w392 / ("primary.json" if phase == 0 else "archive.json"))["records"]
        receipt, = (r for r in archived if (r["cutoff"], r["phase"]) == (source["cutoff"], phase))
        origin = ROOT.with_name(f"NoitaEyePuzzle-work{1 if phase == 0 else 3}")
        clauses, top, proof = pinned.build_proof(phase, primary, physical, origin, receipt, source)
        assert lower["proved_cutoff"] == 61 and lower["phase"] == phase
        assert lower["status"] == "UNSAT" and lower["additions"] == source["replay"]["additions"]
        assert lower["proof_sha256"] == source["proof_sha256"] == sha(proof)
        assert lower["formula_sha256"] == source["formula_sha256"]
        proofs.append({"phase": phase, "proof_sha256": sha(proof), "variables": top,
                       "clauses": len(clauses), "original_checked_additions": lower["additions"]})
    return {"upper": upper, "proofs_inherited": proofs, "chart": witness["chart"]}


def main():
    start, wall = cpu(), perf_counter()
    GEN.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    (GEN / ".gitignore").write_text("*\n")
    support.GEN, support.CHECKER = GEN, GEN / "root_rup"
    tempfile.tempdir = str(GEN)
    packets.GEN, packets.OUT = GEN, GEN
    packets.main()
    fresh, old = (load(folder / "packets.json") for folder in (GEN, OLD))
    assert {k: v for k, v in fresh.items() if k != "cpu_seconds"} == {
        k: v for k, v in old.items() if k != "cpu_seconds"
    }
    packed, supplied = GEN / "masked_packets.json", GEN / "supplied_histories.json"
    assert sha(packed) == old["packet_sha256"] and sha(supplied) == old["histories_sha256"]
    primary, physical_eye, hashes = reference()
    eye = eye_pins(primary, physical_eye, hashes)
    template = load(ROOT / "data/derived/messages.json")["messages"]
    physical = {}
    for name, value in load(packed).items():
        packet = as_packet(value)
        rebuilt = make_physical(template, packet)
        assert rebuilt == packet
        checked = packets.validate(physical_eye, rebuilt, old["packets"][name]["role"])
        historical = {
            k: v for k, v in old["packets"][name].items()
            if k not in ("role", "seed", "supplied")
        }
        assert checked == normalize_keys(historical, checked)
        physical[name] = rebuilt
    physical_path = GEN / "physical_packets.json"
    save(physical_path, physical)
    for name, source in load(supplied).items():
        frame = rows(physical[name], source["phase"], source["cutoff"])
        assert complete_witness(frame, source["witness"]) == source["replay"]
    later, later_counts = read_later(physical)
    later_path = GEN / "later_seeds.json"
    save(later_path, later)

    orbit_start = cpu()
    oracle_cases = euler_orbit.qualify(orbit_start + 30)
    euler = euler_orbit.audit(physical_eye, {int(g): c for g, c in eye.pop("chart").items()},
                              orbit_start + 30)
    baseline = load(OLD / "euler_orbit.json")
    for key, value in euler.items():
        # JSON normalization matches numeric mask and cutoff keys.
        assert value == normalize_keys(baseline[key], value)
    support.compile_checker()
    checker = support.qualify_checker()
    assert ANCHOR == 64
    report = {
        "carriers": hashes, "packet_sha256": sha(packed), "supplied_sha256": sha(supplied),
        "physical_sha256": sha(physical_path), "later_seeds_sha256": sha(later_path),
        "packet_count": len(physical), "physical_trigrams": sum(
            len(word) for packet in physical.values() for panel in packet for word in panel),
        "later_witnesses": later_counts, "supplied_positives": 8, "eye": eye,
        "checker": checker, "checker_binary_sha256": sha(support.CHECKER),
        "euler": {"oracle_cases": oracle_cases, "support": euler["support"],
                  "compatible_counts": euler["compatible_counts"],
                  "compatibility_fractions": euler["compatibility_fractions"]},
        "cpu_seconds": cpu() - start, "wall_seconds": perf_counter() - wall,
    }
    save(OUT / "preflight.json", report)
    print("Preflight:", report, flush=True)


def normalize_keys(reference, current):
    if isinstance(current, dict):
        assert set(reference) == {str(key) for key in current}
        return {key: normalize_keys(reference[str(key)], value) for key, value in current.items()}
    if isinstance(current, list):
        return [normalize_keys(a, b) for a, b in zip(reference, current, strict=True)]
    return reference


if __name__ == "__main__":
    main()
