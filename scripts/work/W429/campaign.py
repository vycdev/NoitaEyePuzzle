"""Continue only the W396 primary synthetic controls at the archived threshold."""

from array import array
from collections import Counter
import ctypes as C
from itertools import chain
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "scripts/work"
BULK = ROOT / "generated/work_W429"
RESULTS = ROOT / "results/work/W429"
sys.path.insert(0, str(WORK / "W396"))

from engine import (INT, INTS, PATH, SECONDS, WORD, WORDS, Native, caps_at, cpu,
                    demands, full_bank, save, sha, utc, words)
from packets import HOLD, PARTITION, fresh_packets, hex_digest, require, verify_witness
from physical import demand_inverse, emit, invert_physical, sites_used

THRESHOLD = 60
MAX_SEARCH = 3000
MAX_AUDIT = 900
SLICE = 180
PRIOR = ROOT / "results/work/W396/fresh.json"
ACTIVE = ("row_1", "euler_3", "euler_4", "euler_5", "euler_6", "euler_7", "euler_8",
          "row_3", "row_4", "row_5", "row_6", "row_7")
INHERITED = ("euler_1", "euler_2", "row_2", "row_8")
JOIN_FIELDS = ("left_banks", "right_banks", "closed", "nodes", "pool_pairs", "exact_pairs",
               "hall_calls", "duplicate_pairs", "support_p", "support_q")


class Library(Native):
    def __init__(self):
        path = BULK / "w429.dylib"
        self.lib = C.CDLL(str(path))
        self.lib.enumerate_banks.argtypes = [INT, INT, INT, WORDS, PATH, SECONDS, WORDS]
        self.lib.replay_banks.argtypes = [INT, INT, INT, WORDS, PATH, PATH, INT, SECONDS, WORDS]
        self.lib.join_slice.argtypes = [INT, INT, INT, INT, INT, WORDS, WORDS, WORDS, INT,
                                       PATH, PATH, SECONDS, WORD, WORD, WORDS, INTS]

    def slice(self, ticks, p, q, caps, paths, singles, seconds, closed=0, node_limit=0):
        stats = (WORD * len(JOIN_FIELDS))()
        assignment = (INT * (p + q + 2 * singles))()
        code = self.lib.join_slice(p, q, len(ticks), *caps, words(ticks, p), words(ticks, q),
                                   words(ticks, 2), singles, *map(bytes, paths), seconds, closed,
                                   node_limit, stats, assignment)
        require(code in (0, 1, -1), f"Invalid slice {code} at {caps=}, {closed=}")
        detail = dict(zip(JOIN_FIELDS, stats, strict=True))
        require(detail["closed"] == closed + detail["pool_pairs"] + detail["exact_pairs"],
                "Closed interval differs from accumulated pair counts")
        if code == 0:
            require(detail["closed"] == detail["left_banks"] * detail["right_banks"],
                    "Exhausted join left unvisited banks")
        return code, detail, [sorted(ticks)[i] for i in assignment] if code == 1 else None


class Clock:
    def __init__(self, initial=None):
        self.spent = dict(initial or {"search": 0.0, "audit": 0.0})
        self.limit = {"search": MAX_SEARCH, "audit": MAX_AUDIT}
        self.slice_end = MAX_SEARCH

    def remaining(self, mode):
        ceiling = min(self.limit[mode], self.slice_end) if mode == "search" else self.limit[mode]
        return max(0.0, ceiling - self.spent[mode] - 0.3)

    def measure(self, mode, action, *args, **kwargs):
        start = cpu()
        try:
            return action(*args, **kwargs)
        finally:
            self.spent[mode] += cpu() - start

    def limited(self, mode, action, *args):
        left = self.remaining(mode)
        if left <= 0.05:
            return None
        return self.measure(mode, action, *args, left)


def independent_control(parent, control, arm):
    for original, altered in zip(parent, control, strict=True):
        require(original[0] == altered[0], "Opening changed")
        require(list(map(len, original)) == list(map(len, altered)), "Row lengths changed")
        src = list(chain.from_iterable(original))
        dst = list(chain.from_iterable(altered))
        require(all(a != b for a, b in zip([HOLD, *dst], dst)), "Hold conflict")
        if arm == "euler":
            bridge = len(original[0]) - 1
            transitions = lambda seq: Counter((seq[i], seq[i + 1]) for i in range(bridge, len(seq) - 1))
            require(src[-1] == dst[-1] and transitions(src) == transitions(dst), "Euler matching lost")
        else:
            require(all(sorted(a) == sorted(b) for a, b in zip(original, altered, strict=True)),
                    "Row histogram matching lost")


