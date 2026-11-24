"""Bounded one-worker controller for 57-card hidden-letter practice."""

from datetime import datetime, timezone
import os
import subprocess
import sys
from time import sleep

from ft1578_runtime import Child, GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import sp1710_fresh as frozen
import sp1710_run as historical

OUT = ROOT / "results/hidden57_1712_20261124"
WORK = ROOT / "generated/hidden57_1712"
TMP = WORK / "tmp"
RUNS = WORK / "runs"
ARCHIVED = historical.OUT
ASSETS = historical.ASSETS
FREEZE_REF = "e8f1df55d"
HARD_SECONDS = 12600
CLOSEOUT = 220
PANEL_FLOOR = 6000
REPLAY = "43-en1-sp1710-960"


def initialize():
    for directory in (OUT, TMP, RUNS):
        directory.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()
    if read(OUT / "START.json") is None:
        start_utc = "2026-11-24T00:33:01+00:00"
        wall_elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(start_utc)).total_seconds()
        write(OUT / "START.json", dict(start_utc=start_utc, start_awake=awake() - wall_elapsed,
                                      clock="CLOCK_UPTIME_RAW; start anchored to the first recorded UTC check",
                                      hard_awake_seconds=HARD_SECONDS, free_bytes=free_disk()))


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + HARD_SECONDS


