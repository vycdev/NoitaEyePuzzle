"""Extend the January feasibility test to two independently reversed charts."""

import argparse
from base64 import b85decode, b85encode
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import sys
from random import Random
from time import monotonic, process_time
import zlib

from reflected434 import ROOT, Reflected, erase, independent_inventory, reconstruct, reset_sign, sign, parity
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint
from replay434 import LiteralTrace, add as audit_add, nonzero, physical
from run434 import PRIME, RESULTS, digest, gather_rows, load, partitions, registered, save

sys.path.insert(0, str(ROOT / 'scripts/work/W351'))
from tagged_decks import solve_projected


SEED = 43420261210
PRIOR = ROOT / 'results/work/W351/january_50_5_all_repartition.json'


def partition_menu(n):
    return tuple((0, *tail) for tail in product((0, 1), repeat=n - 1) if any(tail))


def binary_orientations(groups):
    anchors = {groups.index(g) for g in set(groups)}
    remaining = [p for p in range(len(groups)) if p not in anchors]
    return tuple(sum(bit << (p - 1) for bit, p in zip(bits, remaining))
                 for bits in product((0, 1), repeat=len(remaining)))


def reduced(groups, reset, active):
    remap, first = {}, {}
    labels, signs = [], 0
    for i, p in enumerate(active):
        g = groups[p]
        labels.append(remap.setdefault(g, len(remap)))
        s = reset_sign(p, reset)
        if s != first.setdefault(g, s):
            signs |= 1 << (i - 1)
    return tuple(labels), signs


def representatives(n, active):
    result = {}
    multiplicities = Counter()
    for groups in partition_menu(n):
        for reset in binary_orientations(groups):
            key = reduced(groups, reset, active)
            multiplicities[key] += 1
            if key not in result:
                # Normalize chart and sign independently, including panels with no repeated moves.
                remap = {}
                for p in (*active, *range(n)):
                    remap.setdefault(groups[p], len(remap))
                relabelled = tuple(remap[g] for g in groups)
                canonical_reset = sum(1 << (p - 1) for i, p in enumerate(active)
                                      if p and i and key[1] & (1 << (i - 1)))
                assert reduced(relabelled, canonical_reset, active) == key
                result[key] = relabelled, canonical_reset
    return result, multiplicities


class Tagged:
    def __init__(self, base, groups):
        self.base, self.groups, self.prime = base, groups, base.prime
        self.named = sorted({(groups[p], g)
                             for p, row in enumerate(base.rows) for g in row if g is not None})
        self.ids = [(g, self.column(*g)) for g in self.named]
        self.scope = set(groups)
        self.alt = []
        for left, right in base.clauses:
            a, b = base.steps[left], base.steps[right]
            row_choices = []
            for orientation in (1, -1):
                row = {}
                for step, factor in ((b, 1), (a, -orientation)):
                    for site, weight in ((step.current, factor), (step.previous, -factor)):
                        if site != base.start:
                            add_scaled(row, {self.position(step.panel, site): 1}, weight, self.prime)
                row_choices.append(row)
            self.alt.append(row_choices)

    def column(self, group, glyph):
        return group * self.prime + glyph

    def position(self, panel, site):
        if site < self.prime:
            return self.column(self.groups[panel], site)
        assert site > self.prime
        return 2 * self.prime + site - self.prime - 1

    def system(self, reset, signature):
        joint = signature + (reset << self.base.rank)
        field = Echelon(self.prime)
        for i, mask in enumerate(self.base.tie_masks):
            negative = int(sign(mask, joint) < 0)
            field.insert(self.alt[i][negative].copy(), i)
        return field

    def projected(self, field):
        seen = {}
        forms = {}
        for name, col in self.ids:
            form = field.reduce({col: 1})[0]
            key = name[0], tuple(sorted(form.items()))
            if key in seen:
                other = seen[key]
                residual, terms = field.reduce({other: 1, col: self.prime - 1})
                assert not residual and terms
                return {'pair': (other, col), 'terms': sorted(terms.items())}, None
            seen[key] = col
            forms[name] = form
        return None, forms

    def complete(self, forms, seed, deadline):
        return solve_projected(forms, self.named, self.prime, seed, deadline,
                               dfs_seconds=max(0, deadline - process_time()))

    def witness(self, system, coordinates, reset, signature):
        p = self.prime
        for name, x in coordinates.items():
            system.insert({self.column(*name): 1, **({-1: -x % p} if x else {})})
        maps = {}
        for grp in self.scope:
            chart = {g: value for (k, g), value in coordinates.items() if k == grp}
            fill = sorted(set(range(p)) - set(chart.values()))
            chart.update(zip(sorted(set(range(p)) - set(chart)), fill))
            maps[grp] = [chart[g] for g in range(p)]
        latent = {}
        missing = []
        for (panel, t), site in self.base.erased.items():
            x = system.reduce({self.position(panel, site): 1})[0].get(-1, 0)
            latent[site] = x
            missing.append([panel, t, maps[self.groups[panel]].index(x)])
        negatives = self.base.lift(signature)
        moves = {}
        action_index = self.base.action_index

        def chart(panel, site):
            if site == p:
                return 0
            if site > p:
                return latent[site]
            return coordinates[self.groups[panel], site]

        for step in self.base.steps:
            step_sign = sign(1 << action_index[step.action], negatives)
            prefix_sign = sign(step.prefix, negatives)
            delta = chart(step.panel, step.current) - chart(step.panel, step.previous)
            offset = -step_sign * prefix_sign * reset_sign(step.panel, reset) * delta % p
            move = step_sign, offset
            assert moves.setdefault(step.action, move) == move
        return {'groups': self.groups, 'reset': reset, 'signature': signature,
                'charts': maps, 'moves': moves, 'predictions': missing}


