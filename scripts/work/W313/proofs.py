"""Budgeted bank consensus and conservative full-suffix neighbour veto."""

import ctypes
import time
from collections import Counter
from functools import lru_cache

from fixtures313 import BULK, POSITIONS, READERS, SIZE, menu, neighbours, topology
from solver import BatchQueries, engine, oracle
from engine import force
import solver

GROUP_CAP, SINGLE_CAP, FULL_CAP = 16_384, 250_000, 1_000_000
MEMBERSHIP_DEPTHS = (32, 48, 64, None)
BLOCK_ENDS = (32, 48, 64, 80, None)
CENSUS_CHUNK = 32

engine.BULK = solver.BULK = BULK


@lru_cache(maxsize=1)
def native_clock():
    set_deadline = ctypes.CDLL(str(BULK / "batch.so")).set_cpu_deadline
    set_deadline.argtypes = [ctypes.c_double]
    set_deadline.restype = None
    return set_deadline


def cpu():
    return time.clock_gettime(time.CLOCK_PROCESS_CPUTIME_ID)


def expire_at(deadline):
    native_clock()(deadline)


def take(wire, depth):
    return wire if depth is None else [row[:depth] for row in wire]


def try_key(crib, wire, key, setting, readers=READERS):
    """Independent ciphertext-first interpreter, including prefix validation."""
    if key is None:
        return None
    a, b, depth = setting
    size = len(key)
    inverse = pow(a, -1, size)
    out = []
    for head, body in zip(crib, wire):
        deck, decoded = list(key), []
        for glyph in body:
            rank = deck.index(glyph)
            p = (inverse * (rank - b)) % size
            if p >= readers:
                return None
            decoded.append(p)
            deck.insert(depth, deck.pop(rank))
        if tuple(decoded[:len(head)]) != tuple(head):
            return None
        out.append(decoded)
    return out


def replay(crib, wire, key, setting, readers=READERS):
    size = len(key)
    assert sorted(key) == list(range(size))
    decoded = try_key(crib, wire, key, setting, readers)
    assert decoded is not None
    a, b, d = setting
    mirror = size - a, size - 1 - b, size - 1 - d
    assert [oracle.trace(row, key[::-1], mirror)[0] for row in decoded] == wire
    return decoded


def cells_of(rows, width):
    return {(i, j): p for i, body in enumerate(rows) for j, p in enumerate(body) if j >= width}


def sparse(targets):
    return [[i, j, p] for (i, j), p in sorted(targets.items())]


def dense(items):
    return {(i, j): p for i, j, p in items}


