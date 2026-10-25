"""A fresh mechanistic mask check and explicitly conditional edit map."""
import argparse
import itertools
import json
import math
from pathlib import Path
import sys

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,writecsv,wilson,rankp
from related_text_models_estimator_20261025 import ratio

PAIRS=[(0,1),(0,2),(1,2),(6,7),(6,8),(7,8)]
CP=[24,24,24,20,20,20]
LENS=[min(R.A.LENGTHS[i],R.A.LENGTHS[j])-cp for (i,j),cp in zip(PAIRS,CP)]
ENDS=np.cumsum([0]+LENS)

def forward_backward(bits,e,q):
    """Batch forward/backward; probability matrices integrate unknown keys, never fit one."""
    bits=np.asarray(bits,bool)
    if bits.ndim==1:bits=bits[None,:]
    N,T=bits.shape;alpha=np.zeros((N,T+1,2));alpha[:,0,0]=1;scales=np.zeros((N,T));mats=[];loss=np.zeros(N)
    for t in range(T):
        rate=1. if t==0 else e;eq=bits[:,t];a=np.zeros((N,2,2));a[:,0,0]=np.where(eq,1-rate,rate*q);a[:,0,1]=np.where(eq,0,rate*(1-q));a[:,1,1]=np.where(eq,1/83,82/83)
        out=np.einsum('ni,nij->nj',alpha[:,t],a);scale=out.sum(axis=1);assert np.all(scale>0)
        alpha[:,t+1]=out/scale[:,None];scales[:,t]=scale;loss-=np.log(scale);mats.append(a)
    beta=np.ones((N,2));p=np.zeros((N,T));sync=np.zeros((N,T))
    for t in range(T-1,-1,-1):
        a=mats[t];rate=1. if t==0 else e
        syncweight=alpha[:,t,0]*(a[:,0,0]*beta[:,0]+a[:,0,1]*beta[:,1])/scales[:,t]
        divweight=alpha[:,t,1]*a[:,1,1]*beta[:,1]/scales[:,t]
        p[:,t]=np.where(bits[:,t],0,syncweight)+divweight*rate
        sync[:,t]=syncweight;beta=np.einsum('nij,nj->ni',a,beta)/scales[:,t,None]
    return np.clip(p,0,1),loss,sync

def learn(data,receipt):
    idx=np.ones(510,bool);idx[ENDS[:-1]]=False
    e=float(np.mean(data[:512,idx,1]));q=receipt['q_training']['same']/receipt['q_training']['different']
    return dict(interior_edit_probability=e,same_class_given_edit=q)

def all_probs(data,parameters):
    probs=np.zeros(data.shape[:2]);losses=[];sync=np.zeros_like(probs)
    for lo,hi in zip(ENDS[:-1],ENDS[1:]):
        p,l,s=forward_backward(data[:,lo:hi,0],parameters['interior_edit_probability'],parameters['same_class_given_edit']);probs[:,lo:hi]=p;losses.append(l);sync[:,lo:hi]=s
    return probs,np.array(losses).T,sync

def threshold_on_cal(p,truth,mask):
    choices=[];threshold=None
    for t in [.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,.98]:
        selected=(p>=t)&mask;correct=int(np.sum(selected&truth));n=int(np.sum(selected));ci=wilson(correct,n);choices.append(dict(threshold=t,selected=n,correct=correct,precision=correct/n if n else None,wilson95=ci))
        if threshold is None and n>=100 and ci[0]>=.8:threshold=t
    return threshold,choices

def eval_prob(p,data,threshold,start_rep=0):
    truth=data[:,:,1].astype(bool);mask=np.ones(p.shape,bool);mask[:,ENDS[:-1]]=False;selected=(p>=threshold)&mask if threshold is not None else np.zeros(p.shape,bool)
    N=len(data);meta=np.zeros((N*510,4),int);meta[:,0]=np.repeat(np.arange(start_rep,start_rep+N),510);m=mask.ravel();sel=selected.ravel();tr=truth.ravel();pred=p.ravel();allrows=np.ones(len(m),bool)
    out=dict(interior_sites=int(mask.sum()),edit_precision=ratio(tr,sel,meta),edit_recall=ratio(sel,tr&m,meta),interior_accuracy=ratio((pred>=.5)==tr,m,meta),always_same_accuracy=float(np.mean(~tr[m])),brier=float(np.mean((pred[m]-tr[m])**2)),selected=int(sel.sum()))
    # Size is identifiable here only conditional on this substitution-only source.
    sizes=np.zeros(p.shape,int)
    for n in range(N):
        for lo,hi in zip(ENDS[:-1],ENDS[1:]):
            at=lo
            while at<hi:
                end=at+1
                while end<hi and selected[n,end]==selected[n,at]:end+=1
                if selected[n,at]:sizes[n,at:end]=end-at
                at=end
    out['size_exact_on_selected_true_edits']=ratio((sizes.ravel()==data[:,:,2].ravel()),sel&tr,meta)
    out['size_within1_on_selected_true_edits']=ratio((np.abs(sizes.ravel()-data[:,:,2].ravel())<=1),sel&tr,meta)
    out['mandatory_fork_accuracy']=float(np.mean((p[:,ENDS[:-1]]>=.5)==truth[:,ENDS[:-1]]))
    return out

