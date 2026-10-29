"""Instrument-only detector carrier, never a source-law sample."""
import random,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import detect345 as D,measure345 as M
r=random.Random(345000000);x=[];y=[]
for b in range(4):
 s=[]
 for t in range(24):
  choices=[b*8+i for i in range(8) if not s or b*8+i!=s[-1]];s.append(r.choice(choices))
 x+=s+([70,71] if b<3 else [])
 y += [v+35 for v in s]+([73,74,75] if b<3 else [])
S=[x,y]+[[r.randrange(83) for _ in range(20)] for _ in range(7)]
a=D.offsets(D.scan(S))['0,1'];print('before',a)
z=[row[:] for row in S]
for i in range(81,len(z[1])):z[1][i]=r.randrange(83)
b=D.offsets(D.scan(z))['0,1'];print('after',b)
print('difference',len(a)-len(b))
assert len(a)>=4 and len(a)-len(b)==1 and set(b)<set(a)
# Face relabelling preserves windows up to mapping arrows and leaves offset sets.
sigma=lambda c:(c+17)%83
h=D.scan(S);rel=D.scan([[sigma(v) for v in row] for row in S]);assert D.offsets(h)==D.offsets(rel)
assert all({k:v for k,v in left.items() if k!='arrows'}=={k:v for k,v in right.items() if k!='arrows'} for left,right in zip(h,rel))
# Fixed identity-action physical instruments: paired long return vs repeatedly broken return.
from random import Random
N=83;A=27;key={'deck':list(range(N)),'read':list(range(A)),'actions':[list(range(N)) for _ in range(A)],'id':'K0'}
def emit(pt):
 out=[];last=-1
 for a in pt:
  c=27 if a==last else a
  out.append(c);last=c
 return out
packets=[]
for trial in range(345000000,345000016):
 rng=Random(trial);pt=[[rng.randrange(A) for _ in range(n)] for n in M.SIZES]
 pt[1][:24]=pt[0][:24];pt[0][24]=0;pt[1][24]=1;pt[0][25:]=[2+(i%2) for i in range(len(pt[0])-25)];pt[1][25:len(pt[0])]=pt[0][25:]
 for broken in (False,True):
  p=[z[:] for z in pt]
  if broken:
   for t in range(36,min(len(p[0]),len(p[1])),12):p[1][t]=5
  q={'id':'broken' if broken else 'positive','trial':trial,'pt':p,'key':key,'S':[emit(s) for s in p]};packets.append(q)
path=Path(__file__).parent/'generated/instrument_packets.jsonl';path.write_text(''.join(json.dumps(p)+'\n' for p in packets));count={'positive':0,'broken':0}
for line in path.read_text().splitlines():
 q=json.loads(line);M.physical(q);s=M.returns(q['S']);hist,spans=D.runs(q['S']);assert hist==s['run_histogram'] and spans==s['runs'];count[q['id']]+=bool(spans)
assert count=={'positive':16,'broken':0},count
Path(__file__).with_name('INSTRUMENT.json').write_text(json.dumps({'offset_before':a,'offset_after':b,'relabel_preserves_detector_and_offsets':True,'physical_run13':count,'groups_per_control':16,'scope':'artificial instrument only, not natural rare-event power'},indent=2)+'\n')
