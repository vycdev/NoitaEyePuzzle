"""Execute the sealed-pick development panels after the protocol is pushed."""

from cf1583_pins import cuts_of, mask
from cf1583_worker import prefix_packet
from fm1577_common import awake, read, write
from gp1581_runtime import pin
from lg1603_runtime import (
    ASSETS, CELLS, OLD, OUT, RESERVE, ROOT, ROOTS, WORK,
    assert_pin, before, checkpoint, end, paths, timed, verify_commit,
)

OPEN = ROOT / "generated/sf1593"
PREFIX_CAP = 900
ENDING_CAP = 900


def require_freeze():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    verify_commit(OUT / "STAGE2.json", "origin/main")
    plan = OUT / "PLAN.md"
    assert_pin(plan, read(OUT / "STAGE2.json")["plan"])
    verify_commit(plan, "origin/main")
    for source in sorted((ROOT / "scripts").glob("lg1603_*.py")):
        if source.name == "lg1603_close.py":
            continue
        verify_commit(source, "origin/main")


def enough(seconds):
    return awake() + seconds + RESERVE < end()


def ensure_prefix(label, path):
    cropped = WORK / f"inputs/{label}-prefix.json"
    write(cropped, prefix_packet(read(path)))
    run, raw = timed(f"{label}-prefix", PREFIX_CAP, "lg1603_prefix.py", cropped)
    path = ROOT / run["output"]["path"] if raw.get("certificate") is not None else None
    return run, path, cropped


def solve(label, packet, prefix, language, must_find_fixed=False):
    return timed(label, ENDING_CAP, "lg1603_worker.py", packet, prefix or "-", ASSETS, language,
                 no_witness_limit=600 if must_find_fixed else None)


def seal(label, packet, run, raw, *, cell=None, rung=960):
    control = cell is not None and cell.endswith("-shuffle")
    chosen = raw.get("witness") if control else raw.get("certificate")
    selected = WORK / f"outputs/{label}-selection.json"
    if chosen is not None:
        write(selected, {"certificate": chosen})
    selection = pin(selected) if chosen is not None else None
    status = "SAT" if chosen is not None else run["status"]
    if status == "UNSAT" and raw.get("endings_found") and not control:
        status = "NO_PICK"
    outputs = dict.fromkeys(CELLS)
    statuses = dict.fromkeys(CELLS, "NOT_RUN")
    if cell is not None:
        outputs[cell], statuses[cell] = selection, status
    receipt = checkpoint(f"SEAL_{label}", status="SEALED", disposition=status,
                         plan_sha256=read(OLD / "SEAL.json")["plan_sha256"],
                         addendum=pin(OUT / "PLAN.md"), known=rung, packet=pin(packet),
                         outputs=outputs, statuses=statuses, selection=selection, rule=raw.get("rule"),
                         legal_endings=raw.get("endings_found", 0), exhausted=raw.get("exhausted", False),
                         first_seconds=raw.get("first_seconds"), seed_legal=raw.get("seed_legal"),
                         pool=raw.get("pool", []))
    return receipt


def trial(rung, root, *, shuffle=False, packet=None, prefix=None, a=None, must_find_fixed=False):
    cell = f"W4-29-{root}-floor" + ("-shuffle" if shuffle else "")
    language, _, historical_packet, historical_prefix = paths(cell)
    original = ROOT / f"generated/sg1599/{cell}.json"
    label = f"{rung}-{root}" + ("-shuffle" if shuffle else "")
    if rung == 960:
        packet, prefix = historical_packet, historical_prefix
        frozen = read(OUT / "STAGE0.json")["cases"][cell]
        assert_pin(packet, frozen["input"])
        assert_pin(prefix, frozen["prefix"])
        a = dict(status=frozen["phase_a"], reused=True, key=bool(read(prefix)["certificate"]),
                 seconds=0, cpu_seconds=0, peak_rss_bytes=0)
    run, raw = solve(label, packet, prefix, language, must_find_fixed)
    sealed = seal(label, packet, run, raw, cell=cell, rung=rung)
    graded, grade = timed(f"{label}-grade", 120, "lg1603_grade.py", "grade", cell, rung,
                         original, OUT / f"SEAL_{label}.json")
    result = checkpoint(f"CASE_{label}", status="QUALIFIES" if grade.get("passed") else
                        grade.get("outcome", "MISS"), phase_a=a, phase_b=run,
                        grade=grade, grade_run=graded, legal_endings=sealed["legal_endings"],
                        first_seconds=sealed["first_seconds"], rule=sealed["rule"],
                        exhaustion=sealed["exhausted"], seed_legal=sealed["seed_legal"],
                        selection=sealed["selection"])
    return result


def summary(rows):
    plants = [root for root in ROOTS if rows.get(root, {}).get("grade", {}).get("passed")]
    nulls = [root for root in ROOTS if rows.get(root+"-shuffle", {}).get("grade", {}).get("silent")]
    alarms = [root for root in ROOTS if rows.get(root+"-shuffle", {}).get("status") == "CERTIFICATE"]
    return plants, nulls, alarms