def check_decks(base, witness, check_signature=True):
    groups, reset, p = witness['groups'], witness['reset'], base.prime
    assert len(groups) == len(base.words) and set(groups) <= {0, 1}
    assert not any(reset_sign(groups.index(g), reset) < 0 for g in set(groups))
    maps = {int(g): table for g, table in witness['charts'].items()}
    if set(maps) != set(groups):
        raise AssertionError('missing chart')
    moves = {int(g): move for g, move in witness['moves'].items()}
    assert set(moves) == set().union(*base.words)
    decks = []
    for i, group in enumerate(groups):
        chart = maps[group]
        assert sorted(chart) == list(range(p))
        deck = [None] * p
        reverse = reset_sign(i, reset) == -1
        for glyph, site in enumerate(chart):
            deck[(-site if reverse else site) % p] = glyph
        decks.append(tuple(deck))
    trace = LiteralTrace(base.words, base.rows, p, base.basis)
    if check_signature:
        signs = {action for action, (s, _) in moves.items() if s < 0}
        assert trace.signature(signs) == witness['signature']
    all_reads, reverse_visits = physical(base.words, decks, moves, p)
    latent = []
    for i, (actual, retained) in enumerate(zip(all_reads, base.rows)):
        for t, (g, expected) in enumerate(zip(actual, retained), 1):
            if expected is None:
                latent.append([i, t, g])
            else:
                assert g == expected
    assert latent == witness['predictions']
    return {'retained': sum(map(len, base.rows)) - len(latent), 'erased': len(latent),
            'reverse_visits': reverse_visits}


def independently_check_field(base, literal, current, reset, sig, reason):
    if (reset, sig) not in literal.face_terms:
        literal.face_terms[reset, sig] = (literal.ties_at(sig, reset), literal.action_signs(sig),
                                          {i + 1 for i in literal.selected(reset)}, {})
    ratios, negatives, reverse, cache = literal.face_terms[reset, sig]
    total, touched = Counter(), set()
    for tie, scale in reason['terms']:
        assert 0 < scale < base.prime and 0 <= tie < len(literal.ties) and tie not in touched
        touched.add(tie)
        if tie not in cache:
            term = adjacent_literal(literal, tie, ratios[tie], negatives, reverse)
            assert all(key[0] != 'name' for key in term)
            cache[tie] = term
        audit_add(total, cache[tie], scale)
    a, b = reason['pair']
    group, x = divmod(a, base.prime)
    other, y = divmod(b, base.prime)
    assert group == other and x != y and {('tagged', group, x), ('tagged', group, y)} <= current
    assert nonzero(total, base.prime) == {('tagged', group, x): 1, ('tagged', group, y): base.prime - 1}
    return len(touched)


