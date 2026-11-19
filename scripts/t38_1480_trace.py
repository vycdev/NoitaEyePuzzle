"""Reconstruct queue membership and reader progress from sealed decision streams."""
from collections import Counter
from dataclasses import dataclass

from cl1466_engine import load_case
from fs1467_trace import TIMES
from t38_1480_eval import domain_values, planted_answer
from t38_1480_run import (CAP, CAPS, OUT, ROOT, WORK, checkpoint, clean, executable,
                          frontier, intake, job, load, path, pin, stream, supervise, verify_key, write)


@dataclass(frozen=True)
class Offer:
    serial: int
    decided: int
    priority: float
    evicted: int

    @classmethod
    def parse(cls, fields):
        serial, decided, priority, evicted = fields
        return cls(int(serial), int(decided), float(priority), int(evicted))


def reconstruct(tag, row, output, verifier, receipt):
    case = load_case(path(row["clause"]))
    key, answer_pin = planted_answer(tag, row)
    assert len(verify_key(case, key)) == 1027
    values = domain_values(row, key)
    raw = load(output)
    total = sum(map(len, case.crib))
    known = [sum(x is not None for x in body) for body in case.crib]
    lengths = list(map(len, case.crib))
    frontier_queue = {}
    planted = []
    decisions = []
    samples = []
    time_by_part = Counter()
    per_message_nodes = [Counter() for _ in known]
    per_message_time = [Counter() for _ in known]
    any_hidden = 0
    best_depth = -1
    best_positions = [0]*len(known)
    next_sample = 0
    planted_serial = None
    stall = None

    with stream(output, "positions.txt").open() as positions, stream(output, "decisions.txt").open() as trace:
        def row_for(offer, depth, stamp, compatible):
            nonlocal planted_serial
            if offer.serial >= 0:
                serial, *read = map(int, next(positions).split())
                assert serial == offer.serial and len(read) == len(known)
                assert sum(max(0, p-k) for p, k in zip(read, known, strict=True)) == offer.decided
                frontier_queue[serial] = ((offer.priority, offer.decided, depth, -serial), read)
                if compatible:
                    assert planted_serial is None
                    planted_serial = serial
                    planted.append(dict(serial=serial, depth=depth, read=read, suffix=offer.decided,
                                        generated=stamp, priority=offer.priority))
            elif compatible:
                planted.append(dict(depth=depth, generated=None, stopped=stamp,
                                    rejected=offer.serial))
            if offer.evicted >= 0:
                frontier_queue.pop(offer.evicted)
                if offer.evicted == planted_serial:
                    planted[-1]["evicted"] = stamp
                    planted_serial = None

        def rank(serial):
            order = frontier_queue[serial][0]
            return 1 + sum(candidate > order for candidate, _ in frontier_queue.values())

        def snapshot(stamp, expanded):
            live = None if planted_serial is None else dict(
                serial=planted_serial, depth=planted[-1]["depth"], rank=rank(planted_serial),
                read=planted[-1]["read"], suffix=planted[-1]["suffix"])
            samples.append(dict(seconds=stamp, expanded=expanded, frontier=len(frontier_queue),
                                planted=live, other_max_expanded_depth=best_depth,
                                furthest_read_by_message=best_positions.copy()))

        kind, seconds, *root = next(trace).split()
        assert kind == "root"
        row_for(Offer.parse(root), 0, float(seconds), True)
        count = 0
        for line in trace:
            kind, serial, depth, seconds, variable, pivot, terminal, *payload = line.split()
            assert kind == "node"
            serial, depth, variable, pivot, terminal = map(int, (serial, depth, variable, pivot, terminal))
            seconds = float(seconds)
            children = [Offer.parse(payload[start:start+4]) for start in (0, 4)]
            ns = dict(zip(TIMES, map(int, payload[8:]), strict=True))
            time_by_part.update(ns)
            ours = serial == planted_serial
            if seconds >= next_sample:
                snapshot(seconds, count)
                next_sample += 30
            if planted_serial is not None:
                active = planted[-1]
                if ours:
                    active.update(expanded=seconds, node=count+1, rank=rank(serial),
                                  variable=variable, pivot=pivot, terminal=terminal)
                    planted_serial = None
                else:
                    active["skipped"] = active.get("skipped", 0) + 1
                    active["same_depth"] = active.get("same_depth", 0) + int(depth == active["depth"])
            (_, suffix, _, _), read = frontier_queue.pop(serial)
            count += 1
            any_hidden += suffix > 0
            if not ours:
                best_depth = max(best_depth, depth)
            for message, index in enumerate(read):
                per_message_nodes[message][index] += 1
                per_message_time[message][index] += sum(ns.values())
                best_positions[message] = max(best_positions[message], index)
            if variable < 0:
                continue
            arm = int(values[variable] != pivot) if ours else None
            for i, offer in enumerate(children):
                row_for(offer, depth+1, seconds, ours and i == arm)
            if ours and children[arm].serial >= 0:
                decisions.append((variable, pivot, arm))

        assert next(positions, None) is None
        assert count == raw["expanded"]
        assert len(frontier_queue) == raw["enqueued"] - count - raw["beam_pruned"]
        snapshot(raw["elapsed_seconds"], count)
        if planted_serial is not None:
            last = planted[-1]
            blocked = next(((b, k) for b, k in enumerate(last["read"]) if k < lengths[b]), None)
            if blocked:
                b, k = blocked
                stall = dict(message=b+1, position=k+1, first_hidden_position=known[b]+1,
                             seconds=last["generated"], duration=raw["elapsed_seconds"]-last["generated"],
                             skipped=last.get("skipped", 0), same_depth=last.get("same_depth", 0),
                             final_rank=rank(planted_serial))
        else:
            last = planted[-1]

    work = output.parent.parent / "offline"
    work.mkdir(exist_ok=True)
    domain_file, choices, proof = (work / name for name in ("values.txt", "choices.txt", "verified.txt"))
    domain_file.write_text(" ".join(map(str, values))+"\n")
    choices.write_text("".join(f"{v} {p} {a}\n" for v, p, a in decisions))
    check_job = job(work / "worker", 66, [verifier, path(row["native"]), path(row["readers"]),
                                          proof, domain_file, choices])
    check_file = check_job.directory / "child.json"
    check = load(check_file) if check_file.exists() else (yield check_job)
    clean(check)
    actual = [tuple(map(int, line.split())) for line in proof.read_text().splitlines()]
    expected = [(1, 0, state["suffix"], *state["read"]) for state in planted
                if state["generated"] is not None]
    assert actual == expected and len(actual) == len(decisions)+1
    assert raw["distinct_texts"] == 0 or last.get("terminal") == 1 or planted_serial is not None
    trace_file = work / "path.json"
    write(trace_file, dict(planted=planted, intervals=samples,
                           per_message_expansions=per_message_nodes,
                           per_message_nanoseconds=per_message_time, exclusive_nanoseconds=time_by_part))
    deepest = [max(state["read"][b] for state in planted if "read" in state) for b in range(len(known))]
    elapsed_profile = sum(time_by_part.values())
    return dict(status=raw["status"], expanded=count, enqueued=raw["enqueued"],
                certificates=raw["distinct_texts"], evictions=raw["beam_pruned"],
                frontier_peak=raw["frontier_peak"], queued_at_cap=planted_serial is not None,
                planted_depth=last["depth"], suffix_letters=last.get("suffix", 0),
                deepest_read_by_message=deepest, total_letters=total, first_unread=stall,
                first_hidden_by_message=[k+1 for k in known], any_hidden_expansions=any_hidden,
                highest_other_depth=best_depth, exclusive_seconds={k: v/1e9 for k,v in time_by_part.items()},
                composition_fraction=time_by_part["composition"]/elapsed_profile if elapsed_profile else 0,
                profile_seconds=elapsed_profile/1e9, archived_answer=answer_pin,
                trace=pin(trace_file), decisions=pin(stream(output, "decisions.txt")),
                positions=pin(stream(output, "positions.txt")), native=pin(output),
                offline_checks=len(actual), child=receipt, offline_child=check)