def packet_replay(old):
    geometry = old["geometry"]
    geometry_path = BULK / "geometry_replay.json"
    save(geometry_path, geometry)
    require(sha(geometry_path) == old["geometry_sha256"], "Archived geometry pin differs")
    cohort = fresh_packets(geometry)
    cohort_path = BULK / "packet_replay.json"
    save(cohort_path, cohort)
    require(sha(cohort_path) == old["packet_sha256"], "Archived full cohort pin differs")
    wires, plants = {}, {}
    for packet in cohort:
        arm, ticket, wire = (packet[key] for key in ("arm", "ticket", "wire"))
        key = f"{arm}_{ticket}"
        archived = old["rows"][key]
        require(hex_digest(wire) == archived["wire_sha256"] and packet["seed"] == archived["seed"]
                and packet["attempts"] == archived["attempts"], "Frozen packet does not replay")
        wires[key] = wire
        if arm == "plant":
            witness = archived["60"]["witness"]
            check_physical(wire, witness["cycle_orders"], witness)
            plants[key] = {"sites": witness["total"], "events": witness["events"],
                           "wire_sha256": archived["wire_sha256"]}
        else:
            independent_control(wires[f"plant_{ticket}"], wire, arm)
    return wires, plants


def check_physical(wire, cycles, witness, hold=HOLD, cap=THRESHOLD):
    tape = invert_physical(wire, cycles, "clock", hold)
    require(tape is not None, "Witness hit the held card")
    support = sites_used(tape, cycles)
    require(list(support) == list(witness["sites_by_cycle"]) and sum(support) == witness["total"] <= cap,
            "Physical support differs")
    require(emit(tape, cycles, "clock", hold) == wire and hex_digest(tape) == witness["selector_sha256"],
            "Full physical emission differs")


