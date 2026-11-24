"""Run the frozen synthetic 83-card panel under two single-threaded workers."""
from collections import deque
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from sd1716_packets import ARCHIVE, GEOMETRY, OLD57, OUT, SOURCES, WORK, archive_cases, file, source_info
import wt1713_run as original

START_CAP = 210
SEARCH_CAP = 600
REPAIR_CAP = 300
START_ORDER = tuple(range(16))
PLANTS = ("en0", "fi0", "en1", "fi1")
CONTROLS = ("en0-shuffle", "fi0-shuffle")
OPENED = ("hidden-en", "hidden-fi")
SCHEDULE = original.SCHEDULE
FINAL_RESERVE = 240


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    row = dict(utc=utc(), remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["remaining_awake_seconds"], flush=True)
    return row


def begin(label, seconds, reserve=FINAL_RESERVE):
    end = awake() + min(seconds, remaining() - reserve)
    checkpoint(label + "_START", status="RUNNING", stage_deadline_awake=end, free_bytes=free_disk())
    if end <= awake():
        raise TimeoutError(f"{label} awake limit reached")
    return end


def supervise(label, plans, end, after=None):
    """Run up to two serial job streams and reap every started worker."""
    lanes = [deque(plan) for plan in plans]
    running, results = {}, {}
    timing_file = OUT / f"{label}_TIMINGS.json"
    assert not timing_file.exists()

    def reap(index, result):
        name, child = running.pop(index)
        results[name] = result | {"log": pin(child.log)}
        write(timing_file, results)
        print(name, result["returncode"], result["watchdog"], round(result["awake_seconds"], 2),
              flush=True)
        if after is not None and awake() < end:
            lanes[index].extendleft(reversed(after(name, results[name])))

    try:
        while running or (any(lanes) and awake() < end - 1):
            for i, lane in enumerate(lanes):
                if i not in running and lane and awake() < end - 1:
                    name, entry, params, cap = lane.popleft()
                    cap = min(cap, end - awake())
                    args = (lambda start: params(start, cap)) if callable(params) else params
                    running[i] = name, Child(entry, args, file(name, "log"), cap)
                if i in running:
                    child = running[i][1]
                    reason = ("stage_deadline" if awake() >= end else
                              "thread_limit" if child.peak_threads > 1 else None)
                    result = child.poll(reason)
                    if result is not None:
                        reap(i, result)
            if running:
                time.sleep(.25)
    finally:
        for index, (name, child) in running.items():
            results[name] = child.poll("interrupted") | {"log": pin(child.log)}
        write(timing_file, results)
    return results


