"""Sound necessary phase-coincidence constraints for M1 crib puzzles.

For any two pre49 observations with known current/previous letters, equal
effective phase implies (same source letter iff same glyph), because the AF
map at one phase and the common glyph naming are injective. When that iff
fails we forbid equal phase. Arc consistency only deletes unsupported tau
values; taking the union over all four periods preserves every legal M1 key.
We relax the AF parameters and thus never claim that a survivor has a key.
"""
from m104_1193_common import *

def prefilter(ct,crib,r=6):
 obs=[(t,27 if t==0 else row[t-1],a,ct[b][t]) for b,row in enumerate(crib)for t,a in enumerate(row)]
 assert all(t<49 and (p==27 or 0<=p<27)and 0<=a<27 for t,p,a,g in obs)
 for P in (13,17,19,23):
  domains=[(1<<r)-1]*27+[1];constraints={};impossible=False
  for i,(t,p,a,g)in enumerate(obs):
   for u,q,z,h in obs[:i]:
    if (a==z)==(g==h):continue
    if p==q:
     if t%P==u%P:impossible=True;break
     continue
    if p>q:t0,u0,p0,q0=u,t,q,p
    else:t0,u0,p0,q0=t,u,p,q
    key=(p0,q0);allow=constraints.setdefault(key,[(1<<r)-1 for _ in range(r)])
    # Each v has at most one forbidden w since r<P.
    for v in range(r):
     w=(t0+v-u0)%P
     if w<r:allow[v]&=~(1<<w)
   if impossible:break
  if impossible:continue
  arcs=[]
  for (p,q),allow in constraints.items():
   arcs.append((p,q,allow));rev=[sum(1<<v for v in range(r)if allow[v]>>w&1)for w in range(r)];arcs.append((q,p,rev))
  changed=True
  while changed:
   changed=False
   for p,q,allow in arcs:
    d=sum(1<<v for v in range(r)if domains[p]>>v&1 and allow[v]&domains[q])
    if not d:impossible=True;break
    if d!=domains[p]:domains[p]=d;changed=True
   if impossible:break
  if not impossible:return dict(status='SURVIVES',period_witness=P,necessary_only=True)
 return dict(status='UNSAT',proof='No period admits even arc-consistent necessary phase-coincidence constraints.')

def validate():
 from m104_1193_model import config,draw,encode
 rows=[];old=ROOT/'results/coldecay_1186_20261108'
 for i,p in enumerate(read(old/'GATE_INPUT_SEAL1186.json')['packets']):
  a=read(ROOT/p['answer']['path']);c=[row[:12]for row in a['plaintext']]
  f=prefilter(a['ciphertext'],c);assert f['status']=='SURVIVES';rows.append(dict(case=i,true_C12_crib_kept=True,source=p['answer'],result=f))
 faults=[([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]
 for ct,c in faults:assert prefilter(ct,c)['status']=='UNSAT'
 # Fresh finite supplied-key support checks exercise nonzero tau and phases.
 for i in range(24):
  cfg=config(6);key,sigma=draw(1189600100+i,cfg);rng=random.Random(1189600200+i)
  pt=[[rng.randrange(27)for _ in range(12)]for _ in range(9)]
  assert prefilter(encode(cfg,key,sigma,pt),pt)['status']=='SURVIVES'
 receipt=dict(status='PASS',gate_true_cribs=rows,proved_reset_faults_rejected=2,fresh_support_controls=24,proof=__doc__,framing='Full first12 letters of every body, matching the1186 C12 gate. The1179 shorter consumer-specific OPEN projections are not used.')
 write(R/'PREFILTER_VALIDATION1189.json',receipt)
 return receipt

if __name__=='__main__':validate()
