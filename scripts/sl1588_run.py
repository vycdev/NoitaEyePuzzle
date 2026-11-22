"""Bound the compact W4 practice ladder to one memory-watched child."""
from pathlib import Path
import os
import signal
import subprocess
import sys

from fm1577_common import GIB, ROOT, awake, read, utc, write
from gp1581_runtime import pin
from sl1588_encoding import VARIANTS
from sl1588_pins import LIMIT, OUT, PRIOR, WORK
from ws1584_scale import grade, power_fit
from wt1586_runtime import interrupted, resources, run_child

WORKER = ROOT / "scripts/sl1588_worker.py"
EAGER = ROOT / "scripts/wt1586_worker.py"
CLOSEOUT = 300
SCALING_RESERVE = 1800
SHUFFLE_CAP = 600
PROOF_CAP = 1200
SIZES = (29, 33, 37, 43, 57, 83)


def setup():
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupted)
    for name in ("runs", "tmp", "cache"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str(WORK / "cache")


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def checkpoint(name, **fields):
    seconds = elapsed()
    write(OUT / f"{name}.json", dict(utc=utc(), elapsed_awake_seconds=seconds,
                                    remaining_awake_seconds=LIMIT - seconds, **fields))
    print(name, fields.get("status", ""), f"{seconds:.2f} awake s", flush=True)


def start_stage(number, limit, reserve=0, from_time=None):
    start = read(OUT / "START.json")["start_awake"]
    now = awake()
    end = min((now if from_time is None else from_time) + limit,
              start + LIMIT - CLOSEOUT - reserve)
    checkpoint(f"STAGE{number}_START", status="RUNNING", start_awake=now, deadline_awake=end,
               stage_cap_seconds=limit, resources=resources())
    return end


def records(n, lang):
    return read(OUT / "STAGE0.json")["pins"][f"W4-{n}-{lang}"]


def run(tag, mode, variant, cap, deadline, n=None, lang=None, role="plant"):
    saved = OUT / f"RUN_{tag}.json"
    out = WORK / "runs" / f"{tag}.json"
    if saved.exists():
        return read(saved)
    packet = key = None
    if n is not None:
        pins = records(n, lang)
        selected = pins[role]
        packet = ROOT / selected["path"]
        assert pin(packet) == selected
        if mode == "keyed":
            key = ROOT / pins["key"]["path"]
            assert pin(key) == pins["key"]
    if variant == "eager":
        args = [EAGER, "seed-a", packet, out, "{start}", "{cap}", "-"]
    else:
        args = [WORKER, mode, variant, packet or "-", out, "{start}", "{cap}", key or "-"]
    row = run_child(args, out, cap, deadline)
    raw = read(out) if out.exists() else {}
    stats = raw.get("sat", {})
    row.update(id=tag, mode=mode, variant=variant, cards=n, language=lang,
               role=role, input=pin(packet) if packet else None, key=pin(key) if key else None,
               build_seconds=raw.get("build_seconds", row.get("build_and_root_seconds")),
               load_rss_bytes=raw.get("load_rss_bytes"),
               decisions=stats.get("decisions"), conflicts=stats.get("conflicts"),
               counters_are_lower_bounds=bool(row.get("watchdog") and stats),
               last_counter_awake_seconds=raw.get("elapsed"),
               topology=raw.get("topology"), family_counts=raw.get("family_counts"))
    for name in ("assumptions", "assumption_sat_seconds", "replay_messages", "tests"):
        if name in raw:
            row[name] = raw[name]
    if row["status"] == "ERROR" and row.get("log"):
        row["diagnostic"] = out.with_suffix(".log").read_text()[-6000:]
    if mode == "search" and row["status"] == "SAT":
        try:
            truth = read(ROOT / records(n, lang)["key"]["path"])
            result = grade(read(packet), truth, raw["certificate"])
            row["grade"] = result
            if role == "shuffle":
                row["status"] = "SOUNDNESS_ALARM"
            elif not result["passed"]:
                row["status"] = "ENTRY_MISMATCH"
        except (ValueError, KeyError, AssertionError) as error:
            row.update(status="REPLAY_ERROR", diagnostic=repr(error))
    write(saved, row)
    print(tag, row["status"], f"{row.get('cpu_seconds', 0):.2f} CPU s", flush=True)
    return row


def stage1():
    first = read(OUT / "STAGE1_START.json")["start_awake"]
    deadline = start_stage(1, 3600, from_time=first)
    # Preserve the initial recorded stage start through the later checkpoint.
    toys = run("s1-toys", "toys", "route", 240, deadline)
    if toys["status"] != "PASS":
        status = "SLOT-FAIL" if toys["status"] == "ERROR" else "INCOMPLETE"
        checkpoint("STAGE1", status=status, toys=toys)
        return False
    counts, keyed, fits = {}, {}, {}
    for variant in VARIANTS:
        counts[variant], keyed[variant] = {}, {}
        for n in SIZES:
            for lang in (("EN", "FI") if n <= 37 else ("EN",)):
                mode = "keyed" if n <= 37 else "count"
                tag = f"s1-{n}-{lang}-{variant}-{mode}"
                row = run(tag, mode, variant, 150 if mode == "keyed" else 90, deadline, n, lang)
                expected = "SAT" if mode == "keyed" else "COUNTED"
                if row["status"] != expected:
                    status = "SLOT-FAIL" if row["status"] in {"UNSAT", "ERROR"} else "INCOMPLETE"
                    checkpoint("STAGE1", status=status, toys=toys["status"], failed=row,
                               fits=fits, keyed=keyed, counts=counts)
                    return False
                keyed[variant][f"{n}-{lang}"] = tag if mode == "keyed" else None
                if lang == "EN":
                    counts[variant][n] = row["initial_cnf"]
        fits[variant] = {unit: power_fit([(n, counts[variant][n][unit]) for n in SIZES])
                         for unit in ("variables", "clauses")}
    eager = {n: read(PRIOR / f"RUN_W4-{n}-EN-count.json")["initial_cnf"] for n in SIZES}
    checkpoint("STAGE1", status="PASS", toys=toys["status"], fits=fits, keyed=keyed,
               counts=counts, eager=eager, original_start_awake=first)
    return True


def committed_plan():
    path = OUT / "PLAN.md"
    relative = path.relative_to(ROOT)
    if subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT) != path.read_bytes():
        raise RuntimeError("The on-disk plan differs from the committed freeze")
    return pin(path)


