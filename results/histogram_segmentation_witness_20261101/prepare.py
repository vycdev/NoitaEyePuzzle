import os,sys,signal,faulthandler
print('ENTRY prepare',flush=True); signal.alarm(0); faulthandler.enable()
from pathlib import Path
import json,hashlib,datetime,collections
D=Path(__file__).resolve().parent
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x): (D/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
copies={24:0,25:1,26:2,54:30,84:60,85:61,86:62}
a=[]; fresh=0
for p in range(88):
    if p in copies: a.append(a[copies[p]])
    else: a.append(fresh); fresh+=1
b=[(x+41)%83 for x in a]
menu=[]
for k in range(55,60):
    c=b.copy(); c[54],c[k]=c[k],c[54]
    assert collections.Counter(c)==collections.Counter(b)
    assert c[:24]==b[:24] and all(x!=y for x,y in zip(c,c[1:]))
    menu.append(dict(id=f'swap54_{k}',swap=[54,k],sides=[[a,b],[a,c]],
                     histograms=[[v.count(x) for x in range(83)] for v in [a,b,c]],
                     intended='zero-offset full window splits at30/54; both conflicts share30; off-diagonal anchors unchanged',
                     target_repeat_distances=[24]*6+[k-30]))
seal=json.loads((D.parent/'native_segmentation_redteam_20261101/SEAL.json').read_text())
observer=D.parent/'native_segmentation_redteam_20261101/observer.py'
assert digest(observer)==seal['pins']['observer.py']
pins=[D.parent/'native_segmentation_anchors_20261101/PROOF.md',D.parent/'native_segmentation_redteam_20261101/PROOF.md',observer,D.parent/'key_selected_return_20261031/boot754.py']
write('ACCESS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    exposed='803/805 notes, proof, explicit recipe, historical outcomes;805 observer/validator/work/run exposed before new validator. No independence from published result claimed. No808/809 outputs used.',
    authentication='805 observer SHA256 equals existing805 SEAL; recipe regenerated; no ignored historical witness inputs required',pins={str(p.relative_to(D.parents[1])):digest(p) for p in pins},
    prefreeze_exposure='Algebraic construction, exact histograms, bounds, no-double, first24 only; no candidate native detector call.'))
write('FREEZE.json',dict(step=810,start_utc='2026-11-01T08:14:36Z',freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    hard_seconds=10800,delivery_reserve_seconds=1800,stage_caps_seconds=[3000,1800,900,2700,2400],cpu_seconds=600,factor2=True,
    menu=menu,candidate_count=5,censoring='Caps/missing remain UNKNOWN; evaluate all5, no expansion or relaxation',
    conditioned_object='Entire named G: ordered lengths,prefix cuts,strict-overlap interval unions,every named positional edge,every active component; exact labelled83-bin histograms per body',
    acceptance='Two bodies<=136,labels0..82,no doubles,native maximal bijection length>=24,richness>=3,4literal<=length;source identical,first24 each identical;full G/cuts/histograms equal;raw closure difference required for HISTOGRAM_LEGAL_COUNTEREXAMPLE;window change alone WINDOW_ONLY_COUNTEREXAMPLE;complete proof/rebuild',
    predicted_offsets=[-60,0,60],intended_conflicts='Source repeat30/54. Swapping target54 with k>54 moves its repeat to30/k at distance25..29. All source repeat distances24; target24-starts drop30. Offset+1 forced forward2/26->3/27; -1 forced inverse3/27->2/26.',
    limits='Synthetic two-body existence only; no source/cipher cohort,law/null/stationarity/mixing/positivity,nine-body,card,pvalue,family,Eye or gate.882 NOT_READY.'))
print('FROZEN five candidates; no detector invoked',flush=True)