class Ticket:
    def __init__(self, key, wire, clock, native, archived=None, record=None,
                 partition=PARTITION, hold=HOLD, directory=BULK):
        self.key = key
        self.wire = wire
        self.clock = clock
        self.native = native
        self.archived = archived or {"catalogs": {}, "60": {"rows": []}}
        self.record = record if record is not None else {"status": "UNKNOWN", "catalogs": {}, "splits": {}}
        self.directory = directory / key
        self.directory.mkdir(exist_ok=True)
        self.hold = hold
        self.p, self.q = partition[-2:]
        self.shorts = len(partition) - 2
        self.ticks, self.cross, self.traces = demands(wire, hold=hold, size=sum(partition) + 1)
        simple, _, bad = demand_inverse(wire, "clock", hold, sum(partition) + 1)
        require(not bad and simple == self.ticks and all(simple.values()), "Empty origin or hold conflict")
        residues = Counter(frozenset(t % 2 for t in values) for values in simple.values())
        self.singles = min(self.shorts, residues[frozenset({0})], residues[frozenset({1})])
        self.record.update(eligible_singles=self.singles, parity_counts={"even_only": residues[frozenset({0})],
                           "odd_only": residues[frozenset({1})], "mixed": residues[frozenset({0, 1})]})

    def bank_path(self, period, cap):
        return self.directory / f"p{period}_{cap}.banks"

    def catalog(self, period, cap):
        key = f"{period}/{cap}"
        detail = self.record["catalogs"].setdefault(key, {})
        bank = self.bank_path(period, cap)
        proof = bank.with_suffix(".proof")
        if detail.get("checked"):
            require(bank.is_file(), f"Missing verified bank file {bank}")
            return detail
        if cap == period:
            full_bank(bank, period, len(self.ticks))
            detail.update(checked=True, banks=1, bank_sha256=sha(bank))
            return detail
        if cap == 0:
            detail.update(checked=True, banks=0, reason="Every origin has a nonempty requirement")
            return detail
        if not detail.get("produced"):
            before = self.clock.spent["search"]
            result = self.clock.limited("search", self.native.enumerate, self.ticks, period, cap, proof)
            if result is None:
                return detail
            code, counts = result
            detail.update(produced=code == 0, last_producer=counts)
            detail["producer_cpu"] = detail.get("producer_cpu", 0) + self.clock.spent["search"] - before
            if code != 0:
                # A producer's incomplete stream alone never authorizes a resumed exclusion.
                return detail
        before = self.clock.spent["audit"]
        result = self.clock.limited("audit", self.native.replay, self.cross, period, cap, proof, bank)
        if result is None:
            return detail
        code, replay = result
        detail["replay_cpu"] = detail.get("replay_cpu", 0) + self.clock.spent["audit"] - before
        if code != 0:
            return detail
        counts = detail["last_producer"]
        require(all(replay[name] == counts[name] for name in counts if name != "nodes"),
                "Bank proof cover and replay differ")
        detail.update(checked=True, banks=replay["banks"], proof_sha256=self.clock.measure("audit", sha, proof),
                      bank_sha256=self.clock.measure("audit", sha, bank), replay=replay)
        prior = self.archived["catalogs"].get(key, {})
        if prior.get("replay_status") == 0:
            require(detail["bank_sha256"] == prior["bank_sha256"] and
                    detail["proof_sha256"] == prior["proof_sha256"], "Inherited bank proof differs")
            detail["archived_match"] = True
        proof.unlink()
        return detail

    def bank_floor(self, period):
        return max((int(key.split("/")[1]) + 1 for key, value in self.record["catalogs"].items()
                    if key.startswith(f"{period}/") and value.get("checked") and not value["banks"]),
                   default=1)

    def witness(self, match, caps, singles):
        p, q = self.p, self.q
        spare = sorted(set(self.ticks) - set(match))
        short = match[p + q:] + spare
        cycles = [short[i:i + 2] for i in range(0, len(short), 2)] + [match[:p], match[p:p + q]]
        cap = sum(caps) + 2 * self.shorts - singles
        witness = verify_witness(self.wire, self.traces, cycles, "clock", self.hold, cap)
        check_physical(self.wire, cycles, witness, self.hold, cap)
        require(all(n <= width for n, width in zip(witness["sites_by_cycle"][-2:], caps, strict=True)) and
                tuple(witness["sites_by_cycle"][:singles]) == (1,) * singles, "Split witness changed")
        return witness

    def split(self, a, b, singles, node_limit=0):
        p, q = self.p, self.q
        key = f"{a}/{b}/{singles}"
        row = self.record["splits"].setdefault(key, {"status": "UNKNOWN"})
        if row["status"] != "UNKNOWN":
            return row
        if singles > self.singles:
            row.update(status="EXCLUDED", reason="short parity")
            return row
        if a < self.bank_floor(p) or b < self.bank_floor(q):
            row.update(status="EXCLUDED", reason="marginal", floors=[self.bank_floor(p), self.bank_floor(q)])
            return row
        for period, cap in ((p, a), (q, b)):
            catalog = self.catalog(period, cap)
            if not catalog.get("checked"):
                row["waiting_for"] = f"{period}/{cap}"
                return row
            if not catalog["banks"]:
                row.update(status="EXCLUDED", reason="marginal", empty=[period, cap])
                return row
        catalogs = self.record["catalogs"]
        pins = [catalogs[f"{period}/{cap}"]["bank_sha256"] for period, cap in ((p, a), (q, b))]
        if "bank_pins" in row:
            require(row["bank_pins"] == pins, "Checkpoint bank catalogs changed")
        row["bank_pins"] = pins
        paths = self.bank_path(p, a), self.bank_path(q, b)
        previous = row.get("closed", 0)
        seconds = self.clock.remaining("search")
        if seconds <= 0.05:
            return row
        before = self.clock.spent["search"]
        code, detail, match = self.clock.measure("search", self.native.slice, self.ticks, p, q, (a, b),
                                                 paths, singles, seconds, previous, node_limit)
        elapsed = self.clock.spent["search"] - before
        row.setdefault("intervals", []).append([previous, detail["closed"], detail["pool_pairs"],
                                                 detail["exact_pairs"], detail["nodes"], elapsed])
        row.update(closed=detail["closed"], pair_total=detail["left_banks"] * detail["right_banks"],
                   hall_calls=row.get("hall_calls", 0) + detail["hall_calls"],
                   duplicate_pairs=row.get("duplicate_pairs", 0) + detail["duplicate_pairs"])
        row.pop("waiting_for", None)
        if code == 0:
            row.update(status="EXCLUDED", reason="joint")
        elif code == 1:
            row.update(status="FEASIBLE", support=[detail["support_p"], detail["support_q"]],
                       witness=self.clock.measure("audit", self.witness, match, (a, b), singles))
        return row

    def menu(self, target=THRESHOLD):
        return [(a, b, singles) for singles in range(self.shorts + 1)
                for a, b in caps_at(target, self.p, self.q, self.shorts, singles)]

    def decide(self, checkpoint, target=THRESHOLD):
        menu = self.menu(target)
        require(len(menu) == 123, "Archived split menu changed")
        self.record["menu_size"] = len(menu)
        for a, b, singles in menu:
            if self.clock.remaining("search") <= 0.05:
                break
            row = self.split(a, b, singles)
            checkpoint()
            if row["status"] == "FEASIBLE":
                self.record.update(status="FEASIBLE", split=[a, b, singles], witness=row["witness"])
                checkpoint()
                return
            if row["status"] == "UNKNOWN":
                break
        if all(self.record["splits"].get(f"{a}/{b}/{s}", {}).get("status") == "EXCLUDED" for a,b,s in menu):
            self.record["status"] = "EXCLUDED"
        checkpoint()


