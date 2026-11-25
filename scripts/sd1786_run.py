"""Clock, provenance and archived-stage runner for SOUNDSYM step 1786."""
from contextlib import contextmanager
import resource
import shutil
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from sd1786_rule import ASSETS, WORK, certify, root_source
import sy1785_run as prior

OUT = ROOT / "results/soundsym_1786_20261125"
OLD = ROOT / "results/symrow_1785_20261125"
PACKETS = WORK / "packets"
WORKERS = WORK / "workers"
MAIN, CONTROLS, STRETCH = prior.MAIN, prior.CONTROLS, prior.STRETCH
CLOCK_SCRIPT = ROOT / "scripts/sd1786_worker.py"
CODE = tuple(ROOT / "scripts" / f"sd1786_{name}" for name in (
    "rule.py", "rank.cpp", "symbolic.py", "worker.py", "checks.py", "run.py", "propose.py", "fresh.py", "walk.py", "walk.cpp"))


@contextmanager
def configured():
    with patch.multiple(prior, OUT=OUT, WORK=WORK, ASSETS=ASSETS, PACKETS=PACKETS,
                        WORKERS=WORKERS, SCRIPT=CLOCK_SCRIPT):
        yield


def stage(label, **data):
    with configured():
        return prior.checkpoint(label, **data)


def stop():
    with configured():
        return prior.end() - prior.CLOSEOUT


def worker(tag, phase, args, cap, end=None):
    with configured():
        return prior.launch(tag, phase, args, cap, end)


def finish(name, started, **data):
    user, children = started
    now = resource.getrusage(resource.RUSAGE_CHILDREN)
    return stage(name, controller_cpu_seconds=round(process_time() - user, 6),
                 child_cpu_seconds=round(now.ru_utime + now.ru_stime - children, 6), **data)


def meter():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time(), usage.ru_utime + usage.ru_stime


def compile_assets():
    sources = ("sd1786_rank.cpp", "mb1405_decode.cpp")
    original = ROOT / "scripts"
    native = ASSETS / "sound-root.cpp"
    native.write_text(root_source((original / sources[1]).read_text()))
    for source, name in ((original / sources[0], "sound-rank.dylib"), (native, "sound-root.dylib")):
        free_disk()
        subprocess.run(["clang++", "-std=c++17", "-O3", "-dynamiclib", "-Wno-deprecated-declarations",
                        "-I", str(original), str(source), "-o", str(ASSETS / name)],
                       check=True, timeout=120)
    return {name: pin(ASSETS / name) for name in ("sound-root.cpp", "sound-root.dylib", "sound-rank.dylib")}


def base_cases():
    entries = dict(prior.open600((*MAIN, STRETCH)))
    en_shuffle = prior.archive(1773, "en-shuffle")
    previous = read(OLD / f"SELECT_{CONTROLS[0]}.json")["inputs"]
    p = prior.at(previous["packet"])
    r = prior.at(previous["root"])
    entries[CONTROLS[0]] = entries[MAIN[0]] | dict(packet=p, root=r)
    entries[CONTROLS[1]] = en_shuffle
    for null, source in zip(CONTROLS, (MAIN[0], MAIN[2]), strict=True):
        for field in ("proposal", "soft"):
            assert pin(entries[null][field])["sha256"] == pin(entries[source][field])["sha256"]
    return entries


def result(tag, entry, pick, symbols, rule, cap, oracle=None, profile="base"):
    dest = WORKERS / f"{tag}.json"
    args = [entry[k] for k in ("packet", "root", "proposal")] + [
        pick, dest, symbols, rule, cap, stop(), profile]
    if oracle:
        args.append(oracle)
    run = worker(tag, "read", args, cap)
    data = read(dest) or {}
    status = data.get("status", "ERROR") if run["status"] == "FINISHED" else run["status"]
    if status in {"CPU_CAP", "ARM_CPU_CAP"}:
        status = "TIME_CAP"
    if status in {"ERROR", "SEARCHING"}:
        raise RuntimeError(f"{tag} has no terminal decision: {status}")
    return dict(status=status, cpu_seconds=run["cpu_seconds"], timing=run,
                output=pin(dest) if dest.exists() else None, attempts=data.get("attempts", []),
                selected=read(pick)["order"][:symbols])