def adjacent_literal(literal, tie, ratio, negatives, reverse):
    """Subtract consecutive literal inverse prefixes, retaining each final forward offset."""
    earlier, later = literal.ties[tie]
    row = Counter()
    for cell, factor in ((later, 1), (earlier, -ratio)):
        p, t = cell
        row[literal.current[cell]] += factor
        if t > 1:
            row[literal.current[p, t - 1]] -= factor
        action = literal.words[p][t - 1]
        coefficient = (-1) ** (len(literal.prefix[cell] & negatives) + (p in reverse))
        row['forward_offset', action] += coefficient * factor
    result = nonzero(row, literal.prime)
    assert all(key[0] != 'forward_offset' for key in result)
    return result


def literal_group(base, groups):
    literal = LiteralTrace(base.words, base.rows, base.prime, base.basis)
    literal.current = {cell: ('tagged', groups[cell[0]], value[1]) if value[0] == 'name' else value
                       for cell, value in literal.current.items()}
    literal.face_terms = {}
    return literal, set(literal.current.values())


def qualify_tiny(prime, deadline):
    two = [tuple(w) for k in (1, 2, 3) for w in product(range(2), repeat=k)]
    three = two[:6]
    actions = list(product((1, -1), range(prime)))
    bank = [{0: a, 1: b} for a, b in product(actions, repeat=2)]
    deck = tuple(range(prime))
    flipped = tuple(-i % prime for i in deck)
    counts = defaultdict(Counter)
    for n, word_menu in ((2, two), (3, three)):
        for words in product(word_menu, repeat=n):
            blank = tuple(tuple(0 for _ in word) for word in words)
            base = Reflected(words, blank, prime)
            trace = LiteralTrace(words, blank, prime, base.basis)
            physical_rows = []
            for moves in bank:
                bits = {a for a, (s, _) in moves.items() if s < 0}
                ordinary = gather_rows(words, (deck,) * n, moves, prime)
                reversed_charts = gather_rows(words, (flipped,) * n, moves, prime)
                physical_rows.append((trace.signature(bits), ordinary, reversed_charts))
            for groups in partition_menu(n):
                for reset in binary_orientations(groups):
                    for erase_last in (False, True):
                        checkpoint(deadline)
                        sequence = [(p, t) for p, word in enumerate(words) for t in range(len(word))
                                    if not (erase_last and (p, t) == (n - 1, len(words[-1]) - 1))]
                        cells = [[a for a in sequence if groups[a[0]] == g] for g in range(2)]

                        def canon(reads):
                            labels = [{}, {}]
                            output = [list(row) for row in blank]
                            if erase_last:
                                output[-1][-1] = None
                            for p, t in sequence:
                                mapping = labels[groups[p]]
                                output[p][t] = mapping.setdefault(reads[p][t], len(mapping))
                            return tuple(map(tuple, output))

                        expected = defaultdict(set)
                        for sig, ordinary, reflected in physical_rows:
                            expected[canon([a if reset_sign(i, reset) == 1 else b for i, (a, b) in
                                            enumerate(zip(ordinary, reflected))])].add(sig)
                        for group_pattern in product(*(list(partitions(len(line), prime)) for line in cells)):
                            rows = [list(row) for row in blank]
                            if erase_last:
                                rows[-1][-1] = None
                            for line, values in zip(cells, group_pattern):
                                for (p, t), g in zip(line, values):
                                    rows[p][t] = g
                            rows = tuple(map(tuple, rows))
                            template = Reflected(words, rows, prime)
                            model = Tagged(template, groups)
                            for sig in range(base.signatures):
                                field = model.system(reset, sig)
                                collision, forms = model.projected(field)
                                if collision:
                                    literal, positions = literal_group(template, groups)
                                    counts[n]['field_terms'] += independently_check_field(
                                        template, literal, positions, reset, sig, collision)
                                    actual = False
                                else:
                                    coordinates, stats = model.complete(forms, 1, deadline)
                                    actual = coordinates is not None
                                    if actual:
                                        witness = model.witness(field, coordinates, reset, sig)
                                        check_decks(template, witness)
                                    else:
                                        assert stats.get('dfs_exhausted')
                                        counts[n]['finite_oracle_exhaustion'] += 1
                                assert actual == (sig in expected[rows]), (words, groups, reset, rows, sig)
                                counts[n].update(faces=1, compatible=int(actual), excluded=int(not actual))
                            counts[n]['patterns'] += 1
    return counts


