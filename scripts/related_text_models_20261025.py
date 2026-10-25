"""Independent controls and calibrated related-text ensemble analysis.

All writes stay under the repository. No unknown Eye key or plaintext is fitted.
"""
from __future__ import annotations
from collections import Counter
from datetime import datetime, timezone
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=(ROOT/os.environ.get('NOITA_RELATED_OUTPUT','results/related_text_models_20261025')).resolve()
if not OUT.is_relative_to(ROOT):raise ValueError('Replay output must stay inside repository')
GEN=OUT/'generated'
START='2026-10-25T14:22:18+00:00'
DEADLINE=datetime.fromisoformat(START).timestamp()+12600
sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
sys.path.insert(0,str(GEN/'python'))
import numpy as np
import anomaly_scan_20261025 as A
from lag4_isomorph_precision import fast_scan

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def get(n):return json.loads((OUT/n).read_bytes())
def put(n,x):
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,separators=(',',':'),ensure_ascii=True);f.write('\n')
def guard(stage):
    now=time.time()
    if now>=DEADLINE:raise TimeoutError('Hard wall deadline; no research restart')
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(stage=stage,utc=stamp(),remaining_s=DEADLINE-now))+'\n')
def writecsv(n,rows,fields=None):
    rows=list(rows)
    with (OUT/n).open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)

class Mulberry:
    def __init__(self,seed):self.x=seed&0xffffffff
    def below(self,n):
        self.x=(self.x+0x6d2b79f5)&0xffffffff;z=self.x
        z=((z^(z>>15))*(z|1))&0xffffffff
        z^=(z+(((z^(z>>7))*(z|61))&0xffffffff))&0xffffffff
        return int((((z^(z>>14))&0xffffffff)/4294967296)*n)

def encode(k,pt):
    if k['family']=='recency_pools':
        streams=[Mulberry(s) for s in k['seeds']];last=[None]*len(streams);out=[]
        for a in pt:
            pool=[v for v in k['pools'][a] if v!=last[a]]
            v=pool[streams[a].below(len(pool))];last[a]=v;out.append(v)
        return out
    if k['family']=='finite_local':
        mem=[-1]*k['width'];previous=82;out=[]
        for a in pt:
            q=k['seed']&0xffffffff
            for b in mem:q=((q^(b+1))*16777619)&0xffffffff;q^=q>>13
            rank=(k['rank'][a]+q%82)%82
            v=rank+(rank>=previous);out.append(k['deck'][v]);previous=v;mem=mem[1:]+[a]
        return out
    return A.oracle_encode(k,pt)

def extra_features(S):
    vals=[]
    for i,j in [(0,1),(6,8)]:vals.extend(int(S[i][t]==S[j][t]) for t in range(24 if i==0 else 20,min(len(S[i]),len(S[j]))))
    hits=[h for h in fast_scan({str(i):s[25:] for i,s in enumerate(S)},0,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1]]
    mat=np.zeros((9,9),int)
    for i,j in itertools.combinations(range(9),2):
        hs=[h for h in hits if h[0]==str(i) and h[3]==str(j)]
        v=max([0]+[h[6] for h in hs]);mat[i,j]=mat[j,i]=v
        vals.extend([v,sum(h[6]>=5 for h in hs),sum(h[6]>=7 for h in hs)])
    for th in (3,5,7):
        edges=sum(mat[i,j]>=th for i,j in itertools.combinations(range(9),2));motifs=Counter(sum(mat[i,j]>=th for i,j in itertools.combinations(tr,2)) for tr in itertools.combinations(range(9),3))
        vals.extend([edges,motifs[2],motifs[3]])
    return vals