def unit():
    guard('HMM independent exhaustive path and generator truth controls')
    maxerr=0.;rng=np.random.default_rng(619);tests=0
    for T in range(1,8):
        for _ in range(20):
            bits=np.r_[False,rng.integers(0,2,T-1).astype(bool)];e=.08;q=.48;p,ll,_=forward_backward(bits,e,q);den=0.;num=np.zeros(T)
            for states in itertools.product([0,1],repeat=T):
                state=0;weight=1.;events=[]
                for t,nxt in enumerate(states):
                    rate=1. if t==0 else e;equal=bits[t]
                    if state==0:
                        w=(1-rate if equal else rate*q) if nxt==0 else (0 if equal else rate*(1-q));event=not equal
                    else:w=(1/83 if equal else 82/83) if nxt==1 else 0;event=rate
                    weight*=w;events.append(float(event));state=nxt
                den+=weight;num+=weight*np.array(events)
            assert den>0;err=float(np.max(np.abs(p[0]-num/den)));assert err<1e-10;assert abs(ll[0]+math.log(den))<1e-10;maxerr=max(maxerr,err);tests+=1
    # Literal source truth and physical-card replay on six fresh packets.
    truthcells=0
    for rank in [2,3,4]:
        dat=np.fromfile(GEN/f'HMM_{rank}.u8',np.uint8).reshape(3072,510,3)
        for row in get(f'generated/HMM_{rank}_CHECKS.json'):
            ct=[R.encode(row['key'],p) for p in row['source']['plaintext']];assert ct==row['ciphertext'];z=0
            for (i,j),cp in zip(PAIRS,CP):
                n=min(len(ct[i]),len(ct[j]));bits=[ct[i][t]==ct[j][t] for t in range(cp,n)];true=[row['source']['plaintext'][i][t]!=row['source']['plaintext'][j][t] for t in range(cp,n)];L=len(bits)
                assert np.array_equal(dat[row['trial'],z:z+L,0],bits) and np.array_equal(dat[row['trial'],z:z+L,1],true);truthcells+=2*L;z+=L
    put('PHASE2_CONTROLS.json',dict(status='PASS',exhaustive_hidden_path_controls=tests,max_abs_error=maxerr,literal_truth_cells=truthcells,created_utc=stamp()))
    print(json.dumps(get('PHASE2_CONTROLS.json')))

def validate():
    guard('phaseII fresh held-out literal edit validation before applying estimator to Eyes');assert get('PHASE2_CONTROLS.json')['status']=='PASS';rows=[]
    for rank in [2,3,4]:
        data=np.fromfile(GEN/f'HMM_{rank}.u8',np.uint8).reshape(3072,510,3);par=learn(data,get(f'HMM_DATA_{rank}.json'));p,ll,sync=all_probs(data,par);np.save(GEN/f'HMM_PRED_{rank}.npy',p,allow_pickle=False);np.save(GEN/f'HMM_LOSSES_{rank}.npy',ll,allow_pickle=False)
        mask=np.ones(p[512:1024].shape,bool);mask[:,ENDS[:-1]]=False;threshold,choices=threshold_on_cal(p[512:1024],data[512:1024,:,1].astype(bool),mask);test=eval_prob(p[1024:],data[1024:],threshold,1024)
        cal=ll[512:1024].sum(axis=1);audit=ll[1024:].sum(axis=1);test['mask_score_self_reject05']=int(np.sum([rankp(v,cal)<=.05 for v in audit]));test['mask_score_self_n']=len(audit)
        row=dict(rank=rank,parameters=par,threshold=threshold,calibration_candidates=choices,test=test);rows.append(row);print(json.dumps(row),flush=True)
    put('PHASE2_VALIDATION.json',dict(status='COMPLETE',created_utc=stamp(),results=rows,prior_forest_failed_and_preserved=True,no_Eye_position_inference_before_validation=True))

def knn_distance(train,x,k=8):
    train=train.astype(float);x=x.astype(float);d=x.sum(axis=1)[:,None]+train.sum(axis=1)[None,:]-2*x@train.T
    return np.partition(d,k-1,axis=1)[:,:k].mean(axis=1)

