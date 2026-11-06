"""Exact chained puzzle legality; separated inverse consumer."""
from ck1144_models import *
CT_OR_PUBLIC={'RESET','FINAL_STATE','TRIPLE_FINAL','DELAY49_FINAL','CT_LAST','CT_TAIL4','CT_SUM','CT_FIRST','LENGTH_CUT','ROTATE_LENGTH','DELAY49_CT_LAST','PT_REPLAY','CT_REPLAY_ONE'}
def prefix(ct,H):
 out=[]
 for row in ct:
  if H<=0:break
  out.append(row[:H]);H-=len(out[-1])
 return out

def dial_constraints(d,v,ct):
 assert v in CT_OR_PUBLIC
 B=M96['bank'](0,d['n'],d['A']);n=d['n'];P=d['P'];prior=0
 for b,row in enumerate(ct):
  q=cut(v,[],ct[:b],n);shift=0
  if v=='ROTATE_LENGTH':shift=sum(map(len,ct[:b]))%P
  if v=='PT_REPLAY' and b:shift=len(ct[b-1])%P
  if v=='CT_REPLAY_ONE' and b:shift=1%P
  inv=M96['chart'](b,n)
  for t,g in enumerate(row):
   off=q if v!='DELAY49_CT_LAST' or t>=d['switch'] else 0
   face=(g-off)%n;z=face if t<d['switch'] else inv.index(face);p=(phase(d,b,t)+shift)%P
   yield p,{(z-a)%n for a in B},dict(body=b,clock=t,glyph=g,cut=off,raw=z)

def solve_fast(d,v,ct):
 dom=[set(range(d['n'])) for _ in range(d['P'])];cons=list(dial_constraints(d,v,ct))
 for h,(p,allow,atom) in enumerate(cons):
  dom[p]&=allow
  if not dom[p]:return dict(status='UNSAT',complete=True,first_death=h+1,empty_phase=p)
 key=[min(x) for x in dom];B=M96['bank'](0,d['n'],d['A']);pt=[[] for _ in ct]
 for p,allow,atom in cons:pt[atom['body']].append(B.index((atom['raw']-key[p])%d['n']))
 assert literal(d,v,key,pt)==ct
 return dict(status='SAT',complete=True,key=key,plaintext=pt,key_count=math.prod(map(len,dom)),domains=[sorted(x) for x in dom],unique=all(len(x)==1 for x in dom))

def solve_pt(d,v,ct,cap=10):
 from ortools.sat.python import cp_model
 assert v in ['PT_LAST','PT_TAIL4','PT_SUM'];n,A=d['n'],d['A'];M=cp_model.CpModel();key=[M.new_int_var(0,n-1,f'key{j}') for j in range(d['P'])];offs=[M.new_int_var(0,n-1,f'off{b}') for b in range(len(ct))];M.add(offs[0]==0);aa=[];B=M96['bank'](0,n,A)
 for b,row in enumerate(ct):
  ar=[M.new_int_var(0,A-1,f'a{b}_{t}') for t in range(len(row))];aa.append(ar)
  if b:
   vals=aa[b-1][-1:] if v=='PT_LAST' else aa[b-1][-4:] if v=='PT_TAIL4' else aa[b-1]
   M.add_modulo_equality(offs[b],sum(vals),n)
  inv=M96['chart'](b,n)
  for t,g in enumerate(row):
   tab=[]
   for q in range(n) if b else [0]:
    face=(g-q)%n;z=face if t<d['switch'] else inv.index(face)
    tab.extend(((z-x)%n,q,a) for a,x in enumerate(B))
   M.add_allowed_assignments([key[phase(d,b,t)],offs[b],ar[t]],tab)
 S=cp_model.CpSolver();S.parameters.num_search_workers=1;S.parameters.max_time_in_seconds=cap;S.parameters.random_seed=1144;status=S.solve(M)
 if status==cp_model.INFEASIBLE:return dict(status='UNSAT',complete=True)
 if status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return dict(status='UNKNOWN_TIME',complete=False)
 k=[S.value(x) for x in key];pt=[[S.value(x) for x in r] for r in aa];assert literal(d,v,k,pt)==ct
 return dict(status='SAT',complete=True,key=k,plaintext=pt,unique=None,key_count=None,selection='First complete deterministic one-worker CP witness; no language ranking.')

def solve_rx(d,v,ct):
 n,A=d['n'],d['A'];U=M93['actions']('READER_EXCHANGE',0,n,A);answers=[];tested=0
 for key in keyspace(d):
  tested+=1;pt=[];finals=[];good=True
  for b,row in enumerate(ct):
   s,shift=starts(d,v,key,pt,ct[:b],finals,b);q=cut(v,pt,ct[:b],n);pr=[]
   for t,g in enumerate(row):
    if v=='DELAY49_FINAL' and b and t==d['switch']:s=finals[-1]
    target=(g-(q if v!='DELAY49_CT_LAST' or t>=d['switch'] else 0))%n
    matches=[a for a in range(A) if (key[0]*s[a]+key[1])%n==target]
    if not matches:good=False;break
    a=matches[0];pr.append(a);s=tuple(s[x] for x in U[a])
   if not good:break
   pt.append(pr);finals.append(s)
  if good:assert literal(d,v,key,pt)==ct;answers.append(dict(key=list(key),plaintext=pt))
 return dict(status='SAT' if answers else 'UNSAT',complete=True,key_count=len(answers),tested_keys=tested,**(answers[0] if answers else {}))

def solve(d,v,ct,cap=10):
 if d['host']==HOSTS[1]:return solve_rx(d,v,ct)
 return solve_fast(d,v,ct) if v in CT_OR_PUBLIC else solve_pt(d,v,ct,cap)

def first_death(d,v,flat):
 ct=[];at=0
 for l in L:
  ct.append(flat[at:at+l]);at+=l
 if d['host']==HOSTS[0] and v in CT_OR_PUBLIC:return solve_fast(d,v,ct).get('first_death')
 if d['host']==HOSTS[1]:
  # At their typical death (<49), first-body reset is identical for every
  # variant; if a complete first body survives, continue the exact decoder.
  lo,hi=0,len(flat);r=solve_rx(d,v,ct)
  if r['status']=='SAT':return None
 else:
  lo,hi=0,len(flat);r=solve_pt(d,v,ct,10)
  if r['status']=='UNKNOWN_TIME':raise RuntimeError('COUNT_HORIZON_TIME')
  if r['status']=='SAT':return None
 while hi-lo>1:
  mid=(lo+hi)//2;r=solve(d,v,prefix(ct,mid),10)
  if r['status']=='UNKNOWN_TIME':raise RuntimeError('COUNT_HORIZON_TIME')
  if r['status']=='SAT':lo=mid
  else:hi=mid
 return hi

def main():
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--variant',required=True);p.add_argument('--host',default=HOSTS[0]);p.add_argument('--cap',type=float,default=10);a=p.parse_args();tick=time.monotonic();o=solve(descriptor(a.host),a.variant,read(a.input)['ciphertext'],a.cap);o.update(host=a.host,variant=a.variant,seconds=time.monotonic()-tick);write(a.output,o)
if __name__=='__main__':main()
