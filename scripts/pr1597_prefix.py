"""Frozen prefix-then-whole-text search for the synthetic W4 puzzle."""
from dataclasses import dataclass
from math import perm
from time import process_time

from cg1426_pool import ProjectedModel, peak_rss
from fm1577_common import awake, read, replay, write
from lf1591_worker import make_solver
from pr1597_projection import Prefix, enumerate_readers, lift, limited, projection
from pysat.solvers import Cadical300
from rc1596_loop import Checker, SoundnessAlarm
from sc1409_sat import FixedValues, SEED

MAP_CAP = 100_000
PILOT_DEPTH = 30
PILOT_SECONDS = 900
LAYER_SECONDS = 110
TEST_SEED = 1597007


@dataclass
class Handoff:
    k: int
    letters: tuple
    maps: object


def first_divergence(packet):
    longest = max(map(len, packet["crib"]))
    # Observe the first layer that branches in either stream. A missing
    # observation in a shorter body does not itself create a branch.
    for k in range(1, longest+1):
        if any(len({tuple(body[:k]) for body in packet[field] if len(body) >= k}) > 1
               for field in ("crib", "ciphertext")):
            return k
    return 1


def groups(engine, letters, row, deadline):
    out = []
    for offset in range(0, len(letters), 2):
        group = letters[offset:offset+2]
        universe = engine.universe(group)
        if row["exact"] and row["lower"] == engine.universe(letters):
            lower = upper = universe
        else:
            status, support = enumerate_readers(engine, group, min(deadline, awake()+1.5), universe)
            lower = len(support)
            upper = lower if status == "EXACT" else universe
        out.append(dict(letters=group, lower=lower, upper=upper, exact=lower == upper))
    return out


def supplied_control(packet, key, deadline, publish):
    """Check the canonical planted key separately; the blind pipeline lacks it."""
    assert replay(packet | {"sites": key["readers"]}, key, "W4") == len(packet["crib"])
    start, cpu = awake(), process_time()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        engine = Prefix(solver, packet)
        checked = 0
        for k in range(1, max(map(len, packet["crib"]))+1):
            engine.extend()
            found = limited(solver, engine.assumptions(key), deadline)
            if found is False:
                raise SoundnessAlarm(f"True key and reader map pruned at prefix {k}")
            if found is None:
                break
            checked = k
            if k % 8 == 0:
                publish(dict(status="CHECKING", checked_through=k))
        return dict(status="PASS" if checked == k else "TIME_CAP", checked_through=checked,
                    total_prefixes=k, anchor=engine.anchor, sat=solver.accum_stats(),
                    awake_seconds=awake()-start, cpu_seconds=process_time()-cpu,
                    peak_rss_bytes=peak_rss())


def prefixes(packet, start, deadline, publish, data):
    divergence = first_divergence(packet)
    data["first_divergence"] = divergence
    data["anchor"] = None
    decision_at = min(start+PILOT_SECONDS, deadline-20)
    longest = max(map(len, packet["crib"]))
    prev = None
    handoff = None
    status = "PREFIX-TIME"
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        engine = Prefix(solver, packet)
        data["anchor"] = engine.anchor
        for k in range(1, longest+1):
            if awake() >= decision_at and k <= PILOT_DEPTH:
                break
            if awake() >= deadline-20:
                break
            layer_started, layer_cpu = awake(), process_time()
            prior_conflicts = solver.accum_stats()["conflicts"]
            letters = engine.extend()
            if k < divergence:
                continue
            universe = engine.universe(letters)
            layer_cap = min(awake()+LAYER_SECONDS, decision_at if k <= PILOT_DEPTH else deadline-20)
            row = dict(k=k, letters=letters, letters_covered=len(letters), universe=universe,
                       full_extensions_per_partial=perm(packet["n"]-1-len(letters)+(engine.anchor in letters),
                                                        packet["a"]-len(letters)-(engine.anchor not in letters)))

            def measure(lower, upper):
                row.update(lower=lower, upper=upper, awake_seconds=awake()-layer_started,
                           cpu_seconds=process_time()-layer_cpu,
                           conflicts=solver.accum_stats()["conflicts"]-prior_conflicts,
                           peak_rss_bytes=peak_rss(),
                           minimum_excluded_fraction=(universe-upper)/universe,
                           maximum_excluded_fraction=(universe-lower)/universe)

            def progress(lower):
                measure(lower, universe)
                data["current"] = row
                publish(data)

            result = projection(engine, letters, layer_cap, MAP_CAP, progress)
            common = {name: value for name, value in result.items() if name not in {"core_maps", "lower", "upper"}}
            row.update(common, core_maps_seen=len(result["core_maps"]), clauses=engine.formula.clauses)
            wide = result["lower"] > MAP_CAP
            if wide or not result["exact"]:
                row["groups"] = groups(engine, letters, result, min(deadline-20, awake()+12))
            if result["exact"] and result["lower"] <= 1_024:
                row["survivors"] = [list(sites) for sites in lift(engine, letters, result["core_letters"],
                                      result["factored_letters"], result["core_maps"])]
            measure(result["lower"], result["upper"])
            data.pop("current", None)
            data["curve"].append(row)
            publish(data)

            last_for_power = k == PILOT_DEPTH or awake() >= decision_at
            enough = result["upper"]*100 <= universe
            same_projection = prev is not None and prev["exact"] and prev["letters"] == letters and prev["lower"] == result["lower"]
            if wide or (last_for_power and result["lower"]*100 > universe):
                data["power"] = {"k": k, "reason": "over 100,000 witnessed maps" if wide else "under 99% excluded"}
                status = "PREFIX-WIDE"
                break
            if result["exact"] and not result["lower"]:
                status = "PREFIX-UNSAT"
                break
            if last_for_power and (not enough or not result["exact"]):
                data["power"] = dict(k=k, reason="joint projection unresolved at the power check")
                break
            if result["exact"] and (len(letters) == packet["a"] or (enough and same_projection) or k == longest):
                handoff = Handoff(k, letters, lift(engine, letters, result["core_letters"],
                                                  result["factored_letters"], result["core_maps"]))
                status = "HANDOFF"
                break
            prev = row
        if not data.get("power") and data["curve"] and status == "PREFIX-TIME":
            row = data["curve"][-1]
            if row["lower"]*100 > row["universe"]:
                data["power"] = dict(k=row["k"], reason="under 99% excluded at last affordable depth")
                status = "PREFIX-WIDE"
    return status, handoff


