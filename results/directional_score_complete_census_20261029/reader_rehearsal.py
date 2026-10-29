#!/usr/bin/env python3
import json,copy
from pathlib import Path
from redteam import fit,score,export,write,shift
from independent_reader import verify
P=Path(__file__).resolve().parent
m=fit([[0,0,0,0],[1,1,1,1],[2,2,2,2],[3,3,3,3]])
cal=[score(m,[i%4,i%4,0,i%4]) for i in range(256)]
arms={'en':[(str(i),[i%4,0,0,0]) for i in range(8)],'fi':[(str(i),[i%4,0,0,0]) for i in range(8)]}
out=export(m,cal,arms); expected={k:[(i,v,score(m,v)) for i,v in rows] for k,rows in arms.items()};p=P/'generated'/'reader.json';write(p,out)
tests={'complete':verify(p,expected,cal)=='COMPLETE','missing':verify(P/'generated'/'does_not_exist.json',expected,cal)=='MISSING_OR_CORRUPT'}
for name in ('id','raw','score','numerator','denominator','detected'):
 x=copy.deepcopy(out);r=x['en'][0]
 r[name]={'id':'wrong','raw':[3,3,3,3],'score':r['score']+1,'numerator':999,'denominator':2,'detected':not r['detected']}[name]
 write(p,x);tests['corrupt_'+name]=verify(p,expected,cal)=='DISCREPANCY'
p.write_text('{');tests['bad_json']=verify(p,expected,cal)=='MISSING_OR_CORRUPT'
# Each arm gets its own actual calibration denominator.
for n in (99,256):
 c=cal[:n];o=export(m,c,arms);write(p,o);tests['strata_'+str(n)]=verify(p,expected,c)=='COMPLETE' and all(r['denominator']==n+1 for a in o.values() for r in a)
# Raw signed movement must increase each nonconstant term individually.
base=[1,1,0,1];old=score(m,base)
for j,delta in [(0,.5),(1,-.5),(2,.5),(3,-.5)]:
 v=base[:];v[j]+=delta;tests['direction_'+str(j)]=score(m,v)>old
write(P/'READER_REHEARSAL.json',{'checks':tests,'pass':all(tests.values())});print(json.dumps(tests,indent=2));assert all(tests.values())
