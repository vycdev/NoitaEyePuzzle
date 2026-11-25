"""Exact copy-window constraints for the L1249 practice puzzle."""

from collections import defaultdict
from itertools import groupby
from pathlib import Path

from cg1426_pool import MeteredFormula
from dc1483_lean import compact_layout
from kn25_1493_eager import materialize
from c83_1754_prefix import add_prefix_paths
from fm1577_common import decrypt, encrypt, replay
from sc1409_replay_sat import FALSE, TRUE


GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
REPAIRS = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")


class Components:
    def __init__(self):
        self.parents = {}

    def root(self, item):
        self.parents.setdefault(item, item)
        while item != self.parents[item]:
            self.parents[item] = self.parents[self.parents[item]]
            item = self.parents[item]
        return item

    def join(self, left, right):
        self.parents[self.root(right)] = self.root(left)

    def groups(self):
        groups = defaultdict(list)
        for item in self.parents:
            groups[self.root(item)].append(item)
        return groups.values()


def pairs(run):
    (i, s), (j, t) = run["starts"]
    return [((i, s + k), (j, t + k)) for k in range(run["length"])]


def infer(case, windows, branches):
    """Keep every published edit choice consistent with solver-side data."""
    survivors, rejected = [], defaultdict(int)
    for index, edits in enumerate(branches):
        edits = set(map(tuple, edits))
        components = Components()
        runs = []
        reason = None
        for window in windows:
            i, j, s, t, width = (window[key] for key in ("i", "j", "s", "t", "n"))
            clean = lambda k: (i, s + k) not in edits and (j, t + k) not in edits
            for retained, offsets in groupby(range(width), key=clean):
                if not retained:
                    continue
                offsets = list(offsets)
                start = offsets[0]
                run = dict(window=window["id"], starts=((i, s + start), (j, t + start)),
                           length=len(offsets))
                arrows = sorted({(case.ciphertext[b][u], case.ciphertext[c][v])
                                 for (b, u), (c, v) in pairs(run)})
                if len(dict(arrows)) != len(arrows) or len({h for _, h in arrows}) != len(arrows):
                    reason = "non_bijection"
                    break
                run["arrows"] = arrows
                runs.append(run)
                for left, right in pairs(run):
                    components.join(left, right)
            if reason:
                break
        if reason:
            rejected[reason] += 1
            continue
        groups = list(components.groups())
        if any(len({case.crib[b][t] for b, t in group if case.crib[b][t] is not None}) > 1
               for group in groups):
            rejected["contradictory_crib"] += 1
            continue
        survivors.append(dict(index=index, edits=sorted(edits), runs=runs, groups=groups))
    return survivors, dict(rejected)


def glyph_code(bits, glyph):
    return tuple(bit if glyph >> offset & 1 else -bit for offset, bit in enumerate(bits))


def imply_code(formula, guard, source, target):
    if FALSE in source:
        return
    antecedent = (-guard, *(-bit for bit in source))
    for bit in target:
        if bit != TRUE and bit not in source:
            formula.add(*antecedent, bit)


def extra_anchors(case, run):
    """Add redundant map links near the known/hidden boundary, then near the end."""
    (i, s), (j, t) = run["starts"]
    length = run["length"]
    offsets = {0}
    for body, start in ((i, s), (j, t)):
        first_hidden = next((k for k in range(length) if case.crib[body][start + k] is None), length)
        if 0 < first_hidden < length:
            offsets.add(first_hidden)
    if length >= 10:
        offsets.add(length - 1)
    return sorted(offsets)


def copy_constraints(case, branches, *, reduce_links=False):
    """Group identical consequences of separate allowed repair branches."""
    letters, glyphs = defaultdict(list), defaultdict(list)
    for index, branch in enumerate(branches):
        equalities = {((i, s), right) for (i, s), *rest in branch["groups"] for right in rest}
        for cells in sorted(equalities):
            letters[cells].append(index)
        links = set()
        for run in branch["runs"]:
            (i, s), (j, t) = run["starts"]
            # Matching letters and deterministic transport keep the entire deck
            # relabelling constant throughout each clean run.
            for offset in ([0] if reduce_links else extra_anchors(case, run)):
                for g, h in run["arrows"]:
                    links.add(((i, s + offset), (j, t + offset), g, h))
        for link in sorted(links):
            glyphs[link].append(index)
    return letters, glyphs


class MeasuredFormula(MeteredFormula):
    """Log exact emitted clause counts during a potentially interrupted build."""

    def raw(self, clause):
        super().raw(clause)
        if self.clauses % 250_000 == 0:
            print("FORMULA", self.clauses, self.variables, self.family, flush=True)


