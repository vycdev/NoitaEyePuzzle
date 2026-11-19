"""Capture and independently exhaust a fixed random sample of real dead states."""
import random
from struct import Struct

from fm1449_run import (PRACTICE, WORK, begin, call, checkpoint, children,
                        need, output, replay, runtime)
from lb1394_common import load, pin

SAMPLE = 1000
NODES = 3500
SEED = 14491249
SIZE = Struct("<I")


def records(path):
    with path.open("rb") as stream:
        while (prefix := stream.read(SIZE.size)):
            (size,) = SIZE.unpack(prefix)
            payload = stream.read(size)
            need(len(payload) == size, "Truncated compressed dead state")
            yield prefix + payload


def preflight():
    begin("STAGE1")
    off = replay("replay_disabled", WORK / "fast")
    checkpoint("STAGE1_REPLAY", **off, binary=pin(WORK/"fast"), source=pin(WORK/"fast.cpp"))
    need(off["pass_"], "Disabled FAILMEMO changed the historical trace")

    calls = []
    for case in PRACTICE:
        tag = f"sample_{case}"
        source = runtime(case, tag, 400, NODES)
        calls.append(call(tag, source, 400, flags=("--fm-exact", "--fm-sample", str(SAMPLE))))
        probe = f"probe_{case}"
        source = runtime(case, probe, 150)
        calls.append(call(probe, source, 150, flags=("--fm-probe",)))
    receipts = children(calls)
    probes, cases = {}, {}
    pools = {}
    for case in PRACTICE:
        probe = f"probe_{case}"
        audit = f"sample_{case}"
        probe_status, sample_status = load(output(probe)), load(output(audit))
        need(probe_status["status"] == "PROBED", f"Probe incomplete: {case}")
        need(sample_status["status"] in ("NODE_LIMIT", "ALL", "UNSAT", "BEAM_EXHAUSTED"),
             f"Fixed-node sample incomplete: {case}")
        memo = load(output(audit, ".fm.json"))
        need(memo["planted_hits"][0] == 0 and not memo["refused_inserts"][0],
             f"Invalid sample arm: {case}")
        sample = output(audit, ".fm-sample.bin")
        pools[case] = list(records(sample))
        need(len(pools[case]) == memo["sample_size"], f"Bad sample count: {case}")
        cases[case] = dict(sample=pin(sample), child=receipts[audit], cache=memo["entries"][0],
                           pool=len(pools[case]), expanded=sample_status["expanded"])
        probes[case] = dict(load(output(probe, ".fm-probe.json")),
                            child=receipts[probe], trace=pin(output(probe, ".fm.tsv")))
    checkpoint("PLANT_PROBES", cases=probes)
    rng = random.Random(SEED)
    shortfall = 0
    selected = {}
    for case, pool in pools.items():
        rng.shuffle(pool)
        selected[case] = min(SAMPLE//len(PRACTICE), len(pool))
        shortfall += SAMPLE//len(PRACTICE) - selected[case]
    for case, pool in pools.items():
        extra = min(shortfall, len(pool)-selected[case])
        selected[case] += extra
        shortfall -= extra
    need(not shortfall, "Could not capture 1,000 unique closed states")
    calls = []
    for case, count in selected.items():
        tag = f"audit_{case}"
        path = WORK / "inputs" / f"{tag}.bin"
        path.write_bytes(b"".join(pools[case][:count]))
        cases[case].update(selected=count, selected_entries=pin(path))
        if count:
            source = runtime(case, tag, 400)
            calls.append(call(tag, source, 400, flags=("--fm-audit", path)))
    audited = children(calls)
    for case, count in selected.items():
        if not count:
            continue
        tag = f"audit_{case}"
        trace = output(tag, ".fm-audit.tsv")
        data = [list(map(int, row.split())) for row in trace.read_text().splitlines()]
        need(load(output(tag))["status"] == "AUDITED" and len(data) == count and
             all(i == j and v > 0 and dead == 1 for i, (j, v, dead) in enumerate(data)),
             f"Incomplete independent proof check: {case}")
        cases[case].update(audit=pin(trace), checked=sum(row[2] for row in data),
                           independent_nodes=sum(row[1] for row in data), audit_child=audited[tag])
    checkpoint("DEAD_AUDIT", cases=cases, checked=sum(row.get("checked", 0) for row in cases.values()),
               seed=SEED, node_limit_per_case=NODES)
