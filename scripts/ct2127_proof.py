"""Checked all-size and fixed-size proof slices for synthetic Separator cribs."""

import asyncio
import os
import resource
import shutil
import signal
import subprocess
from itertools import combinations
from math import floor
from time import process_time

from cm1959_model import Contradiction
from cp2106_engine import verify_key
from cp2106_model import Formula
from ct2127_common import SIZES, WORK, awake, check, pin, write
from ec2122_engine import measured_task
from jc1962_model import crib_geometry, crib_sites
from wp2110_engine import NoSolver, sat_model
from wp2110_model import CribTransport
from ws1993_model import move_domains

BUILD = WORK / "build"
TRACE_CAP = 432 << 20
MEMORY_CAP = 5 << 30
MARGIN = 3
POLL = .20


class Capped(Exception):
    pass


class RangeFormula(Formula):
    def __init__(self, stream, n, width):
        self.n = n
        self.width = width
        self.range_counts = 0
        super().__init__(NoSolver(), stream)

    def count(self, literals, bound, *, exact=False):
        if exact and len(literals) == self.n and all(lit < 0 for lit in literals):
            low, high = self.width
            assert bound == high and self.range_counts == 0
            self.range_counts += 1
            if low != high:
                super().count(literals, high)
                super().count([-v for v in literals], self.n - low)
                return
        super().count(literals, bound, exact=exact)


class CribBounds(CribTransport):
    """Channel known common-deck offsets and derived move domains explicitly."""

    def __init__(self, case, formula, deadline, width):
        super().__init__(case, formula, deadline)
        if self.clash:
            return
        f, n = self.f, self.n
        boards, edges = crib_geometry([(parent, glyph) for parent, glyph, _ in self.nodes],
                                      self.labels, self.space)
        for observations in boards.values():
            for (a, x, g), (b, y, h) in combinations(observations, 2):
                if a == b or x == y:
                    continue
                for p, left in enumerate(self.sites[a]):
                    right = self.sites[b][(p + x - y) % n]
                    f.add([-left, right] if g == h else [-left, -right])
                    if g == h:
                        f.add([left, -right])
            self.check()
        try:
            allowed, _, _, fixed = crib_sites(dict(case, space_site=0), boards)
        except Contradiction:
            return
        for a, row in self.sites.items():
            for p, lit in enumerate(row):
                if p not in allowed[a]:
                    f.add([-lit])
        for p, glyph in fixed[-1].items():
            f.add([self.reset[glyph][p]])
        try:
            moves = move_domains(n, *width, fixed, edges)
        except Contradiction:
            # A native proof of the underlying clauses is still required.
            return
        for destination, sources in enumerate(moves):
            for source in range(n):
                if source not in sources:
                    f.add([-self.forward[source][destination]])
            self.check()


class Timeline:
    def __init__(self, cpu_cap, deadline):
        self.spent = 0.0
        self.limit = cpu_cap
        self.deadline = deadline

    def guard(self, stage, active=0):
        if self.spent + active >= self.limit:
            raise Capped(stage + "_CPU_CAP")
        if awake() >= self.deadline:
            raise Capped(stage + "_AWAKE_CAP")

    def slice(self, limit):
        return Timeline(min(limit, self.limit - self.spent), self.deadline)


def reap(child, options):
    pid, status, usage = os.wait4(child.pid, options)
    if pid:
        child.returncode = os.waitstatus_to_exitcode(status)
        return usage.ru_utime + usage.ru_stime
    return None


async def native(command, log, timeline, name):
    check(timeline.deadline)
    timeline.guard(name)

    hard_cpu = floor(timeline.limit - timeline.spent)
    if hard_cpu < 1:
        raise Capped(name + "_CPU_CAP")

    def restrict_size():
        resource.setrlimit(resource.RLIMIT_CPU, (hard_cpu, hard_cpu))
        resource.setrlimit(resource.RLIMIT_FSIZE, (TRACE_CAP, TRACE_CAP))

    with log.open("wb") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, preexec_fn=restrict_size)
        peak = 0
        try:
            while (used := reap(child, os.WNOHANG)) is None:
                rss, nanos, threads = measured_task(child.pid)
                peak = max(peak, rss)
                if peak >= MEMORY_CAP or threads > 1:
                    raise Capped(name + "_RESOURCE_CAP")
                timeline.guard(name, (nanos or 0) / 1e9)
                if shutil.disk_usage(log.parent).free < 6 << 30:
                    raise Capped(name + "_DISK_FLOOR")
                await asyncio.sleep(POLL)
            timeline.spent += used
            timeline.guard(name)
        finally:
            if child.returncode is None:
                try:
                    child.kill()
                except ProcessLookupError:
                    pass
                timeline.spent += reap(child, 0)
    if child.returncode == -signal.SIGXCPU or child.returncode == -signal.SIGKILL and used >= hard_cpu - .5:
        raise Capped(name + "_CPU_CAP")
    if child.returncode in (-signal.SIGXFSZ, 128 + signal.SIGXFSZ):
        raise Capped(name + "_TRACE_CAP")
    return child.returncode, peak