def grade(entry, row, rule, truth=None, control=False):
    data = read(entry["packet"])
    if row["status"] != "LEGAL_KEY":
        return (dict(has_key=False, keyless=row["status"] in {"TIME_CAP", "RESTRICTED_UNSAT"})
                if control else dict(qualifies=False, correct=None, messages=0))
    key = read(prior.at(row["output"]))["key"]
    physical = certify(data, key, rule)
    if control:
        return dict(has_key=True, keyless=False, **physical)
    certify(data, truth, "sound")
    differences = [[m, i, a, b] for m, (left, right) in enumerate(zip(
        truth["plaintext"], key["plaintext"], strict=True))
        for i, (a, b) in enumerate(zip(left, right, strict=True)) if a != b]
    correct = physical["letters"] - len(differences)
    return dict(qualifies=correct >= 1007 and physical["messages"] == 9, correct=correct,
                ciphertext_equivalent=True, residuals=differences, **physical)


def sound_entry(tag, entry, match=None):
    d = {}
    if match is None:
        root = PACKETS / f"{tag}.sound-root.json"
        proposal = WORKERS / f"{tag}.sound-proposal.json"
        d["root"] = worker(tag + "-sound-root", "root", [entry["packet"], root], 160)
        assert d["root"]["status"] == "FINISHED"
        d["rank"] = worker(tag + "-sound-rank", "rank",
                           [entry["packet"], entry["proposal"], entry["soft"], proposal], 90)
        assert d["rank"]["status"] == "FINISHED"
        return entry | dict(root=root, proposal=proposal), d
    root = PACKETS / f"{tag}.sound-root.json"
    d["root"] = worker(tag + "-sound-root", "root", [entry["packet"], root], 160)
    assert d["root"]["status"] == "FINISHED"
    assert read(root) == read(match["root"])
    return entry | dict(root=root, proposal=match["proposal"]), d


def select(tag, entry):
    dst = WORKERS / f"{tag}.pick.json"
    timing = worker(tag + "-pick", "select", [entry[k] for k in ("packet", "proposal", "soft")] + [dst], 30)
    assert timing["status"] == "FINISHED"
    return dst, timing


def stage0():
    started = meter()
    stage("STAGE0_START", status="RUNNING", free_bytes=free_disk(),
          ledger_query="SOUNDSYM_1786|step 1786|soundsym against exact ledger and map; no match",
          repeated_case="1753 EN0 and 1753 EN0 stretch name the same archived packet and proposal; count once.")
    with configured():
        fixed_assets = prior.install_assets()
        for spec in read(prior.V4W)["code"]:
            prior.at(spec)
    compiled = compile_assets()
    cases = base_cases()
    audits = {}
    for tag in (*MAIN, STRETCH):
        entry = cases[tag]
        _, spec = prior.get_truth(tag)
        out = WORKERS / f"{tag}.audit.json"
        timing = worker(tag + "-cause-audit", "audit",
                        [entry[k] for k in ("packet", "root", "proposal", "soft")]
                        + [prior.at(spec), out], 75)
        assert timing["status"] == "FINISHED" and read(out)["status"] == "PASS"
        audits[tag] = read(out) | dict(timing=timing)
    stage("CAUSE_AUDIT", status="PASS", cases=audits,
          counts={k: sum(row["counts"][k] for row in audits.values())
                  for k in ("blanket_double", "another_filter", "ranked_out")})
    with configured():
        old = prior.baseline()
    stage("LEGACY_CONTROL", status="PASS", **old)
    output = WORKERS / "sound-decks.json"
    checks = worker("sound-decks", "checks", [output], 1500)
    assert checks["status"] == "FINISHED" and read(output)["status"] == "PASS"
    stage("SOUND_DECK_CONTROLS", **read(output), timing=checks)
    archive = prior.archive(1739, "en0")
    sound, setup = sound_entry("1739-en0", archive)
    pick, selection = select("1739-en0-sound", sound)
    trial = result("1739-en0-sound-S1", sound, pick, 1, "sound", 600)
    # This archival calibration uses the physically certified 1739 witness.
    witness = read(prior.at(archive["decision"]["witness"]))
    grading = grade(sound, trial, "sound", truth=witness)
    assert grading["qualifies"]
    finish("STAGE0", started, status="PASS", supplied_840=dict(trial, grade=grading),
           sound_setup=setup, selection=selection, fixed_assets=fixed_assets, new_assets=compiled,
           legacy_control=pin(OUT / "LEGACY_CONTROL.json"), cause_audit=pin(OUT / "CAUSE_AUDIT.json"),
           deck_controls=pin(OUT / "SOUND_DECK_CONTROLS.json"))