def stage3():
    require_freeze()
    before(3)
    rows = {}
    fixed = read(OUT / "STAGE1.json")["cases"]
    for root in ROOTS[:2]:
        rows[root] = trial(960, root, must_find_fixed=fixed[root]["fixed"]["endings"] > 0)
        if rows[root]["legal_endings"] == 0 and fixed[root]["fixed"]["endings"] > 0:
            checkpoint("STAGE3", status="LEGALFIRST-CAPS", cases=rows, reads=[], silent=[], alarms=[],
                       reason="600-second no-witness cutoff on a known feasible fixed-key program")
            return
    if any(row["grade"]["passed"] for row in rows.values()):
        for root in ROOTS[2:]:
            rows[root] = trial(960, root)
        for root in ROOTS:
            rows[root+"-shuffle"] = trial(960, root, shuffle=True)
    plants, nulls, alarms = summary(rows)
    status = ("LEGALFIRST-UNSOUND" if alarms
              else f"LEGALFIRST-READS-960-{len(plants)}of4"
              if len(plants) >= 3 and set(ROOTS[2:]) <= set(plants) and len(nulls) == 4
              else "LEGALFIRST-PARTIAL" if set(ROOTS[:2]) & set(plants)
              else "LEGALFIRST-CAPS")
    checkpoint("STAGE3", status=status, cases=rows, reads=plants, silent=nulls, alarms=alarms)


def legacy():
    require_freeze()
    before("3_EXTRA")
    results = {}
    for tag in ("dev-en", "1577-en"):
        if not enough(ENDING_CAP + (PREFIX_CAP if tag == "1577-en" else 0)):
            results[tag] = dict(status="SKIPPED", reason="Full call caps plus closeout exceed remaining time")
            continue
        opened_answer = OPEN / f"archive1590/pins/{tag}.answer.json"
        label = f"960-{tag}"
        if tag == "dev-en":
            path = OPEN / f"inputs/{tag}-960.json"
            prefix = OPEN / f"pins/CERT_{tag}-960-prefix.json"
            a = dict(status="RETAINED", seconds=0, cpu_seconds=0, peak_rss_bytes=0)
        else:
            parent = read(OPEN / f"inputs/{tag}-899.json")
            full_input = read(ROOT / "generated/fm1577/inputs/W4-en-full.json")
            assert parent["ciphertext"] == full_input["ciphertext"]
            plain = full_input["crib"]
            base = cuts_of(parent["crib"])
            assert mask(plain, base) == parent["crib"]
            cuts = [cut + (len(body)-cut)//2 for cut, body in zip(base, plain, strict=True)]
            assert sum(cuts) == 960
            path = WORK / f"inputs/{label}.json"
            write(path, parent | {"crib": mask(plain, cuts)})
            a, prefix, _ = ensure_prefix(label, path)
        run, raw = solve(label, path, prefix, "en")
        sealed = seal(label, path, run, raw)
        selected = ROOT / sealed["selection"]["path"] if sealed["selection"] else ROOT / run["output"]["path"]
        graded, grade = timed(f"{label}-grade", 120, "lg1603_grade.py", "additional", path,
                             opened_answer, selected)
        results[tag] = dict(status="QUALIFIES" if grade["passed"] else "MISS", grade=grade,
                            phase_a=a, phase_b=run, legal_endings=sealed["legal_endings"],
                            first_seconds=sealed["first_seconds"], selection=sealed["selection"],
                            rule=sealed["rule"], grade_run=graded)
    checkpoint("STAGE3_EXTRA", status="DONE", cases=results)


def stage4():
    require_freeze()
    before(4)
    if not read(OUT / "STAGE3.json")["status"].startswith("LEGALFIRST-READS-"):
        checkpoint("STAGE4", status="SKIPPED", reason="960-read rule was not met")
        return
    expected = read(OPEN / "pins/open_masks.json")
    rows, deferred = {}, []
    # Pair each plant with its shuffle, so an attempted root gets its control.
    for root in ROOTS:
        if not enough(PREFIX_CAP + 2*ENDING_CAP + 120):
            deferred.append(root)
            continue
        packets = []
        for suffix in ("", "-shuffle"):
            cell = f"W4-29-{root}-floor{suffix}"
            packet_path = WORK / f"inputs/899-{root}{suffix}.json"
            packet = read(paths(cell)[2])
            source = read(ROOT / f"generated/sg1599/{cell}.json")
            cuts = source["known_letter_masks"]["899"]
            assert sum(cuts) == 899
            assert cuts == expected["899"]
            write(packet_path, packet | {"crib": mask(packet["crib"], cuts)})
            packets.append(packet_path)
        a, prefix, cropped = ensure_prefix(f"899-{root}", packets[0])
        assert read(cropped) == prefix_packet(read(packets[1]))
        rows[root] = trial(899, root, packet=packets[0], prefix=prefix, a=a)
        shared = a | {"shared": True, "seconds": 0, "cpu_seconds": 0, "peak_rss_bytes": 0}
        rows[root+"-shuffle"] = trial(899, root, shuffle=True, packet=packets[1], prefix=prefix, a=shared)
        if rows[root+"-shuffle"]["status"] == "CERTIFICATE":
            break
    plants, nulls, alarms = summary(rows)
    checkpoint("STAGE4", status="LEGALFIRST-UNSOUND" if alarms else "PARTIAL" if deferred else "DONE",
               cases=rows, reads=plants, silent=nulls, alarms=alarms, deferred=deferred)
