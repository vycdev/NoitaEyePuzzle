"""Decisions/render validation, independent algebra and full812 tape checks."""
from fractions import Fraction
from math import prod
from common813 import *
from schema812 import validate,PAIRS
from validator812 import check,lcp_accept

def independent_safe(p):
    ans=[]
    for f,e in zip(p['forks'],p['edits']):
        row=[]
        for c in e['children']:
            forbidden=False
            for g in p['forks']:
                if g['at'] in range(f['at']+1,f['at']+1+p['block_length']) and set(g['group'])<=set(f['children'][c]):forbidden=True
            if not forbidden:row.append(c)
        ans.append(row)
    return ans

def certificate_row(p,stats,formula,make,obs):
    row={'packet':p['id'],**stats,'safe_children':formula['safe'],'obstructions':formula['obstructions'],
         'exact_Z':formula['Z'],'status':'POSITIVE' if Fraction(formula['Z'])>0 else 'ZERO',
         'witness':None,'witness_output':None,'full_tape_lower_bound':None,'choice_cylinder_lower_bound':None,'zero_certificate':None}
    if row['status']=='POSITIVE':
        choices=[s[0] for s in formula['safe']];h=make(p,choices);x=obs(p,h)['output'];v=check(p,h,x)
        assert v['ok'];row.update(witness=h,witness_output=x,full_tape_lower_bound=v['mass'],
                                choice_cylinder_lower_bound=str(prod((Fraction(1,len(e['children'])) for e in p['edits']),start=Fraction(1))))
    else:
        fi=next(i for i,s in enumerate(formula['safe']) if not s)
        row['zero_certificate']={'type':'every_permitted_child_forces_equal_split','edit_fork':fi,
                                 'children':[{'child':x['child'],**x['hits'][0]} for x in formula['obstructions'][fi]]}
    validate_row(p,row);return row

def validate_row(p,r):
    validate(p);safe=independent_safe(p)
    z=prod((Fraction(len(v),len(e['children'])) for v,e in zip(safe,p['edits'])),start=Fraction(1))
    assert r['packet']==p['id'] and r['safe_children']==safe and Fraction(r['exact_Z'])==z
    assert r['status']==('POSITIVE' if z>0 else 'ZERO')
    assert Fraction(r['total_weight'])==1 and Fraction(r['accepted_weight'])==z
    assert 0<=r['accepted_assignments']<=r['assignments']
    assert Fraction(r['accepted_assignments'],r['assignments'])==z # marginal weights proved uniform in THIS frozen domain
    assert r['pre_split_equality_failures']==0
    if z:
        assert check(p,r['witness'],r['witness_output'])['ok']
        assert Fraction(r['full_tape_lower_bound'])>0 and Fraction(r['full_tape_lower_bound'])<=z
        assert check(p,r['witness'])['mass']==r['full_tape_lower_bound']
        assert 0<Fraction(r['choice_cylinder_lower_bound'])<=z
        assert r['zero_certificate'] is None
    else:
        c=r['zero_certificate'];assert c and c['type']=='every_permitted_child_forces_equal_split'
        fi=c['edit_fork'];f=p['forks'][fi]
        assert not safe[fi] and [v['child'] for v in c['children']]==p['edits'][fi]['children']
        for q in c['children']:
            g=p['forks'][q['descendant']];i,j=q['pair']
            assert f['at']<g['at']<=f['at']+p['block_length'] and set(g['group'])<=set(f['children'][q['child']])
            assert q['coordinate']==g['at'] and p['prefix'][PAIRS.index((i,j))]==g['at']
            assert not any(i in child and j in child for child in g['children'])
        assert r['witness'] is None and r['full_tape_lower_bound'] is None
    return True

def fixture_decisions(rows,ps):
    by={r['packet']:r for r in rows};out=[]
    for f in load('FIXTURES.json'):
        route=f['route'];p=ps[f['packet']]
        if route!='exact':
            status='UNKNOWN';cert=False;reason=route
        else:
            try:validate(p)
            except (AssertionError,KeyError,TypeError):status='INVALID';cert=False;reason='packet_schema'
            else:status=by[p['id']]['status'];cert=True;reason='exact_normalizer'
        assert status==f['expected']
        out.append({'id':f['id'],'packet':f['packet'],'status':status,'certificate_present':cert,'reason':reason})
    return out

def validate_report(r):
    ps=packets();assert r['label']=='PREFIX_NORMALIZER_THEOREM' and r['historical_provenance']=='UNVERIFIED'
    assert r['fixtures']==fixture_decisions(r['packets'],ps)
    for row in r['packets']:validate_row(ps[row['packet']],row)
    assert sum(row['assignments'] for row in r['packets'])==load('DOMAIN.json')['total_assignments']==r['total_assignments']
    plan=load('CONTROLS_PLAN.json');assert len(r['controls'])==len(plan)
    for actual,expected in zip(r['controls'],plan):assert actual['id']==expected[0] and actual['label']==expected[1]
    assert r['fault_disagreements']==sum(q['fault_disagreements'] for q in r['packets'])>0
    assert all(m['full_mass']==m['marginal_mass']=='1' and m['Z_full']==m['Z_marginal'] for m in r['micro'])
    return True
