#!/usr/bin/env python3
import itertools,json,time
import study as s
from pathlib import Path

def mutant_timing(st,a,b,kind,guard,us):
    # Deliberately emit from decks after, rather than before, their persistent updates.
    d,e,hl,hr,ll,lr=st
    d=tuple(d[us[a][j]] for j in range(len(d)))
    e=tuple(e[us[b][j]] for j in range(len(e)))
    unit=(tuple(range(len(d))),)*2
    return s.pull_step((d,e,hl,hr,ll,lr),a,b,kind,guard,unit)

def mutated_bit(st,a,b,kind,guard,us):
    next_,eq=s.pull_step(st,a,b,kind,guard,us)
    return next_,not eq

def status(x,y):
    if x['status']!='PASS' or y['status']!='PASS': return 'UNKNOWN/capped'
    return 'PASS finite agreement' if s.compare(x,y) else 'DISCREPANCY'

start=time.monotonic(); pilot=json.loads((s.OUT/'pilot.json').read_text()); mutations={}
# Exhaust all paths in a fixed N5 fixture until the mutant is distinguished, without hashes.
for name,func in [('timing',mutant_timing),('equality',mutated_bit)]:
    found=None
    for word in itertools.product((0,1),repeat=6):
        true=bad=s.initial(5)
        for t,bit in enumerate(word,1):
            b=bit^(t in (2,5)); true,e=s.pull_step(true,bit,b,'LF4',True,s.actions(5,3)); bad,f=func(bad,bit,b,'LF4',True,s.actions(5,3))
            if s.as_loc(true)!=s.as_loc(bad) or e!=f: found=[list(word),t]; break
        if found: break
    mutations[name]=found
    assert found
# Rational sum, zero/positive exports, explicit 13/17 masks, and real reload.
examples=[]
for length in (13,17):
 for guard in (False,True):
    v=s.census(5,3,'LF4','two',guard,s.pull_step,[1]*length)
    assert v['status']=='PASS'
    examples.append([length,guard,v])
assert all(v[2]['denominator']==2**v[0] for v in examples)
assert sum(s.Fraction(v[2]['numerator'],v[2]['denominator']) for v in examples)>=0
s.save('pilot_export.json',{'examples':examples,'mutations':mutations})
assert json.loads((s.OUT/'pilot_export.json').read_text())=={'examples':examples,'mutations':mutations}
p=examples[0][2]; bad=dict(p); bad['numerator']+=1
unknown={'status':'UNKNOWN'}
assert status(p,p)=='PASS finite agreement' and status(p,bad)=='DISCREPANCY' and status(p,unknown)=='UNKNOWN/capped'
# Time complete N7 boundary set, plus slow grid candidates, before selecting a forecast.
t=time.monotonic(); bounds=s.boundary_check(7); boundary_seconds=time.monotonic()-t
s.save('pilot_boundary.json',bounds)
t=time.monotonic()
for kind,law,g in itertools.product(s.READERS,s.LAWS,(False,True)):
 a=s.census(7,3,kind,law,g,s.pull_step); b=s.census(7,3,kind,law,g,s.loc_step)
 assert a['status']=='PASS' and b['status']=='PASS' and s.compare(a,b)
grid_seconds=time.monotonic()-t
# Conservative: each of 16 N/action groups costs max of this full N7 group;
# 4 boundary Ns, two complete passes plus a factor 2 safety margin.
forecast=2*(2*(16*grid_seconds+4*boundary_seconds)+60)
result={'prior_pilot':pilot,'mutation_witnesses':mutations,'boundary_seconds_one_n':boundary_seconds,'grid_seconds_one_action':grid_seconds,'conservative_seconds_with_clean_rebuild':forecast,'pilot_seconds':time.monotonic()-start,'resolution':'exhaustive finite arithmetic; statistical power is inapplicable','branches':['PASS finite agreement','DISCREPANCY','UNKNOWN/capped']}
s.save('pilot_gate.json',result); print(json.dumps(result,sort_keys=True),flush=True)