def stage1():
    started = meter()
    stage("STAGE1_START", status="RUNNING", seconds_per_run=300,
          cases=["1753-fi1", "1773-en0"], symbols=[1, 2, 3], rule="old",
          isolation="All nonsymbolic planted move rows fixed. Reset and hidden letters withheld.")
    cases = base_cases()
    trials = {}
    for tag in ("1753-fi1", "1773-en0"):
        entry = cases[tag]
        pick = OLD / f"SELECT_{tag}.json"
        expected, spec = prior.get_truth(tag)
        trials[tag] = {}
        for s in (1, 2, 3):
            fixed = WORKERS / f"{tag}.oracle.S{s}.fixed-rows.json"
            export = {str(x): row for x, row in enumerate(expected["T"]) if x not in read(pick)["order"][:s]}
            write(fixed, export)
            trial = result(f"oracle-{tag}-S{s}", entry, pick, s, "old", 300, fixed)
            trials[tag][str(s)] = trial | dict(grade=grade(entry, trial, "old", truth=expected),
                                                supplied_rows=pin(fixed), reference=spec)
            stage(f"ORACLE_{tag}_S{s}", **trials[tag][str(s)])
    finish("STAGE1", started, status="COMPLETE", cases=trials)


def alternate():
    started = meter()
    prior_stage = read(OUT / "STAGE1.json")
    requested = [(tag, int(s)) for tag, runs in prior_stage["cases"].items()
                 for s, trial in runs.items() if trial["status"] != "LEGAL_KEY"]
    stage("STAGE1_ALTERNATE_START", status="RUNNING" if requested else "NOT_REQUIRED",
          cases=requested, cpu_seconds_per_case=300,
          change="Replace the suffix SAT transport with exact native branching on the first unresolved move. "
                 "Intersect next-glyph reader sites across paused paths and branch on legal two-swap rows.")
    if not requested:
        return finish("STAGE1_ALTERNATE", started, status="NOT_REQUIRED", requested=requested, cases={})
    code = ROOT / "scripts/sd1786_walk.cpp"
    library = ASSETS / "physical-walk.dylib"
    free_disk()
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(code), "-o", str(library)], check=True, timeout=120)
    control_path = WORKERS / "physical-walk-control.json"
    control_timing = worker("physical-walk-control", "walk-check", [control_path], 120)
    assert control_timing["status"] == "FINISHED" and read(control_path)["status"] == "PASS"
    stage("PHYSICAL_CONTROL", **read(control_path), timing=control_timing)
    cases = base_cases()
    trials = {}
    for tag, s in requested:
        pick = OLD / f"SELECT_{tag}.json"
        fixed = WORKERS / f"{tag}.oracle.S{s}.fixed-rows.json"
        trial = result(f"oracle-walk-{tag}-S{s}", cases[tag], pick, s, "old", 300,
                       fixed, profile="oracle-walk")
        expected, _ = prior.get_truth(tag)
        trials.setdefault(tag, {})[str(s)] = trial | dict(grade=grade(cases[tag], trial, "old", truth=expected))
        stage(f"ORACLE_WALK_{tag}_S{s}", **trials[tag][str(s)])
    return finish("STAGE1_ALTERNATE", started, status="COMPLETE", requested=requested, cases=trials,
                  native=pin(library), code=pin(code))


