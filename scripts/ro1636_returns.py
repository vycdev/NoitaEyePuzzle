"""Encode 4–12 update same-card returns with only move arcs and slot markers."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise

from sc1409_replay_sat import FALSE, TRUE


GAPS = range(4, 13)
CLAUSE_BUDGET = 73_000
FRACTION = 100


def observations(case):
    """Collapse shared-trie occurrences before counting identical row relations."""
    raw = Counter()
    seen = {}
    relations = defaultdict(list)
    for body, (text, glyphs) in enumerate(zip(case.crib, case.ciphertext, strict=True)):
        assert None not in text and len(text) == len(glyphs)
        for gap in GAPS:
            for pos in range(len(text) - gap):
                end = pos + gap
                if glyphs[pos] != glyphs[end]:
                    continue
                raw[gap] += 1
                relation = (tuple(text[pos:end]), case.readers[text[pos]], case.readers[text[end]])
                occurrence = (tuple(glyphs[:end + 1]), pos)
                if occurrence in seen:
                    assert seen[occurrence] == relation
                    continue
                seen[occurrence] = relation
                relations[relation].append((body, pos))
    return raw, relations


def select(case, budget):
    raw, relations = observations(case)
    queues = []
    for gap in GAPS:
        same_length = [rel for rel in relations if len(rel[0]) == gap]
        same_length.sort(key=lambda rel: ((rel[1] - gap) % case.n == rel[2],
                                           -len(relations[rel]), rel))
        queues.append(iter(same_length))
    selected = []
    bound = 0
    while queues:
        remaining = []
        for queue in queues:
            relation = next(queue, None)
            if relation is None:
                continue
            word, start, end = relation
            cost = (len(word) - 1) * case.n**2
            if budget is not None and bound + cost > budget:
                continue
            bound += cost
            selected.append(dict(word=list(word), start=start, end=end,
                                 observations=[list(where) for where in relations[relation]]))
            remaining.append(queue)
        queues = remaining
    counts = dict(
        raw_by_gap=dict(sorted(raw.items())),
        shared_prefix_deduplicated=sum(map(len, relations.values())),
        distinct_by_gap=dict(sorted(Counter(len(word) for word, *_ in relations).items())),
        distinct_relations=len(relations),
        selected_by_gap=dict(sorted(Counter(len(item['word']) for item in selected).items())),
        selected_relations=len(selected),
        selected_nonadvance=sum((item['start'] - len(item['word'])) % case.n != item['end']
                                for item in selected),
        selected_repeated_letters=sum(len(set(item['word'])) < len(item['word']) for item in selected),
        clause_upper_bound=bound)
    return selected, counts


def markers(formula, moves, word, start, end, emit):
    """Require the only marked start slot to reach the only marked end slot."""
    n = len(moves[0].forward)
    layers = [[TRUE if site == start else FALSE for site in range(n)]]
    layers.extend([formula.fresh() for _ in range(n)] for _ in word[1:])
    layers.append([TRUE if site == end else FALSE for site in range(n)])
    for letter, (before, after) in zip(word, pairwise(layers), strict=True):
        for old, destinations in enumerate(moves[letter].forward):
            if before[old] == FALSE:
                continue
            for new, arc in destinations.items():
                terms = (-arc, -before[old], after[new])
                if TRUE not in terms:
                    emit(tuple(lit for lit in terms if lit != FALSE))
    return layers


def append(pool, enforce_fraction=True):
    formula = pool.formula
    stock = formula.counts()
    if pool.names is None:
        assert not enforce_fraction
        return dict(selection=[], selected_relations=0, selected_by_gap={}, added=dict.fromkeys(stock, 0))

    selected, counts = select(pool.case, CLAUSE_BUDGET if enforce_fraction else None)
    digest = sha256()
    sizes = Counter()

    def emit(clause):
        formula.raw(clause)
        digest.update((' '.join(map(str, clause)) + ' 0\n').encode('ascii'))
        sizes[len(clause)] += 1

    with formula.section('same_card_returns'):
        for relation in selected:
            markers(formula, pool.moves, relation['word'], relation['start'], relation['end'], emit)
    added = {name: value - stock[name] for name, value in formula.counts().items()}
    assert added['clauses'] == sum(sizes.values()) <= counts['clause_upper_bound']
    if enforce_fraction:
        assert counts['clause_upper_bound'] <= CLAUSE_BUDGET <= stock['clauses'] // FRACTION
        assert selected
    # JSON round trips this with the same keys in both the plan and timed worker.
    return counts | dict(selection=selected, stock=stock, added=added, clause_sizes=dict(sorted(sizes.items())),
                         dimacs_lines_sha256=digest.hexdigest())
