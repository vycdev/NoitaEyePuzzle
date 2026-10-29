"""Seal after capability, all rehearsals and unscored mechanical pilot."""
from common import *

def main():
    clock('Stage2 before protocol seal')
    assert read('CAPABILITY.json')['pass_capability'] and read('PREPARATION.json')['status']=='PASS'
    assert read('RUNTIME.json')['mechanical_never_scored']
    access=read('ACCESS.json')
    # Pin exactly the declared scientific code/corpora, own source and saved fixtures.
    paths=set(access['read_files'])
    paths.update(str(p) for p in OUT.iterdir() if p.suffix in ['.py','.cjs'])
    paths.update(str(OUT/n) for n in ['CAPABILITY.json','CAPABILITY_PLAN.json','PREPARATION.json','REHEARSAL.json','TINY.json','RUNTIME.json','ACCESS.json'])
    paths.update([str(ROOT/'results/marathon17_20261029/generated/saved_fixtures_packets.jsonl'),str(ROOT/'results/marathon17_20261029/generated/tiny_hands.json')])
    p=dict(task='SG4 single-arm context gate, step248',seal_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_utc=START.isoformat(),cap_seconds=CAP,workers=1,namespace=248000000,pilot_n=read('CAPABILITY.json')['pilot_n'],main_n=read('RUNTIME.json')['main_n'],streams=dict(pilot=248000000,main=248100000,mechanical=248700000,power=248900001),model='unchanged238 SG4 only:8swap core then6site S3 gate',source='121armA+BE3; same public ninebook schedule; namespace248 edit RNG, historical109key salt',binding='all6 floors>=ceil(.1n);zero doubles;central95S2 contains66;lower-middle median b>=110.904;positive mean TB3minusSG4 E8;inclusive exact one-sided sign p<.01, ties<=1e-12 removed',structure_thresholds=THRESHOLDS,quantiles='one-based ceil(.025n),ceil(.975n), inclusive',descriptive=['C6','four155marginals','card-v3','cohort-v5','literal .227 onset','any13','maximumrun','pairedE8S2variance'],validation='roundtrip everypacket;independent scalars>=16pairs;independent detector/structure8pairs;replay8seeds perstage',labels=['CAPABILITY FAIL','NONE','SHIFT ONLY','CANDIDATE'],main_authorization='only after pilot passes every criterion; no retuning or replacement',pins=[pin(x) for x in sorted(paths)])
    save('protocol.json',p);h=pin(OUT/'protocol.json')['sha256'];(OUT/'protocol.sha256').write_text(h+'\n')
    clock('Stage2 protocol seal checkpoint '+h)

if __name__=='__main__':main()