def inputs(entry):
    return {key: pin(entry[key]) for key in ("packet", "root", "proposal", "soft")}


def probe_proposer():
    """Exercise each v4w proposer adapter on the named 840-letter control."""
    from ji1728_run import proposal_row
    from s83_1739_calibrate import check_work
    from s83_1739_work import proposal_inputs
    from sh1723_run import SCHEDULE

    started = meter()
    stage("PROPOSER_PROBE_START", status="RUNNING", case="1739-en0", starts=[17, 18, 13, 0])
    archive = prior.archive(1739, "en0")
    root = PACKETS / "1739-en0.sound-root.json"
    packet, _ = proposal_inputs((archive["packet"], root), PACKETS / "1739-en0.proposer-probe.json")
    schedule = read(SCHEDULE)["starts"]
    runs = {}
    for i in (17, 18, 13, 0):
        out = WORKERS / f"1739-en0.proposer-probe-{i}.json"
        base = [prior.at(runs[17][key]) for key in ("proposal", "soft")] if i == 18 else []
        timing = worker(out.stem, "sound-work", [packet, root, out, i, *base], None, awake()+500)
        assert timing["status"] == "FINISHED"
        row = proposal_row(packet, out, i, timing)
        trace = out.with_suffix(".trace.json")
        if trace.exists():
            row["trace"] = pin(trace)
        check_work(row, schedule)
        runs[i] = row
    finish("PROPOSER_PROBE", started, status="PASS", cases=runs)

def protocol():
    from se1731_panel import publish

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    base = read(OUT / "STAGE1.json")
    alt = read(OUT / "STAGE1_ALTERNATE.json")
    assert base["status"] == "COMPLETE" and alt["status"] in {"COMPLETE", "NOT_REQUIRED"}
    alt_passes = sum(trial["grade"]["qualifies"] for runs in alt["cases"].values() for trial in runs.values())
    profile = "walk-menu" if alt_passes else "base"
    settings = [{"id": f"sound-S{s}", "rule": "sound", "symbols": s, "profile": profile} for s in (1, 2)]
    inputs_path = OUT / "PROTOCOL.json"
    if inputs_path.exists():
        raise FileExistsError("Keep the pushed development freeze")
    cases = base_cases()
    stage("PROTOCOL", status="FROZEN_BEFORE_DEVELOPMENT", settings=settings, cases={tag: inputs(cases[tag])
          for tag in (*MAIN, *CONTROLS)}, case_order=[*MAIN, *CONTROLS], reader_cpu_seconds=600,
          footprint_bytes=5 * (1 << 30), workers=1,
          selections="Use the unchanged 1785 answer-free selector on the packet and matched sound proposal.",
          proposal="Keep the archived soft weights and retain a surviving incumbent at rank one. "
                   "Rerank up to 128 rows per letter by the same score under observed-pair bans.",
          root="Rebuild sound prefix masks from each archived packet. Nulls reuse their donor proposal.",
          rules="At least 3/4 plants correct at 98% or better with nine exact re-encryptions. "
                "Both shuffles must finish keyless within their own budgets. Stop immediately on any shuffle key.",
          reader_profile=("Use the oracle physical encoding on incumbent rows for up to 12% of the reader "
                          "budget at S=1 or 50% at S=2. Precheck single saved-menu changes by exact prefix arc "
                          "support. Keep up to six sorted by rank and letter, dividing the remaining portion "
                          "of the first 60% equally among remaining choices, at most 55% each. Use the symbolic "
                          "all-menu SAT reader for the rest."
                          if alt_passes else "Use the inherited 26% incumbent and 74% all-menu symbolic SAT split."),
          qualifying_preference="Prefer the fewest symbolic rows among qualifying settings.",
          oracle=pin(OUT / "STAGE1.json"), alternate=pin(OUT / "STAGE1_ALTERNATE.json"),
          stage0=pin(OUT / "STAGE0.json"), v4w=pin(prior.V4W),
          native={name: pin(ASSETS / name) for name in ["sound-root.dylib", "sound-rank.dylib"]
                  + (["physical-walk.dylib"] if alt_passes else [])},
          files=[pin(p) for p in CODE])
    receipts = [p for p in OUT.iterdir() if p.is_file() and p.suffix == ".json"]
    return publish("Freeze the SOUNDSYM archived 720-letter development grid",
                   [*CODE, WORK / ".gitignore", *receipts])["PROTOCOL.json"]


