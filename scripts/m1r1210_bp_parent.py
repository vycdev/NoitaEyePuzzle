"""Owned1196 structural parent wrapper; no Eye imports occur here."""
from m1r1210_bp_null import *
def main():
 x=read(sys.argv[1]);out=[]
 for seed in x['seeds']:
  a=parent_null(x['ct'],seed);b=parent_null(x['ct'],seed);assert a==b and a['status']=='PASS'
  assert all(p[:49]==q[:49]for p,q in zip(x['ct'],a['ciphertext']))
  out.append(dict(ct=a['ciphertext'],seed=seed,certificate=a['certificate'],seed_replayed=True))
 write(sys.argv[2],dict(status='PASS',parents=out))
if __name__=='__main__':main()
