"""Complete finite source/key enumeration versus independent symbolic equations."""
from ck1144_models import *
import z3

def symbolic(d,v,lengths):
 n,A,P=d['n'],d['A'],d['P'];paid=d['host']==HOSTS[0];S=z3.Solver();S.set(timeout=10000)
 key=[z3.Int(f'k{i}') for i in range(P if paid else 2)]
 for i,k in enumerate(key):S.add(k>= (1 if not paid and i==0 else 0),k<n)
 pt=[[z3.Int(f'a{b}_{t}') for t in range(l)] for b,l in enumerate(lengths)]
 for a in sum(pt,[]):S.add(a>=0,a<A)
 def pick(xs,a):
  val=xs[-1]
  for i in range(len(xs)-2,-1,-1):val=z3.If(a==i,xs[i],val)
  return val
 U=None if paid else M93['actions']('READER_EXCHANGE',0,n,A);B=M96['bank'](0,n,A) if paid else range(A)
 def action(s,a):return [pick([s[u[x]] for u in U],a) for x in range(n)]
 ct=[];ends=[]
 for b,row in enumerate(pt):
  s=list(key) if paid else list(range(n));shift=0
  if v=='FINAL_STATE' and b:s=ends[-1]
  if v=='TRIPLE_FINAL' and b>=3:s=ends[3*(b//3)-1]
  if v=='ROTATE_LENGTH':
   m=sum(lengths[:b])%len(s);s=s[m:]+s[:m]
  if v in ['PT_REPLAY','CT_REPLAY_ONE'] and b:
   word=pt[b-1] if v=='PT_REPLAY' else [ct[-1][-1]%A]
   if paid:shift=len(word)%P
   else:
    for a in word:s=action(s,a)
  q=0
  if b:
   if v in ['CT_LAST','DELAY49_CT_LAST']:q=ct[-1][-1]
   elif v=='CT_TAIL4':q=sum(ct[-1][-4:])
   elif v=='CT_SUM':q=sum(ct[-1])
   elif v=='CT_FIRST':q=ct[-1][0]
   elif v=='PT_LAST':q=pt[b-1][-1]
   elif v=='PT_TAIL4':q=sum(pt[b-1][-4:])
   elif v=='PT_SUM':q=sum(pt[b-1])
   elif v=='LENGTH_CUT':q=lengths[b-1]
  rr=[]
  for t,a in enumerate(row):
   if v=='DELAY49_FINAL' and b and t==d['switch']:s=ends[-1]
   if paid:
    z=(pick(B,a)+s[(phase(d,b,t)+shift)%P])%n
    if t>=d['switch']:z=pick(M96['chart'](b,n),z)
   else:z=(key[0]*pick(s,a)+key[1])%n;s=action(s,a)
   g=z3.Int(f'g{b}_{t}');S.add(g==(z+(q if v!='DELAY49_CT_LAST' or t>=d['switch'] else 0))%n);rr.append(g)
  ct.append(rr);ends.append(s)
 return S,key,pt,ct

def eqtree(ct,tree):return all(lcp(ct[i],ct[j])==f for i,j,f in tree)
def addtree(S,ct,tree):
 for i,j,f in tree:
  S.add(*[ct[i][t]==ct[j][t] for t in range(f)])
  if f<min(len(ct[i]),len(ct[j])):S.add(ct[i][f]!=ct[j][f])

def run():
 clock('stage1_exhaustive_before');rows=[];total=0
 for host in HOSTS:
  for vv in VARIANTS:
   v=vv['id'];checks=[]
   for i in range(8):
    n=[5,7][i%2];P=1+(i//2)%2;lengths=[3,3] if i>=6 else [2,1,1] if i>=4 else [2,2]
    d=descriptor(host,n,2,P);f=i%min(lengths);tree=[(b,c,f) for b in range(len(lengths)) for c in range(b+1,len(lengths))]
    S,key,pt,ct=symbolic(d,v,lengths);addtree(S,ct,tree);answer=S.check();assert answer!=z3.unknown,(host,v,i,S.reason_unknown())
    matches=0;tested=0;ks=0;one=None
    for k in keyspace(d):
     ks+=1
     for flat in itertools.product(range(2),repeat=sum(lengths)):
      at=0;p=[]
      for l in lengths:p.append(list(flat[at:at+l]));at+=l
      cy=literal(d,v,k,p);assert cy==encode(d,v,k,p),'TWO_FORWARD_IMPLEMENTATIONS'
      tested+=1
      if host==HOSTS[0] and v in ['FINAL_STATE','TRIPLE_FINAL','DELAY49_FINAL']:assert cy==literal(d,'RESET',k,p),'RESET_ALIAS_THEOREM'
      if eqtree(cy,tree):matches+=1;one=(k,p,cy)
    assert (answer==z3.sat)==bool(matches),(host,v,i,answer,matches)
    if answer==z3.sat:
     m=S.model();k=[m.eval(x).as_long() for x in key];p=[[m.eval(x).as_long() for x in r] for r in pt];cc=[[m.eval(x).as_long() for x in r] for r in ct];assert cc==literal(d,v,k,p) and eqtree(cc,tree)
    checks.append(dict(case=i,n=n,A=2,P=P,lengths=lengths,tree=tree,keys_enumerated=ks,all_source_key_tuples=tested,compatible_tuples=matches,symbolic=str(answer),proof_equations_equal_exhaustive=True));total+=tested
   rows.append(dict(host=host,variant=v,packets=checks));print('EXHAUSTIVE',host,v,'8 PASS',flush=True)
 write(R/'EXHAUSTIVE1144.json',dict(status='PASS',pairs_with_controls=len(rows),reduced_packets=8*len(rows),all_key_source_tuples=total,disagreements=0,rows=rows,method='Independent Z3 operational equations decide each reduced relational opening tree. Every legal key and every complete source tuple are separately enumerated with the card-push forward implementation; both SAT verdicts agree and every symbolic witness is re-encrypted. Full-size existence/refutation certificates are separate; reduced results are not extrapolated to83.'))
 faults=[]
 for host in HOSTS:
  d=descriptor(host,5,2,1);lengths=[2,2];sets={}
  for v in ['RESET','CT_LAST']:
   values={}
   for key in keyspace(d):
    for flat in itertools.product(range(2),repeat=4):
     pt=[list(flat[:2]),list(flat[2:])];ct=literal(d,v,key,pt);values.setdefault(tuple(map(tuple,ct)),dict(key=key,plaintext=pt))
   sets[v]=values
  for true,false in [('RESET','CT_LAST'),('CT_LAST','RESET')]:
   diff=sorted(set(sets[true])-set(sets[false]));assert diff,('NO_FAULT_SEPARATOR',host,true)
   ct=[list(x) for x in diff[0]];w=sets[true][diff[0]];S,k,p,c=symbolic(d,false,lengths)
   for x,y in zip(sum(c,[]),sum(ct,[])):S.add(x==y)
   assert S.check()==z3.unsat
   assert literal(d,true,w['key'],w['plaintext'])==ct
   faults.append(dict(host=host,true_rule=true,mislabelled_rule=false,descriptor=d,ciphertext=ct,witness=w,correct_all_key_text_set_size=len(sets[true]),wrong_all_key_text_set_size=len(sets[false]),opposite_exhaustive_memberships=0,opposite_symbolic='unsat',caught=True))
 write(R/'FAULTS1144.json',dict(status='PASS',faults=faults,proved_faults=len(faults),scope='A reset packet mislabelled chained and the reverse for each host. Complete opposite key/source set is empty, stronger than merely rejecting the supplied key.'))
 clock('stage1_complete',reduced_packets=8*len(rows),tuples=total,faults=len(faults));checkpoint('stage1 exact opening proofs exhaustive packets and two-way faults')
if __name__=='__main__':run()
