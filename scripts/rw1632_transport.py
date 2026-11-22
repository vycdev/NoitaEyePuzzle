"""Exact shared slot transport for repeated letter blocks in practice prefixes."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from unittest.mock import patch

from sc1409_replay_sat import FALSE, TRUE

LENGTHS = range(4, 13)
MAX_WORDS = 24
MAX_OCCURRENCES = 6
FRACTION = 20


def repeated(case):
    """Index observed endpoints by word, deduplicating on the stock start node."""
    groups = defaultdict(dict)
    for message, (crib, glyphs) in enumerate(zip(case.crib, case.ciphertext, strict=True)):
        known = crib.index(None) if None in crib else len(crib)
        for length in LENGTHS:
            for start in range(known - length):
                end = start + length
                node = tuple(glyphs[:start])
                word = tuple(crib[start:end])
                groups[word].setdefault(node, (message, start, case.readers[crib[end]],
                                               glyphs[start], glyphs[end]))
    return {word: list(nodes.values()) for word, nodes in groups.items() if len(nodes) > 1}


def candidates(case, groups):
    for word, occurrences in groups.items():
        start_slot = case.readers[word[0]]
        by_slot = defaultdict(list)
        for message, start, end_slot, first, last in occurrences:
            by_slot[end_slot].append((message, start, first, last))
        for end_slot, available in by_slot.items():
            # Prefer distinct observed glyphs at the start reader. Each
            # retained label then witnesses a different starting deck.
            labels = {first for _, _, first, _ in available}
            if len(labels) < 2:
                continue
            picks = []
            seen = set()
            for loc in available:
                if loc[2] not in seen:
                    picks.append(loc)
                    seen.add(loc[2])
            picks = (picks + [loc for loc in available if loc not in picks])[:MAX_OCCURRENCES]
            equal = {first == last for _, _, first, last in picks}
            if len(equal) != 1:
                # Contradictory observations will still be handled by stock.
                continue
            pure_advance = (start_slot - len(word)) % case.n == end_slot
            priority = (0 if True in equal else 1 if pure_advance else 2,
                        -len(seen), -len(picks), len(word), word, end_slot)
            yield priority, word, start_slot, end_slot, picks


def select(case, stock_clauses, enforce_fraction=True):
    groups = repeated(case)
    ranked = sorted(candidates(case, groups))
    remaining = stock_clauses // FRACTION if enforce_fraction else float('inf')
    plans, chosen = [], set()
    width = (case.n - 1).bit_length()
    for _, word, start_slot, end_slot, occurrences in ranked:
        if word in chosen:
            continue
        # Both directions, two clauses per arc, then two glyph channels
        # per occurrence and one equivalence tying the queried slot pair.
        upper = (4 * len(word) * case.n**2
                 + 2 * len(occurrences) * case.n * (width + 3) + 2)
        if upper > remaining:
            continue
        remaining -= upper
        chosen.add(word)
        plans.append(dict(word=list(word), start_slot=start_slot, end_slot=end_slot,
                          occurrences=[list(loc) for loc in occurrences], upper_clauses=upper))
        if len(plans) == MAX_WORDS:
            break
    counts = Counter(map(len, groups))
    visits = Counter()
    for word, occurrences in groups.items():
        visits[len(word)] += len(occurrences)
    info = dict(blocks_by_length=dict(sorted(counts.items())), visits_by_length=dict(sorted(visits.items())),
                eligible_pairs=len(ranked), budget_clauses=stock_clauses // FRACTION if enforce_fraction else None)
    return plans, info


def slot_path(formula, moves, word, anchor, backward=False):
    """Return exact flags for the final position of one abstract marker."""
    n = len(moves[0].forward)
    flags = [TRUE if i == anchor else FALSE for i in range(n)]
    for letter in reversed(word) if backward else word:
        arcs = moves[letter].inverse if backward else moves[letter].forward
        possible = {j for i, row in enumerate(arcs) if flags[i] != FALSE for j in row}
        target = [
            FALSE if j not in possible else TRUE if len(possible) == 1 else formula.fresh()
            for j in range(n)
        ]
        for i, row in enumerate(arcs):
            for j, selected in row.items():
                formula.equality(selected, flags[i], target[j])
        flags = target
    return flags


def link(formula, moves, decks, paths, plan, glyph_literals):
    """Give each occurrence its own glyph channels to a shared slot relation."""
    n = len(moves[0].forward)
    word, source, target = (plan[k] for k in ('word', 'start_slot', 'end_slot'))
    forward = slot_path(formula, moves, word, source)
    backward = slot_path(formula, moves, word, target, backward=True)
    formula.equality(TRUE, forward[target], backward[source])

    def glyph_at(deck, glyph, slot):
        if deck.permutation is not None:
            return deck.positions_for(glyph).get(slot, FALSE)
        bits = tuple(deck.bits(slot))
        key = (bits, glyph)
        if key not in glyph_literals:
            terms = [bit if glyph >> i & 1 else -bit for i, bit in enumerate(bits)]
            if FALSE in terms:
                lit = FALSE
            else:
                terms = [term for term in terms if term != TRUE]
                if len(terms) <= 1:
                    lit = terms[0] if terms else TRUE
                else:
                    lit = formula.fresh()
                    for term in terms:
                        formula.add(-lit, term)
                    formula.add(lit, *(-term for term in terms))
            glyph_literals[key] = lit
        return glyph_literals[key]

    for message, start, first, last in plan['occurrences']:
        start_node = paths[message][start]
        end_node = paths[message][start + len(word)]
        before, after = decks[start_node], decks[end_node]
        for slot in range(n):
            formula.equality(TRUE, forward[slot], glyph_at(after, first, slot))
            formula.equality(TRUE, backward[slot], glyph_at(before, last, slot))


def append(pool, enforce_fraction=True):
    formula = pool.formula
    before = formula.counts()
    plans, info = select(pool.case, before['clauses'], enforce_fraction)
    hasher = sha256()
    raw = formula.raw

    def record(clause):
        hasher.update((' '.join(map(str, clause)) + ' 0\n').encode())
        raw(clause)

    if pool.names is not None:
        glyph_literals = {}
        with patch.object(formula, 'raw', record), formula.section('repeated_word_transport'):
            for plan in plans:
                link(formula, pool.moves, pool.decks, pool.paths, plan, glyph_literals)
    else:
        plans = []
    added = {unit: count - before[unit] for unit, count in formula.counts().items()}
    upper = sum(plan['upper_clauses'] for plan in plans)
    assert added['clauses'] <= upper
    if enforce_fraction:
        assert upper <= before['clauses'] // FRACTION
    return dict(**info, stock=before, added=added, upper_clauses=upper, words=len(plans),
                occurrences=sum(len(plan['occurrences']) for plan in plans),
                positive_pairs=sum(plan['occurrences'][0][2] == plan['occurrences'][0][3] for plan in plans),
                selection_sha256=sha256(json.dumps(plans, separators=(',', ':')).encode()).hexdigest(),
                dimacs_lines_sha256=hasher.hexdigest(), selection=plans)
