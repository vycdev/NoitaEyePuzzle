"""Search one case at a time and keep durable, charged portfolio slices."""
from itertools import chain
from math import floor
import os
import signal
import subprocess
import sys
from time import sleep

from cd2089_run import complete_readers, pattern
from cs2093_pilot import anchoring
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, make_key, replay, support, trace
from ft1578_runtime import ROOT, awake, free_disk, pin, read, task_info, verify, write
from jc1962_cases import replay as replay_join
from jl1966_cases import at_zero
from sf2097_run import BUILD, PORTFOLIO_CAP, RESERVE, SCREEN_CAP, SIZES, time_left
from wf1995_portfolio import next_slice

TERMINAL = {"KEY", "KEYLESS", "CAPPED"}


def witnessed(path, case, width):
    [witness] = read(path)
    text = witness["plaintext"]
    assert replay_join(at_zero(dict(case, width=width)), witness) == len(LENGTHS)
    key = complete_readers(make_key(witness["q"], 1, witness["sites"], witness["separator_row"]), text)
    assert trace(key, case["ciphertext"]) == text
    assert replay(key, text, case["ciphertext"]) == LENGTHS
    assert support(key) == width and pattern(text) == case["pattern"]
    return key, text


def solve(directory, source, width, cap, scripts=ROOT / "scripts"):
    """Charge sampled OS CPU, with the historical kernel hard cap as a backstop."""
    path = directory / "input.json"
    receipt = directory / "receipt.json"
    case = read(ROOT / verify(source)["path"])
    body = dict(case, width=width)
    if saved := read(receipt):
        assert read(path) == body and saved["cap"] == cap
        verify(saved["input"], path)
        if saved["witness"]:
            verify(saved["witness"])
        return saved
    # Reuse successful receipts. A screen interrupted before its receipt can run again.
    free = free_disk()
    if time_left() <= RESERVE:
        raise TimeoutError("Awake deadline reached with closeout reserve")
    directory.mkdir(exist_ok=True, parents=True)
    write(path, body)
    witness = path.with_name("witnesses.json")
    status_file = path.with_name("status.json")
    for stale in (witness, status_file, path.with_name("first_key_cpu.json")):
        stale.unlink(missing_ok=True)
    entry = "sb2005_worker.py" if isinstance(width, int) else "sf2097_worker.py"
    argv = [str(BUILD / "js2005-v1"), str(5 << 30), str(cap), sys.executable, "-B",
            str(scripts / entry), str(path), str(BUILD), "first"]
    start = awake()
    stop = None
    with path.with_name("worker.log").open("wb") as log:
        child = subprocess.Popen(argv, cwd=directory, stdout=log, stderr=subprocess.STDOUT)
    try:
        while True:
            pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                child.returncode = os.waitstatus_to_exitcode(raw)
                break
            rss, used, threads = task_info(child.pid)
            if time_left() <= RESERVE:
                stop = "AWAKE_LIMIT"
            elif rss >= 5 << 30 or threads > 1:
                stop = "RESOURCE_LIMIT"
            elif used is not None and used >= cap:
                stop = "CPU_LIMIT"
            if stop:
                child.kill()
                _, raw, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(raw)
                break
            sleep(.20)
    finally:
        if child.returncode is None:
            pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
            if not pid:
                child.kill()
                _, raw, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(raw)
    cpu = usage.ru_utime + usage.ru_stime
    result = read(status_file) or {}
    code = child.returncode
    first = read(path.with_name("first_key_cpu.json"))
    timed_out = (stop == "CPU_LIMIT" or code in (-signal.SIGPROF, -signal.SIGXCPU)
                 or (code == -signal.SIGKILL and cpu >= cap))
    size = None
    selected = None
    if stop in {"AWAKE_LIMIT", "RESOURCE_LIMIT"}:
        status = stop
    elif witness.exists() and first is not None and first <= cap and (timed_out or code == 0):
        [candidate] = read(witness)
        size = sum(i != p for i, p in enumerate(candidate["separator_row"]))
        assert size == width if isinstance(width, int) else width[0] <= size <= width[1]
        witnessed(witness, body, size)
        selected = pin(witness)
        status = "KEY"
    elif code == 0 and result.get("status") == "KEYLESS" and cpu <= cap:
        status = "KEYLESS"
    elif timed_out or cpu >= cap:
        status = "CAPPED"
    else:
        status = "ERROR"
    row = dict(status=status, width=width, cap=cap, cpu_s=round(cpu, 6), awake_s=round(awake()-start, 6),
               code=code, watchdog=stop, first_key_cpu_s=first, key_size=size, witness=selected,
               reencrypted_bodies=len(LENGTHS) if selected else 0, input=pin(path), free_before=free)
    write(receipt, row)
    print(directory.relative_to(ROOT), status, row["cpu_s"], flush=True)
    if status not in TERMINAL and status != "AWAKE_LIMIT":
        raise RuntimeError(f"{status} from {path.with_name('worker.log')}")
    return row