def build(solver, case, root, branches, *, windows=True, reduce_links=False):
    """Tie all branch-consistent windows, emitting a shared clause group once."""
    encoding, args, _, _, _ = compact_layout("adaptive", case, root)
    model = encoding(MeasuredFormula(solver), case, root, *args)
    materialize(model, "E+P")
    add_prefix_paths(model, root)
    if not windows or model.names is None:
        return model
    formula = model.formula
    letters, glyphs = copy_constraints(case, branches, reduce_links=reduce_links)
    guard_cache = {tuple(range(len(branches))): TRUE}
    with formula.section("copy_branches"):
        guards = [formula.fresh() for _ in branches] if len(branches) > 1 else [TRUE]
        formula.add(*guards)

    def when_any(indices):
        if len(indices) == 1:
            return guards[indices[0]]
        signature = tuple(indices)
        if signature not in guard_cache:
            with formula.section("copy_shared_guards"):
                shared = formula.fresh()
                members = [guards[index] for index in indices]
                for member in members:
                    formula.add(-member, shared)
                formula.add(-shared, *members)
            guard_cache[signature] = shared
        return guard_cache[signature]

    with formula.section("copy_letters"):
        for ((i, s), (j, t)), indices in letters.items():
            guard = when_any(indices)
            a = model.letters[model.paths[i][s + 1]]
            b = model.letters[model.paths[j][t + 1]]
            for x in sorted(a.keys() | b.keys()):
                formula.equality(guard, a.get(x, FALSE), b.get(x, FALSE))
    with formula.section("copy_position_links"):
        for ((i, s), (j, t), g, h), indices in glyphs.items():
            guard = when_any(indices)
            a = model.decks[model.paths[i][s]]
            b = model.decks[model.paths[j][t]]
            for slot in range(case.n):
                ga, hb = glyph_code(a.bits(slot), g), glyph_code(b.bits(slot), h)
                imply_code(formula, guard, ga, hb)
                imply_code(formula, guard, hb, ga)
    return model


def physical(packet, key, branches):
    """Audit every linked glyph and the full prefix-implied relabelling."""
    messages = replay(packet, key, "L1249")
    n = packet["n"]
    q = key["q"]
    inverse_name = {g: s for s, g in enumerate(q)}
    paths, states = [], []
    for text in key["plaintext"]:
        deck = q[:]
        prefixes = [list(range(n))]
        decks = [deck]
        for letter in text:
            row = key["T"][letter]
            # Record all starting slots' destinations, independently of glyph names.
            push = [0] * n
            for new, old in enumerate(row):
                push[(old + 1) % n] = new
            prefixes.append([push[slot] for slot in prefixes[-1]])
            rotated = deck[1:] + deck[:1]
            deck = [rotated[slot] for slot in row]
            decks.append(deck)
        paths.append(prefixes)
        states.append(decks)

    def check(run):
        (i, s), (j, t) = run["starts"]
        mapping = dict(zip(states[i][s], states[j][t], strict=True))
        right_origins = [0] * n
        for origin, site in enumerate(paths[j][t]):
            right_origins[site] = origin
        prefix_mapping = {g: q[right_origins[paths[i][s][origin]]]
                          for g, origin in inverse_name.items()}
        assert mapping == prefix_mapping
        for offset, ((b, u), (c, v)) in enumerate(pairs(run)):
            if key["plaintext"][b][u] != key["plaintext"][c][v]:
                return False
            if dict(zip(states[i][s+offset], states[j][t+offset], strict=True)) != mapping:
                return False
        return all(mapping[g] == h for g, h in run["arrows"])

    accepted = [branch for branch in branches if all(map(check, branch["runs"]))]
    if not accepted:
        return None
    selected = accepted[0]
    return dict(messages=messages, characters=sum(map(len, key["plaintext"])),
                relabellings=len(selected["runs"]), passed_branches=[b["index"] for b in accepted],
                windows=len({run["window"] for run in selected["runs"]}),
                window_letters=sum(run["length"] for run in selected["runs"]),
                copy_card_arrows=sum(len(run["arrows"]) for run in selected["runs"]))


def independent_key_search(packet, branches, move_banks, resets):
    """Finite oracle over every row tuple and every allowed reset completion."""
    from itertools import product

    found = {}
    for q in resets:
        for rows in product(*move_banks):
            text = decrypt(packet["ciphertext"], q, rows, packet["sites"])
            if text is None or encrypt(text, q, rows, packet["sites"]) != packet["ciphertext"]:
                continue
            if any(x is not None and x != y for crib, line in zip(packet["crib"], text, strict=True)
                   for x, y in zip(crib, line, strict=True)):
                continue
            if any(all(len({text[b][t] for b, t in group}) == 1 for group in branch["groups"])
                   for branch in branches):
                found[tuple(q), tuple(map(tuple, rows))] = tuple(map(tuple, text))
    return found