def certify(packet, start, deadline, publish, data, handoff=None, blocked=None):
    """Check exact candidates on the 1596 whole-text formula."""
    with make_solver("space-efficient") as solver:
        engine = Checker(solver, packet)
        data["full_root_ok"] = engine.root_ok
        data["whole_text_cnf"] = engine.pool.formula.counts()
        publish(data)
        if not engine.root_ok:
            return "UNSAT_ROOT"
        if handoff is None and blocked is None:
            return data["prefix_status"]
        if blocked is not None:
            engine.pool.formula.add(*(-engine.pool.reader[x][site] for x, site in enumerate(blocked)))
        candidates = ((),) if blocked is not None else handoff.maps
        values = ProjectedModel(FixedValues(solver))
        for sites in candidates:
            tested, cpu = awake(), process_time()
            if tested >= deadline:
                return "TIME_CAP"
            choices = [] if blocked is not None else list(zip(handoff.letters, sites, strict=True))
            budget, seconds = (float("inf"), deadline-tested) if blocked is not None else (2_000_000, 60)
            query_end = min(deadline, tested+seconds)
            before = solver.accum_stats()["conflicts"]
            data["active_query"] = dict(choices=choices, deadline_awake_seconds=query_end-start)
            publish(data)
            found, _ = engine.query(choices, query_end, budget, lambda: None)
            outcome = "SAT" if found is True else "UNSAT" if found is False else "UNKNOWN"
            row = dict(choices=choices, outcome=outcome, awake_seconds=awake()-tested,
                       cpu_seconds=process_time()-cpu, conflicts=solver.accum_stats()["conflicts"]-before,
                       peak_rss_bytes=peak_rss())
            data.pop("active_query")
            data["checks"].append(row)
            if found:
                readers = [next(site for site, lit in enumerate(allowed) if lit in values)
                           for allowed in engine.pool.reader]
                if blocked is not None:
                    assert readers != blocked
                data["certificate"] = engine.certificate(readers)
                return "SAT"
            if len(data["checks"]) < 8 or len(data["checks"]) % 100 == 0:
                publish(data)
        return "UNKNOWN" if any(row["outcome"] == "UNKNOWN" for row in data["checks"]) else "UNSAT"


def work(mode, path, output, start, cap, extra):
    deadline = start+cap-.35

    def publish(fields):
        write(output, fields | dict(awake_seconds=awake()-start, cpu_seconds=process_time(),
                                    peak_rss_bytes=peak_rss()))

    data = dict(status="RUNNING", curve=[], checks=[])
    try:
        if mode == "toys":
            from pr1597_toys import check_toys
            publish(check_toys(deadline))
            return
        packet = read(path)
        if mode == "supplied":
            publish(supplied_control(packet, read(extra), deadline, publish))
            return
        if mode == "blocked":
            data["status"] = certify(packet, start, deadline, publish, data, blocked=read(extra)["readers"])
        else:
            assert mode == "pipeline"
            prefix_status, handoff = prefixes(packet, start, deadline, publish, data)
            data["prefix_status"] = prefix_status
            publish(data)
            status = certify(packet, start, deadline, publish, data, handoff=handoff)
            data["status"] = status
            if status == "SAT":
                data["handoff_depth"] = handoff.k
    except SoundnessAlarm as error:
        data.update(status="PREFIX-UNSOUND", error=str(error))
    publish(data)
