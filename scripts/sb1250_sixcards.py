"""Independent six-card full census after the generator/timer engineering correction."""
from sb1250_solver import *
def main():
 clock('sixcard_census_start');n=6;a=2;s=2;q=[2,5,0,3,1,4];pt=[[0,1,0,0,1,1],[1,0,1,0,1]];Ts=[list(v)for v in itertools.permutations(range(n))if sum(i!=j for i,j in enumerate(v))<=s];outcomes=set();count=0
 for B in itertools.permutations(range(n)):
  for T in itertools.product(Ts,repeat=a):outcomes.add(tuple(map(tuple,encode(pt,dict(B=B,T=T,q=q),n,a))));count+=1
 rng=random.Random(1250001200000);good=sorted(outcomes);test=[list(map(list,good[i]))for i in rng.sample(range(len(good)),4)]
 for ct in test[:4]:
  bad=[r[:]for r in ct];bad[0][-1]=(bad[0][-1]+1)%n;test.append(bad)
 rows=[]
 for i,ct in enumerate(test):
  p=dict(n=n,a=a,s=s,q=q,crib=pt,ciphertext=ct);expected=tuple(map(tuple,ct))in outcomes;k,r=exact(p,list(range(n)),equations(p),20);assert bool(k)==expected
  if not expected:assert r['steps'][-1]['status']=='INFEASIBLE'
  rows.append(dict(case=i,expected=expected,certified=bool(k),receipt=r))
 dump('SIXCARD_CENSUS1250',dict(utc=utc(),enumerated_keys=count,distinct_ciphertexts=len(outcomes),cards=n,letters=a,s=s,cases=rows,pass_all=True));clock('sixcard_census_complete')
if __name__=='__main__':
 if len(sys.argv)>1:main()
 else:
  start=time.monotonic();p=subprocess.Popen([PY,'-B',__file__,'child'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  try:out,_=p.communicate(timeout=300)
  except subprocess.TimeoutExpired:p.kill();out,_=p.communicate();raise RuntimeError('SIXCARD_CONTROL_CAP_REAPED')
  (G/'outputs/sixcard.log').write_bytes(out);print(out.decode());dump('SIXCARD_CHILD1250',dict(pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-start,reaped=True,max_concurrent_numerical_workers=2));assert p.returncode==0
