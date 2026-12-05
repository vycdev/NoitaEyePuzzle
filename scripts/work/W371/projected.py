"""Clausal proofs of the sign-coupled model projected onto prefix parity."""

from collections import Counter, defaultdict
from itertools import product
from time import process_time

from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, evaluate, find_injective
from field import complete_fixed
from replay import Ascending, independent_row, raw_parity
from rup import RUP


def projection(primary):
    pivots, basis, forms = {}, [], []
    for i, (a, b) in enumerate(primary.clauses):
        mask = primary.steps[a].prefix ^ primary.steps[b].prefix
        image = 0
        for lead, (row, expansion) in sorted(pivots.items(), reverse=True):
            if mask & lead:
                mask ^= row
                image ^= expansion
        if mask:
            basis.append(i)
            image ^= 1 << (len(basis) - 1)
            pivots[1 << (mask.bit_length() - 1)] = mask, image
            image = 1 << (len(basis) - 1)
        forms.append(image)
    return basis, forms


def parity(mask):
    return bin(mask).count('1') % 2


def blocking(mask, value, rank):
    return tuple(-(i + 1) if value & (1 << i) else i + 1 for i in range(rank) if mask & (1 << i))


def solve(primary, deadline, rank_limit=12, finite_limit=100000):
    began = process_time()
    basis, forms = projection(primary)
    rank = len(basis)
    stats = {'rank': rank, 'signature_space': 1 << rank, 'started_faces': 0, 'covered_faces': 0,
             'finite_nodes': 0}
    if rank > rank_limit:
        return {'status': 'UNKNOWN', 'reason': 'rank cap', 'stats': stats}
    p = primary.prime
    groups = defaultdict(list)
    for i, mask in enumerate(forms):
        groups[mask].append(i)
    order = [i for _, indices in sorted(groups.items(), key=lambda pair: (-len(pair[1]), pair[1][0]))
             for i in indices]
    alternatives = [[primary.branch(i, sign)[0] for sign in (0, 1)] for i in range(len(forms))]
    scope = (primary.start, *primary.cards)
    reasons = []
    covered = []
    face_limit = (1 << rank) - 1
    anchors = {-2: {primary.cards[0]: 1}, -1: {primary.cards[1]: 1, -1: p - 1}}

    def linear_face(value):
        field = Echelon(p)
        for origin, equation in anchors.items():
            field.insert(equation.copy(), origin)
        for i in order:
            equation = alternatives[i][parity(forms[i] & value)]
            remaining, terms = field.reduce(equation.copy())
            if set(remaining) == {-1}:
                reason = {i: 1}
                add_scaled(reason, terms, -1, p)
                factor = pow(remaining[-1], -1, p)
                return 'constant', [], {j: c * factor % p for j, c in reason.items()}
            field.insert(equation.copy(), i)
            seen = {}
            for card in primary.cards:
                reduced, _ = field.reduce({card: 1})
                signature = tuple(sorted(reduced.items()))
                other = seen.get(signature)
                if other is not None:
                    zero, reason = field.reduce({other: 1, card: p - 1})
                    assert not zero
                    return 'collision', [other, card], reason
                seen[signature] = card
        free = sorted(set(scope) - set(field.pivots))
        mappings = [field.reduce({card: 1})[0] for card in scope]
        equations = [[form.get(var, 0) for var in (-1, *free)] for form in mappings]
        choice, nodes = find_injective(equations, p, deadline)
        stats['finite_nodes'] += nodes
        if choice is not None:
            chart = dict(zip(scope, evaluate(equations, choice, p)))
            witness = complete_fixed(primary, primary.witness(chart))
            assert witness is not None
            return 'witness', witness, {}
        if p ** len(free) > finite_limit:
            raise BudgetReached
        return 'finite', [], {i: 1 for i in range(len(forms))}

    try:
        for value in range(1 << rank):
            checkpoint(deadline)
            if any(value & mask == forbidden for mask, forbidden in covered):
                stats['covered_faces'] += 1
                continue
            stats['started_faces'] += 1
            kind, result, terms = linear_face(value)
            if kind == 'witness':
                return {'status': 'SAT', 'witness': result, 'stats': stats, 'cpu_seconds': process_time() - began}
            needed = 0
            for i in terms:
                if i >= 0:
                    needed |= forms[i]
            if kind == 'finite':
                needed = face_limit
                terms = {}
            reasons.append({'clause': blocking(needed, value, rank), 'kind': kind,
                            'pair': result, 'terms': sorted(terms.items())})
            covered.append((needed, value & needed))
    except BudgetReached:
        return {'status': 'UNKNOWN', 'reason': 'certificate budget', 'stats': stats,
                'cpu_seconds': process_time() - began}

    derivation = []
    checker = RUP(item['clause'] for item in reasons)

    def close(prefix, depth):
        if not checker.conflicts(tuple(-lit for lit in prefix)):
            assert depth < rank
            close((*prefix, depth + 1), depth + 1)
            close((*prefix, -(depth + 1)), depth + 1)
            assert checker.conflicts(tuple(-lit for lit in prefix))
        checker.add(prefix)
        derivation.append(prefix)

    close((), 0)
    return {'status': 'UNSAT', 'certificate': {'basis_ties': basis, 'reasons': reasons, 'rup': derivation},
            'stats': stats, 'cpu_seconds': process_time() - began}