def verify_checkpoint(row):
    cursor = 0
    for start, stop, coarse, exact, _, _ in row.get("intervals", []):
        require(start == cursor and stop == start + coarse + exact <= row["pair_total"],
                "Checkpoint coverage has a gap or overlap")
        cursor = stop
    require(cursor == row.get("closed", 0), "Checkpoint totals differ")
    if row.get("reason") == "joint":
        require(cursor == row["pair_total"], "Excluded split has an open interval")


def qualifying(native):
    from itertools import combinations
    from qualify import HOLD as TOY_HOLD, PART, fixture, oracle

    started = utc()
    clock = Clock()
    results = {}
    for name, single in (("over_capacity", False), ("one_site_short", True)):
        wire = fixture(single)
        occupancies, orders = clock.measure("audit", oracle, wire)
        minimum = min(map(sum, occupancies))
        require(minimum == (8 if single else 9), "Toy exact minimum changed")
        ticket = Ticket(f"toy_{name}", wire, clock, native, partition=PART, hold=TOY_HOLD)
        counts = Counter()
        for target in range(1, TOY_HOLD + 1):
            for a, b, singles in ticket.menu(target):
                actual = ticket.split(a, b, singles)
                expected = any(x <= a and y <= b and short <= 2 - singles for short, x, y in occupancies)
                require(actual["status"] == ("FEASIBLE" if expected else "EXCLUDED"),
                        "Toy differs from uninterrupted physical enumeration")
                verify_checkpoint(actual)
                counts[actual["status"]] += 1
        results[name] = {"orders": orders, "minimum": minimum, "split_counts": dict(counts)}

    def tiny_banks(period, cap, ticks, path):
        raw = [sum(1 << x for x in sites) for sites in combinations(range(period), cap)]
        records = []
        with path.open("wb") as handle:
            for support in raw:
                rotations = {sum(1 << ((i + offset) % period) for i in range(period) if support >> i & 1)
                             for offset in range(period)}
                word = lambda mask: tuple(mask >> i & 1 for i in range(period))
                if support != min(rotations, key=word):
                    continue
                domains = [set(label for label, residues in ticks.items()
                               if all(support >> ((i + t) % period) & 1 for t in residues))
                           for i in range(period)]
                pool = sum(1 << label for label in set.union(*domains))
                array("Q", (support, pool, 0)).tofile(handle)
                records.append(domains)
        return records

    # Include individually deficient banks to keep a two-pair join with exact leaf checks.
    # The complete join must still reject them without relying on marginal pruning.
    left_ticks = {i: (0,) if i < 7 else (0, 1, 2) for i in range(9)}
    right_ticks = {i: (0,) if i < 7 else (0, 1) if i == 7 else (0, 1, 2, 3) for i in range(9)}
    ticks = {label: tuple(t for t in range(12) if t % 3 in left_ticks[label] and t % 4 in right_ticks[label])
             for label in left_ticks}
    paths = BULK / "cover_left.banks", BULK / "cover_right.banks"
    left = tiny_banks(3, 2, left_ticks, paths[0])
    right = tiny_banks(4, 2, right_ticks, paths[1])

    def injective(rows, used=frozenset()):
        return not rows or any(injective(rows[1:], used | {label}) for label in rows[0] - used)

    brute = [(i, j, injective(a + b)) for i, a in enumerate(left) for j, b in enumerate(right)]
    require(brute == [(0, 0, False), (0, 1, False)], "Forced checkpoint fixture changed")
    args = ticks, 3, 4, (2, 2), paths, 0, 10
    stopped, part, _ = clock.measure("audit", native.slice, *args, node_limit=2)
    checkpoint_path = BULK / "forced_checkpoint.json"
    save(checkpoint_path, {"closed": part["closed"], "bank_pins": list(map(sha, paths))})
    reopened = json.loads(checkpoint_path.read_text())
    require(reopened["bank_pins"] == list(map(sha, paths)), "Toy checkpoint pins changed")
    resumed, rest, _ = clock.measure("audit", native.slice, *args, closed=reopened["closed"])
    status, whole, _ = clock.measure("audit", native.slice, *args)
    require(stopped == -1 and 0 < part["closed"] < len(brute) and resumed == status == 0 and
            rest["closed"] == whole["closed"] == len(brute) and
            all(part[name] + rest[name] == whole[name] for name in ("pool_pairs", "exact_pairs", "hall_calls")),
            "Forced checkpoint cover differs from independent complete enumeration")
    results["forced_checkpoint"] = {"independent_pairs": brute, "prior_interval": [0, part["closed"]],
                                    "resumed_interval": [part["closed"], rest["closed"]],
                                    "uninterrupted": whole}
    receipt = {"start_utc": started, "end_utc": utc(), "cases": results, "cpu_seconds": clock.spent}
    save(RESULTS / "qualification.json", receipt)
    print("Qualified two physical toy tickets and forced checkpoint", flush=True)
    return receipt