def checkpoint(label, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - hard_end() + HARD_SECONDS, 3),
               remaining_awake_seconds=round(hard_end() - now, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(number, seconds, from_start=False):
    prior = read(OUT / f"STAGE{number}_START.json")
    if prior is not None:
        free_disk()
        if awake() >= prior["deadline_awake"]:
            raise TimeoutError(f"Stage {number} ran out of awake time")
        return prior["deadline_awake"]
    now = awake()
    base = hard_end() - HARD_SECONDS if from_start else now
    end = min(base + seconds, hard_end() - CLOSEOUT)
    if end <= now:
        raise TimeoutError(f"Stage {number} ran out of awake time")
    checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def launch(entry, args, label, cap, end):
    cap = min(cap, end - awake())
    if cap < 2:
        raise TimeoutError(label)
    if entry == "sp1710_worker.py":
        entry = "hl1712_worker.py"
    log = TMP / f"{label}.log"
    attempt = 1
    while log.exists():
        attempt += 1
        log = TMP / f"{label}-attempt{attempt}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        row = worker.result | dict(log=pin(log), entry=entry, label=label)
        write(log.with_suffix(".timing.json"), row)
        print(label, row["returncode"], row["watchdog"], round(row["awake_seconds"], 2), flush=True)
    return row


def output(name):
    return RUNS / f"{name}.json"


def bind(schedule, *, proposal_cap, engine_cap):
    # Reuse the 1710 selection and whole-message controller without changing its source.
    frozen.FREEZE = schedule
    frozen.PROPOSAL_CAP = proposal_cap
    frozen.PLANT_CAP = engine_cap
    frozen.launch = historical.launch = launch
    frozen.output = historical.output = output


def pinned_pair(row):
    return tuple(ROOT / verify(row[name])["path"] for name in ("packet", "root"))


def archive_replay(end):
    archive_freeze = ARCHIVED / "FREEZE.json"
    committed = subprocess.check_output(
        ["git", "show", f"{FREEZE_REF}:{archive_freeze.relative_to(ROOT)}"], cwd=ROOT, timeout=30)
    assert committed == archive_freeze.read_bytes()
    spec = read(archive_freeze)
    for item in spec["code"]:
        verify(item)
    for name, item in spec["native"].items():
        verify(item, ASSETS / name)
    verify(spec["pysolvers"])
    verify(spec["source_geometry"])
    verify(spec["source_contract"])
    bind(archive_freeze, proposal_cap=210, engine_cap=1800)
    pair = pinned_pair(read(ARCHIVED / "SEALED_INPUTS.json")["inputs"][REPLAY])
    selected = frozen.select(REPLAY, pair, end)
    assert selected["complete"] and selected["proposal"]
    result = frozen.primary(REPLAY, pair, selected, end)
    assert result["status"] == "REPLAY", result["status"]
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    key = read(ROOT / verify(result["raw"])["path"])["certificate"]["witness"]
    expected = read(ARCHIVED / "STAGE3.json")["grades"][REPLAY]["text_sha256"]
    digest = text_hash(key["plaintext"])
    assert digest == expected
    return checkpoint("ARCHIVE_REPLAY", status="PASS", case=REPLAY, freeze=FREEZE_REF,
                      selection=selected, result=result, text_sha256=digest,
                      independent=replay(read(pair[0]), key, "L1249"))


OPENED_BUDGET = dict(proposal=210, engine=390, repair=360, shuffle=360, oracle=100)
OPENED = ("57-en-opened-960", "57-fi-opened-960")
PANEL = ("57-en0-960", "57-fi0-960", "57-en1-960", "57-fi1-960")


def draw(mode, label, end):
    intake = OUT / f"{label}.json"
    local = WORK / f"{mode}-intake.json"
    if intake.is_file():
        return read(ROOT / verify(read(intake)["generated"])["path"])
    timing = launch("hl1712_packets.py", (mode, local), f"{mode}-generation", 240, end)
    assert historical.good(timing), timing
    row = read(local)
    write(intake, row | dict(timing=timing, generated=pin(local)))
    return row


def check_57(end):
    archive = read(OUT / "ARCHIVE_REPLAY.json")
    assert archive["status"] == "PASS"
    old = ROOT / "results/multistart43_1705_20261123/SEALED_SELECTION.json"
    selected = read(old)["selections"]["43-en1-960"]["selected"]
    lane1 = ROOT.with_name("NoitaEyePuzzle")
    prior = verify(selected, lane1 / selected["path"])
    exact = ROOT / "results/exacthit57_1708_20261123/FREEZE.json"
    exact57 = [verify(row) for row in read(exact)["main_inputs"]["57-fi-full"]]
    opened = draw("opened", "OPENED_INPUTS", end)
    known = draw("controls", "KNOWN_KEY", end)
    hashes = [row["text_sha256"] for unit in (opened, known) for row in unit["checks"].values()]
    assert len(hashes) == len(set(hashes)) == 6
    from cl1466_engine import load_case
    from cs1464_engine import prefix_packet
    from h43_1607_packets import DOMAIN_FIELDS

    packet_path, root_path = pinned_pair(opened["inputs"][OPENED[0]])
    prefix = TMP / "root-parity.prefix"
    raw_path = TMP / "root-parity.json"
    case = load_case(packet_path)
    case.lm = str(ASSETS / "lm_en.bin")
    case.source_model = str(ASSETS / "S_en.bin")
    prefix_packet(case, prefix, 90)
    parity = launch("nj1606_prepare.py", ("--export", ASSETS / "root_export", prefix, raw_path),
                    "root-parity", 100, end)
    assert historical.good(parity)
    raw = read(raw_path)
    assert {field: raw[field] for field in DOMAIN_FIELDS} == read(root_path)
    assert awake() < end
    checkpoint("STAGE0", status="PASS", archive=pin(OUT / "ARCHIVE_REPLAY.json"),
               earlier_1705_proposal=prior, earlier_1708_fit=pin(exact), earlier_1708_files=exact57,
               known_key_cases=len(known["checks"]), roundtrip_messages=36,
               matched_shuffle_controls=1, root_exporter_parity=parity, controls=pin(OUT / "KNOWN_KEY.json"),
               opened_inputs=pin(OUT / "OPENED_INPUTS.json"))


def witness(case):
    primary, repair = case.get("primary", {}), case.get("repair", {})
    if primary.get("status") == "REPLAY":
        return "engine", read(ROOT / verify(primary["raw"])["path"])["certificate"]["witness"]
    if repair.get("status") == "LEGAL_KEY":
        return "repair", read(ROOT / verify(repair["raw"])["path"])["key"]
    return None, None


def grade_case(case, packet, answer):
    from nj1606_common import grade

    route, key = witness(case)
    if key is None:
        return dict(route=None, correct=None, total=1027, ciphertext_equivalent=False, qualifying=False)
    result = grade(packet, answer, key, "L1249")
    fields = ("correct", "total", "hidden_correct", "hidden", "ciphertext_equivalent", "residuals",
              "text_sha256", "messages", "forward", "reverse", "decoded", "exact_reset_names",
              "exact_move_rows")
    return {k: result[k] for k in fields} | dict(
        route=route, qualifying=result["correct"] >= 1007 and result["ciphertext_equivalent"])


def solve(intake, tags, schedule, caps, end, *, sealed):
    bind(schedule, proposal_cap=caps["proposal"], engine_cap=caps["engine"])
    prefix = "SEALED" if sealed else "OPENED"
    pairs = {tag: pinned_pair(row) for tag, row in intake["inputs"].items()}
    decisions = {}

    def progress():
        checkpoint(f"{prefix}_PROGRESS", status="SOLVER_ONLY", cases=decisions)

    for tag in tags:
        if end - awake() < 5:
            break
        selection = frozen.select(tag, pairs[tag], end)
        decisions[tag] = dict(selection=selection)
        if selection["proposal"] and end - awake() >= 5:
            decisions[tag]["primary"] = frozen.primary(tag, pairs[tag], selection, end)
        progress()
    for tag in tags:
        null = tag + "-shuffle"
        selection = decisions.get(tag, {}).get("selection", {})
        if null not in pairs or not selection.get("first") or end - awake() < 5:
            continue
        from ss1686_moves import adapter, prefix_hits

        packet, null_packet = (read(pairs[key][0]) for key in (tag, null))
        assert adapter(null_packet) == adapter(packet)
        assert pin(pairs[null][1])["sha256"] == pin(pairs[tag][1])["sha256"]
        first = ROOT / verify(selection["first"])["path"]
        assert prefix_hits(null_packet, read(first)["guess"]) == selection["prefix_hits"]
        decisions[null] = historical.run_proof(null, "shuffle", f"{null}.proof", caps["shuffle"],
                                                end, pair=pairs[null], first=first)
        progress()
    for tag in tags:
        case = decisions.get(tag, {})
        selection = case.get("selection", {})
        if (case.get("primary", {}).get("status") in ("TIME_CAP", "ERROR")
                and selection.get("first") and end - awake() >= 5):
            first = ROOT / verify(selection["first"])["path"]
            case["repair"] = historical.run_proof(tag, "repair", f"{tag}.repair", caps["repair"],
                                                   end, pair=pairs[tag], first=first)
            progress()
    return decisions


def oracle(tag, case, pair, answer_file, cap, end):
    from nj1606_common import replay

    proposal = ROOT / verify(case["selection"]["proposal"])["path"]
    truth, guess = read(answer_file), read(proposal)
    result = {}
    for fixed in ("names", "rows"):
        raw_path = output(f"{tag}.oracle-{fixed}")
        actual_cap = min(cap, end - awake() - 1)
        if actual_cap < 3:
            result[fixed] = dict(status="UNRUN_STAGE_CAP")
            continue
        args = lambda invoked: ("oracle", *pair, proposal, answer_file, raw_path, fixed,
                                 invoked, actual_cap, os.getpid())
        timing = launch("hl1712_worker.py", args, f"{tag}-oracle-{fixed}", actual_cap, end)
        raw = read(raw_path) or {}
        verdict = raw.get("status", "ERROR")
        if not historical.good(timing) and verdict != "REPLAY":
            verdict = "TIME_CAP" if timing["watchdog"] == "time" else "ERROR"
        check = dict(status=verdict, raw=pin(raw_path) if raw else None, timing=timing,
                     rounds=len(raw.get("rounds", ())), cutoffs=raw.get("cutoffs"))
        if verdict == "REPLAY":
            key = raw["certificate"]["witness"]
            field = "q" if fixed == "names" else "T"
            assert key[field] == truth[field]
            check["grade"] = grade_case(dict(primary=dict(status="REPLAY", raw=pin(raw_path))),
                                        read(pair[0]), truth)
        result[fixed] = check
    wrong = [x for x, row in enumerate(guess["T"]) if row != truth["T"][x]]
    bound = case.get("repair", {}).get("bound_proved")
    result.update(planted_distance=len(wrong), exact_bound_excluded_through=bound,
                  planted_rows_outside_top_128=[x for x in wrong if truth["T"][x] not in guess["rankings"][x]],
                  planted_key_replays=replay(read(pair[0]), truth, "L1249"))
    return result


def cpu(case):
    selection = case.get("selection", {})
    seconds = sum(row["timing"]["cpu_seconds"] for row in selection.get("scores", ()))
    seconds += sum(case.get(arm, {}).get("timing", {}).get("cpu_seconds", 0)
                   for arm in ("primary", "repair"))
    seconds += case.get("timing", {}).get("cpu_seconds", 0)
    seconds += sum(row.get("timing", {}).get("cpu_seconds", 0) for row in case.get("oracle", {}).values()
                   if isinstance(row, dict))
    return round(seconds, 3)


def grade_panel(intake, decisions, tags, *, opened=False, end=None):
    from ss1686_moves import used_rows

    results, controls = {}, {}
    pending = []
    for tag in tags:
        case = decisions.get(tag, {})
        pair = pinned_pair(intake["inputs"][tag])
        packet = read(pair[0])
        answer_file = ROOT / verify(intake["commitments"][tag])["path"]
        answer = read(answer_file)
        grade = grade_case(case, packet, answer)
        chosen = case.get("selection", {})
        grade["proposal_hits"] = chosen.get("prefix_hits")
        grade["primary"] = case.get("primary", {}).get("status", "UNRUN")
        grade["repair"] = case.get("repair", {}).get("status", "UNRUN")
        grade["repair_excluded_through"] = case.get("repair", {}).get("bound_proved")
        if chosen.get("proposal"):
            guess = read(ROOT / verify(chosen["proposal"])["path"])
            wrong = [i for i, row in enumerate(guess["T"]) if row != answer["T"][i]]
            used = used_rows(packet)
            whole = {x for body in answer["plaintext"] for x in body[:-1]}
            grade.update(reset_names_right=sum(x == y for x, y in zip(guess["q"], answer["q"], strict=True)),
                         wrong_rows=wrong, wrong_rows_used_in_supplied=sorted(set(wrong) & used),
                         wrong_rows_used_in_message=sorted(set(wrong) & whole))
            if opened and not grade["qualifying"]:
                pending.append((tag, case, pair, answer_file))
        grade["cpu_seconds"] = cpu(case)
        results[tag] = grade
        null = tag + "-shuffle"
        if null in intake["inputs"]:
            control = decisions.get(null, {})
            controls[null] = dict(status=control.get("status", "UNRUN"), cpu_seconds=cpu(control),
                                  excluded_through=control.get("bound_proved"),
                                  replay=control.get("independent_replay"))
    for i, (tag, case, pair, answer_file) in enumerate(pending):
        cap = min(OPENED_BUDGET["oracle"], (end - awake() - 8) / (2 * (len(pending) - i)))
        case["oracle"] = oracle(tag, case, pair, answer_file, cap, end)
        results[tag].update(oracle=case["oracle"], cpu_seconds=cpu(case))
    return dict(plants=results, qualifying=sum(row["qualifying"] for row in results.values()),
                shuffles=controls)


def run_opened():
    end = begin(1, 4500)
    checkpoint("OPENED_BUDGET", status="DECLARED_BEFORE_SEARCH", caps=OPENED_BUDGET,
               selection="All 16 original starts under separate per-start caps",
               order="Proposals and engine per plant, then English shuffle, then needed repairs and oracles")
    intake = read(OUT / "OPENED_INPUTS.json")
    end_solve = end - 2 * OPENED_BUDGET["oracle"] - 12
    decisions = solve(intake, OPENED, ARCHIVED / "FREEZE.json", OPENED_BUDGET, end_solve, sealed=False)
    checkpoint("OPENED_DECISIONS", status="OPENED_DEVELOPMENT", cases=decisions)
    grades = grade_panel(intake, decisions, OPENED, opened=True, end=end)
    passed = grades["qualifying"] >= 1
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", **grades)
    return passed


def git(*args, check=True, capture=False):
    timeout = min(60, hard_end() - awake() - 2)
    if timeout <= 0:
        raise TimeoutError("No awake time left for repository publication")
    return subprocess.run(["git", "-c", "pack.threads=1", *map(str, args)], cwd=ROOT,
                          text=True, check=check, capture_output=capture, timeout=timeout)


def publish(title, paths):
    assert not git("diff", "--cached", "--name-only", capture=True).stdout.strip()
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT,
                   check=True, timeout=min(40, hard_end() - awake()))
    git("diff", "--cached", "--check")
    git("commit", "-m", title)
    for _ in range(6):
        if git("push", "origin", "main", check=False).returncode == 0:
            return git("rev-parse", "HEAD", capture=True).stdout.strip()
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Origin main advanced during six publication attempts")