def stage2():
    plan = committed_plan()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    deadline = start_stage(2, 1500, SCALING_RESERVE)
    en = run("s2-29-EN-route", "search", "route", 600, deadline - 600, 29, "EN")
    eager = run("s2-29-EN-eager", "search", "eager", 300, deadline - 600, 29, "EN")
    fi = run("s2-29-FI-route", "search", "route", 600, deadline, 29, "FI")
    eligible = any(row["status"] == "SAT" for row in (en, fi))
    checkpoint("STAGE2", status="CONTINUE" if eligible else "SLOT-SLOWER",
               slot_english=en["status"], slot_finnish=fi["status"], eager_english=eager["status"],
               prior_english_cpu_seconds=44.984753, prior_finnish_cpu_seconds=103.10, plan=plan)
    return eligible


def stage3():
    deadline = start_stage(3, 3000, SCALING_RESERVE)
    search = {}
    for variant in VARIANTS:
        plant = run(f"s3-33-EN-{variant}", "search", variant, PROOF_CAP,
                    deadline - SHUFFLE_CAP, 33, "EN")
        search[variant] = plant["status"]
        if plant["status"] != "SAT":
            continue
        null = run(f"s3-33-EN-{variant}-shuffle", "search", variant, SHUFFLE_CAP,
                   deadline, 33, "EN", "shuffle")
        if null["status"] in {"SOUNDNESS_ALARM", "REPLAY_ERROR"}:
            checkpoint("STAGE3", status="SOUNDNESS_ALARM", search=search,
                       variant=variant, shuffle=null["status"], finnish="SKIPPED")
            return None, True
        if awake() + PROOF_CAP + 1 <= deadline:
            fi = run(f"s3-33-FI-{variant}", "search", variant, PROOF_CAP, deadline, 33, "FI")["status"]
        else:
            fi = "SKIPPED_TIME"
        checkpoint("STAGE3", status="SLOT-READS-33", search=search,
                   variant=variant, shuffle=null["status"], finnish=fi)
        return variant, False
    checkpoint("STAGE3", status="NO_CERTIFICATE", search=search)
    return None, False


