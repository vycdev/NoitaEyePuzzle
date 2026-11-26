"""Execute and checkpoint the free-site correctness and development gates."""
import argparse
from time import process_time

from fs1795_checks import blind_packet, prepare
from fs1795_reader import certify
from fs1795_replay import OUT, PRIOR, RULE, WORK, checkpoint, configure
from fs1795_sites import grade, select
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write

CPU = 900


def stage0(h, fit):
    h.require_time()
    checkpoint("stage0_start", status="RUNNING", free_bytes=free_disk())
    cases = prepare(h, WORK, PRIOR)
    tested = read(OUT / "fs1795_soundness.json")
    tested = tested["blocks"] if tested else {}
    for part in range(0, len(cases), 4):
        tag = f"soundness-{part // 4 + 1:02}"
        source = WORK / "inputs" / f"{tag}.json"
        destination = WORK / "workers" / f"{tag}.json"
        payload = dict(tiny=part == 0, cases=cases[part:part + 4])
        if tag in tested and tested[tag]["status"] == "PASS" and read(source) == payload:
            continue
        h.require_time()
        write(source, payload)
        timing = h.simple_worker(tag, "soundness", 1200, source, destination)
        details = read(destination) or {}
        tested[tag] = details | dict(timing=timing)
        checkpoint("soundness", status="RUNNING", blocks=tested)
        if timing["status"] != "FINISHED" or details.get("status") != "PASS":
            raise RuntimeError(f"{tag} soundness stopped: {timing['status']} {details.get('status')}")
    tested_rows = [entry for block in tested.values() for entry in block["cases"]]
    assert len(tested_rows) == 32
    tiny, = [block["tiny"] for block in tested.values() if block["tiny"]]
    checkpoint("soundness", status="PASS", blocks=tested, tiny_matching=tiny["matching"],
               certificate_and_roundtrip=tested_rows[:2], known_key_decks=len(tested_rows[2:]),
               true_sites_in_menus=len(tested_rows[2:]), failures=0,
               cpu_seconds=sum(block["timing"]["cpu_seconds"] for block in tested.values()))

    rule = read(RULE)
    assert verify(read(OUT / "fs1795_start.json")["rule"], RULE)
    lists = read(OUT / "fs1795_bank_lists.json")
    assert lists["status"] == "COMPLETE"
    report = {}
    began = process_time()
    for tag in fit.archived_cases():
        h.require_time()
        packet = fit.packet_for(tag)
        ranked = fit.result(lists["cases"][tag])
        selection = select(fit.prefix(packet, h.CUTS), ranked, rule, fit.LIB)
        write(WORK / "inputs" / f"{tag}.menu.json", selection)
        results = grade(selection, ranked, packet)
        report[tag] = results
        print(tag, "R", results["r_size"], "rank", results["true_bank_prefix_rank"],
              "wrong", results["wrong_consensus"], "short", results["short_menus"], flush=True)
    passed = sum(row["covered"] for row in report.values())
    checkpoint("stage0", status="PASS" if passed >= rule["stage0_minimum"] else "COVERAGE_STOP",
               cases=report, coverage=passed,
               wrong_consensus=sum(bool(row["wrong_consensus"]) for row in report.values()),
               short_menus=sum(bool(row["short_menus"]) for row in report.values()),
               fixed_minimum=rule["stage0_minimum"], cpu_seconds=process_time() - began,
               rule=pin(RULE), soundness=pin(OUT / "fs1795_soundness.json"),
               lists=pin(OUT / "fs1795_bank_lists.json"))


