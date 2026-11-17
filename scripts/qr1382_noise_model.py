"""Certify the coarse-bank/small-inward-noise description for every RGB pixel."""
from qr1382_common import *
import numpy as np
check('stage3_full_model_begin')
noise=np.load(BULK/'noise.npy');base=np.load(BULK/'base.npy')
meta=json.loads((OUT/'noise_rows.json').read_text());offset=np.array([r['offset'] for r in meta]);offset-=offset.min()
r=np.concatenate([noise[:,:,k] for k in range(3)]).astype(int);b=np.concatenate([base]*3)
v=r+b;coord=offset[:,None]+np.arange(468)[None,:];length=int(coord.max())+1
lower=np.full(length,-10000,int);upper=np.full(length,10000,int)
# Each observation yields an interval for the shared integer bank sample.
for polarity in (0,255):
    p=b==polarity
    mid=p&(v>0)&(v<255)
    lo=r if polarity==255 else r-9
    hi=r+9 if polarity==255 else r
    np.maximum.at(lower,coord[mid],lo[mid]);np.minimum.at(upper,coord[mid],hi[mid])
    zero=p&(v==0);full=p&(v==255)
    np.minimum.at(upper,coord[zero],0 if polarity==0 else -246)
    np.maximum.at(lower,coord[full],246 if polarity==0 else 0)
conflict=np.flatnonzero(lower>upper)
receipt={'RGB_channel_pixels':int(v.size),'source_slots':length,'row_start_range':[int(offset.min()),int(offset.max())],'inward_fine_range':[0,9],'infeasible_bank_slots':conflict.tolist()}
if len(conflict)==0:
    bank=np.where(lower>0,upper,np.where(upper<0,lower,0));bank=np.clip(bank,-255,255)
    # At one-sided unbounded extremes choose a saturated representative.
    bank=np.maximum(lower,np.minimum(upper,bank));shared=bank[coord]
    e=np.where(b==0,r-shared,shared-r);e=np.clip(e,0,9)
    e[np.clip(b+shared,0,255)==v]=0
    reconstructed=np.clip(b+np.where(b==0,e,-e)+shared,0,255)
    errors=np.count_nonzero(reconstructed!=v)
    receipt.update(reconstruction_errors=int(errors),witness_fine_histogram=np.bincount(e.reshape(-1),minlength=10).tolist(),bank_interval_width_median=float(np.median(np.minimum(upper-lower,10000))),interpretation='Exact fitted description with many ambiguous clipped samples; the witness is not the original generator or a unique noise realization.')
    assert errors==0
    np.save(BULK/'exact_model_bank.npy',bank);np.save(BULK/'exact_model_fine.npy',e)
else:
    receipt['conclusion']='0..9 model fails; this exact bound is rejected.'
dump('stage3_exact_model.json',receipt);print(json.dumps(receipt,indent=2));check('stage3_full_model_complete')
