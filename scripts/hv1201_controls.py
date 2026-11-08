from hv1201_model import *
from hv1201_harness import *
def brute(c,k,s,ct,active):
 inv={g:i for i,g in enumerate(s)};prev=None;pt=[]
 for b,row in enumerate(ct):
  if not c['carry']:prev=None
  rr=[]
  for t,g in enumerate(row[::-1]if c['reverse']else row):
   aa=[a for a in active if site(c,k,b,t,a,prev)==inv[g]]
   if len(aa)!=1:return None
   rr.append(aa[0]);prev=aa[0]
  pt.append(rr[::-1]if c['reverse']else rr)
 return pt

def controls(variant='BASE',native=True):
 c=config(variant);A=c['alphabet'];active=[0,A-1];summ=[]
 for z in range(12):
  rng=random.Random(1201100000+z);n=51 if z>=6 else 3+z%3;pt=[[rng.choice(active)for _ in range(n)]for _ in range(2)];k,s=draw(c,1201100100+z);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*A);k['tau'][0]=rng.randrange(3);k['tau'][-1]=rng.randrange(3);ct=encode(c,k,s,pt)
  cc=c|dict(periods=[13],ranks=[0],multipliers=[1],powers=[1],shifts=[0],body_offsets=[[0]]*9)
  expected=[];nativekeys=[]
  for a,b in itertools.product(range(3),repeat=2):
   tt=[0]*A;tt[0]=a;tt[-1]=b;kk=k|dict(tau=tt);q=brute(cc,kk,s,ct,active)
   if q is not None:expected.append(dict(active_tau=[a,b],plaintext=q))
   if native:
    out=call(dict(config=cc,ct=ct,supplied=kk,tau=tt,sigma=s),10,f'ctrl_r2_{variant}_{z}_{a}_{b}','old'if variant=='BASE'else'driver');check(out,cc,ct)
    assert out['status']in('SAT','UNSAT'),out
    if out['status']=='SAT'and all(v in active for row in out['plaintext']for v in row):nativekeys.append(dict(active_tau=[a,b],plaintext=out['plaintext']))
  inp=dict(config=cc,ct=ct,supplied=k,sigma=s,active_letters=active,tau_fixed={a:0 for a in range(A)if a not in active},enumerate=True)
  out=call(inp,40,f'cpctrl_r2_{variant}_{z}');assert out['enumeration_complete'],out
  canon=lambda x:sorted(json.dumps(v,sort_keys=True)for v in x)
  assert canon(expected)==canon(out['complete_keys']),(variant,z,expected,out)
  if native:assert canon(expected)==canon(nativekeys),(variant,z,expected,nativekeys)
  summ.append(dict(case=z,cells=2*n,cross49=n>49,complete_legal_keys=len(expected),brute_CP_equal=True,native_equal=native))
 # Same phase and letter cannot have two different fixed glyphs.
 fg=encode(cc,k,s,[[0]])[0][0]
 fault=dict(config=cc,ct=[[fg^1]],supplied=k,tau=k['tau'],sigma=s,crib=[[0]])
 if variant=='BASE':fault=dict(config=cc,ct=[[ct[0][0]],[ct[0][0]^1]],supplied=k,tau=k['tau'],sigma=s,crib=[[pt[0][0]],[pt[0][0]]])
 o=call(fault,30,f'fault_r2_{variant}');assert o['status']=='UNSAT',o
 write(R/f'CONTROLS_{variant}1201.json',dict(status='PASS',rows=summ,proved_UNSAT_fault=True,reduced_scope='Fixed naming and AF mechanics; all9 tau pairs on two active letters, other tau fixed. Complete finite key sets, not full-family uniqueness.'))
 return summ
if __name__=='__main__':controls(sys.argv[1]if len(sys.argv)>1 else'BASE')