def inherited(primary, masks):
    archived = load(PRIOR)['selected']
    witness = archived['witness']
    assert witness['orbit_size'] == PRIME and len(set(archived['partition'])) == 3
    decks = witness['reset_decks']
    assert all((a == b) == (decks[i] == decks[j]) for i, a in enumerate(archived['partition'])
               for j, b in enumerate(archived['partition']))
    moves = {a: (1, -d % PRIME) for a, d in witness['action_scalars']}
    rows, visits = physical(primary.words, decks, moves, PRIME)
    assert rows == primary.rows
    assert len(moves) == 862
    return {'receipt_sha256': digest(PRIOR), 'partition': archived['partition'], 'actions': len(moves),
            'distinct_charts': len({tuple(deck) for deck in decks}), 'reverse_visits': visits,
            'replayed_reads': sum(map(len, rows)),
            'retained_by_arm': {arm: sum(map(len, rows)) - len(mask) for arm, mask in masks.items()}}


def full_controls():
    began, wall = process_time(), monotonic()
    order, shape = reconstruct()
    words = order.words
    masks, _ = registered(shape)
    rng = Random(SEED)
    receipts = []
    replay_cpu = 0.0
    for draw in range(8):
        groups, reset, charts, moves, resets, arbitrary = paired_control(words, rng)
        plant, null = [gather_rows(words, decks, moves, PRIME) for decks in (resets, arbitrary)]
        started = process_time()
        assert physical(words, resets, moves, PRIME)[0] == plant
        assert physical(words, arbitrary, moves, PRIME)[0] == null
        replay_cpu += process_time() - started
        stats = {}
        for arm, mask in masks.items():
            stats[arm] = {}
            for name, packet in (('reflected', plant), ('arbitrary', null)):
                rows = erase(packet, mask)
                base = Reflected(words, rows, PRIME)
                if name == 'reflected':
                    started = process_time()
                    proof = {'groups': groups, 'reset': reset,
                             'charts': {g: [chart.index(x) for x in range(PRIME)]
                                        for g, chart in enumerate(charts)},
                             'predictions': [[p, t, packet[p][t - 1]] for p, t in sorted(mask)],
                             'moves': moves}
                    stats[arm]['supplied'] = check_decks(base, proof, check_signature=False)
                    replay_cpu += process_time() - started
                model = Tagged(base, groups)
                literal, current = literal_group(base, groups)
                solutions = Counter()
                deadline = min(began + 300, process_time() + 8)
                try:
                    for r in binary_orientations(groups):
                        for sig in range(base.signatures):
                            checkpoint(deadline)
                            field = model.system(r, sig)
                            collision, forms = model.projected(field)
                            if collision:
                                started = process_time()
                                independently_check_field(base, literal, current, r, sig, collision)
                                replay_cpu += process_time() - started
                                solutions['excluded'] += 1
                            else:
                                try:
                                    coordinates, _ = model.complete(
                                        forms, SEED + draw, min(deadline, process_time() + .25))
                                except BudgetReached:
                                    coordinates = None
                                if coordinates is not None:
                                    started = process_time()
                                    check_decks(base, model.witness(field, coordinates, r, sig))
                                    replay_cpu += process_time() - started
                                    solutions['witness'] += 1
                                    break
                                solutions['unknown'] += 1
                        if solutions['witness']:
                            break
                except BudgetReached:
                    solutions['cap'] += 1
                if name == 'reflected':
                    assert solutions['excluded'] < len(binary_orientations(groups)) * base.signatures
                stats[arm][name] = solutions
        receipts.append({'groups': groups, 'reset': reset, 'arms': stats})
        print('two-chart control pair', draw + 1, 'elapsed CPU', round(process_time() - began, 3), flush=True)
    save('two_controls', {'seed': SEED, 'controls': receipts, 'replay_cpu_seconds': replay_cpu,
                          'search_cpu_seconds': process_time() - began - replay_cpu,
                          'wall_seconds': monotonic() - wall})


