"""Run ranked reader banks through the frozen v4w practice reader."""
from collections import deque
from random import Random

from ft1578_runtime import ROOT, awake, pin, read, write
import ho1783_run as h
from nj1606_common import mask
from nj1775_model import separated
from s83_1739_work import proposal_inputs

from js1789_audit import fill
from js1789_fit import Objective, packed
from js1789_replay import OUT, SITE, WORK, assert_pushed, setup, stage
from js1789_run import LIB, key_for, packet_for, prefix, result, unseal

SHUFFLE = "fresh-shuffle-en"
WRONG = "wrong-bank-list"
ROOT_CPU = 60
WRONG_SIZE = 6


def legal_sets(receipt, packet):
    record = result(receipt)
    if record["status"] != "RANKED":
        return []
    return [fill(row[0], record["used"], packet["a"]) for row in record["banks"]]


def prior_misses(development):
    previous = read(SITE / "DEVELOPMENT.json")["cases"]
    missed = [tag for tag, row in previous.items() if not row["combined"]["covered"]]

    def rank(tag):
        row = development[tag]
        qualified = [r for r in (row.get("full_exact_rank"), row.get("equivalent_rank")) if r is not None]
        return min(qualified, default=float("inf")), tag

    return tuple(min((tag for tag in missed if f"-{lang}-" in tag), key=rank) for lang in ("en", "fi"))


def wrong_banks(packet, receipt):
    record = result(receipt)
    used = record["used"]
    base = record["banks"][0][0]
    obj = Objective(prefix(packet, h.CUTS), LIB)
    rng = Random(17890341)
    controls = []
    try:
        for _ in range(3000):
            x, y = rng.sample([i for i in range(len(used)) if i != obj.anchor], 2)
            trial = list(base)
            trial[x], trial[y] = rng.sample(range(83), 2)
            if not separated(trial, 83) or sum(a != b for a, b in zip(trial, base, strict=True)) != 2:
                continue
            hard, _ = obj.pair(packed([trial]))
            if hard[0] == 0:
                continue
            full = fill(trial, used, packet["a"])
            if full not in controls:
                controls.append(full)
            if len(controls) == WRONG_SIZE:
                return controls
    finally:
        obj.close()
    return []


def root_attempt(tag, packet):
    directory = WORK / "inputs"
    source, root = (directory / f"{tag}.{part}.json" for part in ("packet", "root"))
    write(source, packet)
    root.unlink(missing_ok=True)
    timing = h.simple_worker(tag + "-root", "root", ROOT_CPU, source, root)
    return (source, root), timing