def stage4(variant):
    deadline = start_stage(4, PROOF_CAP + SHUFFLE_CAP + 10, SCALING_RESERVE)
    if awake() + PROOF_CAP + SHUFFLE_CAP + 1 > deadline:
        checkpoint("STAGE4", status="SKIPPED_TIME")
        return False, False
    plant = run(f"s4-37-EN-{variant}", "search", variant, PROOF_CAP,
                deadline - SHUFFLE_CAP, 37, "EN")
    if plant["status"] != "SAT":
        checkpoint("STAGE4", status=plant["status"], shuffle="UNTRIGGERED")
        return False, False
    null = run(f"s4-37-EN-{variant}-shuffle", "search", variant, SHUFFLE_CAP,
               deadline, 37, "EN", "shuffle")
    alarm = null["status"] in {"SOUNDNESS_ALARM", "REPLAY_ERROR"}
    checkpoint("STAGE4", status="SOUNDNESS_ALARM" if alarm else "SLOT-READS-37",
               shuffle=null["status"])
    return not alarm, alarm


def stage5(variant):
    deadline = start_stage(5, SCALING_RESERVE)
    counts = read(OUT / "STAGE1.json")["counts"][variant]
    probes = {}
    for n in (43, 57):
        probes[n] = run(f"s5-{n}-EN-{variant}-keyed", "keyed", variant, 420, deadline, n, "EN")
    measured = [p["load_rss_bytes"] / p["initial_cnf"]["literals"] for p in probes.values()
                if p.get("load_rss_bytes")]
    estimate = int(max(measured) * counts["83"]["literals"] * 1.35 + 64 * 2**20) if measured else None
    if estimate is not None and estimate < 5 * GIB:
        probes[83] = run(f"s5-83-EN-{variant}-keyed", "keyed", variant, 600, deadline, 83, "EN")
    fit = 83 in probes and probes[83]["status"] == "SAT" and probes[83]["peak_rss_bytes"] < 6 * GIB
    checkpoint("STAGE5", status="SLOT-FITS-83" if fit else "NO_83_LOAD_CERTIFICATE",
               variant=variant, estimated_83_load_bytes=estimate,
               estimate_rule="max(43,57 bytes per submitted literal) * 83 literals * 1.35 + 64 MiB",
               rows={n: row["id"] for n, row in probes.items()},
               unbound_search_at_83=False)
    return fit


def ladder():
    go = stage2()
    variant, alarm = stage3() if go else (None, False)
    if not go:
        checkpoint("STAGE3", status="SKIPPED", reason="Neither 29-card slot search certified")
    if variant:
        read37, alarm = stage4(variant)
    else:
        read37 = False
        checkpoint("STAGE4", status="SKIPPED", reason="No 33-card English certificate")
    if alarm:
        checkpoint("STAGE5", status="SKIPPED", reason="Shuffle soundness alarm")
        verdict = "SLOT-FAIL"
    else:
        fits83 = stage5(variant or "route")
        verdict = ("SLOT-READS-37" if read37 else "SLOT-READS-33" if variant else
                   "SLOT-FITS-83" if fits83 else "SLOT-SLOWER")
    checkpoint("LADDER", status=verdict, earlier_29_stop=not go, variant=variant)


if __name__ == "__main__":
    setup()
    command, = sys.argv[1:]
    if command == "validate":
        sys.exit(not stage1())
    if command == "ladder":
        ladder()
    else:
        raise ValueError(command)