def score_archive():
    b83 = read(ARCHIVE / "START_SCORES.json")
    select83 = ARCHIVE / "STAGE2_DECISIONS.json"
    b57_paths = [ROOT / f"results/sealed57_1709_20261123/{name}_SELECTION_PROGRESS.json"
                 for name in ("OPENED", "SEALED")]
    archive = {}
    for tag, rows in b83["case"].items():
        archive[tag] = dict(supplied=b83["supplied_positions"],
                            starts=[r["replay"] for r in sorted(rows, key=lambda r: r["index"])])
    for trace in b57_paths:
        for tag, row in read(trace)["choices"].items():
            directory = OLD57 / "starts" / tag
            scores = sorted(row["scores"], key=lambda r: r["index"])
            archived_files = [directory / f"ws1709_{r['index']:02d}.json" for r in scores]
            archive[f"57/{tag}"] = dict(supplied=899 if tag.endswith("-shuffle") else 1027,
                                        starts=[r["hits"] for r in scores],
                                        verified_from_start_files=all(p.is_file() for p in archived_files))
            if all(p.is_file() for p in archived_files):
                assert [read(p)["prefix_hits"] for p in archived_files] == archive[f"57/{tag}"]["starts"]
    shuffle = read(select83)["cases"]["83-fi-shuffle"]["selection"]["scores"]
    archive["83-fi-shuffle"] = dict(supplied=899,
                                  starts=[r["hits"] for r in sorted(shuffle, key=lambda r: r["index"])])
    for row in archive.values():
        assert len(row["starts"]) == 16
        assert max(row["starts"]) <= row["supplied"]
    peaks = {tag: Fraction(max(row["starts"]), row["supplied"]) for tag, row in archive.items()}
    lower = max(v for tag, v in peaks.items() if tag.endswith("-shuffle"))
    upper = min(v for tag, v in peaks.items() if not tag.endswith("-shuffle"))
    assert lower >= upper
    trial = Fraction(197, 200)
    for tag, row in archive.items():
        first = next((i for i in START_ORDER if row["starts"][i]*trial.denominator >=
                      row["supplied"]*trial.numerator), None)
        row.update(peak_share=str(peaks[tag]), example_98_5_first_index=first,
                   example_98_5_savings_if_certified=0 if first is None else 15-first)
    return dict(status="DROP_EARLY_STOP", threshold=None, starts_saved=0,
                required_threshold=f"> {lower} (shuffle) and <= {upper} (read)",
                perfect_replay_shuffles=[tag for tag, value in peaks.items()
                                         if tag.endswith("-shuffle") and value == 1],
                archive=archive, receipts=[pin(ARCHIVE / "START_SCORES.json"),
                                           pin(select83), *map(pin, b57_paths)])


def job(tag, case, proposal, engine, cap, attempt=""):
    with patch.object(original, "bulk", file):
        return original.search_job(tag, case, proposal, engine, cap, attempt=attempt)


def decision(tag, engine, case, timing, attempt=""):
    def path(name, suffix):
        if suffix == "witness.json":
            name = f"{tag}-{engine}{attempt}"
        return file(name, suffix)

    with patch.object(original, "bulk", path):
        return original.decision(tag, engine, case, timing, attempt=attempt)


def stage1():
    end = begin("STAGE1", 2400)
    early = score_archive()
    checkpoint("STAGE1_PREREG", status="ARCHIVE_RULES_FIXED", early=early,
               test_order=["exact", "ranked"], repair_awake_seconds=REPAIR_CAP,
               combined_search_awake_seconds=SEARCH_CAP, start_order=START_ORDER)
    cases = archive_cases()
    prior = read(ARCHIVE / "STAGE1_SELECTION.json")["choices"]
    proposals = {}
    for tag in cases:
        entry = prior[tag]
        p = ROOT / verify(entry["proposal"])["path"]
        verify(entry["soft"], p.with_suffix(".npz"))
        proposals[tag] = p
    trails = {tag: [] for tag in cases}

    def after(name, timing):
        tag, engine = name.rsplit("-", 1)
        found = decision(tag, engine, cases[tag], timing)
        trails[tag].append(found)
        if engine == "exact" and found["status"] not in {"CERTIFIED", "PROVED_KEYLESS"}:
            return [job(tag, cases[tag], proposals[tag], "ranked",
                        SEARCH_CAP - timing["awake_seconds"])]
        return []

    supervise("STAGE1", ([job(tag, cases[tag], proposals[tag], "exact", REPAIR_CAP)]
                          for tag in cases), end, after)
    passed = all(trail and trail[-1]["status"] == "CERTIFIED" for trail in trails.values())
    checkpoint("STAGE1", status="PASS" if passed else "RETAIN_1713_SEARCH_ORDER",
               early_stop=early, proposed_search_certified=passed, archive_trials=trails,
               proposals={tag: dict(candidate=pin(p), weights=pin(p.with_suffix(".npz")))
                          for tag, p in proposals.items()})


def git(*args, capture=False, check=True):
    return subprocess.run(["git", *map(str, args)], cwd=ROOT, check=check, text=True,
                          capture_output=capture, timeout=120)