def trace_case(tag, row, verifier):
    task, native = frontier(tag, row, WORK / "traces", binary=executable(),
                            flags=("--decision-trace", "--trace-positions"))
    child_file = task.directory / "child.json"
    child = load(child_file) if child_file.exists() else (yield task)
    clean(child)
    summary = yield from reconstruct(tag, row, native, verifier, child)
    checkpoint(f"TRACE_{tag}", **summary)
    return summary


def oracle_case(tag, row, trace, binary):
    case = load_case(path(row["clause"]))
    key, answer_pin = planted_answer(tag, row)
    correct = verify_key(case, key)
    stall = trace["first_unread"]
    if stall is None:
        anchor, start = 0, sum(v is not None for v in case.crib[0])
    else:
        anchor, start = stall["message"]-1, stall["position"]-1
    first = max(0, start-16)
    end = min(len(case.crib[anchor]), start+16)
    letters = set(key["plaintext"][anchor][first:end])
    types = [sum(r != value for r,value in enumerate(move)) for move in key["T"]]
    assert set(types) <= {0, 3, 4}
    base = WORK / "oracle" / tag
    base.mkdir(parents=True, exist_ok=True)
    types_file = base / "types.txt"
    types_file.write_text(" ".join(map(str, types))+"\n")
    results = {}
    for rung in (1, 2, 3):
        lines = path(row["native"]).read_text().splitlines()
        if rung >= 2:
            for letter in letters:
                lines[2+letter] = " ".join(map(str, key["T"][letter]))
        if rung == 3:
            lines[1] = " ".join(map(str, key["q"]))
        packet = base / f"input_{rung}.txt"
        packet.write_text("\n".join(lines)+"\n")
        task, native = frontier(f"rung_{rung}", row, base, binary=binary, native_packet=packet,
                                flags=("--oracle-types", types_file))
        child_file = task.directory / "child.json"
        child = load(child_file) if child_file.exists() else (yield task)
        clean(child)
        raw = load(native)
        certificate = None
        if raw["distinct_texts"]:
            from lb1394_common import rows
            witness = next(rows(stream(native, "alltexts.jsonl")))["witness"]
            text = verify_key(case, witness)
            certificate = dict(correct=sum(a == b for a,b in zip(text, correct, strict=True)),
                               exact_messages=9, first_seconds=raw["first_certificate_seconds"],
                               witnesses=pin(stream(native, "alltexts.jsonl")))
        if raw["status"] == "ORACLE_CERTIFICATE":
            assert certificate is not None
        if certificate:
            assert certificate["first_seconds"] <= CAP
        else:
            assert raw["status"] in ("CAPPED", "UNSAT", "BEAM_EXHAUSTED")
        results[str(rung)] = dict(child=child, status=raw["status"], expanded=raw["expanded"],
                                  certificate=certificate, native=pin(native), input=pin(packet))
        checkpoint(f"ORACLE_{tag}_{rung}", **results[str(rung)])
    return dict(rungs=results, smallest=next((r for r,v in results.items() if v["certificate"]), None),
                window=dict(message=anchor+1, first=first+1, last=end, distinct_letters=len(letters)),
                answer_pin=answer_pin, type_counts=Counter(types))