def paired_control(words, rng):
    groups = rng.choice(partition_menu(len(words)))
    reset = rng.choice(binary_orientations(groups))
    charts = [tuple(rng.sample(range(PRIME), PRIME)) for _ in range(2)]
    moves = {a: (rng.choice((1, -1)), rng.randrange(PRIME)) for a in dict.fromkeys(sum(words, ()))}
    reflected = [tuple(charts[g][reset_sign(i, reset) * site % PRIME] for site in range(PRIME))
                 for i, g in enumerate(groups)]
    arbitrary = [tuple(rng.sample(range(PRIME), PRIME)) for _ in words]
    return groups, reset, charts, moves, reflected, arbitrary


def reduced_controls():
    began, wall = process_time(), monotonic()
    source, shape = reconstruct()
    masks, _ = registered(shape)
    receipts = []
    replay_cpu = 0.0
    rng = Random(SEED)
    given = load(RESULTS / 'two_controls.json')['controls']
    for draw in range(8):
        groups, planted_reset, _, moves, reflected, arbitrary = paired_control(source.words, rng)
        assert (list(groups), planted_reset) == (given[draw]['groups'], given[draw]['reset'])
        pair = {'groups': groups, 'planted_reset': planted_reset, 'arms': {}}
        for arm, mask in masks.items():
            pair['arms'][arm] = {}
            for label, decks in (('reflected', reflected), ('arbitrary', arbitrary)):
                rows = erase(gather_rows(source.words, decks, moves, PRIME), mask)
                base = Reflected(source.words, rows, PRIME)
                model = Tagged(base, groups)
                literal, names = literal_group(base, groups)
                table, multiplicity = {}, Counter()
                for reset in binary_orientations(groups):
                    for signature in range(base.signatures):
                        joint = signature + (reset << base.rank)
                        form = sum(parity(v & joint) << i for i, v in enumerate(base.tie_masks))
                        multiplicity[form] += 1
                        table.setdefault(form, (reset, signature))
                started = process_time()
                # Count the same identical systems from raw literal prefixes, without the bitset masks.
                independent_table = Counter()
                raw_actions = [{i for i in range(base.rank) if signature & (1 << i)}
                               for signature in range(base.signatures)]
                for reset in binary_orientations(groups):
                    reversed_panels = {i + 1 for i in literal.selected(reset)}
                    reactions = [(left[0] in reversed_panels) != (right[0] in reversed_panels)
                                 for left, right in literal.ties]
                    for bits in raw_actions:
                        form = sum(1 << i for i, (prefix, flip) in
                                   enumerate(zip(literal.forms, reactions)) if bool(len(prefix & bits) % 2) != flip)
                        independent_table[form] += 1
                assert independent_table == multiplicity
                planted_sig = literal.signature({a for a, (s, _) in moves.items() if s < 0})
                planted_joint = planted_sig + (planted_reset << base.rank)
                planted_effective = sum(parity(v & planted_joint) << i for i, v in enumerate(base.tie_masks))
                replay_cpu += process_time() - started
                counts = Counter(expected=sum(multiplicity.values()), representative_systems=len(table))
                if label == 'reflected':
                    failure, _ = model.projected(model.system(planted_reset, planted_sig))
                    assert failure is None
                    counts['generating_face_survived'] = 1
                surviving = []
                for form, (reset, signature) in table.items():
                    if process_time() - began - replay_cpu >= 89 or replay_cpu >= 54:
                        break
                    field = model.system(reset, signature)
                    failure, _ = model.projected(field)
                    if failure is not None:
                        assert label != 'reflected' or form != planted_effective
                        started = process_time()
                        counts['field_terms'] += independently_check_field(
                            base, literal, names, reset, signature, failure)
                        replay_cpu += process_time() - started
                        counts['excluded'] += multiplicity[form]
                    else:
                        counts['linear_survivors'] += multiplicity[form]
                        surviving.append(form)
                counts['unchecked'] = counts['expected'] - counts['excluded'] - counts['linear_survivors']
                if label == 'reflected':
                    assert planted_effective in surviving or counts['unchecked']
                pair['arms'][arm][label] = counts
        receipts.append(pair)
        print('reduced two-chart control pair', draw + 1, 'elapsed CPU', round(process_time() - began, 3),
              flush=True)
    save('two_reduced_controls', {'seed': SEED, 'controls': receipts, 'replay_cpu_seconds': replay_cpu,
                                  'search_cpu_seconds': process_time() - began - replay_cpu,
                                  'wall_seconds': monotonic() - wall})


