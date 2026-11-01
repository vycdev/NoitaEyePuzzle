"""Separate column-first report and source-zero certificate consumer."""
import json

def validate(records,parsed,local_counts,label,controls=None):
    assert parsed['label']==label
    assert parsed['local_counts']==local_counts
    if controls is not None:
        assert parsed['control_results']==controls
        assert label==('FAILED_CONTROL' if any(row['expected']!=row['actual'] for row in controls) else 'SOURCE_SUPPORT_EQUIVALENCE')
    ids=[f['id'] for f in records];assert len(ids)==len(set(ids))==12
    assert [r['id'] for r in parsed['rows']]==ids
    d=parsed['totals'];assert d['fixtures']==len(ids)
    assert d['symbols']==sum(len(row) for f in records for row in f['text'])
    for key,compute in (
        ('admitted',lambda f:f['independent']['member'] is True),
        ('zero',lambda f:f['independent']['member'] is False),
        ('unknown',lambda f:f['independent']['member'] is None or f['compiled']['member'] is None),
        ('variables',lambda f:f['compiled']['variables']),
        ('constraints',lambda f:f['compiled']['constraints']),
        ('source_false_admissions',lambda f:f['fixed_only']['member'] is True)):
        assert d[key]==sum(compute(f) for f in records)
    for f,row in zip(records,parsed['rows']):
        for field,actual in [('expected',f['expected']),('independent',f['independent']['member']),('minimum',f['minimum']['member']),('compiled',f['compiled']['member']),('fixed_only',f['fixed_only']['member']),('probability_positive',f['probability_positive']),('variables',f['compiled']['variables']),('constraints',f['compiled']['constraints'])]:assert row[field]==actual
        assert f['expected']==f['independent']['member']==f['minimum']['member']==f['compiled']['member']==f['probability_positive']
        assert f['fixed_only']['member'] is True
        if not f['expected']:
            c=f['zero_certificate']; text=f['text'];p=f['p']
            if c['kind']=='prefix_equality':
                i,j=c['pair'];assert text[i][c['coordinate']]!=text[j][c['coordinate']]
            elif c['kind']=='fork_inequality':
                i,j=c['pair'];assert text[i][c['coordinate']]==text[j][c['coordinate']]
            elif c['kind']=='disjoint_motif_suffix_alphabets':
                left=set(text[1][6:]);right=set(text[2][6:]);assert left and right and not left&right
                assert p['block_length']==1 and all(off>=p['motif_max'] for off in p['motif_offsets'])
                assert p['motif_min']>=2
            else:raise AssertionError('unknown zero certificate')
    return True
