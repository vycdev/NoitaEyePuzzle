"""Bounded exact bank catalogs, split decisions, and replay accounting."""

from array import array
import ctypes as C
from hashlib import file_digest
import json
from os import environ
from pathlib import Path
import resource
import subprocess
import time

from packets import HOLD, PARTITION, ROOT, WORK, require, verify_witness
from independent import release_demands
from physical import demand_inverse, demand_literal
from native_patch import render

SOURCE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W396"
RESULTS = ROOT / "results/work/W396"
BANK_FIELDS = ("nodes", "proof_records", "hall_records", "banks", "explicit_leaves")
JOIN_FIELDS = ("left_banks", "right_banks", "left_groups", "right_groups", "union_group_pairs",
               "union_bank_pairs", "full_group_pairs", "full_bank_pairs", "tree_nodes",
               "winning_left_support", "winning_right_support")
WORD = C.c_uint64
WORDS = C.POINTER(WORD)
INT = C.c_int
INTS = C.POINTER(INT)
PATH = C.c_char_p
SECONDS = C.c_double


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def sha(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def save(path, data):
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")
    pending.replace(path)


def words(ticks, period):
    return (WORD * len(ticks))(*(sum(1 << r for r in {t % period for t in values})
                                 for _, values in sorted(ticks.items())))


def demands(wire, cross=None, hold=HOLD, size=83):
    cross = wire if cross is None else cross
    primary, traces, bad = demand_literal(wire, "clock", hold, size)
    inverse, second_trace, second_bad = demand_inverse(cross, "clock", hold, size)
    release = release_demands(cross, "clock", hold, size)
    require(not bad and not second_bad and traces == second_trace and primary == inverse == release,
            "Three stationary demand routes disagree")
    return primary, release, traces


class Budget:
    def __init__(self, total_search, total_replay):
        self.maximum = {"search": total_search, "replay": total_replay}
        self.spent = dict.fromkeys(self.maximum, 0.0)
        self.preparation = 0.0

    def allocate(self, search, replay):
        self.ceilings = {name: min(self.maximum[name], self.spent[name] + limit)
                         for name, limit in (("search", search), ("replay", replay))}

    def remaining(self, mode):
        return self.ceilings[mode] - self.spent[mode] - 0.1

    def invoke(self, mode, action, *args):
        allowance = self.remaining(mode)
        if allowance < 0.05:
            return None, 0.0
        start = cpu()
        result = action(*args, allowance)
        used = cpu() - start
        self.spent[mode] += used
        return result, used

    def measure(self, mode, action, *args):
        start = cpu()
        result = action(*args)
        self.spent[mode] += cpu() - start
        return result


class Native:
    def __init__(self, library):
        self.lib = C.CDLL(str(library))
        self.lib.enumerate_banks.argtypes = [INT, INT, INT, WORDS, PATH, SECONDS, WORDS]
        self.lib.replay_banks.argtypes = [INT, INT, INT, WORDS, PATH, PATH, INT, SECONDS, WORDS]
        self.lib.join_banks_with_short.argtypes = [INT, INT, INT, INT, INT, WORDS, WORDS, PATH, PATH,
                                                 INT, SECONDS, WORDS, INTS, INT, WORDS]
        self.lib.scan_complements.argtypes = [PATH, PATH, SECONDS, WORDS, WORDS, WORDS]
        self.lib.measure_cardinalities.argtypes = [PATH, PATH, WORDS, WORDS, SECONDS, WORDS, WORDS]

    @classmethod
    def compile(cls):
        path = BULK / "w396.dylib"
        native = render(WORK, BULK)
        prior = WORK / "W375"
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                        str(native), *(str(prior / f"{name}.cpp") for name in
                                       ("banks", "complement", "cardinality")), "-o", str(path)],
                       check=True, env={**environ, "TMPDIR": str(BULK)})
        return cls(path)

    def enumerate(self, ticks, period, cap, proof, seconds):
        stats = (WORD * len(BANK_FIELDS))()
        status = self.lib.enumerate_banks(period, len(ticks), period - cap, words(ticks, period),
                                          bytes(proof), seconds, stats)
        require(status in (0, -1), f"Bank generator failed ({period=}, {cap=}, {status=})")
        return status, dict(zip(BANK_FIELDS, stats, strict=True))

    def replay(self, ticks, period, cap, proof, bank, seconds):
        stats = (WORD * len(BANK_FIELDS))()
        status = self.lib.replay_banks(period, len(ticks), period - cap, words(ticks, period),
                                       bytes(proof), bytes(bank), 1, seconds, stats)
        require(status in (0, -1), f"Bank certificate replay failed ({period=}, {cap=}, {status=})")
        return status, dict(zip(BANK_FIELDS, stats, strict=True))

    def join(self, ticks, p, q, caps, paths, singles, audit, seconds):
        stats = (WORD * len(JOIN_FIELDS))()
        assignment = (INT * (p + q + 2 * singles))()
        status = self.lib.join_banks_with_short(p, q, len(ticks), *caps, words(ticks, p), words(ticks, q),
                                                 *map(bytes, paths), int(audit), seconds, stats,
                                                 assignment, singles, words(ticks, 2))
        require(status in (0, 1, -1), f"Join failed ({caps=}, {singles=}, {audit=}, {status=})")
        labels = sorted(ticks)
        match = [labels[index] for index in assignment] if status == 1 else None
        return status, dict(zip(JOIN_FIELDS, stats, strict=True)), match

    def complement(self, paths, seconds):
        groups, banks, totals = (WORD * 83)(), (WORD * 83)(), (WORD * 3)()
        status = self.lib.scan_complements(*map(bytes, paths), seconds, groups, banks, totals)
        require(status in (0, -1), "Independent complement scan failed")
        return status, list(groups), list(banks), list(totals)

    def cardinality(self, ticks, paths, seconds):
        hist, counts = (WORD * 73)(), (WORD * 7)()
        status = self.lib.measure_cardinalities(*map(bytes, paths), words(ticks, 35), words(ticks, 37),
                                                seconds, hist, counts)
        require(status in (0, -1), "Independent cardinality scan failed")
        return status, list(hist), list(counts)


