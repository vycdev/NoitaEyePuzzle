"""Exact SAT witnesses and capped exact finite-state puzzle feasibility.

A PORT constructive failure is UNKNOWN, never a global UNSAT claim.
A finite solver UNSAT is exact for all naming permutations and all source
strings. No language score, fitted-copy constraints or supplied answers enter.
"""
from m102_1181_models import *
from m102_1181_ports import fixed_ports
defs(ROOT/'scripts/m101_1175_decoder.py',{'matching'},globals())
ALL=(1<<83)-1

def port_trial(name,ct,crib=None,supplied=None,seconds=600,variant=0):
 tick=time.monotonic();order=PORT[name]
 if supplied is not None:
  # A complete seeded key is an explicit, stronger supplied-key control.
  inv=[supplied['sigma'].index(g) for g in range(83)];pt=[]
  for b,row in enumerate(ct):
   context=();ans=[];C=supplied['charts'][b]
   for t,g in enumerate(row):
    if reset(b,t):context=()
    x=inv[g] if t<49 else C.index(inv[g]);a=bank(supplied['bank_seed'],context).index(x);ans.append(a);context=(context+(x,))[-order:]
   pt.append(ans)
  assert encode(name,supplied,pt)==ct
  return dict(status='SAT',plaintext=pt,key=supplied,seeded_key=True,seconds=time.monotonic()-tick,exact_reencryption=True)
 # Fix one legal naming/chart choice. Successful construction proves global SAT;
 # failure only means this explicit legal subfamily did not provide a witness.
 sigma=list(range(83));first=ct[0][0] if ct and ct[0] else 0;sigma[0],sigma[first]=sigma[first],sigma[0];inv=[sigma.index(g) for g in range(83)]
 charts=[]
 for b,row in enumerate(ct):
  q=inv[row[ALIGN[b]]] if len(row)>ALIGN[b] else 0
  C=list(range(83)) if variant==0 else perm(1181210000+100*variant+b)
  at=C.index(q);C[0],C[at]=C[at],C[0];charts.append(C)
 # Process all authorized cells first so unprovided cells never seize crib names.
 raw=[[inv[g] if t<49 else charts[b].index(inv[g]) for t,g in enumerate(row)] for b,row in enumerate(ct)]
 result=fixed_ports(raw,crib,order)
 if result is None:return dict(status='UNKNOWN_CONSTRUCTION',reason='Chosen legal naming/charts have a bank/crib conflict; no global UNSAT claim',seconds=time.monotonic()-tick)
 pt=result['plaintext'];full=result['banks']
 key=dict(sigma=sigma,charts=charts,banks=full)
 assert explicit_encode(name,key,pt)==ct
 if crib is not None:assert all(a is None or pt[b][t]==a for b,row in enumerate(crib) for t,a in enumerate(row))
 return dict(status='SAT',plaintext=pt,key=key,seconds=time.monotonic()-tick,exact_reencryption=True,scope='Literal full legal witness, not a selected plaintext or uniqueness claim',contexts=len(full))


def port_decode(name,ct,crib=None,supplied=None,seconds=600):
 tick=time.monotonic();last=None
 for variant in range(32):
  last=port_trial(name,ct,crib,supplied,seconds=seconds,variant=variant)
  if last['status']=='SAT':return last|dict(construction_attempts=variant+1,total_seconds=time.monotonic()-tick)
  if time.monotonic()-tick>=seconds:break
 return last|dict(construction_attempts=variant+1,total_seconds=time.monotonic()-tick)

def supplied_finite(name,ct,key):
 T,N=table(name);pt=[];inverse=[key['sigma'].index(g) for g in range(83)]
 for b,row in enumerate(ct):
  s=0;ans=[];C=chart(b)
  for t,g in enumerate(row):
   if reset(b,t):s=0
   x=inverse[g] if t<49 else C.index(inverse[g]);a=T[s].index(x);ans.append(a);s=N[s][a]
  pt.append(ans)
 assert encode(name,key,pt)==ct;return dict(status='SAT',plaintext=pt,key=key,exact_reencryption=True)

