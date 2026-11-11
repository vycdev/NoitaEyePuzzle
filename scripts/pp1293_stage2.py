"""Output-only capture around the frozen Eye measurement, plus B sensitivity."""
from pp1293_common import *
import pp1293_run as frozen

def run():
    clock('stage2_capture_setup_before')
    assert read(R/'STAGE1.json')['powered']
    for p in read(R/'PROTOCOL.json')['code_pins']:assert pin(ROOT/p['path'])==p
    dump('STAGE2_CAPTURE',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),code=pin(Path(__file__)),before_eye=True,numerical_procedure='Unmodified frozen pp1293_run.eyes; this wrapper only captures the time-by-glyph input counts for the explicitly conditional Stage3, during the single original public-input read.',B_alternative='Fresh GENERIC arm fixed in original protocol; same +1, L1249 endpoints and source geometry. Ten/language/source, no parameter tuning. Descriptive finite90% spreads; simultaneous144-feature inference unavailable from10 plants.'))
    original_read=frozen.read
    def capture(p):
        x=original_read(p)
        if Path(p)==ROOT/'data/derived/messages.json':
            names=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
            ct=[x['messages'][k]['values'][1:] for k in names]
            counts=np.zeros((N,max(L)),dtype=int)
            for b,t in CELLS:counts[ct[b][t],t]+=1
            np.save(G/'eye_time_profiles.npy',counts)
        return x
    frozen.read=capture
    frozen.eyes()

def alternative():
    clock('stage2_B_alternative_before');eye=read(R/'EYE.json');assert eye['outcome']=='B'
    values=np.array(eye['values']);corpus=corpora();arms=[]
    for ai,(lang,model) in enumerate(itertools.product(('en','fi'),('P','T'))):
        rows=[];metadata=[];tag=f'{lang}_{model}'
        for i in range(10):
            seed=1293000000000+10000000*(ai+1)+5000000+i
            ct,meta,answer=plant(corpus,lang,model,'GENERIC',seed,i)
            rows.append(statistics(ct));metadata.append(meta)
            write(G/(f'B_generic_{tag}_{i}.json'),dict(ciphertext=ct,metadata=meta,answer=answer))
        rows=np.array(rows);np.save(G/(tag+'_B_GENERIC.npy'),rows)
        cal=np.load(G/(tag+'_cal.npy'));ref=np.load(G/(tag+'_ref.npy'))
        _,_,power=frozen.correction(cal,ref,rows)
        pilot=read(R/('ARM_'+tag+'.json'));old={v['law']:v for v in pilot['arms']}
        idx=[FEATURES.index(f'w{w}:mod3') for w in WINDOWS]
        arms.append(dict(arm=tag,metadata=metadata,C0nd_detected=int(sum(power<=.01)),S1_eye=values[idx].tolist(),S1_q05=np.quantile(rows[:,idx],.05,axis=0).tolist(),S1_median=np.median(rows[:,idx],axis=0).tolist(),S1_q95=np.quantile(rows[:,idx],.95,axis=0).tolist(),all_feature_eye_inside_marginal90=int(sum((values>=np.quantile(rows,.05,axis=0))&(values<=np.quantile(rows,.95,axis=0)))),features=FEATURES))
    dump('ALTERNATIVE',dict(arms=arms,parameter='Reader placement sensitivity only: +1 advance and L1249 perturbations retained. A weaker/absent phase can also result from a different advance or stronger perturbations; this one contrast cannot uniquely identify which prior is wrong.',eye_remeasured=False))
    clock('stage2_B_alternative_complete')
if __name__=='__main__':{'run':run,'alternative':alternative}[sys.argv[1]]()