def audit_archived(ticket, checkpoint):
    """Regenerate the archived marginal covers, then replay each archived joint exclusion."""
    archived_rows = [row for row in ticket.archived["60"]["rows"] if row["status"] == "EXCLUDED"]
    if not archived_rows:
        return True
    needed = set()
    for period in (ticket.p, ticket.q):
        empty = [int(key.split("/")[1]) for key, row in ticket.archived["catalogs"].items()
                 if key.startswith(f"{period}/") and row.get("replay_status") == 0 and
                 not row["replay_counts"]["banks"]]
        if empty:
            needed.add((period, max(empty)))
    for period, cap in sorted(needed):
        if not ticket.catalog(period, cap).get("checked"):
            return False
        checkpoint()
    for row in archived_rows:
        a, b, s = row["split"]
        detail = ticket.split(a, b, s)
        if detail["status"] == "UNKNOWN":
            return False
        require(detail["status"] == "EXCLUDED", "Archived exclusion became feasible")
        if "replay_counts" in row:
            old = row["replay_counts"]
            require(detail["reason"] in ("joint", "marginal"), "Unexpected archival joint replay")
            if detail["reason"] == "joint":
                require(sum(interval[3] for interval in detail["intervals"]) == old["full_bank_pairs"] and
                        detail["pair_total"] == old["left_banks"] * old["right_banks"],
                        "Archived negative joint pair count differs")
        detail["inherited_checked"] = True
    if ticket.archived["60"]["status"] == "EXCLUDED":
        require(len(archived_rows) == len(ticket.menu()), "Inherited exclusion has missing splits")
        ticket.record["status"] = "EXCLUDED"
    ticket.record["inherited_exclusions_checked"] = len(archived_rows)
    checkpoint()
    return True


def rates(rows):
    arms = {}
    for arm in ("euler", "row"):
        counts = Counter(rows.get(f"{arm}_{i}", {}).get("status", "UNKNOWN") for i in range(1, 9))
        feasible = counts["FEASIBLE"]
        arms[arm] = {"feasible": feasible, "excluded": counts["EXCLUDED"], "open": counts["UNKNOWN"],
                     "feasible_interval": [feasible, feasible + counts["UNKNOWN"]]}
    return arms


