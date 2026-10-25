"""Independent physical controls and predictive ranks, never fits an Eye key."""
from __future__ import annotations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/near_class_hybrid_20261025';GEN=OUT/'generated'
DEADLINE=datetime.fromisoformat('2026-10-25T19:23:06+00:00').timestamp()
sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
import numpy as np
import related_text_models_20261025 as R
import related_text_models_hmm_20261025 as H
from lag4_isomorph_precision import fast_scan
PAIRS=H.PAIRS;CP=H.CP;ENDS=H.ENDS

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def get(n):return json.loads((OUT/n).read_bytes())
def put(n,x):
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,separators=(',',':'));f.write('\n')
def guard(stage):
    if time.time()>=DEADLINE:raise TimeoutError('Hard wall deadline; no research restart')
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(stage=stage,utc=stamp(),remaining_s=DEADLINE-time.time()))+'\n')
def csvout(n,rows):
    with (OUT/n).open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def physical(k,pt):
    if k['family']!='near_class':return R.encode(k,pt)
    # Card->slot is independent of the producer's slot->card gather.
    slots=[k['deck'].index(card) for card in range(83)];out=[]
    for a in pt:
        out.append(slots.index(k['read'][a]));U=k['actions'][a];inv=[U.index(p) for p in range(83)]
        slots=[inv[p] for p in slots]
    return out
def offsets(S):
    hits=[h for h in fast_scan({str(i):s[25:] for i,s in enumerate(S)},0,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1] and h[6]>=3]
    vals=[]
    for th in (3,5,7):
        hs=[h for h in hits if h[6]>=th];tr=[h for h in hs if (int(h[0])<3 and int(h[3])<3) or (int(h[0])>=6 and int(h[3])>=6)]
        for group in (hs,tr):vals.extend([len(group),sum(h[4]==h[1] for h in group),sum(h[4]!=h[1] for h in group)])
    return vals
def burst(bits):
    z=np.zeros(14)
    for lo,hi in zip(ENDS[:-1],ENDS[1:]):
        x=bits[lo:hi];runs=[(bool(a),len(list(g))) for a,g in itertools.groupby(x)]
        for ri,(a,L) in enumerate(runs):
            if not a:z[L-1 if L<=4 else 4 if L<=8 else 5 if L<=16 else 6]+=1;z[12]+=0<ri<len(runs)-1
            else:z[7+(0 if L==1 else 1 if L==2 else 2 if L<=4 else 3 if L<=8 else 4)]+=1
    z[13]=np.mean(bits);return z.tolist()
def controls():
    guard('independent Python physical encoder and564-feature preflight');rows=get('generated/CONTROL_ORACLES.json');maxerr=0;cells=0
    for row in rows:
        k=row['key'];ct=[physical(k,p) for p in row['source']['plaintext']];assert ct==row['ciphertext']
        if k['family']=='near_class':
            for a,U in enumerate(k['actions']):
                assert sorted(U)==list(range(83));assert all(U[p]!=k['read'][a] for p in k['read'])
                # Recover T independently from S and check declared perturbation shape.
                inv=[k['S'].index(p) for p in range(83)];T=[inv[p] for p in U];seen=set();cycles=[]
                for p in range(83):
                    if p in seen:continue
                    cyc=[];q=p
                    while q not in seen:seen.add(q);cyc.append(q);q=T[q]
                    if len(cyc)>1:cycles.append(len(cyc))
                kind=row['family'].split('_')[0]
                if not k['enabled'][a]:assert not cycles
                elif kind.startswith('swap'):assert cycles==[2]*int(kind[4:])
                elif kind.startswith('cycle'):assert cycles==[int(kind[5:])]
                else:assert cycles==[83]
        bits=[int(ct[i][t]==ct[j][t]) for (i,j),cp in zip(PAIRS,CP) for t in range(cp,min(len(ct[i]),len(ct[j])))];assert bits==row['masks']
        vals=R.A.oracle_features(ct)+R.extra_features(ct)+offsets(ct)+burst(bits)
        err=float(np.max(np.abs(np.asarray(vals)-row['values'])));assert err<1e-8,(row['family'],err);maxerr=max(maxerr,err);cells+=len(vals)
    put('PYTHON_CONTROLS.json',dict(status='PASS',packets=len(rows),feature_cells=cells,max_absolute_error=maxerr,method='Card-to-slot physical permutation, independent original248+mask/network oracle, independent Python isomorph scanner with offsets and groupby runs.',created_utc=stamp(),gate_credit_or_change=0));print(json.dumps(get('PYTHON_CONTROLS.json')),flush=True)