def finite_decode(name,ct,crib=None,seconds=10,supplied=None):
 tick=time.monotonic()
 if supplied is not None:return supplied_finite(name,ct,supplied)|dict(seconds=time.monotonic()-tick)
 import z3
 z3.set_param('parallel.enable',False)
 z3.set_param('smt.threads',1)
 T,N=table(name);S=len(T);solver=z3.Solver();solver.set(threads=1)
 q=[z3.Int(f'q{g}') for g in range(83)];solver.add(z3.Distinct(q));solver.add(*[z3.And(x>=0,x<83) for x in q])
 emit=z3.Function('emit',z3.IntSort(),z3.IntSort(),z3.IntSort());step=z3.Function('step',z3.IntSort(),z3.IntSort(),z3.IntSort())
 for s in range(S):
  for a in range(27):solver.add(emit(s,a)==T[s][a],step(s,a)==N[s][a])
 chars=[];Cfunc=[]
 for b,row in enumerate(ct):
  F=z3.Function(f'chart{b}',z3.IntSort(),z3.IntSort());Cfunc.append(F)
  if len(row)>49:solver.add(*[F(x)==v for x,v in enumerate(chart(b))])
  states=[z3.Int(f's{b}_{t}') for t in range(len(row)+1)];letters=[z3.Int(f'a{b}_{t}') for t in range(len(row))];chars.append(letters)
  for t,g in enumerate(row):
   if time.monotonic()-tick>seconds:return dict(status='CAPPED',phase='encoding',seconds=time.monotonic()-tick)
   solver.add(states[t]>=0,states[t]<S,letters[t]>=0,letters[t]<27)
   if reset(b,t):solver.add(states[t]==0)
   x=emit(states[t],letters[t]);solver.add((x if t<49 else F(x))==q[g])
   # A public reset discards previous state; do not constrain it twice.
   if t+1<len(row) and not reset(b,t+1):solver.add(states[t+1]==step(states[t],letters[t]))
   if crib is not None and b<len(crib) and t<len(crib[b]) and crib[b][t] is not None:solver.add(letters[t]==crib[b][t])
 remaining=seconds-(time.monotonic()-tick)
 if remaining<=0:return dict(status='CAPPED',phase='encoding',seconds=time.monotonic()-tick)
 solver.set(timeout=max(1,int(remaining*1000)));status=solver.check()
 if status==z3.unsat:return dict(status='UNSAT',seconds=time.monotonic()-tick,scope='Exact full finite transducer plus injective S83 naming; arbitrary source letters')
 if status!=z3.sat:return dict(status='CAPPED',phase='search',seconds=time.monotonic()-tick,reason=solver.reason_unknown())
 m=solver.model();inverse=[m.eval(x).as_long() for x in q];sig=[inverse.index(x) for x in range(83)];pt=[[m.eval(a).as_long() for a in row] for row in chars];key=dict(sigma=sig)
 assert encode(name,key,pt)==ct
 return dict(status='SAT',plaintext=pt,key=key,seconds=time.monotonic()-tick,exact_reencryption=True)

def decode(name,ct,crib=None,seconds=10,supplied=None,first_death=False):
 tick=time.monotonic();fn=port_decode if name in PORT else finite_decode;r=fn(name,ct,crib,seconds=seconds,supplied=supplied)
 if not first_death:return r
 H=sum(map(len,ct))
 if r['status']=='SAT':return r|dict(first_death_cell=None,first_death_lower_bound=H+1,exact_survival_through=H,first_death_bracket=[H+1,None])
 if r['status']!='UNSAT':return r|dict(first_death_cell=None,first_death_bracket=[1,None])
 lo=0;hi=H;trace=[];boundary=None
 while hi-lo>1:
  remaining=seconds-(time.monotonic()-tick)
  if remaining<=.2:break
  h=(hi+lo)//2;rr=fn(name,prefix(ct,h),seconds=remaining);trace.append(dict(horizon=h,status=rr['status']))
  if rr['status']=='SAT':lo=h;boundary=rr|dict(ct=prefix(ct,h))
  elif rr['status']=='UNSAT':hi=h
  else:break
 r.update(first_death_cell=hi if hi-lo==1 else None,first_death_bracket=[lo+1,hi],trace=trace,total_seconds=time.monotonic()-tick,boundary_witness=boundary);return r

if __name__=='__main__':write(sys.argv[2],decode(**read(sys.argv[1])))
