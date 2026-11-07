"""Exact arbitrary-permutation puzzle consumer controls and universal faults."""
from sd1151_consumer import *
from sd1151_reference import reference

def partial_bijection_exists(raw,ct):
 f={};r={}
 for x,y in zip(sum(raw,[]),sum(ct,[])):
  if (x in f and f[x]!=y) or (y in r and r[y]!=x):return False
  f[x]=y;r[y]=x
 return True

def main():
 clock('consumer_controls_before');prepare();rows=[]
 for case,lengths in enumerate(([2,3],[3,2],[1,4],[4,1],[3,3],[2,4])):
  total=sum(lengths);checked=0
  raws=[]
  for word in itertools.product(range(2),repeat=total):
   pt=[list(word[:lengths[0]]),list(word[lengths[0]:])];raws.append(encode('T_LINEAR',dict(sigma=list(range(83))),pt))
  for cyword in itertools.product(range(2),repeat=total):
   ct=[list(cyword[:lengths[0]]),list(cyword[lengths[0]:])];exists=any(partial_bijection_exists(raw,ct) for raw in raws);out=solve_matching('T_LINEAR',ct,5,A=2);assert (out['status']=='SAT')==exists and out['status']!='WALL'
   if out['status']=='SAT':assert reference('T_LINEAR',out['key'],out['plaintext'])==ct
   checked+=1
  rows.append(dict(case=case,lengths=lengths,cipher_patterns=checked,source_words=len(raws),all83_factorial_namings_quantified_by_exact_partial_bijection_extension=True))
 faults=[]
 for name,A,ct,proof in [('T_LINEAR',27,[[0]*28],'All equal glyphs require one initial site in28translated27-site intervals; intersection is empty.'),('T_POLY',2,[[0]*7],'A nonconstant degree<=3polynomial cannot lie in two residues at7distinct field points: product of the two shifted polynomials is nonzero degree<=6and has at most6roots.'),('T_POLY',1,[[0],[1]],'At both reset clock0, h(0)=0 and the only source rank is0. A shared bijection cannot emit two different glyphs. This exercises the Hall/global-bijection check even when unary domains are nonempty.')]:
  out=solve_matching(name,ct,30,A=A);assert out['status']=='UNSAT',(name,out);faults.append(dict(id=name,A=A,proof=proof,result=out))
 full=[]
 for name in ('T_LINEAR','T_POLY'):
  for case in range(6):
   seed=1151090000+case;key=draw(name,seed);rng=random.Random(seed+9000);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=reference(name,key,pt);assert encode(name,key,pt)==ct;out=consumer(name,ct,30);assert out['status']=='SAT',(name,out);assert reference(name,out['key'],out['plaintext'])==ct;full.append(dict(id=name,seed=seed,status='SAT',correct=sum(a==b for rr,ss in zip(pt,out['plaintext']) for a,b in zip(rr,ss)),characters=1027,seconds=out['seconds'],tested=out['tested']))
 write(R/'CONSUMER_CONTROLS1151.json',dict(status='PASS',reduced=rows,proved_faults=faults,full_controls=full,qualification='Exposed synthetic controls only; zero owner-gate credit. Constant-polynomial fault proof uses u!=0, so the polynomial is nonconstant.'))
 clock('consumer_controls_complete')
if __name__=='__main__':main()