def read_case(h, tag, packet, selection, proposal, budget):
    source = WORK / "inputs" / f"{tag}.reader-input.json"
    output = WORK / "workers" / f"{tag}.reader-output.json"
    write(source, dict(packet=packet, menus=selection["menus"], proposal=proposal))
    output.unlink(missing_ok=True)
    timing = h.simple_worker(f"fs1795-{tag}-reader", "free-sites", budget, source, output,
                             h.ACTIVE, budget - 4, WORK / "assets/deadline.dylib")
    result = read(output) or {}
    status = result.get("status") if timing["status"] == "FINISHED" else timing["status"]
    witness = None
    if status == "LEGAL_KEY":
        witness = WORK / "workers" / f"{tag}.witness.json"
        certify(packet, result["key"])
        write(witness, result.pop("key"))
        witness = pin(witness)
    return dict(status=status, source=pin(source), output=pin(output) if output.exists() else None,
                reader_timing=timing, reader_cpu_seconds=timing["cpu_seconds"], witness=witness,
                statistics=result if len(str(result)) < 6000 else dict(status=status))


class TerminalProbe(Exception):
    def __init__(self, decision, selected):
        self.decision = decision
        self.selected = selected


def solve_case(h, tag, packet, supplied, selection, ranked, rule, *, donor=None, probe=None):
    from ji1728_run import choose
    from jl1778_outer import reset_contradiction
    from js1789_audit import fill
    from s83_1739_work import proposal_inputs

    check = reset_contradiction(supplied)
    if check:
        return dict(status="PROVED_KEYLESS", reset_proof=check, starts=0, root_cpu_seconds=0.,
                    proposal_cpu_seconds=0., reader_cpu_seconds=0.)
    trials, proposal, warm, terminal = [], None, None, None
    benchmark = dict(starts=0, proposal_cpu_seconds=0., proposal_awake_seconds=0.)
    pool = ranked["banks"][:rule["top_banks"]] if donor is None else ()
    if donor is not None:
        donor_path = ROOT / verify(donor["source"])["path"]
        data = read(donor_path)
        assert data["menus"] == selection["menus"]
        assert all(left[:len(prefix)] == right[:len(prefix)]
                   for field in ("crib", "ciphertext")
                   for left, right, prefix in zip(packet[field], data["packet"][field],
                                                   supplied["crib"], strict=True))
        proposal = data["proposal"]
        benchmark.update(reused_proposal=donor["source"], reused_starts=donor["starts"])
    for i, row in enumerate(pool, 1):
        h.require_time()
        surrogate = fill(row[0], ranked["used"], packet["a"])
        if any(surrogate[int(x)] != site for x, site in selection["settled"].items()):
            continue
        prefix = f"fs1795-{tag}-r{i:02}"
        pair = tuple(WORK / "inputs" / f"{prefix}.{kind}.json" for kind in ("packet", "root"))
        write(pair[0], packet | {"sites": surrogate})
        timing = h.simple_worker(prefix + "-root", "root", 60, *pair)
        trials.append(dict(bank_rank=i, timing=timing))
        if timing["status"] != "FINISHED":
            continue
        root = read(pair[1])
        if not (root["root_complete"] and root["root_consistent"]):
            continue
        paths = proposal_inputs(pair, WORK / "inputs" / f"{prefix}.prefix.packet.json")
        audit = WORK / "workers" / f"{prefix}.starts.json"

        def load(start):
            return read(ROOT / verify(start["proposal"])["path"]) | {"sites": surrogate}

        def on_start(row):
            nonlocal warm
            if row["index"] != probe["after_start"]:
                return
            starts = (read(audit) or []) + [row]
            best = choose(starts)
            if best["hits"] < probe["minimum_hits"]:
                return
            warm = read_case(h, tag + "-probe", packet, selection, load(best), probe["cpu_seconds"])
            if warm["status"] in {"LEGAL_KEY", "PROVED_KEYLESS"}:
                write(audit, starts)
                raise TerminalProbe(warm, dict(starts=starts, selection=best,
                                               cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in starts)))

        try:
            selected = h.adapter.propose(prefix, paths, on_start=on_start if probe else None)
        except TerminalProbe as done:
            terminal, selected = done.decision, done.selected
        proposal = load(selected["selection"])
        benchmark.update(starts=len(selected["starts"]), selected_start=selected["selection"]["index"],
                         proposal_cpu_seconds=selected["cpu_seconds"], proposal_bank_rank=i,
                         proposal_awake_seconds=sum(r["timing"]["awake_seconds"] for r in selected["starts"]),
                         start_audit=pin(audit), prefix_hits=selected["selection"]["hits"])
        break

    budget = rule["reader_cpu_seconds_per_case"]
    assert budget == CPU
    if terminal is not None:
        result = terminal
    else:
        spent = warm["reader_cpu_seconds"] if warm else 0.
        result = read_case(h, tag, packet, selection, proposal, budget - spent)
        result["reader_cpu_seconds"] += spent
    return dict(result, root_cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in trials),
                root_trials=trials, probe=warm, **benchmark)