def controls():
    guard('independent Python physical encoders, battery and mask/network controls')
    rows=get('generated/CONTROL_ORACLES.json');maxerr=0.;count=0;event=0
    for ix,row in enumerate(rows):
        ct=[encode(row['key'],p) for p in row['source']['plaintext']]
        assert ct==row['ciphertext'],(row['family'],ix)
        assert [len(s) for s in ct]==A.LENGTHS
        assert [A.lcp(x,y) for x,y in itertools.combinations(ct,2)]==A.PREFIX
        assert all(x!=y for s in ct for x,y in zip(s,s[1:]))
        ft=A.oracle_features(ct)+extra_features(ct)
        err=float(np.max(np.abs(np.asarray(ft)-row['features'])))
        assert err<1e-8,(ix,row['family'],err)
        maxerr=max(maxerr,err);count+=len(ft);event+=sum(map(len,ct))
    put('PYTHON_CONTROLS.json',dict(status='PASS',packets=len(rows),encoder_events=event,feature_cells=count,max_absolute_error=maxerr,physical_encoder='Old physical inverse-card oracle; independent per-letter PRNG pool selector and local-memory rank exclusion.',battery='Independent NumPy/counter oracle for248, Python sliding-window network oracle, direct equality masks167.',original_key_gate_credit_or_change=0,created_utc=stamp()))
    # Fixes during the public preflight do not rewrite the initial declaration.
    put('ANALYSIS_LOCK.json',dict(created_utc=stamp(),source_pins={p:sha((ROOT/p).read_bytes()) for p in ['scripts/related_text_models_20261025.cjs','scripts/related_text_models_20261025.py']},preflight_corrections=['Made all-nine base list mutable; no target computation or target-driven setting change.','Preserved exact source spacing for char-fork substitutions; semantic slot shared by template; cached letter frequencies before control execution.'],protocol_unchanged=True,require_controls_before_target=True))
    print(json.dumps(get('PYTHON_CONTROLS.json')))

def loadcell(f,c,n=None):
    p=get('PROTOCOL.json');n=n or p['n_per_cell'];D=len(get('SCHEMA.json')['names'])
    data=np.fromfile(GEN/f'MAIN_{f}_{c}.f32',dtype='<f4').reshape(n,D).astype(float)
    assert np.isfinite(data).all()
    return data

def score(x,mu,sd,groups):
    z=np.minimum(100,((x-mu)/sd)**2)
    return np.mean([np.mean(z[...,groups==g],axis=-1) for g in sorted(set(groups))],axis=0)

def rankp(value,cal):return float((1+np.sum(cal>=value))/(len(cal)+1))
def wilson(k,n,z=1.959963984540054):
    if not n:return [0.,1.]
    p=k/n;d=1+z*z/n;mid=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0.,mid-h),min(1.,mid+h)]

def analyze():
    guard('frozen joint comparison across all cells; no metric retuning')
    protocol=get('PROTOCOL.json');schema=get('SCHEMA.json');groups=np.array(schema['groups']);eye=np.array(get('EYE_FEATURES.json')['values']);rows=[];diagnostics=[];fits=[]
    for f in protocol['families']:
        assert get('MAIN_'+f+'.json')['status']=='COMPLETE'
        for cell in protocol['cells']:
            guard('analyze '+f+' cell'+str(cell['id']))
            x=loadcell(f,cell['id']);mu=x[:128].mean(axis=0);sd=np.maximum(x[:128].std(axis=0),1e-9)
            cal=score(x[128:256],mu,sd,groups);audit=score(x[256:],mu,sd,groups);dist=float(score(eye,mu,sd,groups));p=rankp(dist,cal)
            rejected=sum(rankp(v,cal)<=.05 for v in audit)
            lo=(1+np.sum(x[128:]<=eye,axis=0))/(len(x)-127);hi=(1+np.sum(x[128:]>=eye,axis=0))/(len(x)-127);pt=np.minimum(1,2*np.minimum(lo,hi))
            row=dict(family=f,cell=cell['id'],genealogy=cell['genealogy'],mode=cell['mode'],rate=cell['rate'],distance=dist,joint_p=p,audit_rejects05=int(rejected),audit_n=len(audit),audit_reject95_low=wilson(rejected,len(audit))[0],audit_reject95_high=wilson(rejected,len(audit))[1],outside98=int(np.sum(pt<=.02)),train_n=128,calibration_n=128)
            rows.append(row);fits.append((dist,row,mu,sd,cal))
            gz=np.minimum(100,((eye-mu)/sd)**2)
            for g,n in enumerate(schema['group_names']):diagnostics.append(dict(family=f,cell=cell['id'],group=n,mean_clipped_z2=float(gz[groups==g].mean())))
    rows.sort(key=lambda r:(-r['joint_p'],r['distance']))
    writecsv('ALL_CELL_FITS.csv',rows);writecsv('ALL_GROUP_DISTANCES.csv',diagnostics)
    # Select by a fixed joint-distance ranking, report p ranking too. Fresh validation keeps this frozen.
    fits.sort(key=lambda v:v[0]);chosen=[];used=set()
    for dist,row,mu,sd,cal in fits:
        if row['family'] in used:continue
        used.add(row['family']);chosen.append(dict(**row,selection_rank=len(chosen)+1))
        put('generated/FROZEN_METRIC_'+str(len(chosen))+'.json',dict(mu=mu.tolist(),sd=sd.tolist(),calibration_scores=cal.tolist()))
        if len(chosen)==4:break
    best_by_family=[]
    for f in protocol['families']:
        rr=[r for r in rows if r['family']==f];best=min(rr,key=lambda r:r['distance']);best_by_family.append(dict(best,maximum_cell_p=max(r['joint_p'] for r in rr)))
    writecsv('BEST_BY_FAMILY.csv',best_by_family)
    put('SELECTION.json',dict(created_utc=stamp(),status='COMPLETE',main_sets=len(rows)*384,cells=len(rows),statistics=len(schema['names']),selection='Lowest frozen joint distance; best cell in each of four distinct families. Predictive p ranking separately retained in ALL_CELL_FITS.',selected=chosen,best_by_family=best_by_family,all_menu_max_p=max(r['joint_p'] for r in rows),no_posterior_probabilities=True,gate_credit_or_change=0))
    print(json.dumps(dict(selected=chosen,best_by_family=best_by_family)))

