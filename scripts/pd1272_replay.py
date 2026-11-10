"""Independent count/p-value replay and small exact no-double reference oracle."""
from pd1272_common import *
from fractions import Fraction

def run():
    clock('replay_before');plan=read(R/'PROTOCOL.json')
    for p in plan['code_pins']:assert pin(ROOT/p['path'])==p
    for field in ('source_pin','alias_pin','stage0_pin','eye_count_pin'):
        p=plan[field];assert pin(ROOT/p['path'])==p
    # Reuse the complete previously published masks, rather than share the new
    # direct-label counter. They include all shorter-end censoring information.
    prior=read(ROOT/'results/divergence_text_hunt_20261023/PROFILES.json')['pairs']
    eye=read(R/'EYE.json');rows=[]
    for i,p in enumerate(prior):
        left=next(k for k,n in enumerate(NAMES) if {'E1':'east1','W1':'west1','E2':'east2','W2':'west2','E3':'east3','W3':'west3','E4':'east4','W4':'west4','E5':'east5'}[n]==p['a'])
        right=next(k for k,n in enumerate(NAMES) if {'E1':'east1','W1':'west1','E2':'east2','W2':'west2','E3':'east3','W3':'west3','E4':'east4','W4':'west4','E5':'east5'}[n]==p['b'])
        mask=p['post_divergence_mask'];r=eye['pairs'][i]
        assert (r['i'],r['j'],r['L'])==(left,right,p['common_prefix'])
        assert r['equal_positions']==[p['common_prefix']+d for d,v in enumerate(mask) if v=='1']
        for h in (8,16,32,9999):
            assert r['windows'][str(h)]['agreements']==mask[:h].count('1')
            assert r['windows'][str(h)]['opportunities']==len(mask[:h])
        rows.append((left,right,p['common_prefix'],mask))
    primary=sum(mask[:16].count('1') for i,j,l,mask in rows if (i,j,l) in DEDUP)
    assert primary==eye['primary']==12
    # Exact small-alphabet enumeration of TWO independent no-double chains,
    # beginning at unequal fork labels. No simulation or binomial independence.
    toy=[]
    for n in (3,4,5):
        counts={(0,1):1};den=1
        for d in range(1,5):
            nxt=collections.Counter()
            for (x,y),c in counts.items():
                for a in range(n):
                    for b in range(n):
                        if a!=x and b!=y:nxt[a,b]+=c
            den*=(n-1)**2;counts=nxt
            prob=Fraction(sum(c for (x,y),c in counts.items() if x==y),den)
            expected=Fraction(1,n)*(1-Fraction(1,(n-1)**2)**d)
            assert prob==expected;toy.append(dict(n=n,d=d,probability=str(prob)))
    # Replay empirical p-values with integer histograms and exact fractions.
    pilot=read(R/'PILOT.json');pchecks=0;packet_count=0;hashes=[]
    def get(phase,law,lang,model):
        out=[]
        for p in sorted(G.glob(f'{phase}_{law}_{lang}_{model}_*.json')):
            out.extend(read(p)['rows'])
        out.sort(key=lambda r:r['index'])
        assert [r['index'] for r in out]==list(range(len(out)))
        return out
    for r in pilot['rows']:
        refs=get('reference',r['reference_law'],r['language'],r['model'])
        held=get('standin',r['standin_law'],r['language'],r['model'])
        assert len(refs)==1024 and len(held)==10
        hits=0
        for h,saved in zip(held,r['heldout']):
            c=sum(v['primary']>=h['primary'] if r['tail']=='upper' else v['primary']<=h['primary'] for v in refs)
            p=Fraction(c+1,1025)
            assert float(p)==saved['raw_p'] and h['primary']==saved['value']
            hits+=p<Fraction(1,800);pchecks+=1
        assert hits==r['successes']
    assert pilot['passed']==all(r['successes']>=8 for r in pilot['rows'] if r['model']=='P')
    for p in sorted(G.glob('*.json')):
        if not p.name.startswith(('reference_','standin_','main_')):continue
        for r in read(p)['rows']:
            assert r['primary']==sum(r['curve'][:16])
            assert not set(r)&{'pt','ct','plaintext','ciphertext','deck','moves','key'}
            packet_count+=1
        hashes.append(pin(p))
    assert packet_count==8272 if not pilot['passed'] else packet_count>=8272
    main=read(R/'MAIN.json')
    if not pilot['passed']:
        assert main['status']=='STOPPED_UNPOWERED' and main['packets']==0 and main['corrected_eye_p'] is None
        assert not list(G.glob('main_*.json'))
    # Seed replay with a fresh implementation context; verifies source, all
    # exact key priors and the first/last reference packet in every cell.
    from pd1272_controls import Experiment
    ex=Experiment();seed_checks=0
    for law,lang,model in itertools.product(LAWS[:2],('en','fi'),('P','T')):
        rr=get('reference',law,lang,model)
        for r in (rr[0],rr[-1]):
            q=ex.packet(law,lang,model,r['index'],'reference',True)
            assert all(q[k]==r[k] for k in ('seed','primary','curve','raw16','book_index'))
            seed_checks+=1
    known=read(R/'KNOWN_KEY.json');assert known['passed'] and known['plants']==10
    dump('REPLAY',dict(passed=True,old_pair_masks=36,independent_window_counts=144,primary=primary,exact_baseline_oracles=toy,pilot_pvalues=pchecks,packet_scalar_records=packet_count,seed_replays_with_physical_checks=seed_checks,frozen_code_pins=len(plan['code_pins']),known_key_plants=10,main_gate_enforced=True))
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regenerate='See REPRODUCE.md; sources include exact saved provider bytes and SHA-256 pins.'))
    clock('replay_complete',passed=True,packets=packet_count,seed_checks=seed_checks)

if __name__=='__main__':run()
