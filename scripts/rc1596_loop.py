"""Propose injective sites, check whole-text W4 witnesses, and learn reader clauses."""
from collections import deque
import random
from statistics import median
from time import process_time

from cg1426_pool import ProjectedModel
from fm1577_common import awake, read, replay, write
from lf1591_paths import return_path_pool
from lf1591_worker import make_solver
from pysat.solvers import Cadical300
from rf1594_domains import anchor_letter, r0
from sc1409_sat import FixedValues

SEED = 1596007
LIMITS = ((90, 240_000), (180, 480_000), (360, 960_000))
PILOT_TIME = 600
PILOT_REFUTATIONS = 20
MASTER_BUDGET = 30_000


class SoundnessAlarm(Exception):
    """A claimed exact W4 witness or proof disagreed with an independent check."""


class Master:
    def __init__(self, solver, cards, alphabet, anchor):
        self.solver = solver
        self.reader = [[1+letter*cards+site for site in range(cards)] for letter in range(alphabet)]
        for row in self.reader:
            solver.add_clause(row)
        for group in [*self.reader, *zip(*self.reader, strict=True)]:
            for i, left in enumerate(group):
                for right in group[i+1:]:
                    solver.add_clause([-left, -right])
        solver.add_clause([self.reader[anchor][0]])
        # Seeded preferences choose sites without a layout family or key data.
        sites = list(range(1, cards))
        random.Random(SEED).shuffle(sites)
        sites.insert(anchor, 0)
        solver.set_phases([lit if site == sites[letter] else -lit
                           for letter, row in enumerate(self.reader) for site, lit in enumerate(row)])

    def block(self, choices):
        self.solver.add_clause([-self.reader[letter][site] for letter, site in choices])

    def propose(self):
        self.solver.conf_budget(MASTER_BUDGET)
        self.solver.dec_budget(MASTER_BUDGET)
        found = self.solver.solve_limited()
        if found is not True:
            return found, None
        values = set(self.solver.get_model())
        return True, tuple(next(site for site, lit in enumerate(row) if lit in values)
                           for row in self.reader)


def stats_delta(solver, before):
    return {key: value-before[key] for key, value in solver.accum_stats().items()}


class Checker:
    def __init__(self, solver, packet):
        self.solver = solver
        self.packet = packet
        self.pool = return_path_pool(solver, packet)
        r0(self.pool, packet)
        self.solver.set_phases(self.pool.formula.phases)
        self.values = ProjectedModel(FixedValues(solver))
        self.decisions_per_chunk = max(12_000, 2*self.pool.formula.variables)
        counts = [0] * packet["a"]
        for body in packet["crib"]:
            for letter in body:
                counts[letter] += 1
        self.order = sorted(range(packet["a"]), key=lambda letter: (-counts[letter], letter))
        self.root_ok, _ = solver.propagate()

    def query(self, choices, deadline, budget, progress):
        assumptions = {self.pool.reader[letter][site]: (letter, site) for letter, site in choices}
        baseline = self.solver.accum_stats()["conflicts"]
        while awake() < deadline:
            remaining = budget - (self.solver.accum_stats()["conflicts"] - baseline)
            if remaining <= 0:
                break
            self.solver.conf_budget(min(1_000, remaining))
            self.solver.dec_budget(self.decisions_per_chunk)
            result = self.solver.solve_limited(assumptions=list(assumptions))
            if result is False:
                # Read immediately: the next native call replaces failed assumptions.
                literals = self.solver.get_core() or []
                if not set(literals) <= assumptions.keys():
                    raise SoundnessAlarm("Failed assumptions are outside the input query")
                failed = set(literals)
                return False, tuple(choice for lit, choice in assumptions.items() if lit in failed)
            if result is True:
                return True, None
            progress()
        return None, None

    def shrink(self, core, deadline, progress):
        trials = 0
        # Drop less frequent letters first. Only a fresh UNSAT permits a deletion.
        for choice in reversed(core):
            if awake() >= deadline:
                break
            if choice not in core:
                continue
            trials += 1
            trial = [entry for entry in core if entry != choice]
            result, smaller = self.query(trial, min(deadline, awake()+.25), 1_200, progress)
            if result is False:
                core = smaller
        return core, trials

    def certificate(self, readers):
        try:
            key = self.pool.extract(self.values)
            assert key["readers"] == list(readers) and key["readers"][self.order[0]] == 0
            assert replay(self.packet | {"sites": key["readers"]}, key, "W4") == len(self.packet["crib"])
        except (AssertionError, StopIteration, ValueError, IndexError) as error:
            raise SoundnessAlarm(f"Whole-text certificate failed replay: {error!r}") from error
        return key