def verify(other, certificate, deadline=float('inf'), finite_limit=100000):
    """Replay literal prefix sets, original modular sums and the final Boolean proof."""
    basis_ties = certificate['basis_ties']
    rank = len(basis_ties)
    assert rank <= 12 and len(set(basis_ties)) == rank
    original_masks = [frozenset(raw_parity(other, i, False)[0]) for i in range(len(other.clauses))]
    independent = {frozenset(): 0}
    for j, tie in enumerate(basis_ties):
        assert 0 <= tie < len(original_masks)
        m = original_masks[tie]
        fresh = {row ^ m: coefficients | (1 << j) for row, coefficients in independent.items()}
        assert not independent.keys() & fresh.keys()
        independent.update(fresh)
    forms = [independent[mask] for mask in original_masks]
    p = other.prime
    anchors = {-2: {other.cards[0]: 1}, -1: {other.cards[1]: 1, -1: p - 1}}
    clauses = []
    terms_checked = finite_checked = 0

    def finite(face):
        nonlocal finite_checked
        system = Ascending(p)
        for row in anchors.values():
            system.insert(row)
        for i, form in enumerate(forms):
            system.insert(independent_row(other, i, parity(form & face)))
        assert system.constant not in system.pivots
        free = sorted(set(other.cards + (other.start,)) - set(system.pivots))
        assert p ** len(free) <= finite_limit
        for values in product(range(p), repeat=len(free)):
            checkpoint(deadline)
            coords = dict(zip(free, values))
            coords[system.constant] = 1
            for col, row in sorted(system.pivots.items(), reverse=True):
                coords[col] = -sum(coef * coords[v] for v, coef in row.items() if col != v) % p
            assert len({coords[g] for g in other.cards}) < len(other.cards)
            finite_checked += 1

    for item in certificate['reasons']:
        checkpoint(deadline)
        clause = tuple(item['clause'])
        assert len({abs(lit) for lit in clause}) == len(clause)
        assert all(1 <= abs(lit) <= rank for lit in clause)
        specified = sum(1 << (abs(lit) - 1) for lit in clause)
        values = sum(1 << (-lit - 1) for lit in clause if lit < 0)
        if item['kind'] == 'finite':
            assert len(clause) == rank and not item['terms'] and not item['pair']
            finite(values)
        else:
            total = Counter()
            used = set()
            for i, scale in item['terms']:
                assert i not in used and -2 <= i < len(forms) and 0 < scale < p
                used.add(i)
                if i < 0:
                    row = anchors[i]
                else:
                    assert not forms[i] & ~specified
                    row = independent_row(other, i, parity(forms[i] & values))
                for col, coefficient in row.items():
                    total[col] += scale * coefficient
                terms_checked += 1
            total = {col: value % p for col, value in total.items() if value % p}
            if item['kind'] == 'collision':
                a, b = item['pair']
                assert a != b and a in other.cards and b in other.cards
                assert total == {a: 1, b: p - 1}
            else:
                assert item['kind'] == 'constant' and not item['pair'] and total == {-1: 1}
        clauses.append(clause)
    checker = RUP(clauses)
    proof = certificate['rup']
    assert proof and not proof[-1]
    for row in proof:
        checkpoint(deadline)
        assert len({abs(lit) for lit in row}) == len(row)
        assert all(1 <= abs(lit) <= rank for lit in row)
        assert checker.conflicts(tuple(-lit for lit in row))
        checker.add(row)
    return {'basis_rank': rank, 'raw_prefix_masks': len(forms), 'field_clauses': len(clauses),
            'field_terms': terms_checked, 'rup_steps': len(proof), 'finite_charts_replayed': finite_checked}
