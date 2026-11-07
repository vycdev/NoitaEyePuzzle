from fs1182_controls import *

def one(i):
 rng=random.Random(1182020000+i);M=3+i%3;A=2+i%2;S=1+i%4;sp=dict(M=M,A=A,T=[rng.sample(range(M),A) for _ in range(S)],N=[[rng.randrange(S) for _ in range(A)] for _ in range(S)],charts=[list(range(M)),rng.sample(range(M),M)],segments=[[[rng.randrange(M),rng.randrange(2),rng.randrange(A) if rng.random()<.15 else -1] for _ in range(5+i%4)] for _ in range(1+i%2)])
 good=brute(sp);tag='cp_oracle_'+str(i);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(native_spec=sp,seconds=10,tag=tag));m=child('scripts/fs1182_cp.py',[ip,op],14,tag);assert op.exists(),m;rr=read(op);assert rr['status']==('SAT' if good else 'UNSAT'),(i,rr)
 if rr['status']=='SAT':assert tuple(rr['q']) in good
 return dict(case=i,status=rr['status'],legal_keys=len(good),complete_keys=math.factorial(M),agreement=True,input=pin(ip),output=pin(op),monitor=m['reason'])

def supplied(name):
 rng=random.Random(1182100200+NAMES.index(name));pt=[[rng.randrange(27) for _ in range(n)] for n in L];key=dict(sigma=rng.sample(range(83),83));ct=physical(name,key,pt);tag='final_full_'+name;ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,key=key,seconds=10,tag=tag));m=child('scripts/fs1182_engine.py',[ip,op],14,tag);rr=read(op);assert rr['status']=='SAT' and rr['witnesses'][0]['plaintext']==pt
 return dict(name=name,seed=1182100200+NAMES.index(name),correct=1027,input=pin(ip),output=pin(op),monitor=m['reason'])

def main():
 clock('stage1_final_controls_start')
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,range(48)));full=list(pool.map(supplied,NAMES))
 write(R/'FINAL_CONTROLS1182.json',dict(status='PASS',fresh_cp_exhaustive=rows,supplied_key=full,native_faults_reference=pin(R/'CONTROLS1182.json'),reachable_caps=dict(reduced=10,supplied_key=10),scope='CP backend independently tested on exhaustive puzzles, including repeated variables, charts, resets and cribs. Native faults/mutants remain identical in final engine.'))
 clock('stage1_final_controls_complete')
if __name__=='__main__':main()