def power(rows, reason, elapsed):
    checked = [row for row in rows if row["attempt"] == 1]
    refutations = [row for row in rows if row["outcome"] == "UNSAT"]
    size = median(row["core_size"] for row in refutations) if refutations else None
    seconds = median(row["checker_awake_seconds"] for row in checked) if checked else None
    return dict(trigger=reason, elapsed_awake_seconds=elapsed, refutations=len(refutations),
                completed_proposals=len(checked), median_shrunk_core_size=size,
                median_checker_awake_seconds=seconds,
                stop=(size is not None and size > 12) or (seconds is not None and seconds > 60))


def reader_search(packet, started, deadline, publish, *, pilot=False, enumerate_maps=False, previous=None):
    """Return certificates and learned reader clauses. Unresolved maps carry no proof."""
    with make_solver("space-efficient") as native, Cadical300() as proposals:
        checker = Checker(native, packet)
        anchor = anchor_letter(packet)
        master = Master(proposals, packet["n"], packet["a"], anchor)
        assert checker.order[0] == anchor
        rows, cores, certificates = [], [], []
        pending = deque()
        unresolved = set()
        active, power_check = None, None
        built = awake()-started
        saved = -float("inf")
        pilot_at = started + PILOT_TIME
        fresh_since_retry = 0
        master_unknown = 0
        if previous:
            blocked = tuple(previous["readers"])
            assert len(blocked) == packet["a"] and blocked[anchor] == 0
            master.block(tuple(enumerate(blocked)))
            carried = [tuple(map(tuple, entry)) for entry in previous["cores"]]
            for core in carried:
                master.block(core)
        else:
            blocked, carried = None, []

        def snapshot(status="RUNNING"):
            nonlocal saved
            saved = awake()
            live = None if active is None else active | {
                "awake_seconds_so_far": saved-started_call,
                "cpu_seconds_so_far": process_time()-cpu_start,
                "conflicts_so_far": native.accum_stats()["conflicts"]-before["conflicts"],
            }
            state = dict(status=status, awake_seconds=saved-started, build_and_root_seconds=built,
                         formula=checker.pool.formula.counts(), topology=dict(checker.pool.topology),
                         sat=native.accum_stats(), proposals=rows, learned_cores=cores,
                         certificates=certificates, pending_unresolved=len(unresolved),
                         carried_blocks=len(carried), blocked_reader_map=blocked, power_check=power_check,
                         active_proposal=live, master_unresolved_calls=master_unknown,
                         blocks_per_awake_minute=60*len(cores)/max(saved-started, 1e-9))
            publish(state)
            return state

        def progress():
            if awake()-saved >= 3:
                snapshot()

        def ruled_out(sites):
            return any(all(sites[letter] == site for letter, site in core) for core in carried) or any(
                all(sites[letter] == site for letter, site in row["learned"]) for row in cores)

        def retry():
            while pending:
                sites, attempt = pending.popleft()
                if ruled_out(sites):
                    unresolved.discard(sites)
                else:
                    return sites, attempt
            return None, 0

        def check_power():
            nonlocal power_check
            if pilot and power_check is None:
                refutations = len(cores)
                if refutations >= PILOT_REFUTATIONS or awake() >= pilot_at-.10:
                    reason = "20-refutations" if refutations >= PILOT_REFUTATIONS else "600-seconds"
                    power_check = power(rows, reason, awake()-started)
                    return power_check["stop"]
            return False

        if not checker.root_ok:
            master.block(())
            cores.append(dict(source="root", raw=(), learned=()))
            return snapshot("UNSAT_ROOT")

        snapshot()
        while awake() < deadline:
            if check_power():
                return snapshot("CORE-CAPS")
            sites, attempt = (None, 0)
            if fresh_since_retry >= 5:
                sites, attempt = retry()
                fresh_since_retry = 0
            if sites is None:
                proposed, sites = master.propose()
                if proposed is False:
                    sites, attempt = retry()
                    if sites is None:
                        unresolved = {item for item in unresolved if not ruled_out(item)}
                        return snapshot("EXHAUSTED_WITH_UNRESOLVED" if unresolved else "EXHAUSTED")
                elif proposed is None:
                    master_unknown += 1
                    progress()
                    continue
                else:
                    attempt = 1
                    fresh_since_retry += 1

            seconds, budget = LIMITS[attempt-1]
            choices = tuple((letter, sites[letter]) for letter in checker.order if letter != anchor)
            before = native.accum_stats()
            started_call, cpu_start = awake(), process_time()
            end = min(deadline, started_call+seconds)
            if pilot and power_check is None:
                end = min(end, pilot_at-.05)
            active = dict(index=len(rows)+1, attempt=attempt, readers=sites,
                          started_awake_offset=started_call-started, initial_conflicts=before["conflicts"])
            snapshot()
            result, raw = checker.query(choices, end, budget, progress)
            checker_seconds, checker_cpu = awake()-started_call, process_time()-cpu_start
            checker_stats = stats_delta(native, before)
            row = dict(**active, checker_awake_seconds=checker_seconds, checker_cpu_seconds=checker_cpu,
                       checker_conflicts=checker_stats["conflicts"], core_size_raw=None, core_size=None)
            if result is False:
                shrink_start, shrink_cpu = awake(), process_time()
                smaller, trials = checker.shrink(raw, min(end, shrink_start+3), progress)
                row.update(outcome="UNSAT", core_size_raw=len(raw), core_size=len(smaller),
                           shrink_trials=trials, shrink_awake_seconds=awake()-shrink_start,
                           shrink_cpu_seconds=process_time()-shrink_cpu,
                           shrink_conflicts=stats_delta(native, before)["conflicts"]-checker_stats["conflicts"])
                cores.append(dict(source=row["index"], raw=raw, learned=smaller))
                master.block(smaller)
                unresolved.discard(sites)
            elif result is True:
                row["outcome"] = "SAT"
                key = checker.certificate(sites)
                if sites == blocked or any(sites == tuple(cert["readers"]) for cert in certificates):
                    raise SoundnessAlarm("The master returned an enumerated or explicitly blocked map")
                certificates.append(key)
                unresolved.discard(sites)
                master.block(tuple(enumerate(sites)))
            else:
                row["outcome"] = "UNRESOLVED"
                if attempt == 1:
                    master.block(tuple(enumerate(sites)))
                unresolved.add(sites)
                if attempt < len(LIMITS):
                    pending.append((sites, attempt+1))
            rows.append(row)
            active = None
            if certificates and not enumerate_maps:
                return snapshot("SAT")
            if result is False and not smaller:
                return snapshot("UNSAT_FREE")
            if check_power():
                return snapshot("CORE-CAPS")
            snapshot()
        return snapshot("TIME_CAP")


def search(mode, packet, output, start, cap, previous):
    try:
        result = reader_search(packet, start, start+cap-.4, lambda row: write(output, row),
                               pilot=mode == "pilot", previous=previous)
        if mode == "shuffle" and result["certificates"]:
            raise SoundnessAlarm("A suffix shuffle yielded an exact certificate")
    except SoundnessAlarm as error:
        state = read(output) if output.exists() else {}
        write(output, state | {"status": "SOUNDNESS_ALARM", "alarm": str(error)})