def exact_size(witness):
    return sum(a != b for a, b in enumerate(witness["separator_row"]))


def clipped(case, horizon):
    return dict(case, ciphertext=[row[:horizon] for row in case["ciphertext"]])


async def prove(case, width, horizon, directory, timeline, strengthen=True):
    """Check every accepted UNSAT with forward LRAT on the exact emitted CNF."""
    directory.mkdir(parents=True, exist_ok=True)
    tested = dict(clipped(case, horizon), width=width[1])
    formula = directory / "formula.cnf"
    trace = directory / "refutation.lrat"
    search_log = directory / "search.log"
    check_log = directory / "check.log"
    row = dict(status="OPEN", horizon=horizon, sizes=list(range(width[0], width[1] + 1)),
               cap_cpu_s=timeline.limit, rounds=[], extra_anchors=[])
    try:
        while True:
            timeline.guard("BUILD")
            start = process_time()
            audit = {}
            row["rounds"].append(audit)
            try:
                with formula.open("w", buffering=1 << 20) as stream:
                    f = RangeFormula(stream, tested["n"], width)
                    guard = lambda: timeline.guard("BUILD", process_time() - start)
                    model = CribBounds(tested, f, guard, width) if strengthen else CribTransport(tested, f, guard)
                    assert f.range_counts == int(not model.clash)
                    for index in row["extra_anchors"]:
                        model.refine(index)
                        guard()
                    f.finish()
                    audit.update(model.shape())
            finally:
                audit["build_cpu_s"] = process_time() - start
                timeline.spent += audit["build_cpu_s"]

            before = timeline.spent
            try:
                code, audit["search_peak_rss"] = await native(
                    [BUILD / "cadical", "--lrat", "--binary", "--seed=0", formula, trace],
                    search_log, timeline, "SEARCH")
            finally:
                audit["search_cpu_s"] = timeline.spent - before
                if trace.exists():
                    audit["trace_bytes"] = trace.stat().st_size
            audit["native_exit"] = code
            if code == 10:
                start = process_time()
                try:
                    witness, extra = model.inspect(sat_model(search_log))
                    if witness is not None:
                        size = exact_size(witness)
                        assert width[0] <= size <= width[1] and verify_key(dict(tested, width=size), witness)
                        path = directory / "witness.json"
                        write(path, witness)
                        row.update(status="PREFIX_KEY" if tested["ciphertext"] != case["ciphertext"] else "FULL_KEY",
                                   witness=pin(path), witness_size=size)
                        break
                    assert extra and not set(extra).intersection(row["extra_anchors"])
                    row["extra_anchors"].extend(extra)
                finally:
                    timeline.spent += process_time() - start
                    trace.unlink(missing_ok=True)
                continue
            if code != 20:
                raise RuntimeError(f"CaDiCaL exit {code}: {search_log}")
            before = timeline.spent
            try:
                code, audit["check_peak_rss"] = await native(
                    [BUILD / "lrat-trim", "--forward", formula, trace], check_log, timeline, "CHECK")
            finally:
                audit["check_cpu_s"] = timeline.spent - before
            start = process_time()
            try:
                checker_lines = check_log.read_text().splitlines()
                assert code in (0, 20) and "s VERIFIED" in checker_lines, check_log
                certificate = dict(cnf=pin(formula), lrat=pin(trace), checker_log=pin(check_log),
                                   checker_verdict="s VERIFIED")
            finally:
                timeline.spent += process_time() - start
            timeline.guard("RECEIPT")
            row.update(status="KEYLESS", certificate=certificate)
            break
    except Capped as error:
        row["reason"] = str(error)
    finally:
        row["cpu_s"] = round(timeline.spent, 6)
        write(directory / "receipt.json", row)
        formula.unlink(missing_ok=True)
        trace.unlink(missing_ok=True)
        search_log.unlink(missing_ok=True)
    return row


HORIZONS = ((42, 18), (68, 37), (None, 86))
FIXED = 16


def valid_full_key(case, witness, sizes=SIZES):
    """Accept a prefix key only if its physical continuation covers all bodies."""
    from cp2106_engine import inverse_encrypt

    size = exact_size(witness)
    if size not in sizes:
        return None
    reset, pull, sites = (witness[k] for k in ("q", "separator_row", "sites"))
    labels = {p: a for a, p in enumerate(sites)}
    full = []
    for body in case["ciphertext"]:
        deck = reset
        text = []
        for glyph in body:
            label = labels.get(deck.index(glyph))
            if label is None:
                return None
            text.append(label)
            advanced = deck[1:] + deck[:1]
            deck = [advanced[p] for p in pull] if label == len(sites) - 1 else advanced
        full.append(text)
    grown = dict(witness, plaintext=full)
    assert verify_key(dict(case, width=size), grown)
    assert inverse_encrypt(full, reset, pull, sites) == case["ciphertext"]
    return grown
