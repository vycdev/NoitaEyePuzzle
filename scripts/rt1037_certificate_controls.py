"""Exposed CL adaptation controls for the unchanged1011 certificate logic."""
from rt1037_common import *
from rt1037_physical import *
from rt1037_certificate import certificate,passes
import random
import ast

clock('CL certificate adapter controls before fresh plants')
oraclefile=ROOT/'scripts/clrt992_common.py'
defs=[x for x in ast.parse(oraclefile.read_text()).body if isinstance(x,ast.FunctionDef) and x.name in ('physical_actions','encrypt','decode')]
oracle={};exec(compile(ast.Module(body=defs,type_ignores=[]),str(oraclefile),'exec'),oracle)
cases=[]
for i in range(4):
    rng=random.Random(1037130000+i)
    w=[rng.randrange(27) for _ in range(4)];q=list(range(83));rng.shuffle(q)
    moves=destinations(83,27,w)
    pairs=[(a,b) for a in range(27) for b in range(a+1,27) if moves[a][3*a]==moves[b][3*b]]
    assert pairs
    a,b=pairs[0];text=[[a]+[rng.randrange(27) for _ in range(59)] for _ in range(9)]
    inverse=[moves[b].index(s) for s in range(83)]
    q2=[inverse[moves[a][s]] for s in q]
    alternative=[[b]+body[1:] for body in text]
    ct=encrypt(text,w,q)
    assert oracle['encrypt'](text,w,q)==ct==oracle['encrypt'](alternative,w,q2)
    planted=dict(w=w,q=q,text=text);selected=dict(w=w,q=q2,text=alternative)
    exact=certificate(planted,planted,ct,27);equivalent=certificate(selected,planted,ct,27)
    assert exact['status']=='EXACT' and passes(exact)
    assert equivalent['status']=='CERTIFIED_LEADING' and passes(equivalent)
    assert equivalent['correct']==531 and equivalent['total']==540
    bad=dict(selected,q=list(q))
    rejected=certificate(bad,planted,ct,27)
    assert not passes(rejected)
    cases.append(dict(case=i,exact=exact,equivalent=equivalent,illegal_alternative_caught=not passes(rejected)))
write(R/'CERTIFICATE_CONTROLS1037.json',dict(status='PASS',cases=cases,
      unchanged_checker=pin(ROOT/'scripts/tq1011_certificate.py'),adapter=pin(ROOT/'scripts/rt1037_certificate.py'),
      grader=pin(ROOT/'scripts/rt1037_physical.py'),oracle=pin(oraclefile),
      adaptation='unchanged1011construct/certificate/passes; CL destinations/readers/identity chart and all4keyword entries legal'))
clock('CL certificate controls PASS')