def packed(data):
    raw = json.dumps(data, separators=(',', ':'), sort_keys=True).encode()
    return {'raw_sha256': sha256(raw).hexdigest(),
            'buffer': b85encode(zlib.compress(raw, 9)).decode()}


def unpacked(record):
    raw = zlib.decompress(b85decode(record['buffer']))
    assert sha256(raw).hexdigest() == record['raw_sha256']
    return json.loads(raw)


def search_arm(base, deadline):
    active = tuple(sorted({base.steps[i].panel for tie in base.clauses for i in tie}))
    reps, sizes = representatives(len(base.words), active)
    assertions = []
    unresolved = []
    reasons, ids = [], {}
    candidates = []
    witnesses = []
    meta = {}
    for key, (groups, reset) in sorted(reps.items()):
        model = Tagged(base, groups)
        for sig in range(base.signatures):
            if process_time() >= deadline:
                return {'active': active, 'records': assertions, 'reasons': reasons, 'witnesses': witnesses,
                        'unresolved': unresolved, 'representatives': len(reps),
                        'search_cap': True, 'completion': meta}
            field = model.system(reset, sig)
            reason, forms = model.projected(field)
            if reason:
                signature = repr(reason)
                if signature not in ids:
                    ids[signature] = len(reasons)
                    reasons.append(reason)
                assertions.append([key, sig, ids[signature]])
            else:
                # Untied glyphs are still all-different, but can be filled from spare sites.
                incident = {col for pair in model.alt for row in pair for col in row}
                touched = sum(model.column(*g) in incident for g in forms)
                candidates.append((touched, key, sig))
    meta['collision_free_representatives'] = len(candidates)
    print('two-chart linear census', len(assertions), 'field exclusions and',
          meta['collision_free_representatives'], 'collision-free representatives', flush=True)
    for i, (_, key, signature) in enumerate(sorted(candidates)):
        if process_time() >= deadline:
            break
        groups, reset = reps[key]
        model = Tagged(base, groups)
        field = model.system(reset, signature)
        no_collision, forms = model.projected(field)
        assert no_collision is None
        try:
            coordinates, stats = model.complete(forms, SEED + i, min(deadline, process_time() + 4))
        except BudgetReached:
            coordinates, stats = None, {'cap': True}
        if coordinates is not None:
            witness = model.witness(field, coordinates, reset, signature)
            witnesses.append({'representative': key, 'solution': witness, 'solver': stats})
            break
        unresolved.append({'representative': key, 'signature': signature, 'finite': stats})
        if (i + 1) % 25 == 0:
            print('two-chart completions attempted', i + 1, flush=True)
    assert sum(sizes.values()) == 255 * 128
    return {'active': active, 'records': assertions, 'reasons': reasons, 'witnesses': witnesses,
            'unresolved': unresolved, 'representatives': len(reps), 'search_cap': process_time() >= deadline,
            'completion': meta}