def queue(batch='main'):
    guard('launch bounded supplied-key simulation queue '+batch);assert get('PYTHON_CONTROLS.json')['status']=='PASS'
    p=get('PROTOCOL.json');tasks=[(f,None) for f in p['families']] if batch=='main' else [(s['family'],s['cell']) for s in get('SELECTION.json')['selected']]
    env=os.environ.copy();env['TEMP']=env['TMP']=str(GEN/'tmp');env['PIP_CACHE_DIR']=str(GEN/'pip-cache');env['PYTHONDONTWRITEBYTECODE']='1'
    def run(task):
        f,c=task;guard('start task-owned child '+batch+' '+f+' '+str(c));name='LOG_'+batch+'_'+f+('' if c is None else '_'+str(c))+'.txt'
        with (GEN/name).open('x',encoding='utf8') as log:
            cmd=['node',str(ROOT/'scripts/near_class_hybrid_20261025.cjs'),'simulate',f,batch]+([] if c is None else [str(c)])
            result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError('Task failed, inspect exact '+name)
        return dict(family=f,cell=c,completed_utc=stamp())
    with ThreadPoolExecutor(max_workers=3) as ex:
        futures=[ex.submit(run,t) for t in tasks]
        for future in as_completed(futures):print(json.dumps(future.result()),flush=True)
    put('QUEUE_'+batch+'.json',dict(status='COMPLETE',tasks=len(tasks),concurrent_children=3,completed_utc=stamp()))
def load(prefix):
    rec=get(prefix+'.json');x=np.fromfile(GEN/(prefix+'.f32'),'<f4').reshape(rec['sets'],564).astype(float);m=np.fromfile(GEN/(prefix+'_masks.u8'),np.uint8).reshape(rec['sets'],510);assert np.isfinite(x).all();return x,m
def score(x,mu,sd,lo=0,hi=532):
    if lo==0 and hi==532:return R.score(x[...,lo:hi],mu[lo:hi],sd[lo:hi],np.array(get('SCHEMA.json')['groups'][:532]))
    return np.minimum(100,((x[...,lo:hi]-mu[lo:hi])/sd[lo:hi])**2).mean(axis=-1)
def frozen_hmm(m):
    par=json.loads((ROOT/'results/related_text_models_20261025/PHASE2_VALIDATION.json').read_bytes())['results'][0]['parameters'];loss=np.zeros((len(m),6))
    for pi,(lo,hi) in enumerate(zip(ENDS[:-1],ENDS[1:])):loss[:,pi]=H.forward_backward(m[:,lo:hi],par['interior_edit_probability'],par['same_class_given_edit'])[1]
    return loss
def markov_fit(m):
    counts=np.ones((6,13,8,2))*.5
    for pi,(lo,hi) in enumerate(zip(ENDS[:-1],ENDS[1:])):
        ctx=np.zeros(len(m),int)
        for t in range(hi-lo):
            bn=t//8
            for c in range(8):
                for b in range(2):counts[pi,bn,c,b]+=np.sum((ctx==c)&(m[:,lo+t]==b))
            ctx=((ctx<<1)|m[:,lo+t])&7
    return counts/counts.sum(axis=-1,keepdims=True)
