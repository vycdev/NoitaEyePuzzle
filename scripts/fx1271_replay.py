"""Independent scalar-receipt replay; no Eye decoder, map oracle or key fit."""
from fx1271_common import *
from fractions import Fraction
import statistics

def records(phase,law,lang):
    rr=[]
    for p in G.glob(f'controls_{phase}_{law}_{lang}_*.json'):rr.extend(read(p)['rows'])
    rr.sort(key=lambda x:x['index']);assert [r['index'] for r in rr]==list(range(len(rr)))
    return rr

def exact_value(r):return Fraction(r['nonzero_fixed_arrows'],r['nonzero_runs'])
def upper(ref,x):
    counts=collections.Counter(exact_value(r) for r in ref)
    return Fraction(1+sum(n for v,n in counts.items() if v>=x),1+sum(counts.values()))

def run():
    clock('replay_before');plan=read(R/'PROTOCOL.json');pins=0
    for p in plan['code']:
        assert pin(ROOT/p['path'])==p,p['path'];pins+=1
    sources=0
    for b in read(R/'SOURCES.json')['books']:
        for field in ('body','raw','metadata'):
            if field in b:assert pin(ROOT/b[field]['path'])==b[field];sources+=1
    branch_count=0
    for row in read(R/'BRANCHES.json')['rows']:
        tag=row['tag'];variant=row['variant'];rr=[]
        for p in G.glob(f'{tag}_{variant}_*.json'):rr.extend(read(p))
        assert len(rr)==row['branches'];branch_count+=len(rr)
        for r in rr:assert float(exact_value(r))==r['fixed_per_nonzero_run']
        for k,v in row['ranges'].items():
            vals=[r[k] for r in rr];assert v==dict(min=min(vals),median=statistics.median(vals),max=max(vals))
    pilot=read(R/'PILOT.json');num=0;passed=[]
    for row in pilot['rows']:
        ref=records('reference','C0nd',row['language']);held=records('standin',row['law'],row['language']);assert len(ref)==2048 and len(held)==10
        successes=0
        for h,saved in zip(held,row['heldout']):
            pp=upper(ref,exact_value(h));assert float(pp)==saved['p'] and h['fixed_per_nonzero_run']==saved['value'];successes+=pp<Fraction(17,10000);num+=1
        assert successes==row['successes']
        if row['law']=='W8':passed.append(successes>=6)
    assert all(passed)==pilot['passed']
    main=read(R/'MAIN.json');main_rows=0
    if not pilot['passed']:
        assert main['status']=='STOPPED_UNPOWERED' and main['packets']==0 and not list(G.glob('controls_main_*.json'))
    else:
        for row in main['rows']:
            rr=records('main',row['law'],row['language']);assert len(rr)==row['N'];pp=upper(rr,Fraction(row['eye']).limit_denominator(10000))
            assert float(pp)==row['raw_p'] and float(min(Fraction(1),6*pp))==row['corrected_p'];main_rows+=1
    # Every control record stores only scalar map counts and cohort metadata.
    packet_count=0;validated=0
    for p in G.glob('controls_*.json'):
        for r in read(p)['rows']:
            assert float(exact_value(r))==r['fixed_per_nonzero_run'];assert not {'pt','ct','key','deck','moves','plaintext','ciphertext'}&r.keys();packet_count+=1;validated+=r['validated']
    clock('replay_complete',passed=True,packets=packet_count)
    dump('REPLAY',dict(passed=True,frozen_code_pins_verified=pins,public_source_artifact_pins_verified=sources,branch_variant_records_recounted=branch_count,pilot_pvalues_recounted=num,main_pvalues_recounted=main_rows,control_scalar_records=packet_count,physically_validated_control_records=validated,no_control_packet_text_or_keys_stored=True,exact_fraction_recount=True))
if __name__=='__main__':run()
