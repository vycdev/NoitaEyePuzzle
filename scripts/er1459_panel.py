"""Run frozen endpoint repair on opened puzzle plants and controls."""
from importlib.metadata import version
from pathlib import Path
import sys

from cf1453_data import NULL, SHUFFLED, check, publish_check, verified
from er1459_inputs import CF, CONTROL, DEVELOPMENT, OPENED, TAIL, config, path
from er1459_watch import CAP, GIB, OUT, WORK, awake, checkpoint, children, ensure_time, job, setup, watchdog
from sc1409_replay_io import pin, read, text_hash, write
from te1444_pins import exterior

CHECKS = "scripts/er1459_checks.py"
INPUTS = "scripts/er1459_inputs.py"
REPAIR = "scripts/er1459_search.py"
PILOTS = ("opened_fi1", "dev_EN_a")
CONTROLS = (f"control_{NULL}", f"control_{SHUFFLED}", *CONTROL)
LABELS = (*OPENED, *DEVELOPMENT, *CONTROLS)
OPTIMA = ("dev_fi0", "dev_EN_c", "opened_fi0")


def output(name):
    return WORK / "outputs" / f"{name}.json"


def group(jobs):
    timings = {}
    for i in range(0, len(jobs), 2):
        batch = children(jobs[i:i + 2])
        timings.update(batch)
        for name, item in batch.items():
            print(name, item["returncode"], item["watchdog"], round(item["awake_seconds"], 1), flush=True)
    return timings


def prepare():
    ensure_time("prepare")
    tags = [tag for tag in LABELS if not output(f"prepare_{tag}").exists()]
    timings = group([(f"prepare_{tag}", 240, [INPUTS, "prepare", tag]) for tag in tags])
    assert all(t["returncode"] == 0 for t in timings.values())
    checkpoint("PREPARED", status="PASS", inputs={tag: read(output(f"prepare_{tag}")) for tag in LABELS},
               timings={tag: read(output(f"prepare_{tag}.timing")) for tag in LABELS})


def correctness():
    ensure_time("1")
    if not (OUT / "STAGE1_START.json").exists():
        checkpoint("STAGE1_START", status="CORRECTNESS")
    if not output("check_toys").exists():
        group([("check_toys", 300, [CHECKS, "toys"])])
    jobs = [(f"check_member_{tag}", 140, [CHECKS, "member", tag]) for tag in (*OPENED, *DEVELOPMENT)
            if not output(f"check_member_{tag}").exists()]
    proofs = group(jobs)
    assert all(child["returncode"] == 0 for child in proofs.values())
    pair_names = [(tag, engine) for tag in OPTIMA for engine in ("endpoint", "tailenc")]
    for tag, engine in pair_names:
        result = output(f"check_optimum_{tag}_{engine}")
        if result.exists():
            check(read(result)["status"] in ("BUILT", "FEASIBLE", "OPTIMAL", "UNKNOWN"),
                  f"Exact check for {tag}/{engine} needs review")
    jobs = [(f"check_optimum_{tag}_{engine}", 650, [CHECKS, "optimum", tag, engine])
            for tag, engine in pair_names if not output(f"check_optimum_{tag}_{engine}").exists()]
    group(jobs)
    proof()


def proof():
    ensure_time("1 equivalence")
    if not output("check_transport_equivalence").exists():
        group([("check_transport_equivalence", 60, [CHECKS, "transport"])])
    group([(f"check_equality_{tag}", 220, [CHECKS, "equality", tag]) for tag in OPTIMA
           if not output(f"check_equality_{tag}").exists()])
    optima = {}
    for label in OPTIMA:
        rows = [read(output(f"check_optimum_{label}_{engine}")) for engine in ("endpoint", "tailenc")]
        equality = read(output(f"check_equality_{label}"))
        check(equality["status"] == "PASS", f"{label}: exact optimum agreement unproved")
        optima[label] = dict(optimizers={r["engine"]: r for r in rows}, equivalence=equality)
    members = {label: read(output(f"check_member_{label}")) for label in (*OPENED, *DEVELOPMENT)}
    toys = read(output("check_toys"))
    assert toys["status"] == "PASS" and all(r["status"] == "PASS" for r in members.values())
    names = ["check_toys", *(f"check_member_{tag}" for tag in members),
             "check_transport_equivalence", *(f"check_equality_{tag}" for tag in OPTIMA),
             *(f"check_optimum_{tag}_{engine}" for tag in OPTIMA for engine in ("endpoint", "tailenc"))]
    checkpoint("STAGE1", status="PASS", toys=toys, planted_membership=members, optimum_equality=optima,
               timings={name: read(output(name + ".timing")) for name in names})