def contrast():
    old = ROOT / "results/endrepair_1459_20261119"
    repair, grades = old / "STAGE3.json", old / "GRADE.json"
    a, b = load(repair)["runs"], load(grades)["cases"]
    origins = ROOT / "results/portfolio38_1451_20261119/STAGE2.json"
    earlier = load(origins)["cases"]
    verdict_dir = ROOT / "results/clauseguide_1426_20261118"
    confirmed = dict(dev_EN_c=verdict_dir / "CONFIRM_EN_C_P.json",
                     dev_en1=verdict_dir / "CONFIRM_CR_EN1_P.json")
    rows = {}
    for tag, file in confirmed.items():
        original = load(file)
        result = b[tag]
        attempt, = a[tag]["attempts"]
        rows[tag] = dict(pre_repair_correct=result["baseline"]["correct"], union_correct=result["c1"]["correct"],
                         union_new_text=result["new_text"], repaired_texts=result["repair_distinct"],
                         pre_repair_clause_tail_records=earlier[tag.removeprefix("dev_")]["records_by_source"]["clause/TAILENC"]["records"],
                         pre_repair_frontier_records=earlier[tag.removeprefix("dev_")]["records_by_source"]["fg1412"]["records"],
                         clause_first_seconds=original["grading"]["first"]["seconds"],
                         clause_initial_certificates=original["grading"]["certificates"],
                         clause_complete_sat_models=original["solver"]["complete_sat_models"],
                         clause_restarts=original["solver"]["sat"]["restarts"],
                         clause_conflicts=original["solver"]["sat"]["conflicts"],
                         unique_union_replayed=result["unique_replayed"],
                         repair_first_legal_seconds=attempt["first_legal_seconds"],
                         repair_branches=attempt["branches"], repair_conflicts=attempt["conflicts"],
                         repair_message=attempt["message"], released_letters=attempt["release"],
                         repair_status=attempt["status"])
    return dict(cases=rows, receipts=[pin(repair), pin(grades), pin(origins), *(pin(file) for file in confirmed.values())])


