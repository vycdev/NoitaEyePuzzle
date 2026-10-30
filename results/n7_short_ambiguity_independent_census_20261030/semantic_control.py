"""Negative controls compare data and computed decisions, not hashes."""
from copy import deepcopy
from fractions import Fraction
import json
import audit_route as r

def rejected(f):
    try:f()
    except ValueError:return True
    raise AssertionError('semantic mutation accepted')

a=tuple([0,1,2]*33+[0]);b=list(a);b[10]=2;b[11]=0;b=tuple(b);b=r.canonical(b)
c=list(b);c[12]=1;c=r.canonical(c)
classes={a:{(0,0,0):1},b:{(0,0,0):1},c:{(0,0,0):1}}
red=r.reduce_classes(classes,lambda x:1,lambda _:Fraction(1));grade=r.grade(red,a)
record={'identity':'case-1','grade':grade,'report':r.report(grade)}
assert r.validated_record('case-1',red,a,record)
for key,value in [('width',grade['width']+1),('strict_miss',not grade['strict_miss']),('tie_miss',not grade['tie_miss']),('material',not grade['material']),('selected',c)]:
    altered=deepcopy(record);altered['grade'][key]=value;rejected(lambda:r.validated_record('case-1',red,a,altered))
altered=deepcopy(record);altered['report']=altered['report'].replace('width=3','width=9');rejected(lambda:r.validated_record('case-1',red,a,altered))
altered=deepcopy(record);altered['identity']='case-2';rejected(lambda:r.validated_record('case-1',red,a,altered))
# Same per-body cyclic renaming, but inconsistent across the packet.
x=tuple([0,1,2]*20+[0,1,2]*20);y=tuple([0,1,2]*20+[1,2,0]*20)
assert r.distance(x,y)>0
rejected(lambda:r.compare({'case-1':{r.canonical(x):{(0,0,0):1}}},{'case-1':{r.canonical(y):{(0,0,0):1}}}))
print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','semantic_mutations_rejected':['tie width','strict miss','tie miss','materiality','lexical selection','numerical report','identity','per-body renaming']}))
