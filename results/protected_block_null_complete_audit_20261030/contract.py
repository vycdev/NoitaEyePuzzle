"""Independent final-state/span checker; never calls a source factory or detector."""
from collections import Counter


def span_pairs(S, h):
    i, j, a, b, length = (h[k] for k in ('i', 'j', 'start', 'other_start', 'length'))
    assert all(type(v) is int for v in (i, j, a, b, length)), 'span integer'
    assert 0 <= i < len(S) and 0 <= j < len(S) and length > 0, 'span bodies/length'
    assert 0 <= a <= a+length <= len(S[i]) and 0 <= b <= b+length <= len(S[j]), 'span bounds'
    for name, value in [('end', a+length), ('other_end', b+length), ('offset', b-a)]:
        if name in h:
            assert h[name] == value, 'span '+name
    pairs = list(zip(S[i][a:a+length], S[j][b:b+length]))
    assert len({x for x, y in pairs}) == len({y for x, y in pairs}) == len(set(pairs)), 'span bijection'
    return pairs


def original_spans(S, H):
    for h in H:
        pairs = span_pairs(S, h)
        if 'arrows' in h:
            assert sorted(map(tuple, h['arrows'])) == sorted(set(pairs)), 'original arrows'
        # Detector strength/count fields are retained metadata. They do not enter
        # the construction contract and are not added as extra pass conditions.
    return True


def check(original, result, config):
    """Only ORIGINAL H constrains both S and T. Saved-null H is absent here."""
    N, op = config['N'], config['OPEN']
    S, H, T, P = original['S'], original['H'], result['S'], result['null_receipt']['P']
    assert sorted(P) == list(range(N)), 'P permutation'
    assert len(S) == len(T) == len(op), 'body count'
    checks = dict(permutation=True, lengths=True, alphabet=True, original_adjacency=True,
                  null_adjacency=True, histograms=True, inclusive_openings=True,
                  original_spans=True, common_P_spans=True, must_fixed_labels=True)
    original_spans(S, H)
    fixed, protected = set(), set()
    for i, (s, t) in enumerate(zip(S, T)):
        assert len(s) == len(t), 'length'
        assert all(type(x) is int and 0 <= x < N for x in s+t), 'alphabet'
        assert all(a != b for a, b in zip(s, s[1:])), 'original adjacency'
        assert all(a != b for a, b in zip(t, t[1:])), 'null adjacency'
        assert Counter(s) == Counter(t), 'histogram'
        for pos in range(min(len(s), op[i]+1)):
            fixed.add((i, pos))
            assert t[pos] == s[pos], 'inclusive opening'
    changed_arrows = 0
    for h in H:
        before = span_pairs(S, h)
        after = span_pairs(T, h)
        transformed = [(P[a], P[b]) for a, b in before]
        assert after == transformed, 'common P span'
        changed_arrows += sorted(set(before)) != sorted(set(after))
        for i, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
            for pos in range(start, start+h['length']):
                protected.add((i, pos))
                assert T[i][pos] == P[S[i][pos]], 'protected P direction'
    must = {S[i][pos] for i, pos in fixed & protected}
    assert all(P[v] == v for v in must), 'must label'
    return {'checks': checks, 'fixed_positions': len(fixed), 'block_union_positions': len(protected),
            'fixed_block_intersection_positions': len(fixed & protected), 'must_labels': sorted(must),
            'original_span_count': len(H), 'original_spans_with_changed_arrows': changed_arrows}


def h_metadata(original_H, saved_H):
    """Descriptive comparison only; no detector maximality/completeness predicate."""
    def geometry(h):
        return tuple(h[k] for k in ('i', 'j', 'start', 'other_start', 'length'))
    a, b = {geometry(h): h for h in original_H}, {geometry(h): h for h in saved_H}
    common = a.keys() & b.keys()
    changed = [g for g in sorted(common) if a[g].get('arrows') != b[g].get('arrows')]
    return {'role': 'METADATA_ONLY', 'equal': original_H == saved_H,
            'original_entries': len(original_H), 'saved_null_entries': len(saved_H),
            'original_unique_geometries': len(a), 'saved_null_unique_geometries': len(b),
            'common_geometries': len(common), 'original_only_geometries': len(a.keys()-b.keys()),
            'saved_null_only_geometries': len(b.keys()-a.keys()), 'common_changed_arrows': len(changed),
            'first_changed_arrow_geometry': list(changed[0]) if changed else None,
            'detector_completeness_checked': False}


def described_span(S, h):
    """Fixture metadata from an EXPLICIT span, not a span search/detector."""
    h = dict(h)
    pairs = span_pairs(S, h)
    h.update(end=h['start']+h['length'], other_end=h['other_start']+h['length'],
             offset=h['other_start']-h['start'], distinct=len(set(pairs)),
             strength=h['length']-len(set(pairs)), literal_equalities=sum(a == b for a, b in pairs),
             arrows=[list(p) for p in sorted(set(pairs))])
    return h