def panel_freeze():
    import math

    begin(2, 240)
    opened = read(OUT / "STAGE1.json")
    assert opened["status"] == "PASS"
    decisions = read(OUT / "OPENED_DECISIONS.json")["cases"]
    old = read(ARCHIVED / "FREEZE.json")
    proposal_seconds = max(sum(start["timing"]["awake_seconds"] for start in
                               decisions[tag]["selection"]["scores"]) for tag in OPENED)
    proposal_estimate = math.ceil(proposal_seconds * 1.07)
    unallocated = max(0, int(hard_end() - awake() - CLOSEOUT - 350 - 4*proposal_estimate))
    budget_each = unallocated // 4

    def observed(arm, minimum):
        cap = OPENED_BUDGET[arm]
        name = "primary" if arm == "engine" else arm
        times = [decisions[tag][name]["timing"]["awake_seconds"]
                 for tag, row in opened["plants"].items() if row["qualifying"] and row["route"] == arm]
        return min(cap, max(minimum, math.ceil(max(times, default=0) + 25)))

    engine = observed("engine", 125)
    repair = observed("repair", 110)
    shuffle = 180
    total = engine + repair + shuffle
    # Give time above the observed plant minima to the unrestricted shuffle arm first.
    if budget_each > total:
        shuffle = min(OPENED_BUDGET["shuffle"], shuffle + budget_each - total)
    spare = max(0, budget_each - (engine + repair + shuffle))
    engine = min(OPENED_BUDGET["engine"], engine + (spare + 1)//2)
    repair = min(OPENED_BUDGET["repair"], repair + spare//2)
    budget = dict(proposal=OPENED_BUDGET["proposal"], engine=engine, repair=repair, shuffle=shuffle)
    code = sorted((ROOT / "scripts").glob("hl1712_*.py"))
    tracked = [pin(path) for path in code]
    inherited = [verify(item) for item in old["code"]]
    native = {name: verify(item, ASSETS / name) for name, item in old["native"].items()}
    rule = dict(min_plants=3, min_letters=1007, letters=1027, messages=9, no_shuffle_key=True,
                proof_tiers=["PROVED_KEYLESS", "TIME_CAP"], incomplete_control_invalidates=True,
                equivalence="Each differing position is covered by identical whole ciphertext under a legal key.",
                replay="Independent forward, decoded and reverse checks on all nine messages.",
                gate_scope="Synthetic 960-supplied practice criterion. No credit for recovery without supplied letters.")
    forecast = 4 * (proposal_estimate + engine + repair + shuffle)
    receipt = checkpoint(
        "FREEZE", status="FROZEN_BEFORE_FRESH_GENERATION", baseline_commit=FREEZE_REF,
        archived_freeze=pin(ARCHIVED / "FREEZE.json"), code=tracked, inherited_code=inherited, native=native,
        python=old["python"], numpy=old["numpy"], scipy=old["scipy"], pysolvers=verify(old["pysolvers"]),
        framing=dict(cards=57, alphabet=27, rule="L1249", readers=[57*x//27 for x in range(27)],
                     lengths=[98,102,117,101,136,123,118,119,113], cuts=old["cuts"], supplied=960,
                     hidden=67, geometry=verify(old["source_geometry"]), contract=verify(old["source_contract"])),
        caps=budget, inherited_engine=old["engine"], inherited_screen=old["screen"], starts=old["starts"],
        selector=old["selector"], tags=PANEL, acceptance=rule, panel_floor=PANEL_FLOOR,
        scheduling="Same as 1710. All selected proposals and primary searches, then matched shuffles, then repair.",
        source_rule="1710 source chooser with 1705–1711 and opened-source exclusion, private random draw seeds.",
        estimated_solve_awake_seconds=forecast, proposal_estimate_per_plant=proposal_estimate,
        opened_proposal_awake_seconds_max=proposal_seconds, opened_stage=pin(OUT / "STAGE1.json"),
        worker_count=1, rss_limit_bytes=5*GIB)
    receipts = sorted(OUT.glob("*.json"))
    commit = publish("Freeze the 57-card hidden-letter practice panel",
                     [*code, *receipts, WORK / ".gitignore"])
    checkpoint("STAGE2", status="PUSHED", commit=commit, freeze=pin(OUT / "FREEZE.json"))
    return receipt, commit


def sealed_panel(freeze, revision):
    end = begin(3, HARD_SECONDS)
    entered = hard_end() - awake()
    for spec in (*freeze["code"], *freeze["inherited_code"], *freeze["native"].values()):
        verify(spec)
    config = OUT / "FREEZE.json"
    assert git("show", f"{revision}:{config.relative_to(ROOT)}", capture=True).stdout == config.read_text()
    intake = draw("sealed", "SEALED_INPUTS", end)
    input_commit = publish("Seal fresh 57-card practice input hashes", [OUT / "SEALED_INPUTS.json"])
    checkpoint("INPUT_PUSH", status="PUSHED", commit=input_commit, freeze_commit=revision)
    left = hard_end() - awake()
    if min(entered, left) < PANEL_FLOOR or end - awake() < freeze["estimated_solve_awake_seconds"] + 95:
        return checkpoint("STAGE3", status="SEALED_UNOPENED_TIME_LIMIT", entered_seconds=entered,
                          available_at_solve_decision=left, reserved_solve_awake_seconds=end - awake(),
                          required_panel_awake_seconds=PANEL_FLOOR, forecast=freeze["estimated_solve_awake_seconds"],
                          input_commit=input_commit, packets=list(intake["inputs"]))
    decisions = solve(intake, PANEL, config, freeze["caps"], end - 80, sealed=True)
    complete = all(decisions.get(tag, {}).get("selection", {}).get("complete")
                   and "primary" in decisions.get(tag, {})
                   and tag + "-shuffle" in decisions
                   and (decisions[tag]["primary"]["status"] not in ("TIME_CAP", "ERROR")
                        or "repair" in decisions[tag]) for tag in PANEL)
    checkpoint("SEALED_DECISIONS", status="SEALED_BEFORE_EVALUATION", complete=complete,
               cases=decisions, input_commit=input_commit, inputs=pin(OUT / "SEALED_INPUTS.json"),
               protocol=pin(config))
    decision_commit = publish("Seal blind 57-card practice decisions", [OUT / "SEALED_DECISIONS.json"])
    checkpoint("DECISION_PUSH", status="PUSHED", commit=decision_commit, input_commit=input_commit)
    if not complete:
        return checkpoint("STAGE3", status="PARTIAL_DECISIONS_SEALED_ANSWERS_CLOSED",
                          packets=list(intake["inputs"]), decisions=list(decisions),
                          input_commit=input_commit, decision_commit=decision_commit)
    grades = grade_panel(intake, decisions, PANEL)
    statuses = [row["status"] for row in grades["shuffles"].values()]
    tiers = {key: statuses.count(key) for key in ("PROVED_KEYLESS", "TIME_CAP", "LEGAL_KEY")}
    tiers["other"] = len(statuses) - sum(tiers.values())
    passed = grades["qualifying"] >= 3 and not (tiers["LEGAL_KEY"] or tiers["other"])
    return checkpoint("STAGE3", status="PASS_PRACTICE" if passed else "DID_NOT_PASS",
                      input_commit=input_commit, decision_commit=decision_commit, tiers=tiers, **grades)


def main(command):
    initialize()
    if command == "replay":
        archive_replay(begin(0, 1800, from_start=True))
    elif command == "develop":
        if read(OUT / "STAGE0.json") is None:
            check_57(begin(0, 1800, from_start=True))
        if run_opened():
            freeze, commit = panel_freeze()
            sealed_panel(freeze, commit)
        from hl1712_close import close

        close()
    elif command == "close":
        from hl1712_close import close

        close()
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(*sys.argv[1:])
