"""Owner-directed synthetic family discrimination; no Eye ciphertext input."""
import atexit
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
import csv
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
MAIN=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
OUT=ROOT/'results/family_discrimination_20261027'
GEN=OUT/'generated'
for p in [GEN/'tmp',GEN/'pip-cache']:
    p.mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
sys.path.insert(0,str(MAIN/'results/anomaly_scan_20261025/generated/python'))
import numpy as np
import near_class_hybrid_20261025 as N
import near_class_hybrid_network_20261025 as Net

START='2026-10-27T19:28:00+00:00'
SEED=202610271928
CUT=[24,24,24,5,9,5,20,20,20]
FAMS=[f'{s}_{t}_{a}' for s in ['generic','cycle83'] for t in ['swap1','swap2','swap3','cycle3','cycle4','cut'] for a in [50,100]]+['shared_1','shared_2','shared_3','shared_5','full_xgak','in_faro','cuts_swaps','recency_broad','recency_far','recency_pools','finite_gap','finite_local','seeded_deck']+[f'{s}_anchor_{k}' for k in ['site','card'] for s in ['generic','cycle83']]
# Match the explicitly exported JS menu order for key seed indices.
FAMS[-4:]=['generic_anchor_site','cycle83_anchor_site','generic_anchor_card','cycle83_anchor_card']

def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,separators=(',',':'));f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    v=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v));return v.value/1e7
def clock(stage):
    now=time.time();a=awake();p=OUT/'CLOCK.jsonl'
    if p.exists():first=json.loads(p.read_text().splitlines()[0]);used=first['initial_seconds']+a-first['awake']
    else:first=None;used=now-datetime.fromisoformat(START).timestamp()
    v=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),epoch=now,awake=a,initial_seconds=used if first is None else first['initial_seconds'],used_seconds=used,remaining_seconds=12600-used)
    with p.open('a') as f:f.write(json.dumps(v)+'\n')
    assert used<12600,'3.5-hour measured awake cap';return v
def wake():
    assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    atexit.register(lambda:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000))
