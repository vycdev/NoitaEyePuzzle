"""Exact finite set controls, all-body round trips and injected puzzle faults."""
from m73_1007_common import *
import m73_1007_models as M
import m73_1007_reference as V
from m73_1007_native import Native
def main():
    eng=Native();rng=random.Random(1007190000);rows=[];faults=[]
    js=[r['index']for r in read(R/'SCREEN1007.json')['rows']if r['label']=='MECH_COMPATIBLE']
    for j in js:
        for i in range(4):
            pt=[[rng.randrange(27)for _ in range(n)]for n in L];key=rng.randrange(M.DOMAIN);ct=M.encode(j,key,pt)
            assert V.encode(j,key,pt)==ct==eng.codec(j,key,pt)
            assert V.decode(j,key,ct)==pt==eng.codec(j,key,ct,True)
            lo=max(0,key-24);hi=min(M.DOMAIN,lo+49)
            oracle=[k for k in range(lo,hi)if V.decode(j,k,ct)is not None]
            result=eng.brute(j,ct,lo,hi);assert oracle==result and key in result
            rows.append(dict(proposal=j,index=i,range=[lo,hi],keys=result,key=key,cipher_sha256=digest(ct),physical_characters=1027))
            name=f'control_v2_{j:02d}_{i}';write(G/'inputs'/f'{name}.json',dict(proposal=j,ciphertext=ct,key=key,plaintext=pt,range=[lo,hi]));write(G/'outputs'/f'{name}.json',dict(keys=result,complete=True))
        # Exact independent set comparison on an entire Cartesian subdomain.
        # Full83 reset phases are retained, rather than supplying the phase.
        h=(key//(82*83**2));m=(key//83**2)%82+1;b=key%83
        hlo=max(0,h-1);hhi=min(19683,hlo+3);mlo=max(1,m-1);mhi=min(83,mlo+3);blo=max(0,b-1);bhi=min(83,blo+3)
        expected=[];best=[]
        for hh,mm,bb in itertools.product(range(hlo,hhi),range(mlo,mhi),range(blo,bhi)):
            for q in range(83):
                k=M.pack(hh%27,hh//27%27,hh//729,mm,q,bb);p=V.decode(j,k,ct)
                if p is not None:expected.append(k);best.append((V.score(p),k))
        z=eng.run(f'set_v2_{j:02d}',j,ct,60,(hlo,hhi,mlo,mhi,blo,bhi),keep=max(8,len(expected)))
        assert z['complete'] and z['legal_keys']==len(expected)
        assert sorted(x['key']for x in z['top'])==sorted(expected)
        assert [(x['score'],x['key'])for x in z['top']]==sorted(best,key=lambda x:(-x[0],x[1]))
        # Mutate the last ciphertext value so the fixed key fails at the tail.
        mutant=[x[:]for x in ct]
        for value in range(83):
            mutant[-1][-1]=value
            if V.decode(j,key,mutant)is None:break
        assert eng.codec(j,key,mutant,True)is None and not eng.brute(j,mutant,key,key+1)
        badtext=[x[:]for x in pt];badtext[-1][-1]=(badtext[-1][-1]+1)%27
        assert V.encode(j,key,badtext)!=ct
        badreset=[x[:]for x in ct];alt=key+83 if key//83%83<82 else key-83
        badreset[1]=V.encode(j,alt,pt)[1]
        assert V.encode(j,key,pt)!=badreset
        faults.extend([dict(proposal=j,fault='last ciphertext symbol',detected=True),dict(proposal=j,fault='last recovered letter',detected=True),dict(proposal=j,fault='one body reset phase',detected=True)])
        clock('stage3_controls_mechanism_checkpoint',proposal=j,sets=5,faults=3)
    write(R/'CONTROLS1007.json',dict(label='PASS',proposals=js,random_full_packet_roundtrips=4*len(js),roundtrip_characters=4*len(js)*1027,contiguous_key_sets=rows,cartesian_key_sets=len(js),injected_faults=faults,all_three_faults_detected_per_proposal=True,reference='Literal wheel positions and27-letter trial inversion; imports no production model/native census.',optimized_census='For every(m,b)block, unname all output labels; noninitial differences must be m times1..27 for integrated models. A failing transition excludes every context keyword and every phase in that block. Otherwise enumerate every keyword and27admitted first letters, infer q bijectively, and decode/score all1027positions. AFF does not use the independent-step block test.',nominal_domain=M.DOMAIN,finite_scope_only=True))
if __name__=='__main__':stage('stage3_controls',main)
