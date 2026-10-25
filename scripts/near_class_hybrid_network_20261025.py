"""Secondary exact offset/map audit, preserving all primary results."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import itertools
import json
import os
import subprocess
import sys
import near_class_hybrid_20261025 as N
from near_class_hybrid_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,csvout

def oracle(S):
    hits=[dict(i=int(h[0]),j=int(h[3]),start=h[1]+25,end=h[2]+25,offset=h[4]-h[1],strength=h[6]) for h in N.fast_scan({str(i):s[25:] for i,s in enumerate(S)},0,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1] and h[6]>=3]
    out=[]
    for th in [5,7]:
        hs=[h for h in hits if h['strength']>=th];ab=[abs(h['offset']) for h in hs];v=[sum(a==j for a in ab) for j in range(1,6)]+[sum(6<=a<=10 for a in ab),sum(a>=11 for a in ab),sum(h['offset']>0 for h in hs),sum(h['offset']<0 for h in hs),sum(ab)/len(ab) if ab else 0,max(ab,default=0)];maps=[{S[h['i']][t]:S[h['j']][t+h['offset']] for t in range(h['start'],h['end'])} for h in hs];comm=[0,0,0,0]
        for a,b in itertools.combinations(maps,2):
            comparisons=[a[b[x]]==b[a[x]] for x in a.keys()&b.keys() if b[x] in a and a[x] in b];comm[0]+=len(comparisons);comm[1]+=sum(not v for v in comparisons);comm[2]+=bool(comparisons);comm[3]+=any(not v for v in comparisons)
        out+=v+comm
    overlap=consistent=0;hs=[h for h in hits if h['strength']>=5]
    for i,j,k in itertools.combinations(range(9),3):
        for a,b,c in itertools.product([h for h in hs if (h['i'],h['j'])==(i,j)],[h for h in hs if (h['i'],h['j'])==(j,k)],[h for h in hs if (h['i'],h['j'])==(i,k)]):
            lo=max(a['start'],b['start']-a['offset'],c['start']);hi=min(a['end'],b['end']-a['offset'],c['end'])
            if hi-lo>=12:overlap+=1;consistent+=a['offset']+b['offset']==c['offset']
    return out+[overlap,consistent]
def queue():
    guard('secondary network replay queue');tasks=[(s['family'],s['cell']) for s in get('SELECTION.json')['selected'] if not (OUT/('NETWORK_REPLAY_'+s['family']+'_'+str(s['cell'])+'.json')).exists()]
    def run(task):
        f,c=task;guard('network child '+f+' '+str(c))
        with (GEN/('LOG_network_'+f+'_'+str(c)+'.txt')).open('x',encoding='utf8') as log:r=subprocess.run(['node',str(ROOT/'scripts/near_class_hybrid_network_20261025.cjs'),'simulate',f,str(c)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        assert r.returncode==0,(f,c);return dict(family=f,cell=c)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for fut in as_completed([ex.submit(run,t) for t in tasks]):print(json.dumps(fut.result()),flush=True)
    put('NETWORK_QUEUE.json',dict(status='COMPLETE',new_replay_tasks=len(tasks),independent_set_credit=0,created_utc=stamp()))
def evaluate(f,c,early=False):
    main=np.fromfile(GEN/f'network_main_{f}_{c}.f32','<f4').reshape(256,32).astype(float);fresh=np.fromfile(GEN/f'network_fresh_{f}_{c}.f32','<f4').reshape(4096,32).astype(float);eye=np.array(get('NETWORK_AUDIT_EYE.json')['values']);mu=main[:128].mean(axis=0);sd=np.maximum(main[:128].std(axis=0),1e-9)
    def score(x):return np.minimum(100,((x-mu)/sd)**2).mean(axis=-1)
    ref=score(main[128:]);net=score(fresh);ne=float(score(eye));metric=get('generated/'+('EARLY_METRIC_' if early else 'METRIC_')+f+'_'+str(c)+'.json');x,m=N.load('fresh_'+f+'_'+str(c));e=get('EYE_FEATURES.json');pc=N.components(x,m,metric);pe=N.components(np.array(e['values'])[None,:],np.array(e['masks'],np.uint8)[None,:],metric);primary=N.joint(pc,metric);ep=float(N.joint(pe,metric)[0]);z=(net-ref.mean())/max(ref.std(),1e-9);ez=(ne-ref.mean())/max(ref.std(),1e-9);combined=np.maximum(primary,z);ec=max(ep,float(ez))
    row=dict(family=f,cell=c,network_distance=ne,network_upper_p=N.R.rankp(ne,net),secondary_joint_p=N.R.rankp(ec,combined[:2048]),secondary_audit_reject05=int(sum(N.R.rankp(v,combined[:2048])<=.05 for v in combined[2048:])),audit_n=2048,primary_joint_p=N.R.rankp(ep,primary[:2048]),defined_commutations_eye=int(eye[11]),noncommutations_eye=int(eye[12]),mean_defined_commutations=float(fresh[:,11].mean()),mean_noncommutations=float(fresh[:,12].mean()),mean_abs_shift5_eye=float(eye[9]),mean_abs_shift5_sim=float(fresh[:,9].mean()))
    return row,fresh
def early():
    guard('secondary early candidate independent audit');row,_=evaluate('swap1_50',25,True);checks=get('generated/NETWORK_CHECKS_swap1_50_25.json');err=0
    for r in checks:
        v=oracle(r['ciphertext']);er=float(np.max(np.abs(np.array(v)-r['values'])));assert er<1e-8;err=max(err,er)
    d=json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages'];S=[d[n]['values'][1:] for n in N.R.A.NAMES];assert np.max(np.abs(np.array(oracle(S))-get('NETWORK_AUDIT_EYE.json')['values']))<1e-8
    put('NETWORK_EARLY_ANALYSIS.json',dict(status='COMPLETE',row=row,independent_oracle_packets=3,max_error=err,created_utc=stamp()));print(json.dumps(get('NETWORK_EARLY_ANALYSIS.json')),flush=True)
def analyze():
    guard('secondary full network ranks and independent exact-map audit');rows=[];focused=[];errmax=0;count=0;names=get('NETWORK_AUDIT_PROTOCOL.json')['names'];eye=np.array(get('NETWORK_AUDIT_EYE.json')['values'])
    for s in get('SELECTION.json')['selected']:
        f=s['family'];c=s['cell'];row,x=evaluate(f,c);rows.append(row);p=np.minimum(1,2*np.minimum((1+(x<=eye).sum(axis=0))/4097,(1+(x>=eye).sum(axis=0))/4097));adj=np.ones(32);running=0
        for rank,j in enumerate(np.argsort(p)):running=max(running,min(1,(32-rank)*p[j]));adj[j]=running
        for j,n in enumerate(names):focused.append(dict(family=f,cell=c,feature=n,eye=float(eye[j]),mean=float(x[:,j].mean()),q025=float(np.quantile(x[:,j],.025)),q975=float(np.quantile(x[:,j],.975)),two_sided_p=float(p[j]),holm32=float(adj[j])))
        for r in get('generated/NETWORK_CHECKS_'+f+'_'+str(c)+'.json'):
            v=oracle(r['ciphertext']);err=float(np.max(np.abs(np.array(v)-r['values'])));assert err<1e-8;errmax=max(errmax,err);count+=32
        print(json.dumps(row),flush=True)
    csvout('NETWORK_FITS.csv',rows);csvout('NETWORK_FEATURES.csv',focused);put('NETWORK_ANALYSIS.json',dict(status='COMPLETE',rows=rows,independent_feature_cells=count,max_error=errmax,primary_metrics_preserved=True,independent_set_credit=0,created_utc=stamp()))
if __name__=='__main__':globals()[sys.argv[1]]()