def verify_main():
    guard('selected independent full-matrix source/oracle replay')
    p=get('PROTOCOL.json');rows=[]
    for f in p['families']:
        for c in [0,1,10,21,22,32,43]:rows+=get(f'generated/MAIN_{f}_{c}_CHECKS.json')
    maxerr=0.;count=0
    for row in rows:
        ct=[encode(row['key'],pt) for pt in row['source']['plaintext']];assert ct==row['ciphertext']
        vals=A.oracle_features(ct)+extra_features(ct);err=float(np.max(np.abs(np.asarray(vals)-row['features'])));assert err<1e-8
        x=loadcell(row['family'],row['cell']['id']);ferr=float(np.max(np.abs(x[0]-vals)));assert ferr<1e-4
        maxerr=max(maxerr,err);count+=len(vals)
    put('MAIN_VERIFICATION.json',dict(status='PASS',packets=len(rows),feature_cells=count,max_absolute_js_oracle_error=maxerr,float32_max_tolerance=1e-4,created_utc=stamp()))
    print(json.dumps(get('MAIN_VERIFICATION.json')))

def run_main():
    guard('launch bounded three-child supplied-key simulation queue')
    from concurrent.futures import ThreadPoolExecutor,as_completed
    assert get('PYTHON_CONTROLS.json')['status']=='PASS'
    env=os.environ.copy();env['TEMP']=env['TMP']=str(GEN/'tmp');env['PIP_CACHE_DIR']=str(GEN/'pip-cache');env['PYTHONDONTWRITEBYTECODE']='1'
    def run(f):
        guard('start task-owned child '+f)
        with (GEN/f'LOG_MAIN_{f}.txt').open('x',encoding='utf8') as log:
            result=subprocess.run(['node',str(ROOT/'scripts/related_text_models_20261025.cjs'),'simulate',f],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError(f+' failed; inspect its exact named generated log')
        return get('MAIN_'+f+'.json')
    with ThreadPoolExecutor(max_workers=3) as ex:
        futures={ex.submit(run,f):f for f in get('PROTOCOL.json')['families']}
        for future in as_completed(futures):
            row=future.result();print(json.dumps(dict(family=row['family'],sets=row['sets'],completed_utc=row['completed_utc'])),flush=True)
    put('MAIN_QUEUE.json',dict(status='COMPLETE',concurrent_task_owned_children=3,families=len(futures),completed_utc=stamp()))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['controls','analyze','verify_main','run_main']);a=parser.parse_args();globals()[a.stage]()

if __name__=='__main__':main()