def publish(title, paths):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", ROOT / "scripts/check_artifact_budget.py"],
                   cwd=ROOT, check=True)
    git("commit", "-m", title)
    for _ in range(5):
        if git("push", "origin", "main", check=False).returncode == 0:
            return git("rev-parse", "HEAD", capture=True).stdout.strip()
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Git push rejected across five attempts")


def freeze():
    from nj1606_common import CUTS_960
    from ws1709_generate import CUTS
    from ws1709_panel import check_code

    end = read(OUT / "STAGE1_START.json")["stage_deadline_awake"]
    assert awake() < end, "The 40-minute freeze window elapsed"
    rd = read(OUT / "STAGE1.json")
    adjusted = rd["proposed_search_certified"]
    files = ("sd1716_run", "sd1716_packets", "wt1713_run", "wt1713_worker",
             "ws1709_worker", "ws1709_generate", "ss1686_moves", "rx1254_soft",
             "nh1266_soft", "nj1606_common", "fm1577_common", "h43_1607_packets",
             "cr1413_common", "cr1413_prepare", "ds1484_packets", "eg1279_generator",
             "eg1279_common", "eg1279_priors", "rr1702_inputs", "tq1283_common", "he1699_engine")
    code = check_code()
    old = read(ROOT / "results/sealed57_1709_20261123/FREEZE.json")
    code.update({k: verify(v) for k, v in old["code"].items()})
    code.update({name: pin(ROOT / f"scripts/{name}.py") for name in files})
    sources = {tag: source_info(p)[1] for tag, p in SOURCES.items()}
    assert len({row["normalized_sha256"] for row in sources.values()}) == len(SOURCES)
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_DRAW", code=code, geometry=pin(GEOMETRY),
        assets=[verify(old[k]) for k in ("native", "ranker")],
        schedule=pin(SCHEDULE), repair=pin(original.REPAIR),
        calibration=[pin(OUT / f"{name}.json") for name in ("STAGE0", "STAGE1_PREREG", "STAGE1")],
        sources=sources, law="L1249", cards=83, alphabet=27, readers="floor(83*x/27)",
        plants=PLANTS, shuffles=CONTROLS, shuffled_prefixes=CUTS, opened=OPENED, opened_prefixes=CUTS_960,
        proposal=dict(start_order=START_ORDER, cap_awake_seconds=START_CAP, early_stop_share=None,
                      selection="Maximum physical supplied replay, minimum surrogate loss, lowest index",
                      use_reranking=False, all_starts_required=True),
        search=dict(order=["exact", "ranked"] if adjusted else ["ranked", "exact"],
                    repair_first_awake_seconds=REPAIR_CAP,
                    combined_awake_seconds=SEARCH_CAP if adjusted else None,
                    fallback_1713=dict(plant=original.budgets("plant"),
                                       shuffle=original.budgets("plant-shuffle")) if not adjusted else None,
                    budget_reason="600 seconds leaves time for a complete six-packet forecast with the unmodified 210-second starts."),
        workers=2, rss_limit_bytes=5 << 30, min_disk_bytes=6 << 30,
        rule="At least three plants independently replay nine messages under legal keys with >=98% accuracy and "
             "all residuals ciphertext-equivalent. Neither matched shuffle may yield a key. Distinguish unrestricted "
             "exhaustion, bounded repair proof, and caps. Report missing work separately.",
        text_seed="1716000100 + 100*local source index + first geometry-compatible retry in 0..31",
        key_seed="independent 64-bit draws in the evaluator directory",
        shuffle_seed="17161000 + local source index, first panel draw per language",
        forecast="Three bilingual pairs, with all 16 starts and the full per-case search budget for each lane, plus 20 minutes",
        commands=[f"python -B scripts/sd1716_run.py {step}" for step in ("freeze", "panel <freeze-commit>", "opened")])
    revision = publish("Freeze the 83-card synthetic practice panel",
                       [ROOT / "scripts/sd1716_packets.py", ROOT / "scripts/sd1716_run.py",
                        WORK / ".gitignore", *sorted(OUT.glob("STAGE[01]*.json")), OUT / "START.json",
                        OUT / "FREEZE.json"])
    assert awake() < end, "The freeze push missed the 40-minute window"
    checkpoint("FREEZE_PUSH", status="PUSHED", commit=revision)
    return revision


