"""Explicit secondary rank calibration; original analysis is preserved."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import family_discrimination_20261027 as F
import family_discrimination_audit_20261027 as A
np=F.np

def declare():
    F.clock('Before rank-sensitivity declaration')
    F.put(F.OUT/'RANK_PROTOCOL.json',dict(created_utc=F.datetime.now(F.timezone.utc).isoformat(),status='SECONDARY methodology correction, original protocol/source/output preserved',reason='A lower-tail absence in a skewed cycle-maximum distribution can be very rare while |M-mean| is not extreme relative to its long upper tail. Absolute studentization is a valid but potentially low-power two-sided check. This limitation was identified after inspecting first-cohort directional counts, before the full joint ranking. Disclose the adaptation; no target holdout or independent discovery is claimed.',prior_exposure='First-cohort marginal counts for first ten swap variants inspected. In particular original generic swap1 half has1/768 cycle maxima <=Eye, versus62/768 for all-active. No family menu, source, generator, feature, Eye value, or original survival result is changed.',reference='Original cohort128..1023 (896 packets), using the original128-packet metric training. Seven OLD RAW component scores plus max_z,D,Z83. Old scores map to upper add-one rank; new scalar checks map to min(1,2*min(lower_rank,upper_rank)) with ties. All maps are fixed by those896 reference packets. Max(-log(rank)) across ten components is the joint nonconformity.',fresh='All41 families get a second1024-plant cohort, never previously generated. t=200000..201023 in frozen source/key seed formulas. The same books/source law, common sources across families, framing and255 Euler surrogates are retained. New Euler stream seed SEED+700000000+familyIndex*900001.',splits='Fresh first512 calibrate joint max; last512 independently audit coverage. Individual ranks/component Bonferroni and old14-group Bonferroni use all1024 fresh packets. Ranking: joint p descending, then original distance ascending. Pass requires joint>.05, ten-component Bonferroni>.05, old14-group Bonferroni>.05. No adjustment, model pruning or retuning after second-cohort outcomes.',comparison='Report original frozen standardized-max ranking alongside this secondary rank-based ranking; use the fresh-validated latter for substantive consistency, explicitly retaining the methodological adaptation. Both calibrations are conditional predictive diagnostics, not model probabilities or universal exclusions. Fresh simulations validate calibration, not an unseen Eye claim.',families=F.FAMS,sets_per_family=1024,workers=4,source_offset=200000,extra_software_or_downloads=0,clock=F.clock('Rank protocol frozen before second-cohort plants')))
    F.put(F.OUT/'RANK_FREEZE.json',dict(protocol=F.pin(F.OUT/'RANK_PROTOCOL.json'),sources=[F.pin(F.ROOT/f'scripts/family_discrimination_rank_20261027{ext}') for ext in ['.cjs','.py']],original_freeze=F.pin(F.OUT/'FREEZE.json'),clock=F.clock('Rank sources freeze checkpoint')))

def queue():
    F.clock('Before second fresh cohort');assert F.read(F.OUT/'QUEUE.json')['status']=='COMPLETE'
    def run(f):
        F.clock('Before rank family '+f);assert F.clock('Rank family reserve '+f)['used_seconds']<10800
        if (F.OUT/f'RANK_COMPLETE_{f}.json').exists():return dict(family=f,status='already complete')
        F.cmd(['node',str(F.ROOT/'scripts/family_discrimination_rank_20261027.cjs'),f],F.GEN/f'rank_{f}.log')
        p=F.packet_file(f,'rank_')
        F.cmd([str(F.GEN/'screen.exe'),str(p),str(F.GEN/f'rank_{f}_metrics.csv'),'255',str(F.SEED+700000000+F.FAMS.index(f)*900001),'1800'],F.GEN/f'rank_{f}_screen.log')
        v=F.verify_oracle(f,'rank_');F.put(F.OUT/f'RANK_COMPLETE_{f}.json',dict(status='COMPLETE',sets=1024,verification=v,clock=F.clock('Rank family checkpoint '+f)));return v
    with ThreadPoolExecutor(max_workers=4) as ex:
        for future in as_completed([ex.submit(run,f) for f in F.FAMS]):print(json.dumps(future.result()),flush=True)
    F.put(F.OUT/'RANK_QUEUE.json',dict(status='COMPLETE',families=41,plants=41984,clock=F.clock('Second cohort checkpoint')))

def values(x,m,metric):
    c=F.N.components(x[:,:564],m,metric)
    mu=np.array(metric['net_mu']);sd=np.array(metric['net_sd'])
    net=np.minimum(100,((x[:,564:]-mu)/sd)**2).mean(axis=1)
    return np.column_stack([c,net])

def rank_map(ref,v):
    result=[]
    for j in range(10):
        sort=np.sort(ref[:,j]);hi=(1+len(sort)-np.searchsorted(sort,v[:,j],side='left'))/(len(sort)+1)
        if j<7:p=hi
        else:
            lo=(1+np.searchsorted(sort,v[:,j],side='right'))/(len(sort)+1);p=np.minimum(1,2*np.minimum(lo,hi))
        result.append(-np.log(p))
    return np.column_stack(result)

def analyze():
    F.clock('Before secondary rank analysis');e=F.read(F.ROOT/'results/near_class_hybrid_20261025/EYE_FEATURES.json');ex=np.r_[e['values'],F.read(F.ROOT/'results/near_class_hybrid_20261025/NETWORK_AUDIT_EYE.json')['values']][None,:];em=np.array(e['masks'],np.uint8)[None,:];ep=F.read(F.OUT/'PROTOCOL.json')['eye'];ez=np.array([ep[k] for k in ['max_z','D','z83']]);groups=np.array(F.N.get('SCHEMA.json')['groups'][:532]);rows=[];detail=[];intervals=[]
    names=F.N.COMPONENTS+['network32','cycle_two_sided_rank','D_two_sided_rank','z83_two_sided_rank']
    for f in F.FAMS:
        orig=np.fromfile(F.GEN/f'{f}.f64','<f8').reshape(1024,596);om=np.fromfile(F.GEN/f'{f}.u8',np.uint8).reshape(1024,510);x=np.fromfile(F.GEN/f'rank_{f}.f64','<f8').reshape(1024,596);m=np.fromfile(F.GEN/f'rank_{f}.u8',np.uint8).reshape(1024,510)
        metric=F.N.build_metric(orig[:,:564],om);metric.update(net_mu=orig[:128,564:].mean(axis=0).tolist(),net_sd=np.maximum(orig[:128,564:].std(axis=0),1e-9).tolist());oc=values(orig,om,metric);c=values(x,m,metric);ce=values(ex,em,metric)[0]
        raw=list(csv.DictReader((F.GEN/f'{f}_metrics.csv').open()));fresh=list(csv.DictReader((F.GEN/f'rank_{f}_metrics.csv').open()));oz=np.array([[float(r[k]) for k in ['max_z','D','z83']] for r in raw]);z=np.array([[float(r[k]) for k in ['max_z','D','z83']] for r in fresh]);ref=np.column_stack([oc,oz])[128:];v=np.column_stack([c,z]);ve=np.r_[ce,ez][None,:];rr=rank_map(ref,v);er=rank_map(ref,ve)[0];j=rr.max(axis=1);je=float(er.max());ps=[F.N.R.rankp(er[k],rr[:,k]) for k in range(10)];jp=F.N.R.rankp(je,j[:512]);bf=min(1,10*min(ps))
        mu=np.array(metric['mu'])[:532];sd=np.array(metric['sd'])[:532];gz=np.minimum(100,((x[:,:532]-mu)/sd)**2);egz=np.minimum(100,((ex[0,:532]-mu)/sd)**2);gp=[F.N.R.rankp(float(egz[groups==g].mean()),gz[:,groups==g].mean(axis=1)) for g in range(14)];gb=min(1,14*min(gp));surv=jp>.05 and bf>.05 and gb>.05
        cy=int(np.sum(z[:,0]<=ez[0]));ad=int(np.sum(z[:,1]>=ez[1]));la=int(np.sum(z[:,2]>=ez[2]));row=dict(family=f,distance=float(ce[0]),combined_p=jp,ten_component_bonferroni=bf,old_group_bonferroni=gb,survives=surv,cycle_le_eye=cy,adjacency_ge_eye=ad,lag83_ge_eye=la,n=1024,cycle_fraction=cy/1024,adjacency_fraction=ad/1024,lag83_fraction=la/1024,cycle_detect_rate=sum(float(r['p_cycle'])<=.01 for r in fresh)/1024,D_mean=float(z[:,1].mean()),M_mean=float(z[:,0].mean()),z83_mean=float(z[:,2].mean()),audit_reject05=sum(F.N.R.rankp(v,j[:512])<=.05 for v in j[512:]),audit_n=512)
        rows.append(row);detail.append(dict(family=f,component_p=dict(zip(names,ps)),group_p=gp,eye_ref_tail_ranks=np.exp(-er).tolist(),joint_eye=je))
        for lang in ['pooled','en','fi']:
            ix=np.arange(1024) if lang=='pooled' else np.arange(int(lang=='fi'),1024,2)
            for name,cond in [('cycle',z[:,0]<=ez[0]),('adjacency',z[:,1]>=ez[1]),('lag83',z[:,2]>=ez[2])]:
                k=int(np.sum(cond[ix]));n=len(ix);low,high=F.N.R.wilson(k,n);intervals.append(dict(family=f,language=lang,check=name,k=k,n=n,fraction=k/n,wilson_low=low,wilson_high=high))
        print(json.dumps(row),flush=True)
    rows.sort(key=lambda r:(-r['combined_p'],r['distance']));F.csvout(F.OUT/'RANK_FAMILY_RANKING.csv',rows);F.csvout(F.OUT/'RANK_DIRECTIONAL_INTERVALS.csv',intervals);F.put(F.OUT/'RANK_COMPONENTS.json',detail);F.put(F.OUT/'RANK_SUMMARY.json',dict(status='COMPLETE',ranking=rows,survivors=[r['family'] for r in rows if r['survives']],clock=F.clock('Rank analysis checkpoint')))
    for p in F.read(F.OUT/'RANK_FREEZE.json')['sources']:assert F.pin(p['path'])==p

if __name__=='__main__':F.wake();globals()[sys.argv[1]]()
