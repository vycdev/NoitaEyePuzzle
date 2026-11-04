"""Independent complete-original-body score and first-contradiction controls."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_search import call
import numpy as np
def main():
    clock('stage1_full_score_controls_before');physical=module(ROOT/'scripts/rf1017_physical.py','wm_phys')
    rng=random.Random(1021050000);rows=[];proof=[]
    for A in [27,30]:
        model=np.memmap(read(R/'PINS1021.json')['pins'][f'LM_A{A}']['path'],dtype='<f4',mode='r')
        def score(text):
            value=0.0
            for row in text:
                for t in range(len(row)):
                    lo=max(0,t-4);idx=0;n=t-lo+1
                    for a in row[lo:t+1]:idx=idx*A+a
                    value+=float(model[sum(A**j for j in range(1,n))+idx])
            return value
        source=(ROOT/next(b['path']for b in read(R/'SOURCES1021.json')['books']if b['A']==A)).read_text()
        original=[]
        for n in L:
            start=rng.randrange(len(source)-n);original.append([ABC[A].index(c)for c in source[start:start+n]])
        w=[rng.randrange(A),rng.randrange(A),0,0];q=rng.sample(range(83),83);expected=score(original)
        for sid in ['REV','COL3_forward','RAIL2','BLK4_reverse','IL_left','ENDKEY_aligned']:
            spec=next(s for s in menu()if s['id']==sid);enc=[transform(r,spec)for r in original]
            emission=physical.encrypt('M61_A4',w,q,enc,A);display=cipher_from_emission(emission,spec)
            ct=cipher_to_emission(display,spec)
            assert physical.decode('M61_A4',w,q,ct,A)==enc
            aware=known(original,OPEN,spec);front=[r[:n]for r,n in zip(original,OPEN)]
            frontdepth=[next((i+1 for i,(a,b)in enumerate(zip(row,cr))if a!=b),None)for row,cr in zip(enc,front)]
            assert all(a<0 or a==row[t]for row,cr in zip(enc,aware)for t,a in enumerate(cr))
            if sid=='ENDKEY_aligned':
                # Trace the original legal key on the wrong raw wire, without
                # terminating the entire packet after the first body failure.
                readers,initial,moves=physical.physical_key('M61_A4',w,q,A);rawdepth=[]
                for row in display:
                    positions=initial[:];fail=None
                    for t,y in enumerate(row):
                        if positions[y]not in readers:fail=t+1;break
                        a=readers.index(positions[y]);positions=[moves[a][p]for p in positions]
                    rawdepth.append(fail)
            else:rawdepth=[None]*9
            proof.append(dict(A=A,design=sid,physical_correct_wire=[None]*9,physical_wrong_raw_wire=rawdepth,
                              wrong_front_crib_one_based=frontdepth,aware_crib=[None]*9))
            for c in ['LDS','ANNEAL']:
                s,h=call(f'SCORE_A{A}_{sid}_{c}',c,ct,aware,A,cap=10,fixed=q,domains=[[a]for a in w],spec=spec)
                assert h and s['best_prefix_depth']==1027
                assert abs(s['best_prefix_logp']-expected)<.02,(sid,A,s['best_prefix_logp'],expected)
                rows.append(dict(A=A,design=sid,consumer=c,expected_original_logp=expected,native_logp=s['best_prefix_logp'],
                    input_sha256=s['input_sha256'],output_sha256=s['output_sha256']))
    write(R/'FULL_SCORE_CONTROLS1021.json',dict(passed=True,complete_scores=rows,known_key_depths=proof,
        gate_or_pilot_credit=0,geometry='Nine actual lengths, unconditioned book windows; mechanical known-key controls, not Eye-geometry power plants'))
    clock('stage1_full_score_controls_checkpoint',scores=len(rows),depth_traces=len(proof))
if __name__=='__main__':main()