def verify_freeze(revision=None):
    path = OUT / "FREEZE.json"
    settings = read(path)
    if revision:
        relative = path.relative_to(ROOT)
        assert git("show", f"{revision}:{relative}", capture=True).stdout.encode() == path.read_bytes()
        git("merge-base", "--is-ancestor", revision, "origin/main")
    for entry in (*settings["code"].values(), *settings["assets"], settings["geometry"],
                  settings["schedule"], settings["repair"]):
        verify(entry)
    return settings


def generate(label, tags, end):
    target = file(label, "inputs.json")
    timings = supervise(label + "_DRAW", [[(label + "-draw", "sd1716_packets.py",
                           ("generate", target, *tags), 300)]], end)
    assert original.valid(timings.get(label + "-draw")), f"{label} generator failed"
    return read(target)


def get_inputs(intake):
    return {tag: tuple(ROOT / verify(entry[key])["path"] for key in ("packet", "root"))
            for tag, entry in intake["inputs"].items()}


def proposal_jobs(tag, case):
    with patch.object(original, "bulk", file):
        return original.proposal_jobs(tag, case, cap=START_CAP)


def choose(tag, packet, timing):
    with patch.object(original, "bulk", file):
        return original.choose(tag, packet, timing)


def run_cases(label, cases, lanes, end, settings, *, proposal_only=False):
    case_states = {tag: dict(trials=[], inputs=list(map(pin, paths))) for tag, paths in cases.items()}
    timing = {}
    search = settings["search"]
    first, second = search["order"]

    def after(name, outcome):
        tag, action = name.rsplit("-", 1)
        timing[name] = outcome
        state = case_states[tag]
        case = cases[tag]
        control = tag in CONTROLS
        if action.startswith("start"):
            if int(action[5:]) != START_ORDER[-1]:
                return []
            selection = state["selection"] = choose(tag, case[0], timing)
            if selection["status"] != "SELECTED":
                state["decision"] = dict(status="PROPOSAL_INCOMPLETE")
                return []
            if proposal_only:
                state["decision"] = dict(status="PROPOSAL_ONLY")
                return []
            state["proposal"] = ROOT / selection["proposal"]["path"]
            cap = REPAIR_CAP if first == "exact" else original.budgets(tag)[0]
            state["search_started"] = awake()
            return [job(tag, case, state["proposal"], first, cap)]
        outcome = decision(tag, action, case, outcome)
        state["trials"].append(outcome)
        if action == first:
            continue_search = (control or outcome["status"] not in {"CERTIFIED", "PROVED_KEYLESS"})
            if continue_search:
                cap = (SEARCH_CAP - (awake() - state["search_started"]) if first == "exact"
                       else original.budgets(tag)[1])
                if cap > 1:
                    return [job(tag, case, state["proposal"], second, cap)]
        # A legal control key takes precedence. Only an unrestricted proof settles keylessness.
        finished = next((t for t in state["trials"] if t["status"] == "CERTIFIED"), None)
        if finished is None:
            finished = next((t for t in state["trials"] if t["status"] == "PROVED_KEYLESS"), outcome)
        state["decision"] = finished
        return []

    plans = [[job for tag in lane for job in proposal_jobs(tag, cases[tag])] for lane in lanes]
    supervise(label, plans, end, after)
    for state in case_states.values():
        state.pop("proposal", None)
        state.pop("search_started", None)
        state.setdefault("decision", dict(status="STAGE_TIME_LIMIT"))
    return case_states


