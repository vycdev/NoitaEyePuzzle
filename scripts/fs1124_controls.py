"""Fresh finite controls; stop and preserve every failed-control receipt."""
from fs1124_catalogue import *
from fs1124_harness import run_child

def keys(obj):
 return {(w['key'],tuple(w['naming']),tuple(w['D'])):w['text'] for w in (json.loads(z) for z in (ROOT/obj['all_keys']['path']).read_text().splitlines())}
def generate(i,n=5,A=2):
 rung=['R0','R1','R2','R3','R4','R4'][i%6];m=['CUBIC','BITREVERSE','GRAY'][i%3];seed=1124100000+i;rng=random.Random(seed);sw=3
 dd=tuple(sorted(rng.sample(range(1,n),A))) if rung=='R4' else rng.choice(books_for(m,rung,n,A));q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in [14,15,16,17]];ct=encode_d(m,q,pt,sig,dd,n,sw)
 return dict(model=m,rung=rung,n=n,A=A,switch=sw,seed=seed,q=q,naming=sig,D=dd,plaintext=pt,ciphertext=ct)
# Import catalogue through the owned CP module only; no historical writes.
from fs1124_solver import books_for

def main():
 clock('stage1_fresh_controls_before');report=dict(status='RUNNING',reduced=[],full=[],faults=[],R0_replays=[],R1_at16_replays=[],Eye_reads=0);path=R/'CONTROLS1124.json';write(path,report)
 try:
  for i in range(12):
   clock('stage1_reduced_before',i=i);p=generate(i,A=2+i//6);dest=G/f'controls/reduced{i}.json';write(dest,p);params={k:p[k] for k in ['model','rung','n','A','switch']};params['ct']=p['ciphertext'];out=[]
   for mode in ['exhaustive','callback','nogood']:
    o=run_child('exhaustive' if mode=='exhaustive' else 'cp',f'reduced{i}_{mode}',90,**params,**({} if mode=='exhaustive' else dict(method=mode)))
    out.append(o);write(G/f'controls/reduced{i}_progress.json',out)
    assert o['status']=='COMPLETE',(i,mode,o['status'])
   want,got,ng=map(keys,out);assert want==got==ng,(i,len(want),len(got),len(ng))
   report['reduced'].append(dict(i=i,artifact=pin(dest),keys=len(want),sets_equal=True,terminal=out[2]['terminal_checks'][-1],calls=[pin(G/f'outputs/reduced{i}_{m}.result.json') for m in ['exhaustive','callback','nogood']]));write(path,report)
  for i,rung in enumerate(['R0','R1','R2','R4']):
   clock('stage1_full_before',i=i);m=['CUBIC','BITREVERSE','CUBIC_JUMP','GRAY'][i];seed=1124100000+100+i;rng=random.Random(seed);D=steps(m) if rung=='R0' else tuple(sorted(rng.sample(range(1,83),27))) if rung=='R4' else rng.choice(books_for(m,rung));q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=encode_d(m,q,pt,sig,D);sup=dict(q=q,X=[sig.index(g) for g in range(83)],D=D);p=dict(model=m,rung=rung,seed=seed,q=q,naming=sig,D=D,plaintext=pt,ciphertext=ct);dest=G/f'controls/full{i}.json';write(dest,p)
   oo=[]
   for method in ['callback','nogood']:
    o=run_child('cp',f'full{i}_{method}',60,model=m,rung=rung,ct=ct,supplied=sup,method=method);oo.append(o)
    assert o['status']=='COMPLETE' and o['accepted_keys']==1,(i,method,o['status'])
   ind=run_child('z3',f'full{i}_z3',30,model=m,rung=rung,ct=ct,supplied=sup)
   assert ind['status']=='SAT',(i,ind['status']);assert keys(oo[0])==keys(oo[1])=={(q,tuple(sig),tuple(D)):pt}
   report['full'].append(dict(i=i,artifact=pin(dest),keys=1,sets_equal=True,independent=pin(G/f'outputs/full{i}_z3.result.json')));write(path,report)
   bad=copy.deepcopy(ct);b=i;t=8+i;bad[b][t+1]=bad[b][t];dest=G/f'controls/fault{i}.json';write(dest,dict(model=m,rung='R4',ciphertext=bad,seed=seed))
   fo=run_child('cp',f'fault{i}_cp',30,model=m,rung='R4',ct=bad,method='nogood');zi=run_child('z3',f'fault{i}_z3',30,model=m,rung='R4',ct=bad)
   assert fo['status']=='COMPLETE' and fo['accepted_keys']==0 and zi['status']=='UNSAT',(i,fo['status'],zi['status'])
   report['faults'].append(dict(i=i,artifact=pin(dest),every_codebook=True,type='same_chart_equal_glyph_forces_zero_step',body=b,clocks=[t,t+1],primary=pin(G/f'outputs/fault{i}_cp.result.json'),independent=pin(G/f'outputs/fault{i}_z3.result.json')));write(path,report)
  # The replays are in a separate continuation so repairs cannot erase controls.
  report['status']='PARTIAL_PASS';write(path,report)
 except BaseException as e:
  report.update(status='FAILED_CONTROL',error=repr(e));write(path,report);raise
if __name__=='__main__':main()
