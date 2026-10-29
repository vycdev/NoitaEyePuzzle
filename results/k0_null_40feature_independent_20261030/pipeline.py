import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json,time,subprocess,hashlib,sys,traceback,datetime
from pathlib import Path
import numpy as np
import learn
from finalizer import export,finalize
O=Path(__file__).resolve().parent;G=O/'generated';ROOT=O.parents[1]
def balanced(base,n):
    buckets=[[],[]]
    while min(map(len,buckets))<n//2:
        lang=int(base%9>=3)
        if len(buckets[lang])<n//2:buckets[lang].append(base)
        base+=1
    return [v for pair in zip(*buckets) for v in pair]
def write(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def generate(name,base,arms,n=64):
    trials=balanced(base,n); jobs=[dict(id=a,trial=t) for t in trials for a in arms];src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');write(src,jobs)
    env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
    start=time.monotonic();deadline=datetime.datetime.fromisoformat('2026-10-30T02:00:07+00:00').timestamp();remaining=deadline-time.time();assert remaining>1200,'closeout reserve reached';subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(deadline-1200)],env=env,cwd=ROOT,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=remaining-1200)
    return trials,dst,time.monotonic()-start

def evaluate(name,base,arms,n_groups=64):
    stamp=time.monotonic();trials,path,gent=generate(name,base,arms,n_groups);rows=[json.loads(s) for s in path.read_text().splitlines()];t=time.monotonic();carriers=export(rows);fp=G/(name+'_vectors.json');write(fp,carriers);carriers=json.loads(fp.read_text());chars=finalize(rows,carriers,trials,arms);extract_time=time.monotonic()-t
    hashes=[]
    for trial in trials:
        a,b=[next(q for q in rows if q['trial']==trial and q['id']==arm) for arm in arms]
        hashes.append(dict(trial=trial,source_equal=a['source_hash']==b['source_hash'],key_equal=a['key_hash']==b['key_hash']))
    results={};statuses=[];old=learn.minimize
    def checked(*args,**kwargs):
        r=old(*args,**kwargs);statuses.append(dict(success=bool(r.success),iterations=int(r.nit),gradient_max=float(np.max(np.abs(r.jac))),message=str(r.message)))
        if not r.success:raise RuntimeError('Unconverged optimization: '+str(r.message))
        return r
    learn.minimize=checked
    for n in ((32,64) if n_groups==64 else (32,)):
        subset=trials[:n];index={(q['trial'],q['arm']):q for q in carriers};X=np.array([list(index[t,a]['vector'].values()) for t in subset for a in arms],float);y=np.tile([0,1],n);g=np.repeat(subset,2)
        try:
            z=learn.nested(X,y,g,'logistic');pred=z['predictions'];rank=sum(float(p>q)+.5*float(p==q) for p in pred[y==1] for q in pred[y==0])/(n*n);assert abs(rank-z['AUC'])<1e-15
            results[str(n)]={**z,'predictions':pred.tolist(),'midrank_auc':rank,'status':'PASS'}
        except Exception as e:results[str(n)]={'status':'FAILED_CONTROL','error':str(e)}
    learn.minimize=old
    out=dict(name=name,base=base,trials=trials,arms=arms,packets=pin(path),vectors=pin(fp),characters=chars,source_key_comparisons=hashes,generation_seconds=gent,extract_replay_seconds=extract_time,fit_and_total_seconds=time.monotonic()-stamp,results=results,fit_statuses=statuses)
    write(O/(name.upper()+'.json'),out);return out

def aggregate(runs):
    result={};rng=np.random.default_rng(353300000);vals=np.array([[q['results'][str(n)]['AUC'] for n in (32,64)] for q in runs]);B=rng.integers(0,len(vals),size=(2000,len(vals)))
    for col,n in enumerate((32,64)):
        a=vals[:,col];boot=vals[B,col]
        result[str(n)]=dict(aucs=a.tolist(),mean=float(a.mean()),sd=float(a.std(ddof=1)),central95=np.quantile(a,[.025,.975]).tolist(),q95=float(np.quantile(a,.95)),q99=float(np.quantile(a,.99)),above_60=int(sum(a>.60)),reference=.6357421875,reference_percentile=float(np.mean(a<=.6357421875)),upper_tail_plus_one=float((1+sum(a>=.6357421875))/(len(a)+1)),bootstrap_mean_ci=np.quantile(boot.mean(axis=1),[.025,.975]).tolist(),bootstrap_q95_ci=np.quantile(np.quantile(boot,.95,axis=1),[.025,.975]).tolist(),bootstrap_q99_ci=np.quantile(np.quantile(boot,.99,axis=1),[.025,.975]).tolist())
    result['paired_sd_change']=float(vals[:,1].std(ddof=1)-vals[:,0].std(ddof=1));result['paired_sd_change_ci']=np.quantile(vals[B,1].std(axis=1,ddof=1)-vals[B,0].std(axis=1,ddof=1),[.025,.975]).tolist();return result

def main():
    runs=[]
    for r in range(100):runs.append(evaluate('main_'+str(r),353100000+1000*r,['K0','K0-independent']))
    write(O/'MAIN_TABLE_SEALED.json',runs)
    if any(v['status']!='PASS' for q in runs for v in q['results'].values()):
        write(O/'MAIN_FAILURE.json',dict(reason='At least one frozen optimizer cell did not converge',failed=[(q['name'],n) for q in runs for n,v in q['results'].items() if v['status']!='PASS']))
        return
    write(O/'MAIN_SUMMARY.json',aggregate(runs))

def rebuild(runs):
    checks=[];recreated=[]
    for q in runs:
        z=evaluate(q['name']+'_rebuild2',q['base'],q['arms'],len(q['trials']));recreated.append(z)
        assert Path(z['packets']['path']).read_bytes()==Path(q['packets']['path']).read_bytes()
        assert Path(z['vectors']['path']).read_bytes()==Path(q['vectors']['path']).read_bytes()
        assert z['results']==q['results'] and z['fit_statuses']==q['fit_statuses']
        checks.append(dict(name=q['name'],packet_vector_fit_match=True,seconds=z['fit_and_total_seconds']))
    if all(set(q['results'])=={'32','64'} and all(v['status']=='PASS' for v in q['results'].values()) for q in runs):assert aggregate(recreated)==aggregate(runs)
    write(O/'REBUILD.json',checks)

if __name__=='__main__':
    if sys.argv[1]=='precheck':
        result=evaluate('route_precheck',353000100,['K0','K0-independent'],32);print(json.dumps(result['results']));sys.exit()
    if sys.argv[1]=='main': main();sys.exit()
    if sys.argv[1]=='rebuild':
        runs=json.loads((O/'MAIN_TABLE_SEALED.json').read_text());rebuild(runs);sys.exit()
    assert sys.argv[1]=='pilot'
    start=time.monotonic();runs=[]
    for r in range(8):runs.append(evaluate('pilot_null_'+str(r),353010000+1000*r,['K0','K0-independent']))
    runs.append(evaluate('pilot_positive',353019000,['K0','FA16']))
    ok=all(v['status']=='PASS' for q in runs for v in q['results'].values()) and all(runs[-1]['results'][str(n)].get('AUC',0)>=.9 for n in (32,64))
    write(O/'PILOT_SUMMARY.json',dict(pass_=ok,total_seconds=time.monotonic()-start,replicates=8,positive_aucs={n:runs[-1]['results'][n] for n in ('32','64')}))