def caps_at(target, p, q, shorts, singles):
    total = target - (2 * shorts - singles)
    possible = [(a, total - a) for a in range(p + 1) if 0 <= total - a <= q]
    return sorted(possible, key=lambda caps: (abs((p + q) * caps[0] - p * total), caps[0]))


def full_bank(path, period, nlabels):
    labels = (1 << nlabels) - 1
    with path.open("wb") as handle:
        array("Q", ((1 << period) - 1, labels & ((1 << 64) - 1), labels >> 64)).tofile(handle)


class Decision:
    def __init__(self, native, budget, directory, wire, cross=None, hold=HOLD, partition=PARTITION):
        self.native = native
        self.budget = budget
        self.directory = directory
        directory.mkdir(exist_ok=True)
        self.wire = wire
        self.hold = hold
        self.partition = partition
        self.p, self.q = partition[-2:]
        self.shorts = len(partition) - 2
        self.ticks, self.cross, self.traces = demands(wire, cross, hold, sum(partition) + 1)
        require(all(self.ticks.values()), "Complete split menu requires exercised stationary origins")
        self.singles = min(self.shorts, *(sum({t % 2 for t in row} == {parity}
                                               for row in self.ticks.values()) for parity in (0, 1)))
        self.catalogs = {}
        self.joins = {}

    def bank(self, period, cap):
        return self.directory / f"p{period}_{cap}.banks"

    def proof(self, period, cap):
        return self.directory / f"p{period}_{cap}.proof"

    def catalog(self, period, cap):
        key = f"{period}/{cap}"
        if key in self.catalogs and self.catalogs[key].get("replay_status") == 0:
            return self.catalogs[key]
        proof, bank = self.proof(period, cap), self.bank(period, cap)
        if period == cap:
            full_bank(bank, period, len(self.ticks))
            detail = {"producer_status": 0, "replay_status": 0, "replay_counts": {"banks": 1},
                      "bank_sha256": self.budget.measure("replay", sha, bank)}
            self.catalogs[key] = detail
            return detail
        detail = self.catalogs.get(key, {})
        if detail.get("producer_status") != 0:
            produced, used = self.budget.invoke("search", self.native.enumerate,
                                                self.ticks, period, cap, proof)
            if produced is None:
                return detail
            status, counts = produced
            detail = dict(producer_status=status, producer_counts=counts, search_cpu_seconds=used,
                          proof_bytes=proof.stat().st_size)
            self.catalogs[key] = detail
            if status != 0:
                return detail
        audited, used = self.budget.invoke("replay", self.native.replay, self.cross, period, cap, proof, bank)
        if audited is not None:
            status, counts = audited
            detail.update(replay_status=status, replay_counts=counts, replay_cpu_seconds=used)
            if status == 0:
                require(all(counts[name] == detail["producer_counts"][name] for name in BANK_FIELDS[1:]),
                        "Producer and replay proof counts differ")
                detail["proof_sha256"] = self.budget.measure("replay", sha, proof)
                detail["bank_sha256"] = self.budget.measure("replay", sha, bank)
                proof.unlink()
        return detail

    def marginal_floor(self, period):
        proven = [int(key.split("/")[1]) + 1 for key, row in self.catalogs.items()
                  if int(key.split("/")[0]) == period and row.get("replay_status") == 0
                  and row["replay_counts"]["banks"] == 0]
        return max(proven, default=1)

    def split(self, caps, singles):
        a, b = caps
        key = f"{a}/{b}/{singles}"
        old = self.joins.get(key, {})
        if old.get("status") in ("FEASIBLE", "EXCLUDED"):
            return old
        if a < self.marginal_floor(self.p) or b < self.marginal_floor(self.q):
            row = {"status": "EXCLUDED", "reason": "marginal", "floors": [self.marginal_floor(self.p),
                                                                              self.marginal_floor(self.q)]}
            self.joins[key] = row
            return row
        for period, cap in ((self.p, a), (self.q, b)):
            detail = self.catalog(period, cap)
            if detail.get("replay_status") != 0:
                return {"status": "UNKNOWN", "reason": f"catalog {period}/{cap}"}
            if detail["replay_counts"]["banks"] == 0:
                row = {"status": "EXCLUDED", "reason": "marginal", "empty": [period, cap]}
                self.joins[key] = row
                return row
        paths = self.bank(self.p, a), self.bank(self.q, b)
        primary, used = self.budget.invoke("search", self.native.join,
                                           self.ticks, self.p, self.q, caps, paths, singles, False)
        if primary is None:
            return {"status": "UNKNOWN", "reason": "join search budget"}
        status, counts, match = primary
        row = dict(status="UNKNOWN", primary_status=status, search_counts=counts, search_cpu_seconds=used)
        self.joins[key] = row
        if status == 1:
            p, q = self.p, self.q
            require(len(set(match)) == p + q + 2 * singles, "Origin match reused a label")
            spare = sorted(set(self.ticks) - set(match))
            short = match[p + q:] + spare
            cycles = [short[i:i + 2] for i in range(0, len(short), 2)] + [match[:p], match[p:p + q]]
            cap = sum(caps) + 2 * self.shorts - singles
            witness = self.budget.measure("replay", verify_witness, self.wire, self.traces,
                                          cycles, "clock", self.hold, cap)
            require(all(n <= width for n, width in zip(witness["sites_by_cycle"][-2:], caps, strict=True)),
                    "Physical long banks disagree")
            require(witness["sites_by_cycle"][:singles] == (1,) * singles,
                    "Physical one-site short banks disagree")
            row.update(status="FEASIBLE", witness=witness)
        elif status == 0:
            audited, used = self.budget.invoke("replay", self.native.join,
                                               self.cross, self.p, self.q, caps, paths, singles, True)
            if audited is not None:
                checked, verify, _ = audited
                row.update(replay_status=checked, replay_counts=verify, replay_cpu_seconds=used)
                if checked == 0:
                    require(verify == counts, "Independent join coverage differs")
                    row["status"] = "EXCLUDED"
                else:
                    require(checked == -1, "Independent join found a missed witness")
        return row

    def decide(self, target):
        rows = []
        full = []
        for singles in range(self.shorts + 1):
            caps = caps_at(target, self.p, self.q, self.shorts, singles)
            full.extend((a, b, singles) for a, b in caps)
        for a, b, singles in full:
            split = [a, b, singles]
            row = ({"status": "EXCLUDED", "reason": "short parity"} if singles > self.singles
                   else self.split((a, b), singles))
            rows.append(dict(split=split, **row))
            if row["status"] == "FEASIBLE":
                return {"status": "FEASIBLE", "target": target, "rows": rows, "menu_size": len(full),
                        "witness": row["witness"]}
        status = "EXCLUDED" if all(row["status"] == "EXCLUDED" for row in rows) else "UNKNOWN"
        return {"status": status, "target": target, "rows": rows, "menu_size": len(full)}