def stage2():
    from se1731_panel import confirm_pushed

    started = meter()
    protocol_path = OUT / "PROTOCOL.json"
    confirmed = confirm_pushed(protocol_path)
    frozen = read(protocol_path)
    for p in (*frozen["files"], *frozen["native"].values()):
        prior.at(p)
    stage("STAGE2_START", status="RUNNING", protocol_commit=confirmed, rule=pin(protocol_path), free_bytes=free_disk())
    raw_cases = base_cases()
    cases, picks, prep = {}, {}, {}
    matches = dict(zip(CONTROLS, (MAIN[0], MAIN[2]), strict=True))
    for tag in frozen["case_order"]:
        original = raw_cases[tag]
        assert inputs(original) == frozen["cases"][tag]
        cases[tag], setup = sound_entry(tag, original, cases.get(matches.get(tag)))
        picks[tag], timing = select(tag + "-sound", cases[tag])
        prep[tag] = dict(inputs=inputs(cases[tag]), setup=setup, pick=pin(picks[tag]),
                         timing=timing, prefix_verified=(tag not in matches or
                         read(cases[tag]["root"]) == read(cases[matches[tag]]["root"])))
    stage("STAGE2_MENUS", status="READY", cases=prep)
    grid, qualifying = {}, []
    false_read = None
    for setting in frozen["settings"]:
        arm = setting["id"]
        grid[arm] = dict(settings=setting, cases={})
        decisions = grid[arm]["cases"]
        for tag in frozen["case_order"]:
            trial = result(f"dev-{arm}-{tag}", cases[tag], picks[tag], setting["symbols"],
                           setting["rule"], frozen["reader_cpu_seconds"], profile=setting["profile"])
            decisions[tag] = trial
            stage(f"DEV_{arm}_{tag}", **trial)
            if tag in CONTROLS:
                trial["grade"] = grade(cases[tag], trial, setting["rule"], control=True)
                if trial["grade"]["has_key"]:
                    false_read = dict(setting=arm, case=tag)
                    break
        if not false_read:
            for tag in MAIN:
                truth, _ = prior.get_truth(tag)
                decisions[tag]["grade"] = grade(cases[tag], decisions[tag], setting["rule"], truth=truth)
        good = sum(trial.get("grade", {}).get("qualifies", False) for trial in decisions.values())
        quiet = sum(trial.get("grade", {}).get("keyless", False) for trial in decisions.values())
        grid[arm].update(qualified=good, shuffles_keyless=quiet)
        if good >= 3 and quiet == len(CONTROLS):
            qualifying.append(setting)
        stage(f"DEVELOP_{arm}", status="FALSE_READ" if false_read else "COMPLETE", **grid[arm])
        if false_read:
            break
    selected = qualifying[0] if qualifying and not false_read else None
    return finish("STAGE2", started, status="FALSE_READ" if false_read else "PASS" if selected else "DID_NOT_PASS",
                  protocol_commit=confirmed, selected=selected, grid=grid, false_read=false_read,
                  reader_cpu_seconds=sum(row["cpu_seconds"] for arm in grid.values() for row in arm["cases"].values()))


def main():
    environment(WORK / "tmp")
    interruptible()
    action = sys.argv[1]
    if action in {"stage0", "stage1", "alternate", "probe_proposer", "protocol", "stage2"}:
        globals()[action]()
    elif action in {"freeze_fresh", "opened"}:
        import sd1786_fresh

        (sd1786_fresh.freeze if action == "freeze_fresh" else sd1786_fresh.opened)()
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
