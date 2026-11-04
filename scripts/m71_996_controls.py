"""Finite full-packet and final-symbol controls before blind puzzle pilots."""
from m71_996_common import *
import m71_996_models as M
import m71_996_reference as V
from m71_996_native import Native
def main():
    eng=Native(); rows=[]; rng=random.Random(996190000)
    for j in V.SCALAR:
        alpha=M.AA[j]
        for i in range(4):
            pt=[[rng.randrange(alpha) for _ in range(n)] for n in L]; key=rng.randrange(M.DOMAIN)
            ct=M.encode(j,key,pt)
            assert V.encode(j,key,pt)==ct==eng.codec(j,key,pt)
            assert V.decode(j,key,ct)==pt==eng.codec(j,key,ct,True)
            lo=max(0,key-64); hi=min(M.DOMAIN,lo+129)
            expected=[k for k in range(lo,hi) if V.decode(j,k,ct) is not None]
            z=eng.sweep(j,ct,lo,hi,10)
            assert z['complete'] and z['hits']==expected and key in expected
            name=f'control_{j:02d}_{i}'
            write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j,ranges=[[lo,hi]]))
            write(G/'outputs'/f'{name}.json',z)
            rows.append(dict(name=name,proposal=j,key=key,range=[lo,hi],keys=expected,seed_count=z['seed_count'],seconds=z['seconds'],native_reference_and_model_agree=True))
        changed=[b[:] for b in ct]
        for value in range(83):
            changed[-1][-1]=value
            if V.decode(j,key,changed) is None: break
        else: raise AssertionError('LAST_SYMBOL_MUTANT_NOT_FOUND')
        assert eng.codec(j,key,changed,True) is None
        z=eng.sweep(j,changed,key,key+1,10)
        assert z['complete'] and z['hits']==[] and z['depth_histogram']=={'1026':1}
        name=f'final_symbol_{j:02d}'; write(G/'inputs'/f'{name}.json',dict(ciphertext=changed,proposal=j,ranges=[[key,key+1]])); write(G/'outputs'/f'{name}.json',z)
        rows.append(dict(name=name,proposal=j,range=[key,key+1],keys=[],seed_count=1,seconds=z['seconds'],all_nine_bodies_and_last_symbol_checked=True))
    original=(ROOT/'scripts/m69_986_sweep.cpp').read_text(); own=(ROOT/'scripts/m71_996_sweep.cpp').read_text()
    a=original[original.index('extern "C" uint64_t sweep986'):].replace('sweep986','sweep996').replace('Key986','Key996')
    b=own[own.index('extern "C" uint64_t sweep996'):]
    assert a==b
    for suffix in ['null_kernel.cpp','null_detect.cpp']:
        assert sha(ROOT/('scripts/m71_996_'+suffix))==sha(ROOT/('scripts/m69_986_'+suffix))
    write(R/'CONTROLS996.json',dict(label='PASS',rows=rows,codec_full_packet_cases=28,codec_characters=28*1027,small_domains=28,last_symbol_mutants=7,framework_loop_verbatim_except_names=True,no_caps=True,seeds=[996190000],before_pilots=True))
if __name__=='__main__': stage('stage3_controls',main)