def bank_attempt(tag, index, packet, bank, truth):
    h.require_time(5)
    stem = f"cascade-{tag}-r{index:05}"
    masked = mask(packet | {"sites": bank}, h.CUTS)
    pair, timing = root_attempt(stem, masked)
    stats = dict(rank=index, root_cpu=timing["cpu_seconds"], proposal_cpu=0., reader_cpu=0.)
    if timing["status"] != "FINISHED":
        pair[0].unlink(missing_ok=True)
        return stats | {"status": timing["status"]}
    root = read(pair[1])
    assert root["root_complete"], root
    if not root["root_consistent"]:
        stats["root_sha256"] = pin(pair[1])["sha256"]
        for path in pair:
            path.unlink()
        return stats | {"status": "PREFIX_CONTRADICTION"}
    proposal = proposal_inputs(pair, WORK / "inputs" / f"{stem}.prefix.packet.json")
    try:
        proposed = h.adapter.propose(stem, proposal)
        stats["proposal_cpu"] = proposed["cpu_seconds"]
        stats["proposal_starts"] = len(proposed["starts"])
        stats["selected_start"] = proposed["selection"]["index"]
        stats["prefix_hits"] = proposed["selection"]["hits"]
        readout = h.reader.read_case(stem, 1, pair, proposed["selection"])
    except TimeoutError:
        readout = None
    if readout is None:
        completed = read(WORK / "workers" / f"{stem}.starts.json") or []
        phases = read(WORK / "workers" / f"{stem}.phases.json") or {}
        deltas = [read(path) for path in (WORK / "workers").glob(f"{stem}*.timing.json")]
        interrupted = [row for row in deltas if row["status"] == "SESSION_LIMIT"]
        stats["proposal_cpu"] = sum(r["timing"]["cpu_seconds"] for r in completed) + sum(
            r["cpu_seconds"] for r in interrupted if r["cap_cpu_seconds"] is None)
        stats["reader_cpu"] = sum(r["timing"]["cpu_seconds"] for r in phases.values()) + sum(
            r["cpu_seconds"] for r in interrupted if r["cap_cpu_seconds"] is not None)
        stats["proposal_starts"] = len(completed)
        return stats | {"status": "AWAKE_LIMIT"}
    stats["reader_cpu"] = readout["cpu_seconds"]
    if readout["witness"] is None:
        return stats | {"status": readout["status"]}
    found = read(ROOT / readout["witness"]["path"])
    certified = h.plants.physical(masked, found, "L1249")
    actual = truth["plaintext"] if truth else None
    correct = (sum(a == b for expected, body in zip(actual, found["plaintext"], strict=True)
                   for a, b in zip(expected, body, strict=True)) if actual else None)
    return stats | dict(status="CERTIFIED_EXACT" if correct == 1027 else "CERTIFIED",
                        correct=correct, witness=readout["witness"], replay=certified,
                        bank=bank, text_sha256=readout["replay"]["text_sha256"])


def summary(ledger, terminal, size):
    results = {}
    for tag, trials in ledger.items():
        entry = dict(status=terminal.get(tag, "NOT_FINISHED"), banks_tried=len(trials), list_size=size[tag],
                     cpu_seconds=round(sum(r[k] for r in trials for k in ("root_cpu", "proposal_cpu", "reader_cpu")), 6),
                     awake_seconds=round(sum(r["awake_seconds"] for r in trials), 6),
                     trials=[[r["rank"], r["status"], round(r["root_cpu"], 4), round(r["proposal_cpu"], 4),
                              round(r["reader_cpu"], 4), r.get("root_sha256")] for r in trials])
        if trials and trials[-1]["status"].startswith("CERTIFIED"):
            entry["certificate"] = trials[-1]
        results[tag] = entry
    return results


