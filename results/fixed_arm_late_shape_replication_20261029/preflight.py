#!/usr/bin/env python3
"""Step 287: independent count-level instrument and authenticated-input preflight."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import hashlib,itertools,json,math,random,statistics,time
from fractions import Fraction
from pathlib import Path
from scipy.stats import beta
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029')
START=1793304261 # 2026-10-29 20:04:21 UTC

def clock(stage):
 t=time.time(); row={'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t)),'elapsed':t-START,'remaining':10800-(t-START)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 assert row['remaining']>0

def pin(p):
 p=Path(p); b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def recount(S):
 c=[0]*64;o=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];end=min(len(a),len(b));d=0
   while d<end and a[d]==b[d]:d+=1
   if not 0<d<end:continue
   for k in range(1,min(64,end-d-1)+1):o[k-1]+=1;c[k-1]+=a[d+k]==b[d+k]
 return c,o

def direct(S):
 pairs=[]
 for i,a in enumerate(S):
  for b in S[i+1:]:
   z=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),None)
   if z is not None and z>0:pairs.append((a,b,z))
 return ([sum(int(d+k<min(len(a),len(b)) and a[d+k]==b[d+k]) for a,b,d in pairs) for k in range(1,65)], [sum(int(d+k<min(len(a),len(b))) for a,b,d in pairs) for k in range(1,65)])

def sign(ds):
 p=sum(d>0 for d in ds); n=sum(d<0 for d in ds); m=p+n
 return {'positive':p,'negative':n,'ties':len(ds)-m,'numerator':sum(math.comb(m,i) for i in range(p,m+1)), 'denominator':2**m,'holm_floor':min(1,2**(1-m))}

def main():
 clock('start preflight'); seal=json.loads((OLD/'STUDY_SEAL.json').read_text()); bad=[]
 for entry in seal['pins']:
  try:q=pin(entry['path']);bad.extend([q['path']] if (q['bytes'],q['sha256'])!=(entry['bytes'],entry['sha256']) else [])
  except OSError:bad.append(entry['path'])
 inp=json.loads((OLD/'INPUTS.json').read_text());inputpins=[]
 for item in inp.values():
  q=pin(item['path']);inputpins.append(q)
  if (q['bytes'],q['sha256'])!=(item['bytes'],item['sha256']):bad.append(q['path'])
 assert not bad,bad
 # Exhaust all pairs of binary words of lengths 0..6 and check independent lag implementation.
 words=[list(w) for n in range(7) for w in itertools.product(range(2),repeat=n)];checks=0
 for a in words:
  for b in words:
   assert recount([a,b])==direct([a,b]);checks+=1
 # Exhaust the exact early/flat rational and weighted regression identities.
 marginal_checks=0
 xs=(2.5,6.5,12.5,24.5)
 for counts in itertools.product(range(3),repeat=4):
  for ops in itertools.product(range(1,4),repeat=4):
   if not sum(counts):continue
   c1,c2,c3,c4=counts;o1,o2,o3,o4=ops
   # Ratio simplifies to c1*(c2+c3)*(o2+o3+o4)*o4 /
   # [o1*(c2+c3+c4)*c4*(o2+o3)]; zeros remain undefined/infinite.
   near=Fraction(c2+c3,o2+o3); plateau=Fraction(c2+c3+c4,o2+o3+o4)
   if near and plateau and c4:
    direct_ratio=(Fraction(c1,o1)/plateau)/(Fraction(c4,o4)/near)
    reduced=Fraction(c1*(c2+c3)*(o2+o3+o4)*o4,o1*(c2+c3+c4)*c4*(o2+o3))
    assert direct_ratio==reduced
   ys=[math.log((c+.5)/o) for c,o in zip(counts,ops)]
   sw=sum(ops); sx=sum(x*w for x,w in zip(xs,ops)); sy=sum(y*w for y,w in zip(ys,ops));sxx=sum(w*x*x for w,x in zip(ops,xs));sxy=sum(w*x*y for w,x,y in zip(ops,xs,ys))
   slope=(sw*sxy-sx*sy)/(sw*sxx-sx*sx)
   xm=sx/sw;ym=sy/sw
   slope2=sum(w*(x-xm)*(y-ym) for w,x,y in zip(ops,xs,ys))/sum(w*(x-xm)**2 for w,x in zip(ops,xs))
   assert math.isclose(slope,slope2,rel_tol=1e-10,abs_tol=1e-9);marginal_checks+=1
 # Fractions and sign boundaries, including ties and reversed signs.
 assert sign([Fraction(0)]*128)['holm_floor']==1
 assert sign([Fraction(1)]*8)['holm_floor']<.01
 assert sign([Fraction(1)]*7)['holm_floor']>=.01
 stream=Path(inp['reference']['path']);base=[]
 with stream.open() as f:
  for line in f:
   q=json.loads(line)
   if q['id']!='TB3':continue
   c,o=recount(q['S']);assert (c,o)==direct(q['S']);s=sum(c[:32]);assert s>0
   base.append((q['language'],c,o,s))
 assert len(base)==256
 by={l:[x for x in base if x[0]==l] for l in ('en','fi')};rng=random.Random(287800000);shifts=[];clipped=0;hist={};detected=0
 for rep in range(512):
  ds=[]
  for lang in ('en','fi'):
   for _ in range(64):
    _,c,o,s=rng.choice(by[lang]);x=c.copy();requested=s//10+int(rng.random()<(s%10)/10);capacity=sum(o[i]-c[i] for i in range(8,32));amount=min(requested,sum(c[:8]),capacity);clipped+=amount<requested
    todo=amount
    for i in range(8):v=min(todo,x[i]);x[i]-=v;todo-=v
    todo=amount
    for i in range(8,32):v=min(todo,o[i]-x[i]);x[i]+=v;todo-=v
    assert not todo and sum(x[:32])==s and all(0<=v<=n for v,n in zip(x,o))
    d=Fraction(sum(c[:8]),s)-Fraction(sum(x[:8]),s);ds.append(d);shifts.append(float(d))
  z=sign(ds);n=z['positive']+z['negative'];hist[str(n)]=hist.get(str(n),0)+1
  detected+=2*z['numerator']*100<z['denominator']
 low=float(beta.ppf(.05,detected,513-detected)) if detected else 0
 z={'status':'PASS' if detected/512>=.8 and low>=.8 else 'FAIL','saved_input_pins':inputpins,'study_pins_verified':len(seal['pins']),'bad':bad,'exhausted_short_word_pairs':checks,'marginal_count_opportunity_cases':marginal_checks,'saved_counter_agreements':len(base),'replicates':512,'n':128,'seed':287800000,'detections':detected,'lower95':low,'shift_mean':statistics.mean(shifts),'shift_min':min(shifts),'shift_max':max(shifts),'clipped':clipped,'nonzero_histogram':hist,'all_tie_control':sign([Fraction(0)]*128),'scope':'Count-level instrument response only; no noisy physical-arm power claim.'}
 (P/'PREFLIGHT.json').write_text(json.dumps(z,indent=2)+'\n');clock('preflight checkpoint');print(json.dumps(z))
if __name__=='__main__':main()
