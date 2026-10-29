"""Generate post-screen random-alphabet physical instruments with no repetitive tail."""
import json,random
from pathlib import Path
import measure345 as M,detect345 as D
N=83;A=27;key={'deck':list(range(N)),'read':list(range(A)),'actions':[list(range(N)) for _ in range(A)],'id':'K0'}
def emit(p):
 out=[];last=-1
 for a in p:
  c=27 if a==last else a;out.append(c);last=c
 return out
rows=[]
for trial in range(345000000,345000016):
 r=random.Random(trial);pt=[[r.randrange(A) for _ in range(n)] for n in M.SIZES];pt[1][:24]=pt[0][:24];pt[0][24]=0;pt[1][24]=1
 tail=[]
 for i in range(len(pt[0])-25):
  choices=[x for x in range(2,A) if not tail or x!=tail[-1]];tail.append(r.choice(choices))
 pt[0][25:]=tail;pt[1][25:len(pt[0])]=tail
 for broken in (False,True):
  p=[v[:] for v in pt]
  if broken:
   for t in range(36,len(p[0]),12):p[1][t]=(p[0][t]+9)%A
  q={'id':'broken' if broken else 'positive','trial':trial,'pt':p,'key':key,'S':[emit(s) for s in p]};M.physical(q);hist,spans=D.runs(q['S']);assert bool(spans)!=broken;rows.append(q)
Path(__file__).with_name('generated').joinpath('instrument_route_input.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