def grade(intake, decisions):
    from nj1606_common import grade as check

    rows = {}
    for tag in PLANTS:
        item = decisions[tag]
        result = item["decision"]
        row = rows[tag] = dict(status=result["status"], engine=result.get("engine"),
                               correct=None, total=1027, qualifies=False,
                               proposal_hits=(item.get("selection") or {}).get("best", {}).get("hits"))
        if result["status"] == "CERTIFIED":
            packet = read(ROOT / verify(intake["inputs"][tag]["packet"])["path"])
            answer = read(ROOT / verify(intake["evaluator_commitments"][tag])["path"])
            witness = read(ROOT / verify(result["witness"])["path"])
            g = check(packet, answer, witness, "L1249")
            row.update({k: g[k] for k in ("correct", "total", "residuals", "ciphertext_equivalent",
                                         "messages", "forward", "decoded", "reverse", "text_sha256")})
            row["qualifies"] = 100*g["correct"] >= 98*g["total"] and g["ciphertext_equivalent"]
    shuffles = {}
    complete = True
    for tag in CONTROLS:
        item = decisions[tag]
        status = item["decision"]["status"]
        verdict = {"CERTIFIED": "YIELDED_KEY", "PROVED_KEYLESS": "EXHAUSTED_KEYLESS",
                   "TIME_CAP": "CAPPED", "MEMORY_CAP": "CAPPED",
                   "PROVED_ABOVE_BOUND": "BOUNDED_ONLY"}.get(status, "INCOMPLETE")
        shuffles[tag] = dict(verdict=verdict, status=status,
                             search=[trial["status"] for trial in item["trials"]],
                             proposal_hits=(item.get("selection") or {}).get("best", {}).get("hits"))
        complete &= verdict != "INCOMPLETE"
    complete &= all(item.get("selection", {}).get("status") == "SELECTED" and
                    item["decision"]["status"] in {"CERTIFIED", "PROVED_KEYLESS", "TIME_CAP",
                                                   "MEMORY_CAP", "PROVED_ABOVE_BOUND"}
                    for item in decisions.values())
    qualifying = sum(row["qualifies"] for row in rows.values())
    keys = sum(row["verdict"] == "YIELDED_KEY" for row in shuffles.values())
    status = "PASS" if complete and qualifying >= 3 and not keys else (
        "DID_NOT_PASS" if complete else "INCOMPLETE")
    return dict(status=status, qualified=qualifying, plants=rows, shuffles=shuffles)


def panel(revision):
    settings = verify_freeze(revision)
    end = begin("STAGE2", remaining(), reserve=1200)
    intake = generate("STAGE2", PLANTS, end)
    checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_SOLVING", freeze_commit=revision, **intake)
    input_commit = publish("Seal four 83-card plants and two matched shuffles",
                           [OUT / "SEALED_INPUTS.json"])
    combined = settings["search"]["combined_awake_seconds"]
    search_seconds = 3*combined if combined is not None else (
        2*sum(original.budgets("plant")) + sum(original.budgets("plant-shuffle")))
    forecast = 3*len(START_ORDER)*START_CAP + search_seconds
    fits = remaining() >= forecast + 1200
    checkpoint("STAGE2_FORECAST", status="ADMITTED" if fits else "DEFERRED",
               forecast_awake_seconds=forecast, reserve_awake_seconds=1200, input_commit=input_commit)
    if not fits:
        checkpoint("STAGE2", status="PACKETS_RETAINED_CLOSED", input_commit=input_commit,
                   forecast_awake_seconds=forecast, required_awake_seconds=forecast + 1200)
        return
    decisions = run_cases("STAGE2", get_inputs(intake),
                          [(*PLANTS[::2], CONTROLS[0]), (*PLANTS[1::2], CONTROLS[1])], end, settings)
    decision_path = OUT / "STAGE2_DECISIONS.json"
    checkpoint("STAGE2_DECISIONS", status="SEALED_BEFORE_GRADING", cases=decisions,
               freeze_commit=revision, input_commit=input_commit)
    decision_commit = publish("Seal blind decisions for the 83-card whole-text panel", [decision_path])
    relative = decision_path.relative_to(ROOT)
    assert git("show", f"{decision_commit}:{relative}", capture=True).stdout.encode() == decision_path.read_bytes()
    git("merge-base", "--is-ancestor", decision_commit, "origin/main")
    checkpoint("STAGE2", freeze_commit=revision, input_commit=input_commit,
               decision_commit=decision_commit, **grade(intake, read(decision_path)["cases"]))


