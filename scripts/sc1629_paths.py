"""Exact implications of short observed card paths on shared W4 row arcs."""
from collections import Counter
from hashlib import sha256
from itertools import pairwise, product

from sc1409_replay_sat import FALSE, TRUE


CLAUSE_LIMIT = 250_000


class ClauseLimitExceeded(Exception):
    pass


def anchors(case):
    occurrences = Counter()
    unique = set()
    for crib, glyphs in zip(case.crib, case.ciphertext, strict=True):
        assert None not in crib and len(crib) == len(glyphs)
        for gap in (2, 3):
            for i in range(len(crib) - gap):
                start = case.readers[crib[i]]
                end = case.readers[crib[i + gap]]
                equal = glyphs[i] == glyphs[i + gap]
                if equal or (gap == 2 and (start - 2) % case.n == end):
                    occurrences[gap, equal] += 1
                    unique.add((tuple(crib[i:i + gap]), start, end, equal))
    return occurrences, sorted(unique)


def clauses(case, moves):
    """Build clauses from forward arcs, indexed by pre-advance source slot."""
    raw, relations = anchors(case)
    distinct = Counter((len(block), equal) for block, _, _, equal in relations)
    seen = set()
    ordered = []
    for block, start, end, equal in relations:
        for intermediate in product(range(case.n), repeat=len(block) - 1):
            arcs = [moves[letter].forward[old].get(new, FALSE)
                    for letter, (old, new) in zip(block, pairwise((start, *intermediate, end)), strict=True)]
            # A complete row assignment chooses a unique path. For its
            # intermediate slots, the final arc must agree with glyph equality.
            terms = {-lit for lit in arcs[:-1]}
            terms.add(arcs[-1] if equal else -arcs[-1])
            terms.discard(FALSE)
            if TRUE in terms or any(-lit in terms for lit in terms):
                continue
            clause = tuple(sorted(terms))
            if clause in seen:
                continue
            if len(ordered) == CLAUSE_LIMIT:
                raise ClauseLimitExceeded(f'At least {CLAUSE_LIMIT + 1} distinct extra clauses')
            seen.add(clause)
            ordered.append(clause)
    digest = sha256()
    for clause in ordered:
        digest.update((' '.join(map(str, clause)) + ' 0\n').encode('ascii'))
    labels = ((2, True, 'equal_gap_2'), (3, True, 'equal_gap_3'), (2, False, 'different_gap_2'))
    metrics = dict(raw_anchors={label: raw[d, e] for d, e, label in labels},
                   unique_anchors={label: distinct[d, e] for d, e, label in labels},
                   repeated_row_anchors=sum(len(set(block)) < len(block) for block, *_ in relations),
                   clauses=len(ordered), sizes=dict(sorted(Counter(map(len, ordered)).items())),
                   dimacs_lines_sha256=digest.hexdigest())
    return ordered, metrics


def append(pool):
    if pool.names is None:
        return None
    extra, metrics = clauses(pool.case, pool.moves)
    with pool.formula.section('sc1629_shortmoves'):
        for clause in extra:
            pool.formula.add(*clause)
    return metrics