def independent_multiplicities(n, active):
    """Choose chart-1 members, then independently orient all panels within actual groups."""
    spectrum = Counter()
    representative = {}
    active = set(active)
    for bits in range(1, 1 << (n - 1)):
        blocks = ([0], [])
        for p in range(1, n):
            blocks[bool(bits & (1 << (p - 1)))].append(p)
        group_order = sorted(blocks, key=lambda group: min(active & set(group), default=n))
        labels = tuple(next(g for g, block in enumerate(group_order) if p in block) for p in range(n))
        relative = tuple(labels[p] for p in sorted(active))
        anchored = {min(block) for block in blocks}
        other = [p for p in range(n) if p not in anchored]
        for neg in product((False, True), repeat=len(other)):
            negative = {p for p, reversed_chart in zip(other, neg) if reversed_chart}
            anchors = {g: min(active & set(block), default=n) for g, block in enumerate(group_order)}
            adjusted = {p for p in active if (p in negative) != (anchors[labels[p]] in negative)}
            relative_sign = sum(1 << (i - 1) for i, p in enumerate(sorted(active)) if i and p in adjusted)
            key = relative, relative_sign
            spectrum[key] += 1
            canonical = sum(1 << (p - 1) for p in adjusted)
            representative[key] = labels, canonical
    return spectrum, representative


def audit_arm(base, result, deadline):
    source = LiteralTrace(base.words, base.rows, base.prime, base.basis)
    active = tuple(sorted({cell[0] for pair in source.ties for cell in pair}))
    assert list(active) == result['active']
    assert all(len(source.visits[a]) == 1 for p, word in enumerate(base.words)
               if p not in active for a in word)
    counts, reps = independent_multiplicities(len(base.words), active)
    assert len(reps) == result['representatives'] and sum(counts.values()) == 255 * 128
    traces, covered = {}, set()
    total, fields = 0, 0
    replay_cut = False
    for (groups, orientation), signature, proof_id in result['records']:
        if process_time() >= deadline:
            replay_cut = True
            break
        key = tuple(groups), orientation
        assert key in reps and 0 <= signature < base.signatures and (key, signature) not in covered
        if reps[key][0] not in traces:
            g = reps[key][0]
            traces[g] = literal_group(base, g)
        literal, current = traces[reps[key][0]]
        assert 0 <= proof_id < len(result['reasons'])
        fields += independently_check_field(base, literal, current, reps[key][1], signature,
                                           result['reasons'][proof_id])
        covered.add((key, signature))
        total += counts[key]
    witnesses = []
    for witness in result['witnesses']:
        solution = witness['solution']
        key = reduced(solution['groups'], solution['reset'], active)
        assert key == (tuple(witness['representative'][0]), witness['representative'][1])
        assert (key, solution['signature']) not in covered
        witnesses.append({'full_faces_represented': counts[key],
                          'physical': check_decks(base, solution)})
    volume = sum(counts.values()) * base.signatures
    assert total <= volume
    return {'active_panels': active, 'partitions': 255, 'reset_patterns_per_partition': 128,
            'action_signatures': base.signatures, 'full_faces': volume,
            'representative_faces': len(counts) * base.signatures,
            'field_excluded_representatives': len(covered), 'field_excluded_full_faces': total,
            'literal_terms_checked': fields, 'remaining_full_faces': volume - total,
            'status': 'SAT' if witnesses else 'UNSAT' if total == volume else 'UNKNOWN',
            'replay_cap': replay_cut, 'witnesses': witnesses}


def budget_available():
    measured = (
        'tiny3', 'tiny5', 'controls', 'audit', 'affine_audit', 'scale_audit',
        'depart_audit', 'two_reduced_controls', 'two_controls', 'two_tiny3',
        'two_tiny5', 'native_controls', 'two_unmasked_audit', 'two_audit', 'native_union', 'chart_sum_audit',
    )
    charged = 15.0  # Conservatively charge the interrupted first full control attempt.
    for name in measured:
        path = RESULTS / f'{name}.json'
        if path.is_file():
            record = load(path)
            charged += record.get('replay_cpu_seconds', record.get('qualification_cpu_seconds', 0))
    return max(0, min(145, 690 - charged))


