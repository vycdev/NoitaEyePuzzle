"""Find conflicting held W4 rows and relist them using supplied practice text."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from time import process_time
from types import SimpleNamespace

import numpy as np
from pysat.card import CardEnc, EncType
from pysat.solvers import Minisat22

from eh1708_solver import minimal_cores, route_cores
from rg1797_rows import advance, constraints, remember
from wr1784_rule import bans, row_legal

MAX_RELEASE = 10
SCOPES_PER_START = 48
TOTAL_SCOPES = 320
NODES_PER_SCOPE = 48
REPAIR_CPU = 120
NOVEL_PER_ROW = 256


def letters(mask):
    return [x for x in range(mask.bit_length()) if mask & (1 << x)]


@dataclass
class Block:
    reads: list
    state: tuple
    boundary: int | None


class Prefix:
    def __init__(self, packet, root=None):
        self.packet = packet
        self.n = packet["n"]
        self.a = packet["a"]
        self.sites = packet["sites"]
        self.identity = tuple(range(self.n))
        self.texts = [tuple((x, g) for x, g in zip(xs, gs, strict=True) if x is not None)
                      for xs, gs in zip(packet["crib"], packet["ciphertext"], strict=True)]
        assert all(len(body) == next((i for i, x in enumerate(crib) if x is None), len(crib))
                   for body, crib in zip(self.texts, packet["crib"], strict=True))
        self.counts = Counter(x for body in self.texts for x, _ in body[:-1])
        self.banned = bans(packet["crib"], packet["ciphertext"], self.a)
        self.root = root
        self.allowed = None
        if root is not None:
            masks = root["root_domains"]
            assert len(masks) >= self.a * self.n
            self.allowed = np.array(
                [[[bool(mask & (1 << ((src + 1) % self.n))) for src in range(self.n)]
                  for mask in masks[x*self.n:(x+1)*self.n]] for x in range(self.a)], dtype=np.uint8)

    def legal(self, x, row):
        return (row_legal(row, x, self.sites, self.n, self.banned[x])
                and (self.allowed is None or all(self.allowed[x, i, src] for i, src in enumerate(row))))

    def cores(self, rows):
        """Every clause witnesses a contradictory trace if all its moves are held."""
        found = {1 << x for x, row in enumerate(rows) if not self.legal(x, row)}
        found = {mask & ~1 for mask in found}
        by_slot, by_glyph = defaultdict(list), defaultdict(list)
        for body in self.texts:
            state, prefix_mask, reads = self.identity, 0, []
            for i, (x, glyph) in enumerate(body):
                slot = state[self.sites[x]]
                # Within a reset, only the moves between the two reads are needed.
                span = 0
                for j in range(i - 1, -1, -1):
                    span |= (1 << body[j][0]) & ~1
                    p, g = reads[j]
                    if (p == slot) != (g == glyph):
                        found.add(span)
                reads.append((slot, glyph))
                # Across resets include both paths. Populate only after this body.
                found.update(prefix_mask | mask for g, mask in by_slot[slot] if g != glyph)
                found.update(prefix_mask | mask for p, mask in by_glyph[glyph] if p != slot)
                state = advance(state, rows[x])
                prefix_mask |= (1 << x) & ~1
            prefix_mask = 0
            for (x, _), (slot, glyph) in zip(body, reads, strict=True):
                by_slot[slot].append((glyph, prefix_mask))
                by_glyph[glyph].append((slot, prefix_mask))
                prefix_mask |= (1 << x) & ~1
        if self.root is not None:
            route_packet = self.packet | {"readers": self.sites}
            case = SimpleNamespace(n=self.n, a=self.a, moves={0: self.identity},
                                   packet=lambda: route_packet)
            pulled = [[(src + 1) % self.n for src in row] for row in rows]
            found.update(route_cores(case, self.root, pulled, combine_both=True))
        return minimal_cores(found)

    def blocks(self, held):
        """Restart symbolic names after every free move, retaining local comparisons."""
        anchored_slots, anchored_glyphs = {}, {}
        messages = []
        for body in self.texts:
            blocks, reads = [], []
            state = self.identity
            slots, glyphs = anchored_slots, anchored_glyphs
            for i, (x, glyph) in enumerate(body):
                slot = state[self.sites[x]]
                if not remember(slots, glyphs, slot, glyph):
                    return None
                reads.append((slot, glyph))
                if i == len(body) - 1:
                    blocks.append(Block(reads, state, None))
                elif x in held:
                    state = advance(state, held[x])
                else:
                    blocks.append(Block(reads, state, x))
                    state, reads, slots, glyphs = self.identity, [], {}, {}
            messages.append(blocks)
        return messages

    def problem(self, held, target, messages):
        """Add one-free-move local windows to the pinned 1797 reset windows."""
        problem = constraints(self.packet, held, target)
        if self.allowed is not None:
            problem.allowed &= self.allowed[target]
        for blocks in messages:
            for left, right in zip(blocks, blocks[1:]):
                if left.boundary != target:
                    continue
                old_src = {slot: (i - 1) % self.n for i, slot in enumerate(left.state)}
                known = {glyph: old_src[slot] for slot, glyph in left.reads}
                occupied = list(set(known.values()))
                for dest, glyph in set(right.reads):
                    if glyph in known:
                        src = known[glyph]
                        allowed = problem.allowed[dest, src]
                        problem.allowed[dest] = 0
                        problem.allowed[dest, src] = allowed
                    else:
                        problem.allowed[dest, occupied] = 0
        return problem

    def reset(self, rows):
        """Infer a reset from supplied letters."""
        votes = Counter()
        for body in self.texts:
            state = self.identity
            for x, glyph in body:
                votes[state[self.sites[x]], glyph] += 1
                state = advance(state, rows[x])
        slots, glyphs = {}, {}
        count = 0
        for (slot, glyph), value in sorted(votes.items(), key=lambda item: (-item[1], item[0])):
            if remember(slots, glyphs, slot, glyph):
                count += value
            else:
                return None, 0
        free = iter(sorted(set(range(self.n)) - glyphs.keys()))
        return [slots[i] if i in slots else next(free) for i in range(self.n)], count


def scopes(cores, active, max_size=MAX_RELEASE, max_count=SCOPES_PER_START):
    """Enumerate distinct hitting sets in nondecreasing cardinality."""
    ids = {x: i for i, x in enumerate(active, 1)}
    clauses = [[ids[x] for x in letters(core)] for core in cores]
    emitted = []
    n = len(ids)
    for size in range(min(n, max_size) + 1):
        if len(emitted) >= max_count:
            return
        bound = CardEnc.equals(lits=list(ids.values()), bound=size, top_id=n,
                               encoding=EncType.seqcounter).clauses if n else []
        with Minisat22(bootstrap_with=clauses + bound) as solver:
            warm = [-i for i in ids.values()]
            solver.set_phases(warm)
            while len(emitted) < max_count and solver.solve():
                model = solver.get_model() or []
                chosen = tuple(sorted(x for i, x in enumerate(active) if model[i] > 0))
                assert len(chosen) == size
                emitted.append(chosen)
                yield chosen
                solver.add_clause([-ids[x] for x in chosen])


class Relist:
    def __init__(self, prefix, native, menus, deadline):
        self.prefix, self.native, self.menus, self.deadline = prefix, native, menus, deadline
        self.tally = Counter()
        self.novel = [dict() for _ in range(prefix.a)]
        self.seen_leaves = set()
        self.listed_and_truncated = defaultdict(Counter)
        self.learn = False

    def stash(self, x, row, evidence):
        entries = self.novel[x]
        if row not in self.menus[x]:
            if len(entries) < NOVEL_PER_ROW or row in entries:
                entries[row] = max(entries.get(row, -1), evidence)
            elif evidence > min(entries.values()):
                del entries[min(entries, key=entries.get)]
                entries[row] = evidence
            else:
                self.tally["union_row_limit"] += 1

    def empty_core(self, held, target):
        """Minimize assumptions supporting an empty exact list, preserving the proof."""
        p = self.prefix
        for x in sorted((x for x in held if x), key=lambda y: (p.counts[y], y)):
            if process_time() >= self.deadline:
                break
            reduced = {y: row for y, row in held.items() if y != x}
            blocks = p.blocks(reduced)
            if blocks is None or self.native.list(p.problem(reduced, target, blocks), 1)[0] == []:
                held = reduced
        return sum(1 << x for x in held if x)

    def solve(self, base, scope):
        p = self.prefix
        fixed = {x: tuple(row) for x, row in enumerate(base) if x not in scope}
        start_nodes = self.tally["nodes"]
        self.learned = None

        def descend(held, pending):
            if process_time() >= self.deadline:
                self.tally["cpu_cap"] += 1
                return None
            if self.tally["nodes"] - start_nodes >= NODES_PER_SCOPE:
                self.tally["node_cap"] += 1
                return None
            self.tally["nodes"] += 1
            blocks = p.blocks(held)
            if blocks is None:
                self.tally["inconsistent_segments"] += 1
                return None
            if not pending:
                rows = [held.get(x, tuple(base[x])) for x in range(p.a)]
                fingerprint = tuple(rows)
                if fingerprint in self.seen_leaves:
                    return None
                self.seen_leaves.add(fingerprint)
                q, score = p.reset(rows)
                assert q is not None
                self.tally["prefix_witnesses"] += 1
                for x in scope:
                    self.stash(x, rows[x], score + 10000)
                return rows, q
            options = []
            for x in pending:
                problem = p.problem(held, x, blocks)
                values, detail = self.native.list(problem)
                if values is None:
                    self.tally["truncated_lists"] += 1
                    self.listed_and_truncated[x]["truncated"] += 1
                    rows = [row for row in self.menus[x] if problem.accepts(row)]
                else:
                    self.tally["complete_lists"] += 1
                    self.listed_and_truncated[x]["complete"] += 1
                    rows = list(map(tuple, values))
                evidence = detail["following_reads"] + detail["fixed_prefix_reads"]
                if not rows:
                    self.tally["empty_fallback" if values is None else "empty_lists"] += 1
                    if values is not None:
                        if self.learn and held is fixed:
                            self.learned = self.empty_core(held, x)
                        return None
                    continue
                options.append((values is None, len(rows), -evidence, -p.counts[x], x, rows))
            if not options:
                return None
            _, _, neg_evidence, _, x, rows = min(options)
            # Stored rows come first at equal evidence. Each novel row still obeys
            # the exact windows used for this partial assignment.
            rank = self.menus[x]
            rows.sort(key=lambda row: (row != tuple(base[x]), rank.get(row, len(rank)), row))
            for row in rows[:NOVEL_PER_ROW]:
                self.stash(x, row, -neg_evidence)
            for row in rows:
                witness = descend(held | {x: row}, tuple(y for y in pending if y != x))
                if witness is not None:
                    return witness
                if self.tally["nodes"] - start_nodes >= NODES_PER_SCOPE:
                    self.tally["node_cap"] += 1
                    break
                if process_time() >= self.deadline:
                    break
            return None

        return descend(fixed, tuple(sorted(scope, key=lambda x: (-p.counts[x], x))))


def search(packet, root, starts, native, cpu=REPAIR_CPU):
    """Use only a synthetic puzzle packet, root constraints and frozen proposals."""
    before = process_time()
    prefix = Prefix(packet, root)
    n, a = prefix.n, prefix.a
    assert starts and all(len(proposal["T"]) == a and len(proposal["q"]) == n
                          for _, proposal in starts)
    stored = [dict() for _ in range(a)]
    for _, proposal in starts:
        for x, menu in enumerate(proposal["rankings"]):
            for candidate in menu:
                row = tuple(candidate)
                if row not in stored[x]:
                    stored[x][row] = len(stored[x])
    attempt = Relist(prefix, native, stored, before + cpu)
    attempt.learn = True
    seen = set()
    pending, details = [], []

    def stream(cores, tried):
        active = sorted((x for x in range(1, a) if prefix.counts[x] or
                         any(c & (1 << x) for c in cores)),
                        key=lambda x: (sum(bool(c & (1 << x)) for c in cores), -x))
        for scope in scopes(cores, active, max_count=SCOPES_PER_START + len(tried)):
            if list(scope) not in tried:
                yield scope

    for tag, proposal in starts:
        rows = proposal["T"]
        fingerprint = tuple(map(tuple, rows))
        cores = prefix.cores(rows)
        details.append(dict(start=tag, cores=[letters(c) for c in cores],
                            learned_cores=[], scope_sizes={}, tried=[], duplicate=fingerprint in seen))
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        iterator = stream(cores, [])
        scope = next(iterator, None)
        if scope is not None:
            pending.append((scope, len(details) - 1, iterator, rows, cores))

    prefix_witness = None
    scope_count = 0
    while pending and scope_count < TOTAL_SCOPES and process_time() < attempt.deadline:
        entry = min(pending, key=lambda item: (len(item[0]), len(details[item[1]]["tried"]), item[1]))
        scope, index, iterator, base, cores = entry
        pending.remove(entry)
        detail = details[index]
        tried = detail["tried"]
        tried.append(list(scope))
        scope_count += 1
        case = attempt.solve(base, scope)
        if case:
            rows, q = case
            prefix_witness = dict(T=list(map(list, rows)), q=q, start=detail["start"], scope=list(scope))
            break
        if len(tried) >= SCOPES_PER_START:
            attempt.tally["start_scope_cap"] += 1
            iterator.close()
            continue
        if attempt.learned is not None:
            core = attempt.learned
            assert not set(scope).intersection(letters(core))
            detail["learned_cores"].append(letters(core))
            cores = minimal_cores([*cores, core])
            iterator.close()
            iterator = stream(cores, tried)
        following = next(iterator, None)
        if following is not None:
            pending.append((following, index, iterator, base, cores))
    for _, _, iterator, _, _ in pending:
        iterator.close()
    for detail in details:
        detail["scope_sizes"] = dict(Counter(len(scope) for scope in detail["tried"]))
    if process_time() >= attempt.deadline:
        attempt.tally["cpu_cap"] += 1
    if pending and scope_count >= TOTAL_SCOPES:
        attempt.tally["scope_cap"] += 1
    rankings = [sorted(rows, key=lambda row: (-rows[row], row)) for rows in attempt.novel]
    return dict(rankings=rankings), prefix_witness, dict(
        starts=details, scopes=scope_count, tallies=dict(attempt.tally),
        cpu_seconds=round(process_time() - before, 6),
        per_row=dict(attempt.listed_and_truncated), novel_counts=list(map(len, rankings)),
        prefix_witness=None if prefix_witness is None else
        {key: prefix_witness[key] for key in ("start", "scope")})


SETTINGS = dict(max_release=MAX_RELEASE, scopes_per_start=SCOPES_PER_START,
                total_scopes=TOTAL_SCOPES, nodes_per_scope=NODES_PER_SCOPE,
                repair_cpu_seconds=REPAIR_CPU, novel_per_row=NOVEL_PER_ROW,
                exact_list_cap=4096)
