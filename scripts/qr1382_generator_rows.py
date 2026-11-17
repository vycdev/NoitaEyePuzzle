"""Check every complete row under the finite bank-only generator menu."""
from qr1382_common import *
from qr1382_noise_rng import uniform,normal_forms
import numpy as np
check('stage3_exact_row_probes_begin')
noise=np.load(BULK/'noise.npy');base=np.load(BULK/'base.npy')
meta=json.loads((OUT/'noise_rows.json').read_text());offset=np.array([r['offset'] for r in meta]);offset-=offset.min()
actual=np.concatenate([noise[:,:,k] for k in range(3)])
base_rows=np.concatenate([base]*3)
seed_menu=list(range(64))+[83,101,1382,20261117];hits=[];trials=0;prefix_survivors=0
prefix_coords=offset[:,None]+np.arange(8)[None,:]
for kind in ('numpy_PCG64','MT19937','MSVC','ANSI','NR_LCG','MINSTD','xorshift32'):
    for seed in seed_menu:
        for form,values in normal_forms(uniform(kind,seed,12*4568),4568).items():
            for origin in range(5):
                for sigma in (83,85):
                    bank=np.rint(values*sigma).astype(np.int16);trials+=1
                    predicted=np.clip(base_rows[:,:8]+bank[prefix_coords+origin],0,255)-base_rows[:,:8]
                    survive=np.flatnonzero(np.all(predicted==actual[:,:8],axis=1));prefix_survivors+=len(survive)
                    for row in survive:
                        start=offset[row]+origin
                        full=np.clip(base_rows[row]+bank[start:start+468],0,255)-base_rows[row]
                        if np.array_equal(full,actual[row]):hits.append({'kind':kind,'seed':seed,'form':form,'origin':origin,'sigma':sigma,'row':int(row)})
    print(kind,'done',flush=True)
receipt={'bank_scale_candidates':trials,'rows_per_candidate':1404,'candidate_row_comparisons':trials*1404,'eight_pixel_prefix_survivors':prefix_survivors,'complete_row_exact_hits':hits,'scope':'Direct clipped bank noise only, using recovered source starts and origin 0..4; no independent per-pixel fine-noise source supplied. Finite seeds 0..63,83,101,1382,20261117, sigma 83 or85. No arbitrary-seed or composed-generator exclusion.'}
dump('stage3_exact_rows.json',receipt);print(json.dumps(receipt,indent=2));check('stage3_exact_row_probes_complete')
