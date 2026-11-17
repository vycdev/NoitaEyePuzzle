"""Apply the second-QR menu to literal aligned copy differences, with controls."""
from qr1382_common import *
from qr1382_noise_metrics import qr_views
import numpy as np
check('stage3_copy_QR_begin')
W=468;N=1404;base=np.load(BULK/'base.npy');qrows=np.concatenate([base]*3)
meta=json.loads((OUT/'noise_rows.json').read_text());offset=np.array([r['offset'] for r in meta]);offset-=offset.min()

def diff_maps(noise,off):
    rows=np.concatenate([noise[:,:,k] for k in range(3)]);out=np.full((N,W),np.nan)
    for i in range(N):
        distance=abs(off-off[i]);distance[i]=100000;j=int(np.argmin(distance));shift=int(off[j]-off[i])
        lo=max(0,-shift);hi=min(W,W-shift);x=np.arange(lo,hi)
        a=rows[i,x+shift];b=rows[j,x];ok=(a!=0)&(b!=0)&(np.sign(a)==np.sign(b))&(abs(a)<255)&(abs(b)<255)
        out[i,x[ok]+shift]=(a-b)[ok]
    return out.reshape(3,W,W).transpose(1,2,0)

def scan(a):
    found=[]
    for name,view in [('absolute_copy_difference',abs(a)),('positive_copy_difference',np.where(np.isfinite(a),(a>0).astype(float),np.nan)),('negative_copy_difference',np.where(np.isfinite(a),(a<0).astype(float),np.nan))]:
        for hit in qr_views(view):found.append(dict(field=name,**hit))
    return found

actual=diff_maps(np.load(BULK/'noise.npy'),offset);np.save(BULK/'copy_difference_map.npy',actual)
hits=scan(actual);initial=json.loads((OUT/'stage3_controls.json').read_text());pmfs=[np.array(p) for p in initial['fine_pmfs_black_white']]
rng=np.random.default_rng(202611171382);controls=[]
for trial in range(20):
    starts=rng.integers(0,4096,size=N);bank=np.rint(rng.normal(0,83,size=4096+W)).astype(np.int16)
    coarse=bank[starts[:,None]+np.arange(W)];fine=np.empty((N,W),np.int16)
    for b,p in zip((0,255),pmfs):
        m=qrows==b;fine[m]=rng.choice(len(p),size=int(m.sum()),p=p)
    syn=(np.clip(qrows+np.where(qrows==0,fine,-fine)+coarse,0,255)-qrows).reshape(3,W,W).transpose(1,2,0)
    ch=scan(diff_maps(syn,starts))
    if ch:controls.append({'trial':trial,'hits':ch})
    if trial%5==0:print('literal copy-QR control',trial+1,'of 20',flush=True)
receipt={'method':'Nearest other row start in each channel-row collection; aligned visible same-sign samples; absolute, positive and negative differences. Each field uses four image views, five bit/threshold views, pixel/module rendering and both polarities.','original_QR_decode_hits':hits,'matched_control_images':20,'matched_control_QR_hits':controls,'views_per_image':3*4*5*2*2,'valid_copy_differences':int(np.isfinite(actual).sum())}
dump('stage3_copy_QR.json',receipt);print(json.dumps(receipt,indent=2));check('stage3_copy_QR_complete')
