"""Key-free, simulation-trained edit estimation with packet-held-out evaluation."""
from __future__ import annotations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,sha,writecsv,wilson,score,rankp

KINDS=['match','substitution','left_only','right_only_before','mixed']
WIDTHS=[5,35,18,2]
SLICES=[slice(0,5),slice(5,40),slice(40,58),slice(58,60)]

def environment():
    env=os.environ.copy();env['TEMP']=env['TMP']=str(GEN/'tmp');env['PIP_CACHE_DIR']=str(GEN/'pip-cache');env['PYTHONDONTWRITEBYTECODE']='1';return env

def run_validation():
    guard('launch selected-model fresh validation and known-edit controls')
    def run(rank):
        with (GEN/f'LOG_VALIDATION_{rank}.txt').open('x',encoding='utf8') as log:
            r=subprocess.run(['node',str(ROOT/'scripts/related_text_models_inference_20261025.cjs'),'validate',str(rank)],cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        if r.returncode:raise RuntimeError('validation rank'+str(rank)+' failed; inspect its exact generated log')
        return get(f'VALIDATION_{rank}.json')
    with ThreadPoolExecutor(max_workers=2) as ex:
        fs=[ex.submit(run,r) for r in range(1,5)]
        for f in as_completed(fs):
            z=f.result();print(json.dumps(dict(rank=z['rank'],sets=z['sets'],elapsed_s=z['elapsed_s'])),flush=True)
    put('VALIDATION_QUEUE.json',dict(status='COMPLETE',task_owned_concurrent_children=2,completed_utc=stamp()))

def run_training():
    guard('launch simulation-only forest training queue')
    def run(rank):
        with (GEN/f'LOG_TRAIN_{rank}.txt').open('x',encoding='utf8') as log:
            r=subprocess.run([sys.executable,str(ROOT/'scripts/related_text_models_estimator_20261025.py'),'train',str(rank)],cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        if r.returncode:raise RuntimeError('forest rank'+str(rank)+' failed')
        return get(f'FOREST_{rank}.json')
    with ThreadPoolExecutor(max_workers=2) as ex:
        for f in as_completed([ex.submit(run,rank) for rank in range(1,5)]):print(json.dumps(f.result()),flush=True)
    put('TRAINING_QUEUE.json',dict(status='COMPLETE',completed_utc=stamp()))

def run_lawstress():
    guard('launch alternative-edit-law stress dataset queue')
    def run(rank):
        with (GEN/f'LOG_STRESS_{rank}.txt').open('x',encoding='utf8') as log:
            r=subprocess.run(['node',str(ROOT/'scripts/related_text_models_inference_20261025.cjs'),'stress',str(rank)],cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        if r.returncode:raise RuntimeError('stress rank'+str(rank)+' failed')
        return get(f'STRESS_{rank}.json')
    with ThreadPoolExecutor(max_workers=2) as ex:
        for f in as_completed([ex.submit(run,rank) for rank in range(1,5)]):
            row=f.result();print(json.dumps(dict(rank=row['rank'],sets=row['nine_message_sets'],rows=row['rows'])),flush=True)
    put('STRESS_QUEUE.json',dict(status='COMPLETE',completed_utc=stamp()))

def dataset(rank,split):
    D=len(get('INFERENCE_PROTOCOL.json')['features'])
    y=np.fromfile(GEN/f'EDIT_{rank}_{split}_Y.u8',np.uint8).reshape(-1,4)
    x=np.fromfile(GEN/f'EDIT_{rank}_{split}_X.u8',np.uint8).reshape(len(y),D)
    meta=np.fromfile(GEN/f'EDIT_{rank}_{split}_META.u16',dtype='<u2').reshape(len(y),4)
    assert np.all(y[:,0]<5)
    return x,y,meta

def binx(x):return (x.astype(np.uint16)*16//256).astype(np.uint8)

def leaf_stats(y,prior):
    return np.concatenate([(np.bincount(y[:,j],minlength=n)+prior[sl])/(len(y)+1) for j,(n,sl) in enumerate(zip(WIDTHS,SLICES))]).astype(np.float32)

def fit_tree(x,y,rng,settings,prior):
    nodes=[];depths=[]
    def build(idx,depth):
        at=len(nodes);nodes.append(None);depths.append(depth);yy=y[idx,0];n=len(idx)
        if depth>=settings['max_depth'] or n<2*settings['min_leaf'] or np.all(yy==yy[0]):
            nodes[at]=dict(leaf=leaf_stats(y[idx],prior).tolist(),n=n);return at
        feats=rng.choice(x.shape[1],min(settings['features_per_node'],x.shape[1]),replace=False);best=None
        parent=np.bincount(yy,minlength=5);parent_score=np.dot(parent.astype(float),parent)/n
        for f in feats:
            hist=np.bincount(x[idx,f].astype(int)*5+yy,minlength=16*5).reshape(16,5);left=hist.cumsum(axis=0)[:-1];nl=left.sum(axis=1);right=parent-left;nr=n-nl
            ok=(nl>=settings['min_leaf'])&(nr>=settings['min_leaf']);gain=np.full(15,-np.inf)
            gain[ok]=np.sum(left[ok].astype(float)**2,axis=1)/nl[ok]+np.sum(right[ok].astype(float)**2,axis=1)/nr[ok]-parent_score
            t=int(np.argmax(gain));v=gain[t]
            if best is None or v>best[0]:best=(v,int(f),t)
        if best is None or best[0]<1e-8:
            nodes[at]=dict(leaf=leaf_stats(y[idx],prior).tolist(),n=n);return at
        _,f,t=best;left=x[idx,f]<=t
        l=build(idx[left],depth+1);r=build(idx[~left],depth+1);nodes[at]=dict(feature=f,threshold=t,left=l,right=r,n=n)
        return at
    idx=rng.integers(0,len(y),size=min(settings['bootstrap_rows_per_tree'],len(y)));build(idx,0)
    return nodes

def train(rank):
    guard('train simulation-only edit forest rank'+str(rank));x,y,meta=dataset(rank,'training');s=get('INFERENCE_PROTOCOL.json')['forest'];rng=np.random.default_rng(s['seed']+rank*313)
    ix=rng.choice(len(y),min(s['max_training_rows'],len(y)),replace=False);x=binx(x[ix]);y=y[ix]
    prior=np.concatenate([np.bincount(y[:,j],minlength=n)/len(y) for j,n in enumerate(WIDTHS)]);forest=[];start=time.time()
    for tree in range(s['trees']):
        guard('forest rank'+str(rank)+' tree'+str(tree));forest.append(fit_tree(x,y,np.random.default_rng(s['seed']+rank*100003+tree*7919),s,prior))
    put(f'generated/FOREST_{rank}.json',dict(rank=rank,trees=forest,features=get('INFERENCE_PROTOCOL.json')['features'],training_rows=len(y),settings=s,created_utc=stamp()))
    put(f'FOREST_{rank}.json',dict(status='TRAINED',rank=rank,training_rows=len(y),source_training_packets=1024,trees=len(forest),nodes=sum(map(len,forest)),kind_counts=np.bincount(y[:,0],minlength=5).tolist(),elapsed_s=time.time()-start,created_utc=stamp()))
    print(json.dumps(get(f'FOREST_{rank}.json')),flush=True)

def predict(forest,x):
    x=binx(x);out=np.zeros((len(x),60),np.float32)
    for nodes in forest['trees']:
        todo=[(0,np.arange(len(x)))];
        while todo:
            at,idx=todo.pop();node=nodes[at]
            if not len(idx):continue
            if 'leaf' in node:out[idx]+=node['leaf'];continue
            left=x[idx,node['feature']]<=node['threshold'];todo.append((node['left'],idx[left]));todo.append((node['right'],idx[~left]))
    out/=len(forest['trees']);return out

def cluster_interval(success,eligible,meta,seed=20261025):
    packet=meta[:,0].astype(int);n=int(packet.max())+1
    a=np.bincount(packet,weights=np.asarray(success,float),minlength=n);b=np.bincount(packet,weights=np.asarray(eligible,float),minlength=n)
    reps=np.flatnonzero(b)
    if not len(reps):return [0.,1.]
    even=reps[reps%2==0];odd=reps[reps%2==1];rng=np.random.default_rng(seed);values=[]
    for _ in range(1000):
        idx=np.concatenate([rng.choice(v,len(v),replace=True) for v in (even,odd) if len(v)]);den=b[idx].sum()
        if den:values.append(a[idx].sum()/den)
    return [float(v) for v in np.quantile(values,[.025,.975])] if values else [0.,1.]

def ratio(success,eligible,meta):
    success=np.asarray(success,bool);eligible=np.asarray(eligible,bool);k=int(np.sum(success&eligible));n=int(eligible.sum())
    return dict(value=k/n if n else None,n=n,numerator=k,packet_cluster95=cluster_interval(success&eligible,eligible,meta))

def intervals(pred,qoff,qsize):
    off=np.argmax(np.cumsum(pred[:,SLICES[1]],axis=1)>=.5,axis=1);size=np.argmax(np.cumsum(pred[:,SLICES[2]],axis=1)>=.5,axis=1)
    return off,size,np.maximum(0,off-qoff),np.minimum(34,off+qoff),np.maximum(0,size-qsize),np.minimum(17,size+qsize)

def evaluate(pred,y,meta,threshold,qoff,qsize):
    kind=pred[:,:5].argmax(axis=1);edit=1-pred[:,0];truth=y[:,0];allrows=np.ones(len(y),bool);trueedit=truth!=0;selected=edit>=threshold if threshold is not None else np.zeros(len(y),bool)
    off,size,lo,hi,sl,sh=intervals(pred,qoff,qsize)
    out=dict(rows=len(y),true_kind_counts=np.bincount(truth,minlength=5).tolist(),kind_accuracy=ratio(kind==truth,allrows,meta),always_match_accuracy=float(np.mean(truth==0)),edit_precision=ratio(trueedit,selected,meta),edit_recall=ratio(selected,trueedit,meta),edit_selected=int(selected.sum()),threshold=threshold,
        edit_kind_accuracy=ratio(kind==truth,trueedit,meta),offset_exact=ratio(off==y[:,1],allrows,meta),offset_within1=ratio(np.abs(off.astype(int)-y[:,1])<=1,allrows,meta),offset90_coverage=ratio((lo<=y[:,1])&(y[:,1]<=hi),allrows,meta),size_exact_on_edits=ratio(size==y[:,2],trueedit,meta),size_within1_on_edits=ratio(np.abs(size.astype(int)-y[:,2])<=1,trueedit,meta),size90_coverage_on_edits=ratio((sl<=y[:,2])&(y[:,2]<=sh),trueedit,meta),direct_same_index_accuracy=ratio(pred[:,58:60].argmax(axis=1)==y[:,3],allrows,meta),kind_confusion=np.bincount(truth.astype(int)*5+kind,minlength=25).reshape(5,5).tolist())
    recalls=[]
    for k in range(5):
        if np.any(truth==k):recalls.append(float(np.mean(kind[truth==k]==k)))
    out['macro_recall']=float(np.mean(recalls));out['brier_kind']=float(np.mean(np.sum((pred[:,:5]-np.eye(5)[truth])**2,axis=1)))
    return out

def assess():
    guard('fit confidence rules on calibration; evaluate untouched packet test before Eye feature inference');rows=[];settings=[]
    for rank in range(1,5):
        forest=get(f'generated/FOREST_{rank}.json');x,y,meta=dataset(rank,'calibration');pc=predict(forest,x);edit=1-pc[:,0];trueedit=y[:,0]!=0;choices=[];threshold=None
        for t in [.50,.55,.60,.65,.70,.75,.80,.85,.90,.95,.98]:
            selected=edit>=t;k=int(np.sum(selected&trueedit));n=int(np.sum(selected));ci=wilson(k,n);choices.append(dict(threshold=t,n=n,correct=k,precision=k/n if n else None,wilson95=ci))
            if threshold is None and n>=100 and ci[0]>=.8:threshold=t
        medoff=np.argmax(np.cumsum(pc[:,SLICES[1]],axis=1)>=.5,axis=1);medsize=np.argmax(np.cumsum(pc[:,SLICES[2]],axis=1)>=.5,axis=1)
        # Split conformal residual quantile, inclusive/order-statistic finite sample law.
        def quantile(v,p=.90):return int(np.sort(v)[min(len(v)-1,math.ceil((len(v)+1)*p)-1)])
        qoff=quantile(np.abs(medoff.astype(int)-y[:,1]));qsize=quantile(np.abs(medsize[trueedit].astype(int)-y[trueedit,2])) if trueedit.any() else 17
        rule=dict(rank=rank,threshold=threshold,offset90_radius=qoff,size90_radius=qsize,calibration_candidates=choices,calibration_rows=len(y));settings.append(rule)
        x,y,meta=dataset(rank,'test');pt=predict(forest,x);np.save(GEN/f'EDIT_TEST_PRED_{rank}.npy',pt,allow_pickle=False)
        result=evaluate(pt,y,meta,threshold,qoff,qsize)
        pairs=list(__import__('itertools').combinations(range(9),2));near=np.array([(i<3 and j<3) or (i>=6 and j>=6) for i,j in pairs])[meta[:,1]]
        near_result=evaluate(pt[near],y[near],meta[near],threshold,qoff,qsize)
        rows.append(dict(rank=rank,selection=get('SELECTION.json')['selected'][rank-1],rule=rule,test=result,within_opening_triples=near_result));print(json.dumps(dict(rank=rank,threshold=threshold,kind_accuracy=result['kind_accuracy'],edit_precision=result['edit_precision'],edit_recall=result['edit_recall'],within_triples_kind_accuracy=near_result['kind_accuracy'],within_triples_edit_precision=near_result['edit_precision'],within_triples_edit_recall=near_result['edit_recall'],within_triples_size_accuracy=near_result['size_exact_on_edits'],offset90_radius=qoff,size90_radius=qsize)),flush=True)
    put('ESTIMATOR_RULES.json',dict(created_utc=stamp(),rules=settings))
    put('EDIT_ESTIMATOR_VALIDATION.json',dict(status='COMPLETE',created_utc=stamp(),units='Sampled positions in independent full nine-message test packets; uncertainty resamples complete packets within EN/FI strata1000 times. Canonical alignments, not authorship edits.',results=rows,no_Eye_features_read_by_estimator_before_validation=True,gate_credit_or_change=0))

def cross_stress():
    guard('cross-model transfer stress before Eye maps');rows=[];rules=get('ESTIMATOR_RULES.json')['rules']
    for trainrank in range(1,5):
        forest=get(f'generated/FOREST_{trainrank}.json');rule=rules[trainrank-1]
        for testrank in range(1,5):
            if trainrank==testrank:continue
            x,y,meta=dataset(testrank,'test');pred=predict(forest,x);edit=1-pred[:,0];sel=edit>=rule['threshold'] if rule['threshold'] is not None else np.zeros(len(y),bool)
            rows.append(dict(train_rank=trainrank,test_rank=testrank,kind_accuracy=float(np.mean(pred[:,:5].argmax(axis=1)==y[:,0])),edit_precision=float(np.mean(y[sel,0]!=0)) if sel.any() else None,selected=int(sel.sum()),edit_recall=float(np.mean(sel[y[:,0]!=0]))))
    put('CROSS_MODEL_STRESS.json',dict(status='COMPLETE',rows=rows,created_utc=stamp(),warning='Transfer is model sensitivity, not held-out Eye truth.'))
    print(json.dumps(get('CROSS_MODEL_STRESS.json')))

def law_stress():
    guard('evaluate edit-type and size transfer under other edit laws before Eye maps');rows=[]
    for rank in range(1,5):
        rule=get('ESTIMATOR_RULES.json')['rules'][rank-1];x,y,meta=dataset(rank,'stress');pred=predict(get(f'generated/FOREST_{rank}.json'),x);reps=get(f'STRESS_{rank}.json')['replicates'];modes=np.array([r['mode'] for r in reps]);rates=np.array([r['rate'] for r in reps]);pairs=list(__import__('itertools').combinations(range(9),2));near=np.array([(i<3 and j<3) or (i>=6 and j>=6) for i,j in pairs])[meta[:,1]]
        for mode in ['char','word_equal','word_variable','indel','swap','semantic','mixed']:
            ix=(modes[meta[:,0]]==mode)&near
            result=evaluate(pred[ix],y[ix],meta[ix],rule['threshold'],rule['offset90_radius'],rule['size90_radius']);rows.append(dict(rank=rank,mode=mode,within_opening_triples=True,result=result))
    put('EDIT_LAW_STRESS.json',dict(status='COMPLETE',created_utc=stamp(),rows=rows,limitation='Fresh source/key draws across all7 edit laws and3 rates; source corpus and genealogy reused. Accuracy is canonical alignment of known plaintext, not unobservable author intent.'))
    print(json.dumps(dict(status='COMPLETE',rows=len(rows))))

def fresh_fit():
    guard('frozen metric on independent selected-model validation, simultaneous group checks, language strata');schema=get('SCHEMA.json');groups=np.array(schema['groups']);eye=np.array(get('EYE_FEATURES.json')['values']);rows=[];details=[]
    for rank in range(1,5):
        receipt=get(f'VALIDATION_{rank}.json');x=np.fromfile(GEN/f'VALIDATION_{rank}.f32',dtype='<f4').reshape(4096,len(eye)).astype(float);frozen=get(f'generated/FROZEN_METRIC_{rank}.json');mu=np.array(frozen['mu']);sd=np.array(frozen['sd']);dist=float(score(eye,mu,sd,groups));sc=score(x,mu,sd,groups);exceed=int(np.sum(sc>=dist));p=(1+exceed)/(len(sc)+1)
        gz=np.minimum(100,((eye-mu)/sd)**2);sx=np.minimum(100,((x-mu)/sd)**2);ps=[];grouprows=[]
        for g,name in enumerate(schema['group_names']):
            val=float(gz[groups==g].mean());cal=sx[:,groups==g].mean(axis=1);pg=rankp(val,cal);ps.append(pg);r=dict(rank=rank,group=name,eye_distance=val,predictive_p=pg,mean=float(cal.mean()),q95=float(np.quantile(cal,.95)),q99=float(np.quantile(cal,.99)));grouprows.append(r);details.append(r)
        veto=min(1.,14*min(ps));worst=grouprows[int(np.argmin(ps))]
        admissible=rank in get('HARD_CONSTRAINTS.json')['admissible_selected_ranks']
        row=dict(rank=rank,family=receipt['family'],cell=receipt['cell'],genealogy=receipt['genealogy'],mode=receipt['mode'],rate=receipt['rate'],distance=dist,fresh_sets=4096,exceedances=exceed,predictive_p=p,tail_probability_wilson95=wilson(exceed,4096),any_group_bonferroni_p=veto,worst_group=worst['group'],hard_constraint_admissible=admissible,statistically_adequate=p>.05 and veto>.05,simultaneously_adequate=admissible and p>.05 and veto>.05,mean=float(sc.mean()),q95=float(np.quantile(sc,.95)),q99=float(np.quantile(sc,.99)),languages={l:dict(p=rankp(dist,sc[par::2]),exceedances=int(np.sum(sc[par::2]>=dist)),n=2048) for par,l in enumerate(['en','fi'])})
        rows.append(row)
    writecsv('FRESH_GROUP_FITS.csv',details);put('FRESH_FIT.json',dict(status='COMPLETE',created_utc=stamp(),rows=rows,claim='Selected-cell fresh predictive checks with metric frozen on main train split; reused target and selection acknowledged, no posterior probability or family-wide exclusion.'))
    print(json.dumps(get('FRESH_FIT.json')))

def infer():
    guard('apply validated key-free edit estimator to exposed Eyes, with model-conditional caveats');meta=get('EYE_EDIT_INDEX.json');D=len(get('INFERENCE_PROTOCOL.json')['features']);x=np.fromfile(GEN/'EYE_EDIT_X.u8',np.uint8).reshape(len(meta),D);rules=get('ESTIMATOR_RULES.json')['rules'];allrows=[];summary=[]
    for rank in range(1,5):
        pred=predict(get(f'generated/FOREST_{rank}.json'),x);np.save(GEN/f'EYE_PRED_{rank}.npy',pred,allow_pickle=False);rule=rules[rank-1];off,size,lo,hi,sl,sh=intervals(pred,rule['offset90_radius'],rule['size90_radius']);edit=1-pred[:,0];k=pred[:,:5].argmax(axis=1)
        for ix,m in enumerate(meta):
            row=dict(rank=rank,**m,edit_probability=float(edit[ix]),most_likely_kind=KINDS[k[ix]],kind_probability=float(pred[ix,k[ix]]),high_confidence_edit=bool(rule['threshold'] is not None and edit[ix]>=rule['threshold']),offset_median=int(off[ix])-17,offset90_low=int(lo[ix])-17,offset90_high=int(hi[ix])-17,size_median=int(size[ix]),size90_low=int(sl[ix]),size90_high=int(sh[ix]),same_index_plaintext_difference_probability=float(pred[ix,59]));allrows.append(row)
    writecsv('generated/EYE_POSITION_MAP.csv',allrows)
    # Summaries preserve every one of36 pairs and both orientations. No invented word boundaries.
    compact=[];eligible_ranks=get('HARD_CONSTRAINTS.json')['admissible_selected_ranks'];predictions={r:np.load(GEN/f'EYE_PRED_{r}.npy',allow_pickle=False) for r in range(1,5)}
    for pair in range(36):
        for direction in [0,1]:
            positions=[(i,m) for i,m in enumerate(meta) if m['pair']==pair and m['direction']==direction];indices=[i for i,_ in positions];mm=positions[0][1];ensemble=np.array([predictions[r][indices,0] for r in eligible_ranks]);ped=1-ensemble;uncertainty=float(np.mean(np.max(ped,axis=0)-np.min(ped,axis=0)));regions=[]
            flags=np.min(ped,axis=0)>=.8
            for val,chunk in itertools_group(flags):
                if val:
                    at=list(chunk);regions.append([positions[at[0]][1]['t'],positions[at[-1]][1]['t']+1])
            pair_members=[R.A.NAMES.index(mm['left']),R.A.NAMES.index(mm['right'])];same_base=(max(pair_members)<3 or min(pair_members)>=6)
            row=dict(pair=pair,left=mm['left'],right=mm['right'],direction=direction,known_plaintext_common_prefix=mm['prefix'],postfork_sites=len(indices),same_base_in_best_genealogy=same_base,mean_edit_event_probability=float(ped.mean()),mean_model_probability_range=uncertainty,all_admissible_edit_probability_ge80_intervals=regions,admissible_ensemble_ranks=eligible_ranks,notes='Canonical alignment conditional on sampled shared-class laws. Cross-base pairs have no assumed editorial relationship. Offset/size bands and type detail in ignored generated/EYE_POSITION_MAP.csv; +/-17 offset endpoints and size17 are open-ended censored bins. Terminal positions may be out of training support.')
            summary.append(row)
            for rank in range(1,5):
                rr=[z for z in allrows if z['rank']==rank and z['pair']==pair and z['direction']==direction];events=[]
                for val,run in itertools_group([z['high_confidence_edit'] for z in rr]):
                    if val:
                        zz=[rr[j] for j in run];types=Counter(z['most_likely_kind'] for z in zz);events.append(dict(c1=[zz[0]['t'],zz[-1]['t']+1],kind=types.most_common(1)[0][0],minimum_probability=round(min(z['edit_probability'] for z in zz),3),size_median=round(float(np.median([z['size_median'] for z in zz])),1),size90=[min(z['size90_low'] for z in zz),max(z['size90_high'] for z in zz)]))
                compact.append(dict(rank=rank,pair=pair,left=mm['left'],right=mm['right'],direction=direction,high_confidence_regions=json.dumps(events,separators=(',',':')),median_offset_after_fork=float(np.median([z['offset_median'] for z in rr])),median_offset90_width=float(np.median([z['offset90_high']-z['offset90_low'] for z in rr])),mean_edit_event_probability=float(np.mean([z['edit_probability'] for z in rr]))))
    writecsv('EYE_PAIR_INFERENCE.csv',compact)
    put('EYE_PAIR_MAP.json',dict(status='CONDITIONAL_MAP_NO_PLAINTEXT',created_utc=stamp(),pairs=summary,coordinates='Zero-based c1; add1 for original values array including c0. Known opening prefix comes from injective deterministic emission under the tested common-reset models, not all possible ciphers.',no_semantic_identification=True,unknown_key_fits=0,gate_credit_or_change=0))
    print(json.dumps(dict(position_rows=len(allrows),pair_orientations=len(summary),jointly_adequate=get('FRESH_FIT.json')['rows'])))

def itertools_group(flags):
    import itertools
    # Return runs of indices with the same Boolean flag.
    return ((v,list(i for i,_ in vals)) for v,vals in itertools.groupby(enumerate(flags),key=lambda v:bool(v[1])))

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['run_validation','run_training','run_lawstress','train','assess','cross_stress','law_stress','fresh_fit','infer']);p.add_argument('rank',nargs='?',type=int);a=p.parse_args();globals()[a.stage](*([a.rank] if a.stage=='train' else []))

if __name__=='__main__':main()