def stage1():
    from t38_1480_build import compile_copy, oracle
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    if not (OUT / "STAGE1_START.json").exists():
        checkpoint("STAGE1_START", cases=CAPS)
        checkpoint("ORACLE_PROTOCOL", cases=CAPS, cap=CAP, re_encrypt_messages=9,
                   rungs=["True permutation type for every letter (identity, 3-cycle or double swap).",
                          "Rung 1 plus exact rows for the letters occurring in the 16 positions before and 16 positions starting at the first unresolved letter of the final compatible state, in the earliest incomplete message. Clip to message bounds. If no such state remains use the first hidden position of message 1.",
                          "Rung 2 plus the exact initial deck."],
                   endpoint="Stop each diagnostic search on its first legal certificate or the native cap. A certificate need not reproduce the planted plaintext.",
                   common_bottleneck="Queued compatible state, zero suffix letters along it, at least 95% unscored expansions, and other expansions after the final compatible state is queued. Need at least three cases.")
    offline_source = ROOT / "scripts/t38_1480_offline.cpp"
    compiled = OUT / "STAGE1_BUILDS.json"
    if compiled.exists():
        builds = load(compiled)
    else:
        pristine = path(load(OUT / "PINS.json")["frontier_source"])
        builds = dict(offline=compile_copy("offline", offline_source.read_text()),
                      oracle=compile_copy("oracle", oracle(pristine.read_text())))
        checkpoint("STAGE1_BUILDS", **builds)
    verifier, oracle_build = builds["offline"], builds["oracle"]
    known = intake()
    traces = {}
    for first in range(0, len(CAPS), 2):
        tags = CAPS[first:first+2]
        pending = []
        for tag in tags:
            receipt = OUT / f"TRACE_{tag}.json"
            if receipt.exists():
                traces[tag] = load(receipt)
            else:
                pending.append(tag)
        if pending:
            plans = [trace_case(tag, known[tag], path(verifier["binary"])) for tag in pending]
            traces.update(zip(pending, supervise(*plans), strict=True))
    shared = [tag for tag, result in traces.items()
              if result["queued_at_cap"] and result["suffix_letters"] == 0
              and result["any_hidden_expansions"] <= .05*result["expanded"]
              and result["first_unread"]["skipped"] > 0]
    checkpoint("TRACE_DIAGNOSIS", traces=traces, shared=shared, contrast=contrast(),
               common=len(shared) >= 3, offline_build=verifier, oracle_build=oracle_build)
    oracles = {}
    for first in range(0, len(CAPS), 2):
        tags = CAPS[first:first+2]
        oracles.update(zip(tags, supervise(*(oracle_case(tag, known[tag], traces[tag],
                                                       path(oracle_build["binary"])) for tag in tags)),
                           strict=True))
    checkpoint("STAGE1", status="COMMON" if len(shared) >= 3 else "NO_COMMON_PATTERN",
               trace=pin(OUT / "TRACE_DIAGNOSIS.json"), oracles=oracles)
