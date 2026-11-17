"""Finite, reproducible simple-generator probes of the puzzle image's noise bank."""
from qr1382_common import *
check('stage3_generator_probes_begin')
import numpy as np,math,z3,sys
meta=json.loads((OUT/'noise_rows.json').read_text());offset=np.array([r['offset'] for r in meta]);offset-=offset.min()
lat=np.load(BULK/'latent_bank.npy');real=np.load(BULK/'noise.npy');base=np.load(BULK/'base.npy')
SEEDS=list(range(64))+[83,101,1382,20261117]

from qr1382_noise_rng import uniform,normal_forms
probes=[];n=4568;mask=np.isfinite(lat[:4096])&(abs(lat[:4096])>=10)
target=np.sign(lat[:4096][mask])
for kind in ('numpy_PCG64','MT19937','MSVC','ANSI','NR_LCG','MINSTD','xorshift32'):
    best=None
    for seed in SEEDS:
        u=uniform(kind,seed,12*n)
        for form,values in normal_forms(u,n).items():
            for origin in range(5):
                a=values[origin:origin+4096][mask]
                agree=float(np.mean(np.sign(a)==target))
                if best is None or agree>best['bank_sign_agreement']:
                    best={'family':kind,'normal_transform':form,'seed':seed,'origin':origin,'bank_sign_agreement':agree,'compared_bank_positions':int(mask.sum())}
                # Exact any-row checks for sigma 83 and 85, no added fitted bytes.
                # All rows are tested at inferred source starts under this origin.
                if agree>.70:
                    for sigma in (83,85):
                        bank=np.rint(values*sigma).astype(np.int16)
                        for row in range(1404):
                            c,y=divmod(row,468);start=int(offset[row])+origin
                            pred=np.clip(base[y]+bank[start:start+468],0,255)-base[y]
                            if np.array_equal(pred,real[y,:,c]):best.setdefault('exact_rows',[]).append([row,sigma])
    probes.append(best);print('normal family',kind,'best signs',best['bank_sign_agreement'],flush=True)
# This bank-wide sign diagnostic is separate from the complete all-row checks
# in qr1382_generator_rows.py; a global sign fraction is not an all-row proof.

# Fit unknown 32-bit seed only for explicit common offset-stream laws. Origin
# may be 0..4 because recovered starts span 4092 of a hypothesized 4096 slots.
# Each probe is capped; UNSAT applies only to this named law/order/stride.
z3.set_param('parallel.enable',False)
fits=[]
def advance(a,c,n):
    aa=1;cc=0
    while n:
        if n&1:cc=(a*cc+c)&0xffffffff;aa=(a*aa)&0xffffffff
        c=(a*c+c)&0xffffffff;a=(a*a)&0xffffffff;n>>=1
    return aa,cc
orders={'channel_major':offset,'RGB_per_row':offset.reshape(3,468).T.reshape(-1)}
if '--normal-only' in sys.argv:
    fits=json.loads((OUT/'stage3_generators.json').read_text())['offset_law_probes']
    orders={}
for order,seq in orders.items():
    for family,a,c in [('MSVC',214013,2531011),('ANSI',1103515245,12345),('NR_LCG',1664525,1013904223)]:
        for stride in (1,469,1405):
            aa,cc=advance(a,c,stride)
            for shift in (0,16,20):
                solver=z3.Solver();solver.set(timeout=2000,threads=1)
                state=z3.BitVec('initial_state',32);origin=z3.BitVec('origin',32)
                solver.add(z3.ULE(origin,4));x=state
                for out in seq[:12]:
                    x=x*aa+cc;solver.add(z3.ZeroExt(20,z3.Extract(shift+11,shift,x))==int(out)+origin)
                status=str(solver.check())
                fit={'order':order,'family':family,'stride':stride,'output_shift':shift,'observations':12,'status':status}
                if status=='sat':
                    model=solver.model();initial=model[state].as_long();org=model[origin].as_long();xx=initial
                    pred=[]
                    for _ in seq:xx=(xx*aa+cc)&0xffffffff;pred.append(((xx>>shift)&4095)-org)
                    fit.update(seed=initial,origin=org,all_1404_match=bool(np.array_equal(pred,seq)))
                fits.append(fit)
    for shift in (0,16,20):
        solver=z3.Solver();solver.set(timeout=2000,threads=1);x=z3.BitVec('xs_state',32);origin=z3.BitVec('xs_origin',32);solver.add(z3.ULE(origin,4))
        for out in seq[:12]:
            x=x^(x<<13);x=x^z3.LShR(x,17);x=x^(x<<5)
            solver.add(z3.ZeroExt(20,z3.Extract(shift+11,shift,x))==int(out)+origin)
        fits.append({'order':order,'family':'xorshift32_13_17_5','stride':1,'output_shift':shift,'observations':12,'status':str(solver.check())})
    check('stage3_offset_law_checkpoint_'+order)
receipt={'normal_candidates':7*len(SEEDS)*3*5,'seeds':SEEDS,'normal_probes':probes,'normal_scope':'Finite seed menu; bank origin 0..4. No candidate passed 70% bank-sign agreement; exact whole-row comparisons are recorded separately in stage3_exact_rows.json. MINSTD and xorshift32 normalize zero seed to one; LCGs retain seed zero. This is not an exclusion of arbitrary seeds or composed generators.','seed_zero_correction':'Initial helper normalized zero for all families; corrected for the three LCG families and reran the normal and exact-row menus. Unchanged capped offset-law receipts preserved.','exact_original_generator_identified':False,'offset_law_probes':fits,'offset_probe_counts':dict(__import__('collections').Counter(x['status'] for x in fits))}
dump('stage3_generators.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='offset_law_probes'},indent=2));check('stage3_generators_complete')