def verify_adjacent(trace, deadline):
    """Check all quotient lifts against the fully expanded literal prefix implementation."""
    checked = 0
    for sig in range(1 << len(trace.basis)):
        negatives = trace.action_signs(sig)
        ratio = trace.ties_at(sig, 0)
        for i, factor in enumerate(ratio):
            checkpoint(deadline)
            actual = adjacent_literal(trace, i, factor, negatives, set())
            expected = trace.literal_tie(i, factor, negatives, set())
            assert actual == expected
            checked += 1
    return checked


def main(stage):
    began, wall = process_time(), monotonic()
    if stage.startswith('tiny'):
        p = int(stage[-1])
        sample = qualify_tiny(p, began + 190)
        save(f'two_{stage}', {'prime': p, 'counts': sample,
                              'qualification_cpu_seconds': process_time() - began,
                              'wall_seconds': monotonic() - wall})
        print('two-chart', p, dict(sample), flush=True)
    elif stage == 'controls':
        full_controls()
    elif stage == 'reduced_controls':
        reduced_controls()
    elif stage == 'search':
        for required in ('two_tiny3', 'two_tiny5', 'two_controls'):
            assert (RESULTS / f'{required}.json').is_file()
        primary, shape = reconstruct()
        masks, _ = registered(shape)
        for arm, mask in masks.items():
            start = process_time()
            result = search_arm(Reflected(primary.words, erase(primary.rows, mask), PRIME),
                                min(began + 1_850, start + 900))
            save(f'two_{arm}', {'outcome': packed(result), 'search_cpu_seconds': process_time() - start})
            print(arm, 'two charts', len(result['records']), 'field exclusions,',
                  len(result['witnesses']), 'witnesses', flush=True)
        save('two_search_timing', {'search_cpu_seconds': process_time() - began,
                                   'wall_seconds': monotonic() - wall})
    else:
        other, shape, _ = independent_inventory()
        masks, _ = registered(shape)
        deadline = began + budget_available()
        path = RESULTS / 'two_unmasked_audit.json'
        if stage == 'audit' and path.is_file():
            saved = load(path)
            assert saved['decision_sha256'] == digest(RESULTS / 'two_unmasked.json')
            assert saved['first_prefix_checks'] == 64 * 165
            report = {'unmasked': saved['arm']}
            original_prefix_checks = saved['first_prefix_checks']
        else:
            template = Reflected(other.words, other.rows, PRIME)
            literal = LiteralTrace(template.words, template.rows, PRIME, template.basis)
            original_prefix_checks = verify_adjacent(literal, deadline)
            report = {}
        if stage == 'audit_unmasked':
            decision = RESULTS / 'two_unmasked.json'
            entity = unpacked(load(decision)['outcome'])
            value = audit_arm(template, entity, deadline)
            assert value['status'] == 'UNSAT'
            save('two_unmasked_audit', {'arm': value, 'decision_sha256': digest(decision),
                                        'first_prefix_checks': original_prefix_checks,
                                        'replay_cpu_seconds': process_time() - began,
                                        'wall_seconds': monotonic() - wall})
            print(value, flush=True)
            return
        for arm, mask in masks.items():
            if arm in report:
                continue
            prior = unpacked(load(RESULTS / f'two_{arm}.json')['outcome'])
            report[arm] = audit_arm(Reflected(other.words, erase(other.rows, mask), PRIME), prior, deadline)
        report['archived_upper'] = inherited(other, masks)
        save('two_audit', {'arms': report, 'literal_prefix_checks': original_prefix_checks,
                           'replay_cpu_seconds': process_time() - began,
                           'wall_seconds': monotonic() - wall})
        print(report, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('tiny3', 'tiny5', 'controls', 'reduced_controls', 'search',
                                         'audit_unmasked', 'audit'))
    main(parser.parse_args().stage)