def inspect_grade(packet, planted, decision):
    if not decision.get("witness"):
        return dict(correct=None, total=1027, exact=False, replays=0)
    witness = read(ROOT / verify(decision["witness"])["path"])
    evidence = certify(packet, witness)
    residuals = [[m, i] for m, (body, truth) in enumerate(
        zip(witness["plaintext"], planted["plaintext"], strict=True))
        for i, (x, y) in enumerate(zip(body, truth, strict=True)) if x != y]
    return dict(correct=evidence["letters"] - len(residuals), total=evidence["letters"],
                exact=not residuals, replays=evidence["messages"], ciphertext_equivalent=True,
                differences=len(residuals), residual_positions=residuals)


def pilot(h, fit):
    h.require_time()
    stage = read(OUT / "fs1795_stage0.json")
    assert stage["status"] == "PASS"
    rule = read(RULE)
    checkpoint("stage1_start", status="RUNNING", rule=pin(RULE), free_bytes=free_disk(),
               pool="first root-consistent bank in top 64; frozen 1789 nineteen starts",
               stages="exact free-site prefix repair, then exact free-site full formula")
    lists = read(OUT / "fs1795_bank_lists.json")["cases"]
    report_path = OUT / "fs1795_stage1.json"
    previous = read(report_path)
    rows = previous["cases"] if previous else {}
    for tag in rule["pilot"]:
        if tag in rows:
            continue
        h.require_time()
        packet = fit.packet_for(tag)
        supplied = fit.prefix(packet, h.CUTS)
        masked = blind_packet(packet, h.CUTS)
        ranked = fit.result(lists[tag])
        selection = read(WORK / "inputs" / f"{tag}.menu.json")
        if selection is None:
            selection = select(supplied, ranked, rule, fit.LIB)
        decision = solve_case(h, tag, masked, supplied, selection, ranked, rule)
        row = dict(decision, r_size=len(selection["r"]))
        if "shuffle" not in tag:
            coverage = stage["cases"][tag]
            assert decision["status"] != "PROVED_KEYLESS" or not coverage["covered"], tag
            score = inspect_grade(masked, fit.key_for(tag), decision)
            qualified = score["replays"] == 9 and score["correct"] >= rule["pilot_minimum_correct"]
            row.update(coverage=coverage, grade=score, qualified=qualified,
                       miss=None if qualified else (
                           "wrong key found" if decision["status"] == "LEGAL_KEY" else
                           "coverage miss" if not coverage["covered"] else "search cap"))
        else:
            row.update(qualified=decision["status"] == "PROVED_KEYLESS")
        rows[tag] = row
        checkpoint("stage1", status="RUNNING", cases=rows, rule_changes=[])
    n = sum(row["qualified"] for tag, row in rows.items() if "shuffle" not in tag)
    controls = [row["qualified"] for tag, row in rows.items() if "shuffle" in tag]
    checkpoint("stage1", status="PASS" if n >= 2 and all(controls) else "POWER_STOP",
               cases=rows, qualified=n, shuffle_keyless=all(controls), rule_changes=[],
               reader_cpu_seconds=sum(row["reader_cpu_seconds"] for row in rows.values()),
               proposal_cpu_seconds=sum(row["proposal_cpu_seconds"] for row in rows.values()),
               root_cpu_seconds=sum(row["root_cpu_seconds"] for row in rows.values()))


def main(action):
    h, fit = configure()
    if action == "stage0":
        stage0(h, fit)
    else:
        pilot(h, fit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("stage0", "stage1"))
    main(parser.parse_args().action)
