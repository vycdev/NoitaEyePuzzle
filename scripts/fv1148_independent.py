"""Independent complete NumPy row-space certificates; no original Eye read.

The optional modular CP audit hit its10s cap for GL9. Keep that UNKNOWN
receipt unchanged and verify the same finite row domain by array filtering.
The row ordering/implementation differs from the native scalar counter.
"""
from fv1148_models import *
from fv1148_solver import hill_blocks
import numpy as np

def census(C,q,n,limit):
 codes=np.arange(1,q**n,dtype=np.int64)
 # Most-significant-first coordinates; the native worker counts least-first.
 rows=np.column_stack([((codes//q**(n-1-j))%q).astype(np.int32) for j in range(n)])
 constraints=0
 for c in C:
  constraints+=1;keep=(rows@np.asarray(c,np.int32))%q<limit;rows=rows[keep]
  if not len(rows):break
 return rows.tolist(),dict(enumerated_nonzero_vectors=q**n-1,cipher_block_constraints=len(C),constraints_until_empty_or_end=constraints,accepted=len(rows),rank=rank(rows.tolist(),q))

def main():
 clock('stage6_independent_complete_census_before');reduced=[];controls=[];eyes=[]
 for i in range(6):
  q=2+i%2;n=3 if q==2 else 2;limit=2;rng=random.Random(1148090000+i);C=[[rng.randrange(q) for _ in range(n)] for _ in range(2+i)];a,audit=census(C,q,n,limit);b=[list(v) for v in itertools.product(range(q),repeat=n) if any(v) and all(sum(x*y for x,y in zip(v,c))%q<limit for c in C)];assert sorted(a)==sorted(b);reduced.append(dict(case=i,field=q,n=n,all_vectors=q**n-1,matches=True))
 for r in read(R/'CONTROLS1148.json')['rows']:
  if r['model']=='QTRIFID125':continue
  a=read(ROOT/r['artifact']['path']);q=5 if r['model']=='HILL5' else 83;k=a['setting']['k'];n=3*k if q==5 else k;C,_=hill_blocks(a['ciphertext'],k,q);rows,audit=census(C,q,n,2 if q==5 else 27);assert len(rows)==a['solver']['audit']['accepted'];B=inverse(a['key']['matrix'],q);required=B[::3] if q==5 else B
  assert all(v in rows for v in required);controls.append(dict(model=r['model'],case=r['case'],audit=audit,all_planted_inverse_rows_present=True,native_accept_count_matches=True))
 for c in read(R/'EYE_OUTPUT_SEAL1148.json')['calls']:
  if c['model']=='QTRIFID125':continue
  ct=read(ROOT/c['input']['path'])['ciphertext'];q=5 if c['model']=='HILL5' else 83;k=c['setting']['k'];n=3*k if q==5 else k;C,_=hill_blocks(ct,k,q);rows,audit=census(C,q,n,2 if q==5 else 27);assert not rows;eyes.append(dict(model=c['model'],setting=c['setting'],kind=c['kind'],case=c['case'],status='EXACT_UNSAT_ROW_CERTIFICATE',audit=audit))
 write(R/'INDEPENDENT_ROW_CERTIFICATES1148.json',dict(status='PASS_COMPLETE_FINITE_CENSUS',reduced_instances=reduced,full_size_positive_controls=controls,Eye_and_parent_null_rows=eyes,method='Startwithallnonzeroq^n-1vectorsinMSBorder. Applyexactint32dotproductsmodq and filtereachobservedblock. Emptyarrayprovesnolegalnonzeroinverse rowexists. No floatingpoint,nosampling,nocaps,notailconstraint. Allnonzero rowswereexplicitlyrepresentedinmemory. Integerproductsfitint32(n<=9,q<=83). OptionalCPcapsremainunchangedintheoriginalreceipt;thisindependentcensussettlesall15necessaryrowdecisions.',runtime=pin(Path(__file__))))
 clock('stage6_independent_complete_census_complete',Eye_and_nulls=len(eyes));checkpoint('stage6 independent complete array census settles every Hill row certificate')

if __name__=='__main__':main()