class Proof:
    def __init__(self, crib, wire, setting, deadline, size=SIZE, readers=READERS):
        self.crib, self.wire, self.setting = crib, wire, setting
        self.width = len(crib[0])
        self.prefix = take(wire, self.width)
        self.size, self.readers, self.deadline = size, readers, deadline
        self.record = {"queries": [], "lifted": []}
        self.stats = Counter()
        self.forced = {}
        self.key = None

    def is_open(self):
        return cpu() < self.deadline

    def project(self):
        bindings = engine.checked_bindings(self.crib, self.prefix, self.setting, self.size, self.readers)
        following = [row[self.width:] for row in self.wire]
        state, parts, learned, _ = force.verified(self.crib, following, self.setting, bindings, self.size, self.readers)
        self.forced = {(i, self.width + j): p for i, row in enumerate(parts) for j, p in enumerate(row)}
        self.record.update(projection=state, forced=sparse(self.forced))
        if state == "complete":
            named = {slot: glyph for slot, glyph, _ in bindings}
            named.update({slot: glyph for glyph, slot in learned})
            left = iter(sorted(set(range(self.size)) - set(named.values())))
            self.key = [named[slot] if slot in named else next(left) for slot in range(self.size)]
            replay(self.crib, self.wire, self.key, self.setting, self.readers)
        return state

    def query(self, depth, targets=None, hint=None, cap=GROUP_CAP):
        if not self.is_open():
            self.stats["cpu_unvisited_queries"] += 1
            return "unknown", None
        wire = take(self.wire, depth)
        following = [row[self.width:] for row in wire]
        query = BatchQueries(self.crib, self.prefix, following, self.setting, self.size, self.readers, future=True)
        reference = (None if targets is None else bytes(targets.get((i, j), 255)
                     for i, row in enumerate(wire) for j in range(self.width, len(row))))
        assert reference is None or any(p != 255 for p in reference)
        info = {"depth": depth, "targets": None if targets is None else sparse(targets),
                "hint": hint, "cap": cap, "routes": []}
        self.record["queries"].append(info)
        for route in (0, 1):
            if not self.is_open():
                break
            result, witness = query.route(reference, hint, cap, route)
            info["routes"].append([result, query.stats[f"route{route}_nodes"]])
            if result == 1:
                assert all(code != 0 for code, _ in info["routes"])
                key = witness["deck"]
                decoded = replay(self.crib, wire, key, self.setting, self.readers)
                assert [row[self.width:] for row in decoded] == witness["plaintext"]
                if targets is not None:
                    assert any(decoded[i][j] != p for (i, j), p in targets.items())
                info["key"] = key
                return "feasible", key
        if len(info["routes"]) == 2 and all(code == 0 for code, _ in info["routes"]):
            self.stats["double_exhaustions"] += 1
            return "infeasible", None
        self.stats["unresolved_queries"] += 1
        return "unknown", None

    def lifted(self, key, targets=None):
        decoded = try_key(self.crib, self.wire, key, self.setting, self.readers)
        if decoded is None:
            return False
        if targets is not None and not any(decoded[i][j] != p for (i, j), p in targets.items()):
            return False
        assert replay(self.crib, self.wire, key, self.setting, self.readers) == decoded
        return True

    def membership(self, hint=None):
        status = "unknown"
        if self.is_open():
            status = self.project()
        if status in {"rank", "hall"}:
            self.record["membership"] = "infeasible"
            return "infeasible"
        if status == "complete" or (self.is_open() and self.lifted(hint)):
            if self.key is None:
                self.key = hint
            self.record.update(membership="feasible", key=self.key)
            return "feasible"
        status = "unknown"
        for depth in MEMBERSHIP_DEPTHS:
            if depth is not None and depth <= self.width:
                continue
            status, key = self.query(depth, hint=hint, cap=FULL_CAP if depth is None else GROUP_CAP)
            if status == "feasible":
                if depth is None or self.lifted(key):
                    self.key = key
                    break
                hint = key
            elif status == "infeasible" or not self.is_open():
                break
        result = "feasible" if self.key is not None else ("infeasible" if status == "infeasible" else "unknown")
        self.record["membership"] = result
        if self.key is not None:
            self.record["key"] = self.key
        return result

    def classify(self, targets):
        """Classify claims per cell with full witnesses or safe prefix exclusions."""
        if self.record["membership"] == "infeasible":
            return set(targets), set(), set()
        pending, agreed, differs = set(targets), set(), set()

        def compare(key):
            decoded = replay(self.crib, self.wire, key, self.setting, self.readers)
            changes = {cell for cell in pending if decoded[cell[0]][cell[1]] != targets[cell]}
            differs.update(changes)
            pending.difference_update(changes)

        agreed.update(cell for cell in pending if self.forced.get(cell) == targets[cell])
        pending.difference_update(agreed)
        if self.key is not None and pending:
            compare(self.key)
        previous = self.width
        for end in BLOCK_ENDS:
            todo = sorted(cell for cell in pending if cell[1] >= previous and (end is None or cell[1] < end))
            if end is not None:
                previous = end
            groups = [todo]
            while groups and self.is_open():
                group = [cell for cell in groups.pop() if cell in pending]
                if not group:
                    continue
                subset = {cell: targets[cell] for cell in group}
                cap = SINGLE_CAP if len(group) == 1 else GROUP_CAP
                hint = self.key
                status, key = "unknown", None
                if end is not None:
                    status, key = self.query(end, subset, hint, cap)
                    if status == "feasible":
                        if self.lifted(key, subset):
                            self.record["lifted"].append({"key": key, "targets": sparse(subset)})
                            compare(key)
                            groups.append(group)
                            continue
                        hint = key
                if status != "infeasible":
                    status, key = self.query(None, subset, hint, cap)
                if status == "infeasible":
                    agreed.update(group)
                    pending.difference_update(group)
                elif status == "feasible":
                    compare(key)
                    groups.append(group)
                elif len(group) > 1:
                    middle = len(group) // 2
                    groups.extend((group[middle:], group[:middle]))
        assert len(agreed) + len(differs) + len(pending) == len(targets)
        self.record.update(agree=sparse({cell: targets[cell] for cell in agreed}),
                           conflicts=sparse({cell: targets[cell] for cell in differs}),
                           unresolved=sparse({cell: targets[cell] for cell in pending}))
        return agreed, differs, pending