def main(native):
    old = json.loads(PRIOR.read_text())
    for filename, pin in old["source_sha256"].items():
        require(sha(WORK / "W396" / filename) == pin, f"Frozen source changed at {filename}")
    qualification_path = RESULTS / "qualification.json"
    require(qualification_path.is_file(), "Qualify before generating archived controls")
    result_path = RESULTS / "classification.json"
    if result_path.exists():
        receipt = json.loads(result_path.read_text())
        clock = Clock(receipt["cpu_seconds"])
    else:
        qualification = json.loads(qualification_path.read_text())
        clock = Clock({"search": qualification["cpu_seconds"]["search"],
                       "audit": qualification["cpu_seconds"]["audit"]})
        receipt = {"start_utc": utc(), "threshold": THRESHOLD, "w396_sha256": sha(PRIOR),
                   "historical_geometry_sha256": old["geometry_sha256"],
                   "historical_cohort_sha256": old["packet_sha256"], "historical_boundary_present": False,
                   "schedule": ACTIVE, "search_budget": MAX_SEARCH, "audit_budget": MAX_AUDIT,
                   "tickets": {}, "turns": []}
    wires, plants = clock.measure("audit", packet_replay, old)
    receipt["plants"] = plants
    rows = receipt["tickets"]

    def checkpoint():
        receipt["cpu_seconds"] = dict(clock.spent)
        receipt["arms"] = arms = rates(rows)
        defeated = any(arm["feasible"] >= 2 for arm in arms.values())
        complete = all(not arm["open"] for arm in arms.values())
        receipt["criterion"] = "DEFEATED" if defeated else "MET" if complete and len(plants) >= 7 else "UNKNOWN"
        save(result_path, receipt)

    tickets = {key: clock.measure("audit", Ticket, key, wires[key], clock, native,
                                 archived=old["rows"][key],
                                 record=rows.setdefault(key, {"status": "UNKNOWN", "catalogs": {}, "splits": {}}))
               for key in (*ACTIVE, *INHERITED)}
    for ticket in tickets.values():
        for row in ticket.record["splits"].values():
            verify_checkpoint(row)
        for a, b, s in ticket.menu():
            if s > ticket.singles:
                ticket.record["splits"][f"{a}/{b}/{s}"] = {"status": "EXCLUDED", "reason": "short parity"}
    checkpoint()
    order = (*ACTIVE[:2], *INHERITED, *ACTIVE[2:])
    turn = receipt.get("turn_index", 0)
    while (receipt["criterion"] == "UNKNOWN" and clock.spent["search"] < MAX_SEARCH - 1
           and clock.spent["audit"] < MAX_AUDIT - 1):
        key = order[turn % len(order)]
        turn += 1
        ticket = tickets[key]
        if ticket.record["status"] != "UNKNOWN":
            continue
        start = dict(clock.spent)
        clock.slice_end = min(clock.spent["search"] + SLICE, MAX_SEARCH)
        # The four fully inherited decisions and any earlier closed split are checked
        # before they contribute to the W429 count.
        ready = ("inherited_exclusions_checked" in ticket.record or audit_archived(ticket, checkpoint))
        if ready and key in ACTIVE:
            ticket.decide(checkpoint)
        used = {mode: clock.spent[mode] - start[mode] for mode in start}
        receipt["turn_index"] = turn
        receipt["turns"].append({"key": key, "status": ticket.record["status"], "used": used, "utc": utc()})
        checkpoint()
        print(f"{key} {ticket.record['status']} {used} total={clock.spent}", flush=True)
        if sum(used.values()) < 0.00001:
            break
    for ticket in tickets.values():
        for row in ticket.record["splits"].values():
            verify_checkpoint(row)
    receipt["end_utc"] = utc()
    checkpoint()
    print(receipt["criterion"], receipt["arms"], flush=True)


if __name__ == "__main__":
    library = Library()
    if sys.argv[1:] == ["qualify"]:
        qualifying(library)
    elif not sys.argv[1:]:
        main(library)
    else:
        raise SystemExit("usage: campaign.py [qualify]")
