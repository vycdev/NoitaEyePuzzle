from fs1182_controls import *

def run(sp,tag,cap=10):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(native_spec=sp,seconds=cap,tag=tag));m=child('scripts/fs1182_hybrid.py',[ip,op],cap+4,tag);rr=read(op) if op.exists() else dict(status='CAPPED');return rr,dict(tag=tag,status=rr['status'],seconds=rr.get('seconds'),input=pin(ip),output=pin(op) if op.exists() else None,monitor=m['reason'])

def one(i):
 rng=random.Random(1182010000+i);M=3+i%3;A=2+i%2;S=1+i%4;T=[rng.sample(range(M),A) for _ in range(S)];N=[[rng.randrange(S) for _ in range(A)] for _ in range(S)];charts=[list(range(M)),rng.sample(range(M),M)];segments=[[[rng.randrange(M),rng.randrange(2),rng.randrange(A) if rng.random()<.2 else -1] for _ in range(4+i%5)] for _ in range(1+i%2)];sp=dict(M=M,A=A,T=T,N=N,charts=charts,segments=segments);good=brute(sp)
 # Check CDCL directly as well as hybrid, so easy native successes do not hide it.
 tag='cdcl_oracle_'+str(i);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(native_spec=sp,seconds=10,tag=tag));m=child('scripts/fs1182_sat.py',[ip,op],14,tag);rr=read(op);assert rr['status']==('SAT' if good else 'UNSAT');assert rr['status']!='SAT' or tuple(rr['q']) in good
 return dict(case=i,status=rr['status'],legal_keys=len(good),complete_keys=math.factorial(M),agreement=True,input=pin(ip),output=pin(op),monitor=m['reason'])

def main():
 clock('stage1_cdcl_controls_start')
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,range(48)))
 write(R/'CDCL_CONTROLS1182.json',dict(status='PASS',fresh_reduced=rows,reachable_cap=10,independent='All naming permutations independently enumerated. Separate from original native-control seeds.'))
 clock('stage1_cdcl_controls_complete')
if __name__=='__main__':main()