def markov_loss(m,prob):
    out=np.zeros(len(m));ctx=np.zeros(len(m),int)
    for pi,(lo,hi) in enumerate(zip(ENDS[:-1],ENDS[1:])):
        ctx.fill(0)
        for t in range(hi-lo):out-=np.log(prob[pi,t//8,ctx,m[:,lo+t]]);ctx=((ctx<<1)|m[:,lo+t])&7
    return out
def components(x,m,metric):
    mu=np.array(metric['mu']);sd=np.array(metric['sd']);train=np.array(metric['train_masks'],np.uint8)
    return np.column_stack([score(x,mu,sd),frozen_hmm(m).sum(axis=1),H.knn_distance(train,m),score(x,mu,sd,532,550),score(x,mu,sd,550,564),markov_loss(m,np.array(metric['markov']))])
COMPONENTS=['original532','frozen_complete_mask_HMM','nearest8_complete_mask','shifted_isomorphs','bursts','order3_complete_mask']
def build_metric(x,m):
    metric=dict(mu=x[:128].mean(axis=0).tolist(),sd=np.maximum(x[:128].std(axis=0),1e-9).tolist(),train_masks=m[:128].tolist(),markov=markov_fit(m[:128]).tolist())
    c=components(x[128:256],m[128:256],metric);metric.update(component_mu=c.mean(axis=0).tolist(),component_sd=np.maximum(c.std(axis=0),1e-9).tolist());return metric
def joint(c,metric):return ((c-np.array(metric['component_mu']))/np.array(metric['component_sd'])).max(axis=1)
def analyze():
    guard('all-cell declared joint and frozen-score analysis');eye=get('EYE_FEATURES.json');ex=np.array(eye['values'])[None,:];em=np.array(eye['masks'],np.uint8)[None,:];p=get('PROTOCOL.json');rows=[];best=[];start=time.time()
    for f in p['families']:
        familyrows=[]
        for cell in p['cells']:
            guard('analyze '+f+' '+str(cell['id']));prefix='main_'+f+'_'+str(cell['id']);x,m=load(prefix);metric=build_metric(x,m);ce=components(ex,em,metric);cc=components(x[256:],m[256:],metric);je=float(joint(ce,metric)[0]);jc=joint(cc,metric)
            row=dict(family=f,cell=cell['id'],source=cell['source'],genealogy=cell['genealogy'],mode=cell['mode'],rate=cell['rate'],distance=float(ce[0,0]),joint_p=R.rankp(je,jc),joint_nonconformity=je)
            for j,n in enumerate(COMPONENTS):row[n+'_value']=float(ce[0,j]);row[n+'_p']=R.rankp(ce[0,j],cc[:,j])
            row['component_bonferroni']=min(1,6*min(row[n+'_p'] for n in COMPONENTS));rows.append(row);familyrows.append((row,metric))
        for label,chosen in [('original532',min(familyrows,key=lambda v:v[0]['distance'])),('joint',min(familyrows,key=lambda v:(-v[0]['joint_p'],v[0]['joint_nonconformity'])))]:
            row,metric=chosen
            if any(s['family']==f and s['cell']==row['cell'] for s in best):continue
            best.append(dict(row,selection=label));put('generated/METRIC_'+f+'_'+str(row['cell'])+'.json',metric)
        print(json.dumps(dict(family=f,best_original=min(familyrows,key=lambda v:v[0]['distance'])[0],best_joint=max(r[0]['joint_p'] for r in familyrows),elapsed_s=time.time()-start)),flush=True)
    csvout('ALL_CELL_FITS.csv',rows);put('SELECTION.json',dict(status='COMPLETE',selected=best,selection='Best original532 score per family plus best joint rank if distinct, no key fitting.',created_utc=stamp()));print(json.dumps(dict(selected=len(best),cells=len(rows))),flush=True)
def fresh_analysis():
    guard('fresh selected-law ranks and self-calibration');e=get('EYE_FEATURES.json');ex=np.array(e['values'])[None,:];em=np.array(e['masks'],np.uint8)[None,:];rows=[];detail=[]
    for s in get('SELECTION.json')['selected']:
        f=s['family'];cell=s['cell'];x,m=load('fresh_'+f+'_'+str(cell));metric=get('generated/METRIC_'+f+'_'+str(cell)+'.json');c=components(x,m,metric);ce=components(ex,em,metric)[0];js=joint(c,metric);je=float(joint(ce[None,:],metric)[0]);cal=js[:2048];audit=js[2048:];mu=np.array(metric['mu']);sd=np.array(metric['sd']);groups=np.array(get('SCHEMA.json')['groups'][:532]);gz=np.minimum(100,((x[:,:532]-mu[:532])/sd[:532])**2);egz=np.minimum(100,((ex[0,:532]-mu[:532])/sd[:532])**2)
        group_p=[R.rankp(float(egz[groups==g].mean()),gz[:,groups==g].mean(axis=1)) for g in range(14)]
        row={k:s[k] for k in ['family','cell','source','genealogy','mode','rate','selection']};row.update(distance=float(ce[0]),joint_p=R.rankp(je,cal),joint_nonconformity=je,joint_audit_reject05=int(sum(R.rankp(v,cal)<=.05 for v in audit)),joint_audit_n=2048,any_base_group_bonferroni=min(1,14*min(group_p)))
        ps=[]
        for j,n in enumerate(COMPONENTS):
            pv=R.rankp(ce[j],c[:,j]);ps.append(pv);row[n+'_p']=pv;row[n+'_value']=float(ce[j]);row[n+'_audit_reject05']=int(sum(R.rankp(v,c[:2048,j])<=.05 for v in c[2048:,j]))
        row['component_bonferroni']=min(1,6*min(ps));rows.append(row)
        losses=frozen_hmm(m);eloss=frozen_hmm(em)[0]
        for pi,(i,j) in enumerate(PAIRS):detail.append(dict(family=f,cell=cell,left=R.A.NAMES[i],right=R.A.NAMES[j],mask_loss=float(eloss[pi]),mask_p=R.rankp(eloss[pi],losses[:,pi])))
        print(json.dumps(row),flush=True)
    csvout('FRESH_FITS.csv',rows);csvout('FRESH_MASK_PAIRS.csv',detail);put('FRESH_ANALYSIS.json',dict(status='COMPLETE',rows=rows,created_utc=stamp(),components=COMPONENTS,scope='Main metrics frozen, fresh sources/keys. Joint calibrated on2048, independently audited2048. Individual component descriptive ranks use4096. Target-reused selection remains explicit.'))
def verify(batch='main'):
    guard('independent selected simulation replay '+batch);p=get('PROTOCOL.json');configs=[(f,c) for f in p['families'] for c in [2,10,44,55]] if batch=='main' else [(s['family'],s['cell']) for s in get('SELECTION.json')['selected']];cells=0;errmax=0
    for f,c in configs:
        prefix=batch+'_'+f+'_'+str(c);x,m=load(prefix)
        for row in get('generated/'+prefix+'_CHECKS.json'):
            ct=[physical(row['key'],pt) for pt in row['source']['plaintext']];assert ct==row['ciphertext'];v=R.A.oracle_features(ct)+R.extra_features(ct)+offsets(ct)+burst(row['masks']);err=float(np.max(np.abs(np.array(v)-row['values'])));assert err<1e-8;assert np.max(np.abs(x[0]-v))<1e-4;assert np.array_equal(m[0],row['masks']);cells+=564;errmax=max(errmax,err)
    put('VERIFY_'+batch+'.json',dict(status='PASS',packets=len(configs),feature_cells=cells,max_error=errmax,created_utc=stamp()));print(json.dumps(get('VERIFY_'+batch+'.json')),flush=True)
def diagnostics():
    guard('single-edit burst distribution, independent oracle and matched-null comparison');rows=[];oracles=get('generated/SINGLE_ORACLES.json');e=get('EYE_FEATURES.json');eb=get('KEY_FREE_EYE_BOUNDS.json');eye40=np.array([r['first40_equal'] for r in eb['rows']]);verified=0
    for row in oracles:
        k=row['key'];pt=row['plaintext'];other=row['other'];a=pt[row['at']];b=other[row['at']]
        if k['family']=='shared_class':U=k['shuffles'][k['classes'][a]];V=k['shuffles'][k['classes'][b]]
        else:U=k['actions'][a];V=k['actions'][b]
        assert sum(x!=y for x,y in zip(U,V))==row['support']
        ct=[physical(k,p) for p in [pt,other]];assert ct==row['ciphertexts'];assert [int(x==y) for x,y in zip(ct[0][row['at']:row['at']+128],ct[1][row['at']:row['at']+128])]==row['bits'];verified+=1
    for rec in get('SINGLE_EDIT.json')['rows']:
        f=rec['family'];m=np.fromfile(GEN/('single_'+f+'_masks.u8'),np.uint8).reshape(2048,128);data=get('generated/single_'+f+'.json');first=np.array([next((j for j,v in enumerate(x) if v),128) for x in m]);eq40=m[:,1:41].sum(axis=1);different_runs=Counter(L for r in data for v,L in r['runs'] if not v);later_runs=Counter(L for r in data for ri,(v,L) in enumerate(r['runs']) if not v and ri>0);mismatches=1-m[:,1:];support=np.array([r['support'] for r in data]);active=support>0
        row=dict(family=f,sets=2048,mean_support=float(support.mean()),same_state_fraction=float(np.mean(~active)),post_edit_difference_fraction=float(mismatches.mean()),post_edit_difference_if_state_differs=float(mismatches[active].mean()) if np.any(active) else None,mean_first40_equal=float(eq40.mean()),initial_difference_run_median=float(np.median(first)),initial_difference_run_q95=float(np.quantile(first,.95,method='inverted_cdf')),all_different_run_count=sum(different_runs.values()),all_different_run_length1_fraction=different_runs[1]/sum(different_runs.values()),later_different_run_count=sum(later_runs.values()),later_different_run_length1_fraction=later_runs[1]/sum(later_runs.values()) if later_runs else None,E1W1_first40_equal_lower_p=float((1+np.sum(eq40<=eye40[0]))/2049),E4E5_first40_equal_lower_p=float((1+np.sum(eq40<=eye40[4]))/2049))
        rows.append(row)
    csvout('SINGLE_EDIT_DISTRIBUTIONS.csv',rows);put('SINGLE_EDIT_VALIDATION.json',dict(status='PASS',physical_oracle_packets=verified,rows=rows,observed_first40_matches=eye40.tolist(),observed_total_first40_matches=int(eye40.sum()),observed_opportunities=240,scope='Conditional isolated single substitutions only; observations fail that premise by exact bijection conflicts. Lower-tail ranks illustrate misfit, never family exclusions or edit recovery.',created_utc=stamp()))
    null=get('generated/NULL_PACKETS.json');x=np.array(null['values']);m=np.array(null['masks'],np.uint8);metric=build_metric(x,m);c=components(x[128:],m[128:],metric);ce=components(np.array(e['values'])[None,:],np.array(e['masks'],np.uint8)[None,:],metric)[0]
    put('NULL_COMPARISON.json',dict(status='COMPLETE',sets=256,original532_distance=float(ce[0]),original532_p=R.rankp(ce[0],c[:,0]),component_p={n:R.rankp(ce[j],c[:,j]) for j,n in enumerate(COMPONENTS)},note='Structure-matched random no-double trie baseline. No key family selected or excluded by this control.',created_utc=stamp()));print(json.dumps(dict(single_oracles=verified,rows=rows,null=get('NULL_COMPARISON.json'))),flush=True)
def focused():
    guard('fresh focused anomaly, flatness and offset tables plus training-size robustness');sc=get('SCHEMA.json');eye=np.array(get('EYE_FEATURES.json')['values']);rows=[];groups=[];robust=[];rng=np.random.default_rng(202610251610)
    for s in get('SELECTION.json')['selected']:
        f=s['family'];cell=s['cell'];x,m=load('fresh_'+f+'_'+str(cell));lo=(1+(x<=eye).sum(axis=0))/(len(x)+1);hi=(1+(x>=eye).sum(axis=0))/(len(x)+1);p=np.minimum(1,2*np.minimum(lo,hi));order=np.argsort(p);adj=np.ones(564);running=0
        for rank,j in enumerate(order):running=max(running,min(1,(564-rank)*p[j]));adj[j]=running
        for j,name in enumerate(sc['names']):
            if name.startswith(('frequency:','rejoin:','offset:','burst:')) or name in ['divergence:triple_mean1_40','divergence:early11_25','divergence:offset21','divergence:offset28']:
                rows.append(dict(family=f,cell=cell,feature=name,eye=float(eye[j]),fresh_mean=float(x[:,j].mean()),fresh_q025=float(np.quantile(x[:,j],.025)),fresh_q975=float(np.quantile(x[:,j],.975)),two_sided_p=float(p[j]),holm564=float(adj[j])))
        metric=get('generated/METRIC_'+f+'_'+str(cell)+'.json');z=np.minimum(100,((x-np.array(metric['mu']))/np.array(metric['sd']))**2);ez=np.minimum(100,((eye-np.array(metric['mu']))/np.array(metric['sd']))**2);gg=np.array(sc['groups'])
        for g in range(16):
            val=float(ez[gg==g].mean());groups.append(dict(family=f,cell=cell,group=g,name=(sc['group_names']+['shifted isomorphs','bursts'])[g],eye_group_distance=val,upper_p=R.rankp(val,z[:,gg==g].mean(axis=1))))
        d=[]
        for b in range(128):
            train=x[rng.integers(0,len(x),128)];mu=train.mean(axis=0);sd=np.maximum(train.std(axis=0),1e-9);d.append(float(score(eye,mu,sd)))
        robust.append(dict(family=f,cell=cell,main_training_distance=s['distance'],fresh4096_center_distance=float(score(eye,x.mean(axis=0),np.maximum(x.std(axis=0),1e-9))),new128_training_distance_median=float(np.median(d)),new128_training_distance_q05=float(np.quantile(d,.05)),new128_training_distance_q95=float(np.quantile(d,.95)),note='Predeclared Monte Carlo training-size sensitivity; not a confidence interval, selection criterion or replacement score.'))
    csvout('FOCUSED_FEATURES.csv',rows);csvout('FRESH_GROUPS.csv',groups);csvout('TRAINING_ROBUSTNESS.csv',robust);put('FOCUSED_ANALYSIS.json',dict(status='COMPLETE',selected_laws=len(robust),feature_rows=len(rows),group_rows=len(groups),holm_scope='564 within each selected law; exploratory conditional diagnostics, not new independent cipher discoveries.',created_utc=stamp()));print(json.dumps(get('FOCUSED_ANALYSIS.json')),flush=True)
def early(f):
    """Pipeline the identical declared selection/draws for a completed family."""
    guard('early completed-family selection '+f);e=get('EYE_FEATURES.json');ex=np.array(e['values'])[None,:];em=np.array(e['masks'],np.uint8)[None,:];rows=[]
    for cell in get('PROTOCOL.json')['cells']:
        x,m=load('main_'+f+'_'+str(cell['id']));metric=build_metric(x,m);ce=components(ex,em,metric);cc=components(x[256:],m[256:],metric);je=float(joint(ce,metric)[0]);row=dict(family=f,cell=cell['id'],distance=float(ce[0,0]),joint_p=R.rankp(je,joint(cc,metric)),joint_nonconformity=je);rows.append((row,metric))
    selected=[]
    for label,best in [('original532',min(rows,key=lambda v:v[0]['distance'])),('joint',min(rows,key=lambda v:(-v[0]['joint_p'],v[0]['joint_nonconformity'])))]:
        row,metric=best
        if any(s['cell']==row['cell'] for s in selected):continue
        selected.append(dict(row,selection=label));name='generated/EARLY_METRIC_'+f+'_'+str(row['cell'])+'.json'
        if (OUT/name).exists():assert get(name)==metric
        else:put(name,metric)
    put('EARLY_FAMILY_'+f+'.json',dict(status='COMPLETE',selected=selected,created_utc=stamp(),note='Identical per-family declared selection and exact fresh seed schedule, pipelined before remaining main families finish. Final analysis verifies equality and credits once.'))
    print(json.dumps(dict(stage='early_selection',family=f,selected=selected)),flush=True)
    for s in selected:
        c=s['cell'];guard('early fresh '+f+' '+str(c));rec=OUT/('fresh_'+f+'_'+str(c)+'.json')
        if not rec.exists():
            with (GEN/('LOG_early_'+f+'_'+str(c)+'.txt')).open('x',encoding='utf8') as log:
                result=subprocess.run(['node',str(ROOT/'scripts/near_class_hybrid_20261025.cjs'),'simulate',f,'fresh',str(c)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
            assert result.returncode==0
        x,m=load('fresh_'+f+'_'+str(c));metric=get('generated/EARLY_METRIC_'+f+'_'+str(c)+'.json');ce=components(ex,em,metric)[0];cc=components(x,m,metric);je=float(joint(ce[None,:],metric)[0]);jc=joint(cc,metric)
        out=dict(family=f,cell=c,selection=s['selection'],joint_p=R.rankp(je,jc[:2048]),component_p={n:R.rankp(ce[j],cc[:,j]) for j,n in enumerate(COMPONENTS)},sets=4096,created_utc=stamp())
        put('EARLY_FRESH_'+f+'_'+str(c)+'.json',out);print(json.dumps(out),flush=True)
def manifest():
    guard('generated manifest and historical preservation');pins=get('SCOPE.json')['historical_pins'];hist=[]
    for p,r in pins.items():
        if p=='AGENTS.md':continue
        b=(ROOT/p).read_bytes();assert sha(b)==r['sha256'];hist.append(p)
    put('PRESERVATION.json',dict(status='PASS',paths=hist,created_utc=stamp()));rows=[]
    # Only this task's owned generated directory, never other result folders.
    for p in sorted(GEN.rglob('*')):
        if p.is_file():rows.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
    put('GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes'] for r in rows),created_utc=stamp()));print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),preserved=len(hist))),flush=True)
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