def cascade():
    setup()
    power = read(OUT / "STAGE1.json")
    assert power["status"] == "PASS", "Stage 1 must pass before the cascade"
    stage("STAGE2", reserve=480)
    seal = read(OUT / "HOLDOUT_SEALS.json")
    assert_pushed("HOLDOUT_SEALS.json")
    archived = read(OUT / "DEVELOPMENT.json")["cases"]
    old_misses = prior_misses(archived)
    holdouts = read(OUT / "SEEDS.json")["holdouts"]
    packets = {tag: unseal(tag, seal["draws"][tag]) for tag in (*holdouts, SHUFFLE)}
    packets.update({tag: dict(packet=packet_for(tag), key=key_for(tag)) for tag in old_misses})
    source = seal["lists"] | {tag: archived[tag]["bank_list"] for tag in old_misses}
    banks = {tag: legal_sets(source[tag], info["packet"]) for tag, info in packets.items()}
    parents = [tag for tag in holdouts if "-fi-" in tag] + list(old_misses) + list(holdouts)
    for parent in dict.fromkeys(parents):
        if not banks[parent]:
            continue
        wrong = wrong_banks(packets[parent]["packet"], source[parent])
        if wrong:
            break
    else:
        raise AssertionError("Could not assemble the predetermined hard-conflict controls")
    packets[WRONG] = {"packet": packets[parent]["packet"]}
    banks[WRONG] = wrong
    banks[SHUFFLE] = banks[SHUFFLE][:1]  # The common reset witness excludes every other bank.
    controls = (SHUFFLE, WRONG)
    queue = deque((*holdouts, *old_misses))
    order = (*controls, *queue)
    ledger = {tag: [] for tag in order}
    terminal = {}
    sizes = {tag: len(banks[tag]) for tag in order}
    stage_rule = h.checkpoint("CASCADE_RULE", status="FIXED_BEFORE_READING",
                             code=pin(ROOT / "scripts/js1789_cascade.py"),
                             stage1=pin(OUT / "STAGE1.json"), exact_gate=4, root_cap_cpu=ROOT_CPU,
                             reader_cpu=h.reader.READ_CPU, v4w=h.READER_REV,
                             wrong_control_parent=parent, wrong_control_banks=banks[WRONG], order=order,
                             development_misses=old_misses,
                             scheduling="One worker. Complete both controls first. Then test plant banks in "
                                        "round-robin case order, preserving each sealed bank order. Each root "
                                        "survivor receives the unchanged nineteen starts and v4w reader.",
                             limits="Stop at the first certified key per case or the awake deadline.")
    if (old := read(WORK / "cascade-progress.json")) is not None:
        assert old["order"] == list(order)
        ledger, terminal = old["ledger"], old["terminal"]
        queue = deque(old["queue"])

    def checkpoint(status):
        cases = summary(ledger, terminal, sizes)
        exact = sum(cases[tag]["status"] == "CERTIFIED_EXACT" for tag in holdouts)
        sealed = dict(order=order, ledger=ledger, terminal=terminal, queue=list(queue))
        write(WORK / "cascade-progress.json", sealed)
        keyless = all(terminal.get(tag) == "PROVED_KEYLESS" for tag in controls)
        h.checkpoint("STAGE2", status=status, exact_holdouts=exact, total_holdouts=6, cases=cases,
                     controls_keyless=keyless, gate_met=keyless and exact >= 4,
                     case_rule=pin(OUT / "CASCADE_RULE.json"),
                     started=stage_rule["awake_seconds"])
        return exact

    def step(tag):
        index = len(ledger[tag])
        if index == sizes[tag]:
            terminal[tag] = ("PROVED_KEYLESS" if ledger[tag] and
                             all(row["status"] in ("PROVED_KEYLESS", "PREFIX_CONTRADICTION")
                                 for row in ledger[tag]) else "BANKS_EXHAUSTED")
            return
        info = packets[tag]
        started = awake()
        row = bank_attempt(tag, index + 1, info["packet"], banks[tag][index], info.get("key"))
        row["awake_seconds"] = round(awake() - started, 6)
        ledger[tag].append(row)
        print(tag, row, flush=True)
        if row["status"].startswith("CERTIFIED") or row["status"] in ("AWAKE_LIMIT", "SESSION_LIMIT"):
            terminal[tag] = row["status"]

    try:
        for tag in controls:
            while tag not in terminal:
                step(tag)
                checkpoint("RUNNING")
            if terminal[tag].startswith("CERTIFIED"):
                checkpoint("CONTROL_KEY_STOP")
                return
            if terminal[tag] != "PROVED_KEYLESS":
                checkpoint("CONTROL_UNRESOLVED_STOP")
                return
        while queue:
            tag = queue.popleft()
            if tag not in terminal:
                step(tag)
            if tag not in terminal:
                queue.append(tag)
            checkpoint("RUNNING")
            if awake() >= h.ACTIVE - 5:
                raise TimeoutError
    except TimeoutError:
        for label in order:
            terminal.setdefault(label, "AWAKE_LIMIT" if ledger[label] else "AWAKE_LIMIT_NOT_STARTED")
        checkpoint("AWAKE_LIMIT")
        return
    exact = sum(terminal.get(tag) == "CERTIFIED_EXACT" for tag in holdouts)
    checkpoint("PASS" if exact >= 4 else "POWER_STOP")


if __name__ == "__main__":
    cascade()
