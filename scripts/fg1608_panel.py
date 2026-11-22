"""Schedule the frozen prefix and replay workers without opening evaluator files."""
import sys

from cf1583_worker import prefix_packet
import lg1603_runtime as watchdog
from fg1608_runtime import (
    CUTS, ORDER, OUT, ROOT, RUNG_640_TRIGGER, WORK, begin, cell, checkpoint,
    committed, deadline, install_signal_handlers, pin, require_freeze, setup,
)
from fm1577_common import awake, read, write

PHASE_CAP = 900


def prepare(rung, label, manifest):
    packet_pin = manifest["packets"][label]
    crib_pin = manifest["cribs"][str(rung)][label]
    packet, wrapper = (ROOT / spec["path"] for spec in (packet_pin, crib_pin))
    assert pin(packet) == packet_pin and pin(wrapper) == crib_pin
    public, crib = read(packet), read(wrapper)["crib"]
    assert public["copy_ties"] == [] and public["known_letter_masks"][str(rung)] == list(CUTS[rung])
    solver_packet = dict(n=public["n"], a=public["a"], sites=public["sites"], names=[], moves=[],
                         ciphertext=public["ciphertext"], crib=crib, lm="-", source_model="-")
    assert tuple(map(len, prefix_packet(solver_packet)["crib"])) == CUTS[rung]
    return solver_packet


def save(path, record):
    assert not path.exists(), path
    write(path, record)
    return pin(path)


def cap_receipt():
    return dict(status="TIME_CAP", seconds=0, cpu_seconds=0, peak_rss_bytes=0,
                output=None, launched=False, reason="Awake rung deadline before launch")


def run_phase(rung, label, script, *args):
    if awake() + 1 >= deadline(rung):
        if rung == 770:
            raise TimeoutError("770 deadline reached before all launches")
        return cap_receipt(), {}
    return watchdog.timed(label, PHASE_CAP, script, *args)


def run_prefix(rung, tag, path):
    run, result = run_phase(rung, f"{tag}-prefix", "lg1603_prefix.py", path)
    retained = run["output"] if result.get("certificate") else None
    assert (run["status"] == "SAT") == (retained is not None) or run["status"] in {"TIME_CAP", "MEMORY_CAP"}
    return run, retained


def ending(rung, tag, packet, prefix, prefix_run, root, shuffle):
    language = root[:2].lower()
    prior = ROOT / prefix["path"] if prefix else "-"
    run, raw = run_phase(rung, tag, "lg1603_worker.py", packet, prior, watchdog.ASSETS, language)
    selection = raw.get("witness" if shuffle else "certificate")
    status = "SAT" if selection is not None else run["status"]
    if status == "UNSAT" and raw.get("endings_found") and not shuffle:
        status = "NO_PICK"
    label = cell(root, shuffle)
    folder = WORK / "outcomes"
    selected = save(folder / f"{tag}-selection.json", {"certificate": selection}) if selection else None
    return save(folder / f"{tag}.json", dict(cell=label, known=rung, disposition=status, selection=selected,
                packet=pin(packet), phase_a=prefix_run, phase_b=run, legal_endings=raw.get("endings_found", 0),
                rule=raw.get("rule", "abstain"), exhausted=raw.get("exhausted", False),
                phase_b_raw_status=raw.get("status"), seed_legal=raw.get("seed_legal"),
                first_seconds=raw.get("first_seconds")))


def panel(rung):
    require_freeze()
    manifest_path = OUT / "STAGE1.json"
    committed(manifest_path)
    manifest = read(manifest_path)
    assert manifest["status"] == "PASS"
    begin(f"STAGE2_{rung}", rung)
    inputs = WORK / "inputs"
    inputs.mkdir(exist_ok=True)
    outcomes = {}
    for root in ORDER:
        previous_prefix, previous_pin, previous_run = None, None, None
        for shuffle in (False, True):
            label = cell(root, shuffle)
            tag = f"{rung}-{label}"
            packet = prepare(rung, label, manifest)
            packet_path = inputs / f"{tag}.json"
            cropped = prefix_packet(packet)
            save(packet_path, packet)
            if shuffle:
                assert cropped == read(previous_prefix)
                prior = previous_pin
                phase_a = previous_run | dict(shared=True, seconds=0, cpu_seconds=0, peak_rss_bytes=0)
            else:
                prefix_path = inputs / f"{tag}-prefix.json"
                save(prefix_path, cropped)
                phase_a, prior = run_prefix(rung, tag, prefix_path)
                previous_prefix, previous_pin, previous_run = prefix_path, prior, phase_a
            outcomes[label] = ending(rung, tag, packet_path, prior, phase_a, root, shuffle)
    cases = {key: read(ROOT / spec["path"]) for key, spec in outcomes.items()}
    checkpoint(f"SEAL_{rung}", status="SEALED", plan_sha256=pin(OUT / "PLAN.md")["sha256"], known=rung,
               outcomes=outcomes, outputs={key: row["selection"] for key, row in cases.items()},
               statuses={key: row["disposition"] for key, row in cases.items()})


def consider_640():
    seal_path = OUT / "SEAL_770.json"
    seal_pin = committed(seal_path)
    seal = read(seal_path)
    assert seal["status"] == "SEALED"
    r2 = []
    for root in ORDER:
        label = cell(root)
        spec = seal["outcomes"][label]
        assert pin(ROOT / spec["path"]) == spec
        row = read(ROOT / spec["path"])
        if row["rule"] == "R2" and row["selection"]:
            r2.append(root)
    remaining = watchdog.end() - awake()
    reasons = []
    if len(r2) < 3:
        reasons.append(f"{len(r2)}/4 roots returned R2 at 770; at least three required")
    if remaining < RUNG_640_TRIGGER:
        reasons.append(f"{remaining:.1f} awake seconds remained; at least 4800 required")
    checkpoint("RUNG_640_DECISION", status="640-NOT-RUN" if reasons else "RUNNING",
               r2_roots=r2, remaining_at_decision_s=round(remaining, 3), reasons=reasons, seal_770=seal_pin)
    return not reasons


if __name__ == "__main__":
    rung, = map(int, sys.argv[1:])
    assert rung in CUTS
    setup(rung)
    install_signal_handlers()
    require_freeze()
    if rung == 770 or consider_640():
        panel(rung)