def target():
    guard('complete mask likelihood and conditional map after fresh estimator validation');assert get('PHASE2_VALIDATION.json')['status']=='COMPLETE';raw=(ROOT/'data/derived/messages.json').read_bytes();assert R.sha(raw)==A_SHA
    d=json.loads(raw)['messages'];S=[d[n]['values'][1:] for n in R.A.NAMES];bits=np.array([int(S[i][t]==S[j][t]) for (i,j),cp in zip(PAIRS,CP) for t in range(cp,min(len(S[i]),len(S[j])))],np.uint8);eye=np.zeros((1,510,3),np.uint8);eye[0,:,0]=bits;rows=[];maps=[]
    for vr in get('PHASE2_VALIDATION.json')['results']:
        rank=vr['rank'];p,loss,sync=all_probs(eye,vr['parameters']);ll=np.load(GEN/f'HMM_LOSSES_{rank}.npy',allow_pickle=False);fresh=ll[1024:];val=float(loss.sum());pval=rankp(val,fresh.sum(axis=1));perpair=[]
        data=np.fromfile(GEN/f'HMM_{rank}.u8',np.uint8).reshape(3072,510,3)
        nn=knn_distance(data[:512,:,0],data[1024:,:,0]);eyenn=float(knn_distance(data[:512,:,0],bits[None,:])[0]);nnp=rankp(eyenn,nn)
        for pi,((i,j),cp,lo,hi) in enumerate(zip(PAIRS,CP,ENDS[:-1],ENDS[1:])):
            perpair.append(dict(left=R.A.NAMES[i],right=R.A.NAMES[j],mask_negative_log_likelihood=float(loss[0,pi]),predictive_p=rankp(loss[0,pi],fresh[:,pi])))
            for t in range(lo,hi):maps.append(dict(rank=rank,left=R.A.NAMES[i],right=R.A.NAMES[j],c1=cp+t-lo,conditional_substitution_probability=float(p[0,t]),synchronized_before_probability=float(sync[0,t]),high_confidence=bool(vr['threshold'] is not None and p[0,t]>=vr['threshold']),mandatory_opening_fork=t==lo))
        rows.append(dict(rank=rank,complete_mask_negative_log_likelihood=val,fresh_predictive_p=pval,per_pair=perpair,nearest8_mask_hamming_distance=eyenn,nearest8_density_p=nnp,note='Additional diagnostic of full mask dependence; preserves original532-column score. Mechanistic approximation calibrated on complete supplied-key simulations.'))
    writecsv('CONDITIONAL_SUBSTITUTION_MAP.csv',maps);put('COMPLETE_MASK_CHECK.json',dict(status='COMPLETE',created_utc=stamp(),rows=rows,scope='Six within-opening-triple equality masks jointly. This adds dependence checks, not a family-wide exclusion. Exact edit maps remain conditional on source and encoder.'))
    print(json.dumps(get('COMPLETE_MASK_CHECK.json')))

def stress():
    guard('HMM transfer accuracy under word edits, insertions/deletions and swaps');rows=[]
    for vr in get('PHASE2_VALIDATION.json')['results']:
        rank=vr['rank'];rec=get(f'HMM_STRESS_{rank}.json');data=np.fromfile(GEN/f'HMM_STRESS_{rank}.u8',np.uint8).reshape(rec['sets'],510,4);pred,ll,sync=all_probs(data,vr['parameters']);modes=np.array([r['mode'] for r in rec['replicates']])
        for mode in ['char','word_equal','word_variable','indel','swap','semantic','mixed']:
            subset=modes==mode;p=pred[subset];truth=data[subset];mask=np.ones(p.shape,bool);mask[:,ENDS[:-1]]=False;selected=(p>=vr['threshold'])&mask;meta=np.zeros((p.size,4),int);meta[:,0]=np.repeat(np.arange(len(p)),510)
            selected&=truth[:,:,2]!=5
            rows.append(dict(rank=rank,mode=mode,positions=int(mask.sum()),literal_difference_precision=ratio(truth[:,:,1].ravel().astype(bool),selected.ravel(),meta),canonical_substitution_precision=ratio(truth[:,:,2].ravel()==1,selected.ravel(),meta),selected=int(selected.sum()),shifted_match_selections=int(np.sum(selected&(truth[:,:,2]==6))),left_only_selections=int(np.sum(selected&(truth[:,:,2]==2))),right_only_selections=int(np.sum(selected&(truth[:,:,2]==3)))))
    put('PHASE2_EDIT_LAW_STRESS.json',dict(status='COMPLETE',created_utc=stamp(),rows=rows,scope='Predictor trained only on aligned character edits. Literal current-index difference is distinct from a true substitution after insertion/deletion. Shifted sites and source-law sensitivity prevent unconditional edit-type claims.'))
    print(json.dumps(dict(status='COMPLETE',rows=len(rows))))

A_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
if __name__=='__main__':globals()[sys.argv[1]]()