def census(bank, prefix, settings=menu(), size=SIZE, readers=READERS):
    fits = engine.census(bank, prefix, settings, size, readers)["shared"]
    for crib, accepted in zip(bank, fits):
        for index in accepted:
            engine.checked_bindings(crib, prefix, settings[index], size, readers)
    return fits


def bank_only(bank, wire, deadline):
    width = len(bank[0][0])
    fits = census(bank, take(wire, width))
    retained = [i for i, values in enumerate(fits) if values]
    outcome = {"fits": fits, "selected": None, "records": [], "forecast": [], "key": None}
    if len(retained) != 1:
        outcome["state"] = "empty-prefix" if not retained else "multiple"
        return outcome
    i = outcome["selected"] = retained[0]
    crib = bank[i]
    members, reference, hint = [], None, None
    for rank in fits[i]:
        proof = Proof(crib, wire, menu()[rank], deadline)
        state = proof.membership(hint)
        members.append(proof)
        outcome["records"].append({"schedule": rank, "proof": proof.record})
        if state == "feasible" and reference is None:
            hint = proof.key
            reference = cells_of(replay(crib, wire, hint, menu()[rank]), width)
    outcome["key"] = hint
    if reference is None:
        outcome["state"] = ("empty-full" if all(p.record["membership"] == "infeasible" for p in members)
                            else "unknown-full")
        return outcome
    outcome["state"] = "legal"
    for proof in members:
        # Every legal witness can cheaply disprove cells before any search.
        if proof.key is not None:
            decoded = replay(crib, wire, proof.key, proof.setting)
            reference = {cell: p for cell, p in reference.items() if decoded[cell[0]][cell[1]] == p}
    outcome["reference"] = sparse(reference)
    for proof in members:
        agree, _, _ = proof.classify(reference)
        reference = {cell: reference[cell] for cell in agree}
    outcome["forecast"] = sparse(reference)
    return outcome


def veto(crib, wire, target, deadline, hint=None, positions=POSITIONS,
         settings=menu(), size=SIZE, readers=READERS, check=topology):
    width, witness, unclosed = len(crib[0]), set(), set()
    eligible, rejected = [], 0
    for edit, neighbour in neighbours(crib, positions, readers):
        if check(neighbour):
            eligible.append((edit, neighbour))
        else:
            rejected += 1
    outcome = {"frame_exclusions": rejected, "eligible": len(eligible), "records": [], "census": [],
               "prefix_checked": 0}
    candidates = []
    prefix = take(wire, width)
    for start in range(0, len(eligible), CENSUS_CHUNK):
        if cpu() >= deadline:
            break
        chunk = eligible[start:start + CENSUS_CHUNK]
        fits = census([opener for _, opener in chunk], prefix, settings, size, readers)
        for (edit, opener), indices in zip(chunk, fits):
            outcome["census"].append([edit, indices])
            candidates.extend((edit, opener, index) for index in indices)
    outcome["prefix_checked"] = len(outcome["census"])
    if outcome["prefix_checked"] != len(eligible):
        unclosed.update(target)
    for edit, opener, index in candidates:
        proof = Proof(opener, wire, settings[index], deadline, size, readers)
        state = proof.membership(hint)
        record = {"edit": edit, "schedule": index, "proof": proof.record}
        outcome["records"].append(record)
        # A previous cap cannot prevent labeling a later witnessed conflict.
        current = {cell: p for cell, p in target.items() if cell not in witness}
        if state == "infeasible":
            continue
        _, differs, pending = proof.classify(current)
        witness.update(differs)
        unclosed.update(pending)
    outcome.update(witness=sparse({cell: target[cell] for cell in witness}),
                   unclosed=sparse({cell: target[cell] for cell in unclosed - witness}),
                   forecast=sparse({cell: p for cell, p in target.items() if cell not in witness | unclosed}))
    return outcome