def screen(directory, source, scripts=ROOT / "scripts", *, stop_on_key=False):
    rows = {}
    for width in SIZES:
        if time_left() <= RESERVE:
            break
        row = rows[width] = solve(directory / str(width), source, width, SCREEN_CAP, scripts)
        if stop_on_key and row["status"] == "KEY":
            break
    return rows


def portfolio(directory, source, screen_rows, use_refutation, scripts=ROOT / "scripts"):
    proved_in_screen = {m for m, row in screen_rows.items() if row["status"] == "KEYLESS"}
    sizes = [m for m in SIZES if not use_refutation or m not in proved_in_screen]
    screen_cpu = sum(row["cpu_s"] for row in screen_rows.values())
    journal = directory / "journal.json"
    directory.mkdir(parents=True, exist_ok=True)
    identity = dict(source=source, sizes=sizes, screen=list(screen_rows.values()),
                    total_cap=PORTFOLIO_CAP)
    state = read(journal) or dict(identity=identity, events=[], interrupted_charge=0)
    assert state["identity"] == identity
    events = state["events"]
    if pending := state.pop("reservation", None):
        # Recover a completed child receipt, or conservatively debit the full
        # reservation if the previous controller did not finish recording it.
        saved = read(directory / pending["path"] / "receipt.json")
        if saved:
            events.append(dict(pending["job"], **saved))
        else:
            state["interrupted_charge"] += pending["cap"]
        write(journal, state)

    key = next((row for row in chain(screen_rows.values(), events) if row["status"] == "KEY"), None)

    def charge():
        return screen_cpu + state["interrupted_charge"] + sum(row["cpu_s"] for row in events)

    while key is None and time_left() > RESERVE:
        job = next_slice(events, sizes, first=2 * SCREEN_CAP)
        # Leave one second for sampled CPU-limit delivery at the end of the case.
        remaining = floor(PORTFOLIO_CAP - charge() - 1)
        if job is None or remaining < 1:
            break
        cap = min(job["cpu_ceiling"], remaining)
        attempt = f"slice-{state.get('attempts', 0):03}"
        state["attempts"] = state.get("attempts", 0) + 1
        state["reservation"] = dict(job=job, path=attempt, cap=cap)
        write(journal, state)
        result = solve(directory / attempt, source, job["m"], cap, scripts)
        del state["reservation"]
        event = dict(job, **result)
        events.append(event)
        write(journal, state)
        if event["status"] == "KEY":
            key = event
    if not journal.exists():
        write(journal, state)
    spent = {str(m): round(screen_rows.get(m, {}).get("cpu_s", 0) +
                           sum(row["cpu_s"] for row in events if row["m"] == m), 6) for m in SIZES}
    proved = set(proved_in_screen)
    proved.update(row["m"] for row in events if row["status"] == "KEYLESS")
    status = ("KEY" if key else "KEYLESS" if proved == set(SIZES) else
              "AWAKE_LIMIT" if time_left() <= RESERVE else "CAPPED")
    return dict(status=status, key=key, surviving=[m for m in screen_rows if m not in proved_in_screen],
                portfolio_sizes=sizes, spent_by_size=spent, screen_cpu_s=screen_cpu,
                cpu_s=round(charge(), 6), interrupted_charge=state["interrupted_charge"],
                journal=pin(journal))


def score(row, truth, edited_groups=()):
    row.update(correct=None, read=False, recovered_size=None, differences=None)
    if row["key"] is None:
        return row
    selected = row["key"]
    case = read(ROOT / verify(selected["input"])["path"])
    key, text = witnessed(ROOT / verify(selected["witness"])["path"], case, selected["key_size"])
    row["recovered_size"] = support(key)
    if truth is None:
        return row
    planted_text = truth["plaintext"]
    assert replay(truth["key"], planted_text, case["ciphertext"]) == LENGTHS
    names = anchoring(text, planted_text, set(chain.from_iterable(edited_groups)))
    named = [[names[token] for token in body] for body in text]
    sites = key["sites"][:]
    for token, label in names.items():
        sites[label] = key["sites"][token]
    renamed = dict(key, sites=sites)
    assert replay(renamed, named, case["ciphertext"]) == LENGTHS
    differences = [[i, j] for i, (a, b) in enumerate(zip(named, planted_text, strict=True))
                   for j, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    correct = CELLS - len(differences)
    selected_path = (ROOT / selected["witness"]["path"]).with_name("certified_key.json")
    write(selected_path, dict(key=renamed, plaintext=named))
    row.update(correct=correct, read=correct >= MIN_CORRECT, differences=differences,
               certified_key=pin(selected_path))
    return row
