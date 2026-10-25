"""Equal-length opening-word templates: controls, fixed scoring, fresh checks."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import itertools
import json
import subprocess
import sys

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,score,rankp,writecsv,A
from related_text_models_estimator_20261025 import environment
from related_text_models_hmm_20261025 import all_probs,ENDS,PAIRS,CP

def controls():
    guard('independent equal-word-root physical/oracle verification');rows=get('generated/WORD_ROOT_CONTROLS.json');wordsets={};error=0.
    for lang in ['en','fi']:
        alpha,text,meta=A.corpus(lang);wordsets[lang]=set(text.split())
    for row in rows:
        for root in row['source']['roots']:
            assert all(w in wordsets[row['lang']] and len(w)==len(root['original']) for w in root['replacements'])
            assert len({w[CP[0 if root['members'][0]==0 else 3]-root['start']] for w in root['replacements']})==3
        ct=[R.encode(row['key'],p) for p in row['source']['plaintext']];assert ct==row['ciphertext'];assert [A.lcp(x,y) for x,y in itertools.combinations(ct,2)]==A.PREFIX
        ft=A.oracle_features(ct)+R.extra_features(ct);err=float(np.max(np.abs(np.array(ft)-row['features'])));assert err<1e-8;error=max(error,err)
    put('WORD_ROOT_PYTHON_CONTROLS.json',dict(status='PASS',packets=len(rows),feature_cells=len(rows)*532,max_abs_error=error,corpus_word_lengths_and_forks_verified=True,created_utc=stamp()))
    print(json.dumps(get('WORD_ROOT_PYTHON_CONTROLS.json')))

def queue():
    guard('equal-root word ensemble queue')
    def run(f):
        with (GEN/f'LOG_WORDS_{f}.txt').open('x',encoding='utf8') as log:r=subprocess.run(['node',str(ROOT/'scripts/related_text_models_words_20261025.cjs'),'simulate',f],cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        assert r.returncode==0,f;return get('WORDS_'+f+'.json')
    with ThreadPoolExecutor(max_workers=3) as ex:
        for future in as_completed([ex.submit(run,f) for f in get('WORD_ROOT_PROTOCOL.json')['families']]):print(json.dumps(future.result()),flush=True)

def par_from(data,q):
    idx=np.ones(510,bool);idx[ENDS[:-1]]=False
    return dict(interior_edit_probability=max(1e-6,min(.99999,float(np.mean(data[:,idx,1])))),same_class_given_edit=q['same']/max(1,q['different']))

def analyze():
    guard('score generic equal-root word sources with unchanged532-column metric and complete masks');protocol=get('WORD_ROOT_PROTOCOL.json');schema=get('SCHEMA.json');groups=np.array(schema['groups']);eye=np.array(get('EYE_FEATURES.json')['values']);raw=json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages'];S=[raw[n]['values'][1:] for n in A.NAMES];eyem=np.zeros((1,510,2),np.uint8);eyem[0,:,0]=[int(S[i][t]==S[j][t]) for (i,j),cp in zip(PAIRS,CP) for t in range(cp,min(len(S[i]),len(S[j])))];rows=[]
    for f in protocol['families']:
        for cell in protocol['cells']:
            name=f'WORDS_main_{f}_{cell["id"]}';rec=get(name+'.json');x=np.fromfile(GEN/(name+'.f32'),dtype='<f4').reshape(384,532).astype(float);m=np.fromfile(GEN/(name+'_MASKS.u8'),np.uint8).reshape(384,510,2);mu=x[:128].mean(axis=0);sd=np.maximum(x[:128].std(axis=0),1e-9);cal=score(x[128:256],mu,sd,groups);dist=float(score(eye,mu,sd,groups));p=rankp(dist,cal)
            par=par_from(m[:128],rec['q_training']);_,ll,_=all_probs(m,par);_,el,_=all_probs(eyem,par);pm=rankp(el.sum(),ll[128:256].sum(axis=1));gzt=np.minimum(100,((eye-mu)/sd)**2);gz=np.minimum(100,((x[128:256]-mu)/sd)**2);groupp=[rankp(gzt[groups==g].mean(),gz[:,groups==g].mean(axis=1)) for g in range(14)];veto=min(1,14*min(groupp))
            row=dict(family=f,cell=cell['id'],mode=cell['mode'],rate=cell['rate'],distance=dist,primary_joint_p=p,full_mask_p=pm,any_group_bonferroni_p=veto,combined_two_diagnostic_p=min(1,2*min(p,pm)),source_attempts_per_set=rec['source_attempts']/384,adequate=p>.05 and pm>.05 and veto>.05)
            rows.append(row);put(f'generated/WORD_METRIC_{f}_{cell["id"]}.json',dict(mu=mu.tolist(),sd=sd.tolist(),hmm_parameters=par))
    writecsv('WORD_ROOT_CELL_FITS.csv',rows);selected=[]
    for f in protocol['families']:
        rr=[r for r in rows if r['family']==f];r=min(rr,key=lambda r:(not r['adequate'],-r['combined_two_diagnostic_p'],r['distance']));selected.append(r)
    put('WORD_ROOT_SELECTION.json',dict(status='COMPLETE',created_utc=stamp(),cells=len(rows),sets=len(rows)*384,selected=selected,scope='Exploratory source-law correction after failed independent-character mask law, no Eye-key fitting. All settings retained; selected cells independently validated next.'))
    print(json.dumps(get('WORD_ROOT_SELECTION.json')))

def fresh():
    guard('fresh equal-root word confirmation with frozen cell/metric')
    def run(sel):
        f=sel['family'];cell=sel['cell']
        with (GEN/f'LOG_WORD_FRESH_{f}.txt').open('x',encoding='utf8') as log:r=subprocess.run(['node',str(ROOT/'scripts/related_text_models_words_20261025.cjs'),'simulate',f,'4096','fresh',str(cell)],cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        assert r.returncode==0,f;return dict(family=f,cell=cell,status='COMPLETE')
    with ThreadPoolExecutor(max_workers=3) as ex:
        for future in as_completed([ex.submit(run,r) for r in get('WORD_ROOT_SELECTION.json')['selected']]):print(json.dumps(future.result()),flush=True)

def confirm():
    guard('independent word-root validation and literal conditional-inference controls');schema=get('SCHEMA.json');groups=np.array(schema['groups']);eye=np.array(get('EYE_FEATURES.json')['values']);raw=json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages'];S=[raw[n]['values'][1:] for n in A.NAMES];eyem=np.zeros((1,510,2),np.uint8);eyem[0,:,0]=[int(S[i][t]==S[j][t]) for (i,j),cp in zip(PAIRS,CP) for t in range(cp,min(len(S[i]),len(S[j])))];rows=[];maps=[]
    for sel in get('WORD_ROOT_SELECTION.json')['selected']:
        f=sel['family'];cell=sel['cell'];name=f'WORDS_fresh_{f}_{cell}';rec=get(name+'.json');x=np.fromfile(GEN/(name+'.f32'),dtype='<f4').reshape(4096,532).astype(float);m=np.fromfile(GEN/(name+'_MASKS.u8'),np.uint8).reshape(4096,510,2);metric=get(f'generated/WORD_METRIC_{f}_{cell}.json');mu=np.array(metric['mu']);sd=np.array(metric['sd']);dist=float(score(eye,mu,sd,groups));sc=score(x[2048:],mu,sd,groups);p=rankp(dist,sc)
        par=par_from(m[:1024],rec['q_training']);pred,ll,_=all_probs(m,par);ep,el,_=all_probs(eyem,par);pm=rankp(el.sum(),ll[2048:].sum(axis=1));gzt=np.minimum(100,((eye-mu)/sd)**2);gz=np.minimum(100,((x[2048:]-mu)/sd)**2);gps=[rankp(gzt[groups==g].mean(),gz[:,groups==g].mean(axis=1)) for g in range(14)];gveto=min(1,14*min(gps));thresholds=[];threshold=None;mask=np.ones((1024,510),bool);mask[:,ENDS[:-1]]=False
        for t in [.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,.98]:
            selected=(pred[1024:2048]>=t)&mask;k=int(np.sum(selected&m[1024:2048,:,1].astype(bool)));n=int(selected.sum());ci=R.wilson(k,n);thresholds.append(dict(threshold=t,selected=n,correct=k,wilson95=ci))
            if threshold is None and n>=100 and ci[0]>=.8:threshold=t
        truth=m[2048:,:,1].astype(bool);mask=np.ones(truth.shape,bool);mask[:,ENDS[:-1]]=False;selected=(pred[2048:]>=threshold)&mask if threshold is not None else np.zeros(truth.shape,bool);meta=np.zeros((truth.size,4),int);meta[:,0]=np.repeat(np.arange(2048,4096),510)
        from related_text_models_estimator_20261025 import ratio
        inference=dict(threshold=threshold,calibration_candidates=thresholds,interior_edit_precision=ratio(truth.ravel(),selected.ravel(),meta),interior_edit_recall=ratio(selected.ravel(),truth.ravel()&mask.ravel(),meta),scope='Literal aligned differences; substitution type only meaningful for aligned char/equal-word/mixed cells; indels/variable words need a different alignment estimator.')
        rows.append({**sel,'fresh_primary_p':p,'fresh_full_mask_p':pm,'fresh_group_bonferroni_p':gveto,'combined_two_diagnostic_p':min(1,2*min(p,pm)),'fresh_n':2048,'adequate':p>.05 and pm>.05 and gveto>.05,'hmm_parameters':par,'inference':inference,'source_attempts_per_set':rec['source_attempts']/4096})
        for pi,((i,j),cp,lo,hi) in enumerate(zip(PAIRS,CP,ENDS[:-1],ENDS[1:])):
            for t in range(lo,hi):maps.append(dict(family=f,cell=cell,left=A.NAMES[i],right=A.NAMES[j],c1=int(cp+t-lo),conditional_position_difference_probability=float(ep[0,t]),high_confidence=bool(threshold is not None and ep[0,t]>=threshold),mandatory_opening_fork=t==lo))
        # Independent physical encoder and complete battery on fresh source controls.
        for row in get('generated/'+name+'_CHECKS.json'):
            ct=[R.encode(row['key'],pt) for pt in row['source']['plaintext']];assert ct==row['ciphertext'];ft=A.oracle_features(ct)+R.extra_features(ct);assert np.max(np.abs(np.asarray(ft)-row['features']))<1e-8
    writecsv('WORD_ROOT_CONDITIONAL_MAP.csv',maps);put('WORD_ROOT_FRESH_FIT.json',dict(status='COMPLETE',created_utc=stamp(),rows=rows,no_key_fit=True,source_correction_is_exploratory=True))
    print(json.dumps(get('WORD_ROOT_FRESH_FIT.json')))

if __name__=='__main__':globals()[sys.argv[1]]()