def oracle(tag, packet, selection, answer_pin):
    import numpy as np
    import wt1694_solver as ranked
    from he1699_engine import ASSETS
    from ss1686_moves import used_rows

    selected = ROOT / verify(selection["proposal"])["path"]
    verify(selection["soft"], selected.with_suffix(".npz"))
    answer = ROOT / verify(answer_pin)["path"]
    guess, actual, packet_data = read(selected), read(answer), read(packet)
    case = ranked.stock.load_case(packet)
    with np.load(selected.with_suffix(".npz"), allow_pickle=False) as data:
        with patch.object(ranked, "BINARY", ASSETS / "rank.dylib"):
            ranks, sizes = ranked.NativeRanking().rows(case, data["moves"], mode=2, target=actual["T"])
    assert sizes == guess["menu_counts"]
    used = sorted(used_rows(packet_data) - dict(packet_data["moves"]).keys())
    full_used = sorted({x for body in actual["plaintext"] for x in body[:-1]}
                       - dict(packet_data["moves"]).keys())
    all_rows = {}
    for letter, options in enumerate(guess["rankings"]):
        planted = actual["T"][letter]
        stored_rank = options.index(planted) + 1 if planted in options else None
        rank = ranks[letter]
        assert stored_rank == (rank if rank <= len(options) else None)
        all_rows[letter] = dict(stored_rank=stored_rank, stored_menu=len(options),
                               full_rank=rank, full_menu=sizes[letter],
                               used_supplied=letter in used, used_full=letter in full_used)
    return dict(supplied_replay=guess["prefix_hits"], supplied=960,
                wrong_names=sum(a != b for a, b in zip(guess["q"], actual["q"], strict=True)), names=83,
                wrong_used_rows=sum(guess["T"][x] != actual["T"][x] for x in used), used_rows=len(used),
                wrong_full_rows=sum(guess["T"][x] != actual["T"][x] for x in full_used), full_rows=len(full_used),
                candidate_ranks=all_rows, proposal=selection["proposal"], weights=selection["soft"])


def opened():
    settings = verify_freeze()
    if remaining() < 2700:
        checkpoint("STAGE3", status="SKIPPED_45_MINUTE_RULE")
        return
    end = begin("STAGE3", remaining())
    intake = generate("STAGE3", OPENED, end)
    checkpoint("OPENED_INPUTS", status="OPENED_DIAGNOSTIC_INPUTS", **intake)
    cases = get_inputs(intake)
    decisions = run_cases("STAGE3", cases, [[tag] for tag in OPENED], end, settings, proposal_only=True)
    checkpoint("STAGE3_SELECTION", status="SELECTED_BEFORE_ORACLE", cases=decisions)
    counts = {tag: oracle(tag, cases[tag][0], decisions[tag]["selection"],
                          intake["evaluator_commitments"][tag])
              for tag in OPENED if decisions[tag]["decision"]["status"] == "PROPOSAL_ONLY"}
    checkpoint("STAGE3", status="COMPLETE" if len(counts) == len(OPENED) else "INCOMPLETE",
               counts=counts)


def main():
    environment(WORK / "sd1716_tmp")
    interruptible()
    action, *args = sys.argv[1:]
    if action == "pipeline":
        revision = freeze()
        panel(revision)
        opened()
    else:
        globals()[action](*args)


if __name__ == "__main__":
    main()
