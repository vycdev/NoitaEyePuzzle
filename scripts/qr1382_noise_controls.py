"""Fit a reusable-noise-bank explanation; test residual structure with matched images.

One CPU worker; controls preserve QR base, clipping, row length and reused bank.
They randomize bank samples, start offsets and the small inward noise separately.
All tests are exploratory; the controls diagnose this model, not every generator.
"""
from qr1382_common import *
check('stage3_controls_begin')
import numpy as np
from collections import Counter
import zlib,re,math
import zxingcpp
from qr1382_noise_metrics import *
W=468;N=3*W;REPLICATES=199;SEED=202611171382
real=np.load(BULK/'noise.npy');base=np.load(BULK/'base.npy')
meta=json.loads((OUT/'noise_rows.json').read_text());off=np.array([r['offset'] for r in meta]);off-=off.min()


E,lat,cnt=latent_residual(real,off)
np.save(BULK/'fine_residual.npy',E);np.save(BULK/'latent_bank.npy',lat)
# Separate empirical fine-noise law by black/white base, estimated before controls.
# This absorbs the observed one-sided 0..9 distribution; controls test arrangement.
pmfs=[]
for b in (0,255):
    a=E[base==b];a=a[np.isfinite(a)].astype(int)
    hist=np.bincount(a,minlength=10);pmfs.append(hist/hist.sum())
qrows=np.concatenate([base for _ in range(3)])

# Nearest earlier source offset gives one long-overlap copy per row; same rule on controls.





actual,actual_streams,runs=features(real,off,E)
for k,b in actual_streams.items():(BULK/f'residual_stream_{k}.bin').write_bytes(b)
actual_qr=qr_views(E);print('actual features ready; QR hits',len(actual_qr),flush=True)
# One construction formula, frozen here before synthetic draws. Coarse bank normal
# sigma 83; per-base fine pmfs above; original 468x468 QR; offsets uniform 0..4095.
rng=np.random.default_rng(SEED);controls=[];qr_control_hits=[]
for trial in range(REPLICATES):
    offset=rng.integers(0,4096,size=N);bank=np.rint(rng.normal(0,83,size=4096+W)).astype(np.int16)
    coarse=bank[offset[:,None]+np.arange(W)]
    fine=np.empty((N,W),np.int16)
    for b,p in zip((0,255),pmfs):
        m=qrows==b;fine[m]=rng.choice(len(p),size=int(m.sum()),p=p)
    initial=qrows+np.where(qrows==0,fine,-fine)
    syn=(np.clip(initial+coarse,0,255)-qrows).reshape(3,W,W).transpose(1,2,0)
    residual,_,_=latent_residual(syn,offset)
    f,_,_=features(syn,offset,residual);controls.append(f)
    # Identical second-QR menu on the first 20 matched controls is sufficient to
    # show whether the decoder manufactures a positive; original has no hit.
    if trial<20:
        hits=qr_views(residual)
        if hits:qr_control_hits.append({'trial':trial,'hits':hits})
    if trial==0:
        np.save(BULK/'control0_noise.npy',syn);np.save(BULK/'control0_offsets.npy',offset)
    if trial%20==0:
        print('matched controls',trial+1,'of',REPLICATES,flush=True)
        check(f'stage3_control_checkpoint_{trial+1}')
# Two-sided rank p values are descriptive, with Holm adjustment for the whole menu.
comparisons=[]
for name,value in actual.items():
    a=np.array([c[name] for c in controls],float)
    p=min(1.,2*min((1+int((a<=value).sum()))/(REPLICATES+1),(1+int((a>=value).sum()))/(REPLICATES+1)))
    comparisons.append({'feature':name,'actual':value,'control_min':float(a.min()),'control_median':float(np.median(a)),'control_max':float(a.max()),'two_sided_rank_p':p})
ordered=sorted(comparisons,key=lambda z:z['two_sided_rank_p']);prev=0
for i,row in enumerate(ordered):
    prev=max(prev,min(1.,(len(ordered)-i)*row['two_sided_rank_p']));row['holm_p']=prev
candidates=[]
for name,b in actual_streams.items():
    n,s=max_printable(b)
    if n>=20:candidates.append({'view':name,'length':n,'literal_printable_run':s})
receipt={'model':'Original QR plus independent small inward noise (empirical 0..9 pmf by QR polarity), then one shared rounded Gaussian sigma-83 bank, 4096 random row-start slots, final clipping. This explains row copies; it is not an identified original implementation.','seed':SEED,'controls':REPLICATES,'features':len(actual),'fine_pmfs_black_white':[p.tolist() for p in pmfs],'offset_min':int(off.min()),'offset_max':int(off.max()),'offset_distinct':len(set(off.tolist())),'stream_views':len(actual_streams),'raw_stream_printable_maxima':runs,'literal_candidates_20plus':candidates,'second_QR_actual_hits':actual_qr,'second_QR_control_images':20,'second_QR_control_hits':qr_control_hits,'comparisons':comparisons,'holm_significant':[r for r in comparisons if r['holm_p']<.05],'interpretation':'Exploratory matched-model comparison; distributional misfit is not a hidden message or an Eye-puzzle link.'}
# One common standardization makes the maximum a menu-wide model check. These
# are fitted-model exploratory controls, not fresh cipher-evidence p-values.
names=list(actual)
matrix=np.array([[actual[n] for n in names]]+[[c[n] for n in names] for c in controls],float)
sd=matrix.std(0);keep=sd>1e-12
z=np.abs((matrix[:,keep]-matrix[:,keep].mean(0))/sd[keep]);scores=z.max(1)
receipt['max_abs_standardized_feature_screen']={'standardization':'Common mean/sd across target and 199 controls; maximum across all nonconstant features','target':float(scores[0]),'control_max':float(scores[1:].max()),'rank_p':float(np.mean(scores>=scores[0])),'largest_feature':str(np.array(names)[keep][z[0].argmax()]),'features_nonconstant':int(keep.sum()),'scope':'Exploratory composite-model goodness of fit; parameters were estimated from the target.'}
dump('stage3_controls.json',receipt);dump('noise_control_features.json',controls)
print(json.dumps({k:v for k,v in receipt.items() if k not in ('comparisons','raw_stream_printable_maxima','fine_pmfs_black_white')},indent=2));check('stage3_controls_complete')