def freeze():
    ensure_time("freeze")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    scoring = config()["scoring"]
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT",
               stage0=pin(OUT / "STAGE0.json"), checks=pin(OUT / "STAGE1.json"),
               inputs=read(OUT / "PREPARED.json")["inputs"],
               implementation=[pin(p) for p in sorted(Path("scripts").glob("er1459_*.py"))],
               prior_freezes=[pin(CF / "FREEZE.json"), pin(TAIL / "FREEZE.json")],
               language_assets=scoring["assets"], root=config()["root"],
               runtime=dict(python=sys.version.split()[0], ortools=version("ortools"), numpy=version("numpy")),
               scope="Opened synthetic practice only. No fresh recovery-gate credit.",
               framing="L1249, names unknown, supplied readers, 29 cards, 385/1027 known letters.",
               caps=dict(archive=14400, clause=1800, repair=CAP, watchdog_rss=4*GIB, disk_floor=6*GIB,
                         workers=2, cp_workers=1, awake=12600),
               target="Highest frozen R2 among complete clause and TAILENC witnesses in pool order. "
                      "If absent, highest R2 among retained archive witnesses. No seed if both empty. "
                      "For that key choose the message with the lowest mean frozen order-five log score "
                      "over unknown letters, ties by earlier message. Release the entire hidden suffix.",
               repair="Keep the exterior, move legality, observed emissions and TAILENC integer bigrams. "
                      "One CP-SAT optimization with complete leader hint, one presolve pass and "
                      "linearization disabled. Save every distinct independently replayed incumbent. "
                      "Use the remaining same-case budget on its last 32 hidden letters only if "
                      "whole release construction caps or the whole child reaches the memory watchdog.",
               pilot=dict(cases=PILOTS, cut="At least one comparable whole release that TAILENC could not "
                              "finish under 4 GiB reaches OPTIMAL or FEASIBLE under the watchdog "
                              "and with an independently replayed filling. Reuse both pilot runs in panel."),
               panel=dict(cases=LABELS, drop_order=["scrambled_fi0", "dev_EN_c", "dev_en1"]),
               controls="Matched null and 1453 SHUFFLED use their empty pools. Two dev seeds have "
                        "all hidden tails independently permuted within messages, then re-encrypted "
                        "by the same legal key so the negative repair has a feasible seed. "
                        "Seeds 145900 and 145901 in EN_a, fi0 order. C1 must abstain on all controls.",
               c1=dict(order="Keep frozen existing pool encounter order; append all endpoint returns",
                       fourgram=scoring["floor"], strict_margin=scoring["r0_margin"],
                       worst_message=scoring["thresholds"], minimum_correct=1007,
                       max_top20_spread=20, required_messages_reencrypted=9),
               handoff="Opened >=3/4 and dev 4/4. All completed controls abstain, including at least "
                       "one scrambled seed. No wrong return. Seal all "
                       "repair outputs before grading. Write an unsubmitted fresh-gate handoff only if passed.")


def verify_frozen():
    manifest = OUT / "FREEZE.json"
    publish_check(manifest, "origin/main")
    frozen = read(manifest)
    for item in [*frozen["implementation"], *frozen["prior_freezes"], *frozen["language_assets"], frozen["root"]]:
        verified(item)
    prior = read(CF / "STAGE0.json")
    for item in prior["implementation"] + prior["score_assets"]:
        verified(item)
    return frozen


def run_args(label, width):
    return [REPAIR, path(label, "txt"), path(label, "leader.json"), config()["root"]["path"],
            output(f"repair_{label}_{width}"), width]


def one_batch(labels):
    receipts, lanes = {}, {}
    for label in labels:
        info = read(output(f"prepare_{label}"))
        for name in ("packet", "union"):
            verified(info[name])
        if info["leader"] is None:
            receipts[label] = dict(status="NO_LEADER", message=None, attempts=[])
            continue
        verified(info["leader"])
        lanes[label] = repair_lane(label, info["blind_message"])
    if lanes:
        receipts.update(watchdog.supervise(**lanes))
    return receipts


