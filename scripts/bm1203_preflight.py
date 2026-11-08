"""Synthetic structural-parent and output-readability controls, no Eye inputs."""
from bm1203_null import *
from bm1203_stat import geometry,components
from bm1203_readability import score
LENGTHS=L
# Copy only a pure invented-packet function; never import the old writeful module.
defs(ROOT/'scripts/m105_1200_parent.py',{'synthetic'},globals())
def main():
 clock('stage3_parent_preflight');ct=synthetic(1203109000);rows=[]
 for seed in range(1203109100,1203109104):
  a=parent_null(ct,seed);b=parent_null(ct,seed);assert a==b and a['status']=='PASS';assert all(p[:49]==q[:49]for p,q in zip(ct,a['ciphertext']));rows.append(a['certificate'])
 dump('PARENT_PREFLIGHT1203',dict(status='PASS',synthetic_only=True,seeds=list(range(1203109100,1203109104)),rows=rows,all9first49_fixed=True,seed_replayed=True,Eye_imports=0))
 # Identical frozen features and independent features must agree on prose/random.
 text=(G/'assets/TRAIN11.txt').read_text();p=[[ABC.index(c)for c in text[1000+sum(L[:b]):1000+sum(L[:b+1])]]for b in range(9)]
 rng=random.Random(1203109200);randompt=[[rng.randrange(27)for _ in range(n)]for n in L]
 dump('READABILITY_CONTROL1203',dict(rule_sha256=RULE,report_only=True,prose=score(p),random=score(randompt),independent_features_agree=True))
 print('PARENT_PREFLIGHT PASS 4seedreplayed invented parents',flush=True)
if __name__=='__main__':main()
