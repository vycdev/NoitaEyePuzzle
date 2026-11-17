"""Repeat residual screens while preserving the observed row-start multiset."""
from qr1382_common import *
from qr1382_noise_metrics import *
import numpy as np
check('stage3_conditional_controls_begin')
base=np.load(BULK/'base.npy');real=np.load(BULK/'noise.npy')
meta=json.loads((OUT/'noise_rows.json').read_text());offset=np.array([r['offset'] for r in meta]);offset-=offset.min()
initial=json.loads((OUT/'stage3_controls.json').read_text());pmfs=[np.array(p) for p in initial['fine_pmfs_black_white']]
E,_,_=latent_residual(real,offset);actual,_,_=features(real,offset,E)
seed=202611171383;rng=np.random.default_rng(seed);controls=[];N=1404;W=468;qrows=np.concatenate([base]*3)
for trial in range(199):
    starts=np.concatenate([rng.permutation(offset[c*W:(c+1)*W]) for c in range(3)])
    bank=np.rint(rng.normal(0,83,4564)).astype(np.int16);coarse=bank[starts[:,None]+np.arange(W)]
    fine=np.empty((N,W),np.int16)
    for b,p in zip((0,255),pmfs):
        m=qrows==b;fine[m]=rng.choice(len(p),size=int(m.sum()),p=p)
    syn=(np.clip(qrows+np.where(qrows==0,fine,-fine)+coarse,0,255)-qrows).reshape(3,W,W).transpose(1,2,0)
    residual,_,_=latent_residual(syn,starts);f,_,_=features(syn,starts,residual);controls.append(f)
    if trial%40==0:print('conditional controls',trial+1,'of 199',flush=True);check(f'stage3_conditional_checkpoint_{trial+1}')
# Maximum statistic accounts for selecting among all residual diagnostics.
names=list(actual);a=np.array([[actual[n] for n in names]]+[[c[n] for n in names] for c in controls],float)
mask=np.array([not n.startswith('offset_') for n in names]);sd=a.std(0);mask &= sd>1e-12
z=np.abs((a[:,mask]-a[:,mask].mean(0))/sd[mask]);maximum=z.max(1)
rank=float(np.mean(maximum>=maximum[0]));which=np.array(names)[mask][z[0].argmax()]
receipt={'seed':seed,'controls':199,'construction':'Same coarse-bank / empirical small-noise / QR / clipping model; independently permute each channel\'s observed row-start multiset. This preserves excess repeated row starts and tests their pixel arrangement separately.','residual_features_in_max_screen':int(mask.sum()),'actual_max_abs_standardized_feature':float(maximum[0]),'control_max':float(maximum[1:].max()),'familywise_rank_p':rank,'largest_residual_feature':str(which),'comparisons':[{'feature':n,'actual':actual[n],'control_min':float(min(c[n] for c in controls)),'control_median':float(np.median([c[n] for c in controls])),'control_max':float(max(c[n] for c in controls))} for n in names],'interpretation':'No residual structure beats the matched conditional image controls at 0.05' if rank>=.05 else 'Residual arrangement differs from this matched conditional model; no message inference follows.'}
dump('stage3_conditional.json',receipt);dump('noise_conditional_features.json',controls)
print(json.dumps({k:v for k,v in receipt.items() if k!='comparisons'},indent=2));check('stage3_conditional_controls_complete')