def repair_lane(label, message):
    began = awake()
    timing = yield job(f"repair_{label}_whole", CAP, run_args(label, "whole"))
    whole = read_attempt(label, "whole", timing)
    result = dict(message=message, attempts=[whole])
    if whole["watchdog"] == "memory" or whole["status"] == "ROOT_CAPPED":
        cap = min(CAP-(awake()-began)-2, watchdog.remaining()-watchdog.RESERVE-4)
        if cap > 7:
            timing = yield job(f"repair_{label}_32", cap, run_args(label, "32"))
            result["attempts"].append(read_attempt(label, "32", timing))
        else:
            result["fallback"] = "NO_TIME_WITHIN_CASE_BUDGET"
    result["status"] = result["attempts"][-1]["status"]
    write(output(f"repair_{label}_receipt"), result)
    print(label, result["status"], message, round(awake()-began, 1), flush=True)
    return result


def read_attempt(label, width, timing):
    dest = output(f"repair_{label}_{width}")
    run = read(dest) if dest.exists() else {"status": "BEFORE_SNAPSHOT"}
    if "message" in run:
        assert run["message"] == read(output(f"prepare_{label}"))["blind_message"]
    assert timing["returncode"] == 0 or timing["watchdog"] in ("time", "memory")
    return {k: v for k, v in run.items() if k != "candidates"} | dict(
        candidates=len(run.get("candidates", [])), output=pin(dest) if dest.exists() else None,
        peak_rss_bytes=timing["peak_rss_bytes"], watchdog=timing["watchdog"], timing=timing)


def pilot():
    ensure_time("2")
    verify_frozen()
    checkpoint("STAGE2_START", status="RUNNING")
    fixtures = {
        "dev_EN_a": read(TAIL / "STAGE2.json")["runs"]["pilot_EN_a_whole"],
        "opened_fi1": read(Path("generated/cf1453/outputs/fi1_TAILOPT_span003.json")),
    }
    fixture_en = fixtures["dev_EN_a"]
    en_seed = read(verified(config()["cases"]["EN_a"]["first_incumbent"]))["witness"]
    fixture_en["outside_SHA256"] = text_hash(exterior(
        en_seed["plaintext"], fixture_en["message"]-1, fixture_en["start"]))
    cf_span = read(CF / "STAGE1.json")["cases"]["fi1"]["solver"]["repair"]["spans"][2]["child"]
    fixtures["opened_fi1"].update(peak_bytes=cf_span["peak_rss_bytes"], watchdog=cf_span["watchdog"])
    runs = one_batch(PILOTS)
    for label, receipt in runs.items():
        old, new = fixtures[label], receipt["attempts"][0]
        comparable = (new.get("message"), new.get("start"), new.get("exterior")) == (
            old["message"], old["start"], old["outside_SHA256"])
        receipt["tailenc"] = {k: old.get(k) for k in (
            "message", "start", "size", "peak_bytes", "first_legal_seconds", "watchdog",
        )}
        receipt["same_exterior_and_release"] = comparable
        receipt["pilot_success"] = bool(comparable and new["status"] in ("OPTIMAL", "FEASIBLE")
                                        and not new["watchdog"] and new["candidates"] > 0)
    go = any(r["pilot_success"] for r in runs.values())
    checkpoint("STAGE2", status="GO" if go else "STOP", go=go, runs=runs)


def panel():
    ensure_time("3")
    verify_frozen()
    prior = read(OUT / "STAGE2.json")
    assert prior["go"]
    checkpoint("STAGE3_START", status="RUNNING")
    runs = dict(prior["runs"])
    remaining = [tag for tag in LABELS if tag not in runs]
    empty = [tag for tag in remaining if read(output(f"prepare_{tag}"))["leader"] is None]
    for tag in empty:
        remaining.remove(tag)
    runs.update(one_batch(empty))
    drop = ["scrambled_fi0", "dev_EN_c", "dev_en1"]
    while ((len(remaining) + 1) // 2) * CAP + 900 > watchdog.remaining():
        if not drop:
            break
        drop_tag = drop.pop(0)
        remaining.remove(drop_tag)
        runs[drop_tag] = dict(status="DROPPED_FOR_AWAKE_LIMIT", attempts=[],
                              message=read(output(f"prepare_{drop_tag}"))["blind_message"])
    for i in range(0, len(remaining), 2):
        runs.update(one_batch(remaining[i:i + 2]))
        write(output("panel_progress"), runs)
    checkpoint("STAGE3", status="SEALED_BEFORE_GRADING", runs=runs)


if __name__ == "__main__":
    setup()
    actions = dict(prepare=prepare, checks=correctness, proof=proof,
                   freeze=freeze, pilot=pilot, panel=panel)
    actions[sys.argv[1]]()