def cmd(args,log=None):
    if log:
        with Path(log).open('x',encoding='utf8') as f:r=subprocess.run(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    else:r=subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
    assert r.returncode==0,(args,getattr(r,'stderr',None),str(log));return r
def setup():
    clock('Before freeze stage')
    inputs=[ROOT/p for p in ['AGENTS.md','notes/NEAR_CLASS_HYBRID_20261025.md','notes/NEAR_CLASS_CYCLE_VIEW_20261026.md','notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md','scripts/near_class_hybrid_20261025.cjs','scripts/near_class_hybrid_20261025.py','scripts/related_text_models_20261025.cjs','scripts/related_text_models_20261025.py','scripts/near_class_cycle_screen_20261026.cpp','scripts/near_class_hybrid_network_20261025.cjs','results/near_class_hybrid_20261025/EYE_FEATURES.json','results/near_class_hybrid_20261025/NETWORK_AUDIT_EYE.json','results/near_class_cycle_view_20261026/EYE_SCREEN.json','results/lag83_and_progressive_form_20261027/PART1.json','results/lag83_and_progressive_form_20261027/PART2.json','results/related_text_models_20261025/PHASE2_VALIDATION.json','results/near_class_hybrid_20261025/SCHEMA.json']]+[MAIN/f'results/near_class_replication_20261025/generated/CORPUS_{l}.json' for l in ['en','fi']]
    inputs += [ROOT/p for p in ['README.md','notes/IDEAS.md','data/research-map.json','research-map.html']]
    put(OUT/'SCOPE.json',dict(start=START,cap_awake_seconds=12600,branch=cmd(['git','branch','--show-current']).stdout.strip(),baseline=cmd(['git','rev-parse','HEAD']).stdout.strip(),inputs=[pin(p) for p in inputs],owned=['scripts/family_discrimination_20261027.cjs','scripts/family_discrimination_20261027.py','scripts/family_discrimination_screen_20261027.cpp','results/family_discrimination_20261027/','notes/FAMILY_DISCRIMINATION_20261027.md','notes/pending/familyfit_IDEAS_ROWS.md'],restrictions='Only own worktree writes, no broad scratch/results/raw/truth discovery. Exact main corpus paths read-only. No private fixture, historical answers, Eye ciphertext read/hash/fit, game/saves/login/download/install/contact/external research post, other-process intervention, settings/power/event logs. Owner exact plaintext gate unchanged, zero gate credit. Commit/push side/familyfit authorized.',workers=4,subagents=0,clock=clock('Scope checkpoint')))
    e=read(ROOT/'results/near_class_cycle_view_20261026/EYE_SCREEN.json');d=read(ROOT/'results/lag83_and_progressive_form_20261027/PART2.json')['eye']
    put(OUT/'PROTOCOL.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),families=FAMS,seed=SEED,sets_per_family=1024,split=dict(training=128,reference=128,calibration=384,audit=384),language='Alternating EN/FI, balanced within every split. Same source draw across families.',source='Frozen R.source with R.cells()[25]: all-template, char, nominal .12 opportunities; public Gutenberg1400 EN/11940 FI corpus objects from near_class_replication. Same natural opening tree, 9 lengths, c0 omitted/reset before c1. Main source seeds SEED+100000000+t*107; keys SEED+200000000+familyIndex*900001+t*109. Separate control t=100000,100001.',old_distance='Unchanged original532 columns, clipped z squared capped100, mean within each original14 groups then equal group mean; training128. Original18 offset and14 burst definitions retained (564 columns). Also retain complete-mask HMM with frozen prior parameters, nearest8 training-mask distance, order3 position-binned mask loss,32 secondary map features: old seven components including original distance.',new_checks=dict(cycle='Frozen max studentized excess over L2..83, counts at L and2L; exact historical Euler/Wilson sampler255 surrogates per plant, symmetric observed+null moments. Report lower fraction max_z<=Eye2.995878 and fraction corrected_p>=.175537109375, detection<=.01. Primary directional fraction uses max_z.',adjacency='D=cross-body rate at |dt|1 / pooled rate |dt|2..40, both endpoints >=frozen cutoffs. Report fraction D>=Eye.8196837160096755.',lag83='Same frozen spectrum and symmetric Euler moments. Report fraction Z83>=Eye2.995878; secondary raw count>=26 and single-lag Euler p<=.004150390625. This is previously exposed secondary evidence.',dependence='One packet is the unit. Joint empirical calibration retains dependency between cycle maximum, Z83, adjacency and old features. No product of marginal ranks.'),eye=dict(max_z=e['max_z'],p_cycle=e['p_corrected'],z83=e['z'][81],D=d['ratio_d1_to_d2_40'],lag83=26,p83=.004150390625),euler_draws=255,euler_seed='SEED+300000000+familyIndex*900001, uninterrupted stream across each family batch',combined='Seven old component scores standardized on reference128. New max_z,D,Z83 use absolute standardized deviations (two-sided consistency). Joint max of these ten, calibrated on384 independent packets; remaining384 self-audit. Original7-only max also retained. Rank families by combined upper predictive p descending, then original532 distance ascending. Survive sampled-law diagnostic if joint p>.05, ten-component Bonferroni p>.05, and old14-group Bonferroni p>.05. Marginal new fractions are directional, survival uses two-sided checks. Language splits descriptive with pooled frozen training, no retuning.',extensions='anchor_site: common S then swap emitted card at Q(read_a) with a fixed letter site z_a outside read bank, z_a!=Q(read_a). All letters active. Thus U_a=S o swap(Q(read_a),z_a): fixed near-class reader-anchored perturbation. anchor_card: same but target z_c indexed by emitted ciphertext card, sampled outside R union Q(R); all-active, state-dependent. Both universally prevent doubles and change only2 deck sites per update; intentionally dirty every emitted-card path, expected to suppress clean-cycle peaks while retaining local sparse rejoin/isomorph opportunities. Both generic and single83 bases. No claim these expectations guarantee fit.',multiplicity='Exploratory comparison of exposed target statistics, no held-out Eye message, posterior model probability, universal family exclusion, new cipher SIGNAL or recovery credit. No selecting new text law or parameter setting after scoring.',budget='4 concurrent task workers, <=8 processes/threads total active compute; reserve final30min, stop new work by10800 awake seconds; per-family native screen<=1800 awake seconds.',clock=clock('Protocol frozen before plants')))
    sources=[ROOT/f'scripts/family_discrimination{x}_20261027{ext}' for x,ext in [('', '.cjs'),('', '.py'),('_screen','.cpp')]]
    put(OUT/'FREEZE.json',dict(sources=[pin(p) for p in sources],protocol=pin(OUT/'PROTOCOL.json'),clock=clock('Source freeze checkpoint')))
    print(json.dumps(dict(status='FROZEN',families=len(FAMS),plants=1024*len(FAMS))))
def build():
    clock('Before native build');r=cmd(['clang++','-O3','-std=c++17','-Wall','-Wextra',str(ROOT/'scripts/family_discrimination_screen_20261027.cpp'),'-o',str(GEN/'screen.exe')]);(GEN/'build.log').write_text(r.stdout+r.stderr)
    put(OUT/'BUILD.json',dict(source=pin(ROOT/'scripts/family_discrimination_screen_20261027.cpp'),binary=pin(GEN/'screen.exe'),clock=clock('Build checkpoint')))
def physical(k,pt):
    if k['family'] not in ['near_class','anchor']:return N.R.encode(k,pt)
    slots=[k['deck'].index(card) for card in range(83)];out=[]
    invs=[k['S'].index(p) for p in range(83)]
    invactions=[[U.index(p) for p in range(83)] for U in k.get('actions',[])]
    for a in pt:
        card=slots.index(k['read'][a]);out.append(card)
        if k['family']=='near_class':slots=[invactions[a][p] for p in slots]
        else:
            slots=[invs[p] for p in slots];x=invs[k['read'][a]];y=k['target'][a if k['variant']=='site' else card];slots=[y if p==x else x if p==y else p for p in slots]
    return out
def verify_oracle(f,prefix='control_'):
    rows=read(GEN/f'{prefix}{f}_oracles.json');err=0;count=0
    for r in rows:
        ct=[physical(r['key'],p) for p in r['plaintext']];assert ct==r['ciphertext'],f
        masks=[int(ct[i][t]==ct[j][t]) for (i,j),cp in zip(N.PAIRS,N.CP) for t in range(cp,min(len(ct[i]),len(ct[j])))];assert masks==r['masks']
        v=N.R.A.oracle_features(ct)+N.R.extra_features(ct)+N.offsets(ct)+N.burst(masks)+Net.oracle(ct)
        er=float(np.max(np.abs(np.array(v)-r['values'])));assert er<1e-8,(f,er);err=max(err,er);count+=len(v)
    return dict(family=f,packets=len(rows),feature_cells=count,max_error=err)
def packet_file(f,prefix=''):
    cts=read(GEN/f'{prefix}{f}_packets.json');p=GEN/f'{prefix}{f}_native.txt'
    with p.open('x') as out:
        out.write(str(len(cts))+'\n')
        for ct in cts:
            out.write('83 9\n')
            for s,k in zip(ct,CUT):out.write(f'{len(s)} {k}\n'+' '.join(map(str,s))+'\n')
    return p
def controls():
    clock('Before independent controls');rows=[]
    for f in FAMS:
        cmd(['node',str(ROOT/'scripts/family_discrimination_20261027.cjs'),f,'2','control'],GEN/f'control_{f}.log');rows.append(verify_oracle(f));print(json.dumps(rows[-1]),flush=True)
    # Same sampler/score independently replayed on new synthetic packets.
    f=FAMS[0];p=packet_file(f,'control_');cmd([str(GEN/'screen.exe'),str(p),str(GEN/'control_metrics.csv'),'255',str(SEED+1),'1800'])
    cmd(['clang++','-O3','-std=c++17',str(ROOT/'scripts/near_class_cycle_screen_20261026.cpp'),'-o',str(GEN/'historical_screen.exe')])
    ct=read(GEN/f'control_{f}_packets.json')[0];ip=GEN/'historical_control.txt'
    with ip.open('x') as out:
        out.write('83 9\n')
        for s,k in zip(ct,CUT):out.write(f'{len(s)} {k+1}\n'+' '.join(map(str,s))+'\n')
    cmd([str(GEN/'historical_screen.exe'),str(ip),str(GEN/'historical_control.json'),'255',str(SEED+1)])
    old=read(GEN/'historical_control.json');new=list(csv.DictReader((GEN/'control_metrics.csv').open()))[0]
    assert abs(old['max_z']-float(new['max_z']))<1e-9 and old['p_corrected']==float(new['p_cycle'])
    assert abs(old['z'][81]-float(new['z83']))<1e-9 and old['counts'][81]==int(new['lag83'])
    raw=[0]*41;opp=[0]*41
    for a,b in itertools.combinations(range(9),2):
        for t in range(CUT[a],len(ct[a])):
            for u in range(CUT[b],len(ct[b])):
                d=abs(t-u)
                if d<=40:opp[d]+=1;raw[d]+=ct[a][t]==ct[b][u]
    D=(raw[1]/opp[1])/(sum(raw[2:])/sum(opp[2:]));assert abs(D-float(new['D']))<1e-12
    put(OUT/'CONTROLS.json',dict(status='PASS',rows=rows,packets=2*len(rows),feature_cells=sum(r['feature_cells'] for r in rows),max_error=max(r['max_error'] for r in rows),clock=clock('Controls checkpoint')))
def queue():
    assert read(OUT/'CONTROLS.json')['status']=='PASS';clock('Before fresh generation and Euler screens')
    def run(f):
        fi=FAMS.index(f)
        if (OUT/f'COMPLETE_{f}.json').exists():return dict(family=f,status='already completed')
        clock('Before family '+f)
        assert clock('Family budget check '+f)['used_seconds']<10800,'closeout reserve'
        if not (GEN/f'{f}.f64').exists():cmd(['node',str(ROOT/'scripts/family_discrimination_20261027.cjs'),f,'1024'],GEN/f'{f}.log')
        p=GEN/f'{f}_native.txt'
        if not p.exists():p=packet_file(f)
        cmd([str(GEN/'screen.exe'),str(p),str(GEN/f'{f}_metrics.csv'),'255',str(SEED+300000000+fi*900001),'1800'],GEN/f'{f}_screen.log')
        v=verify_oracle(f,'');put(OUT/f'COMPLETE_{f}.json',dict(status='COMPLETE',sets=1024,verification=v,clock=clock('Family checkpoint '+f)));return v
    with ThreadPoolExecutor(max_workers=4) as ex:
        for fut in as_completed([ex.submit(run,f) for f in FAMS]):print(json.dumps(fut.result()),flush=True)
    put(OUT/'QUEUE.json',dict(status='COMPLETE',families=len(FAMS),plants=1024*len(FAMS),clock=clock('Generation/screens checkpoint')))
def csvout(p,rows):
    with Path(p).open('x',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def analyze():
    clock('Before frozen analysis');e=read(ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json');ex=np.array(e['values'])[None,:];em=np.array(e['masks'],np.uint8)[None,:];en=np.array(read(ROOT/'results/near_class_hybrid_20261025/NETWORK_AUDIT_EYE.json')['values']);groups=np.array(N.get('SCHEMA.json')['groups'][:532]);ep=read(OUT/'PROTOCOL.json')['eye'];rows=[];allraw=[];components=[]
    for f in FAMS:
        assert (OUT/f'COMPLETE_{f}.json').exists();x=np.fromfile(GEN/f'{f}.f64','<f8').reshape(1024,596);m=np.fromfile(GEN/f'{f}.u8',np.uint8).reshape(1024,510);zrows=list(csv.DictReader((GEN/f'{f}_metrics.csv').open()));assert len(zrows)==1024
        z=np.array([[float(r[k]) for k in ['max_z','D','z83']] for r in zrows]);ez=np.array([ep[k] for k in ['max_z','D','z83']]);metric=N.build_metric(x[:,:564],m);c=N.components(x[:,:564],m,metric);ce=N.components(ex,em,metric)[0]
        mu=x[:128,564:].mean(axis=0);sd=np.maximum(x[:128,564:].std(axis=0),1e-9);nc=np.minimum(100,((x[:,564:]-mu)/sd)**2).mean(axis=1);ne=float(np.minimum(100,((en-mu)/sd)**2).mean());old=np.column_stack([c,nc]);oe=np.r_[ce,ne];om=old[128:256].mean(axis=0);osd=np.maximum(old[128:256].std(axis=0),1e-9);ost=(old-om)/osd;oes=(oe-om)/osd;zm=z[128:256].mean(axis=0);zsd=np.maximum(z[128:256].std(axis=0),1e-9);zs=np.abs((z-zm)/zsd);zes=np.abs((ez-zm)/zsd);full=np.column_stack([ost,zs]);fe=np.r_[oes,zes];j=full.max(axis=1);je=float(fe.max());cal=j[256:640];audit=j[640:];joint=N.R.rankp(je,cal);oldp=N.R.rankp(float(oes.max()),ost[256:640].max(axis=1));ps=[N.R.rankp(fe[k],full[256:,k]) for k in range(10)]
        mu=np.array(metric['mu'])[:532];sd=np.array(metric['sd'])[:532];gz=np.minimum(100,((x[:, :532]-mu)/sd)**2);egz=np.minimum(100,((ex[0,:532]-mu)/sd)**2);gp=[N.R.rankp(float(egz[groups==g].mean()),gz[256:,groups==g].mean(axis=1)) for g in range(14)]
        n=768;new=z[256:];cy=int(np.sum(new[:,0]<=ez[0]));ad=int(np.sum(new[:,1]>=ez[1]));la=int(np.sum(new[:,2]>=ez[2]));con=int(np.sum((new[:,0]<=ez[0])&(new[:,1]>=ez[1])&(new[:,2]>=ez[2])));bf=min(1,10*min(ps));gb=min(1,14*min(gp));survive=joint>.05 and bf>.05 and gb>.05
        row=dict(family=f,distance=float(ce[0]),old_joint_p=oldp,combined_p=joint,ten_component_bonferroni=bf,old_group_bonferroni=gb,survives=survive,cycle_le_eye=cy,adjacency_ge_eye=ad,lag83_ge_eye=la,all_three_directional=con,n=n,cycle_fraction=cy/n,adjacency_fraction=ad/n,lag83_fraction=la/n,cycle_p_ge_eye=sum(float(r['p_cycle'])>=ep['p_cycle'] for r in zrows[256:])/n,lag83_count_ge26=sum(int(r['lag83'])>=26 for r in zrows[256:])/n,lag83_p_le_eye=sum(float(r['p83'])<=ep['p83'] for r in zrows[256:])/n,cycle_detect_rate=sum(float(r['p_cycle'])<=.01 for r in zrows[256:])/n,D_mean=float(new[:,1].mean()),cycle_mean=float(new[:,0].mean()),z83_mean=float(new[:,2].mean()),audit_reject05=sum(N.R.rankp(v,cal)<=.05 for v in audit),audit_n=len(audit))
        rows.append(row);components.append(dict(family=f,component_p=dict(zip(N.COMPONENTS+['network32','cycle_two_sided','D_two_sided','z83_two_sided'],ps)),group_p=gp,eye_nonconformity=je,old_eye_components=oe.tolist(),new_reference_mean=zm.tolist(),new_reference_sd=zsd.tolist()))
        for t,r in enumerate(zrows):allraw.append(dict(family=f,language='fi' if t%2 else 'en',split='training' if t<128 else 'reference' if t<256 else 'calibration' if t<640 else 'audit',**r))
        print(json.dumps(row),flush=True)
    rows.sort(key=lambda r:(-r['combined_p'],r['distance']));csvout(OUT/'FAMILY_RANKING.csv',rows);csvout(GEN/'PLANT_STATISTICS.csv',allraw);put(OUT/'COMPONENTS.json',components);put(OUT/'SUMMARY.json',dict(status='COMPLETE',ranking=rows,survivors=[r['family'] for r in rows if r['survives']],clock=clock('Analysis checkpoint')))
def manifest():
    clock('Before preservation and manifests');hist=read(OUT/'SCOPE.json')['inputs'];checks=[]
    for p in hist:assert pin(p['path'])==p;checks.append(p['path'])
    files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()];put(OUT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files)));put(OUT/'PRESERVATION.json',dict(status='PASS',paths=checks,clock=clock('Preservation checkpoint')))
if __name__=='__main__':wake();globals()[sys.argv[1]]()
