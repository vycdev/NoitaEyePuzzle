from oc1251_closure import *

def stage0():
    clock('stage0_before')
    paths=['data/derived/messages.json','results/coreskel3_1225_20261109/SKELETON1225.json',
      'results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json','results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json',
      'results/cleanroom_1242_20261110/SKELETON_DIFF1242.json','results/extraties_1246_20261110/OVERLAP_REPLAY1246.json',
      'results/retspec_1248_20261110/TRIANGLE_CORE_PRICE.json',
      'results/near_class_replication_20261025/generated/sources/pg1400.txt',
      'results/near_class_replication_20261025/generated/sources/pg11940.txt']
    pins=[pin(ROOT/p,git='/generated/'not in p)for p in paths]
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/xt1246/pins')
    for name in ['SKELETON_FREEZE1242.json','S3_CONTRACT_REPLAY1242.json']:
        p=lane/name;assert p.read_bytes()==(ROOT/'results/cleanroom_1242_20261110'/name).read_bytes();pins.append(pin(p,False))
    ws,selections=windows();base=bases()
    for tag,rank in [('S3',378),('D',404),('U',490)]:
        d=source_partition([w for w in ws if w['id']in selections[tag]],base[tag]);assert sum(L)-len({d.find(x)for x in range(sum(L))})==rank
    dump('PINS',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(hours=3)).isoformat(),pins=pins,
      inherited_source_pins=dict(S3='02816852c',discovery='da1238fcf'),
      prior_exposure='All nine public bodies and both known overlap certificates already exposed. No held-out test, key fit, decoder or recovery-gate claim.',
      owned_paths=['scripts/oc1251_*','generated/oc1251','results/overlap_1251_20261110','notes/OVERLAP_20261110.md','notes/EYE_FACTS.md','notes/pending/step1251_IDEAS_ROWS.md'],
      scope='Exact named inputs only; lane2 generated pins read-only; protected tw1249/sb1250 untouched.'))
    dump('WINDOWS',dict(windows=ws,selections=selections,base_equalities=base,coordinates='zero-based body, header-stripped clock; intervals half-open'))
    clock('stage0_complete',windows=29)

def validate_native():
    from oc1251_controls import source,key,encode,mutate,eligible
    from oc1251_native import Native
    clock('native_validation_before');ws,sel=windows();bb=bases();rows=[]
    for tag in ('S3','U'):
        chosen=[w for w in ws if w['id']in sel[tag]];base=bb[tag]
        for i in range(4):
            seed=1251600000+1000*(tag=='U')+i;z,_=source(chosen,base,'en'if i%2==0 else'fi',seed);deck,us=key(seed+10000);ct=encode(z,deck,us)
            if i%2:ct=encode(mutate(z,eligible(chosen)['inside'][:1],seed+20000),deck,us)
            native=Native(ct,base)
            for k in range(12):
                rng=random.Random(seed+k);sub=rng.sample(chosen,rng.randrange(len(chosen)+1));holes=rng.sample(eligible(chosen)['inside'],k%3)
                py=closure(ct,sub,base,holes=holes)['survives'];fast=native(sub,holes);assert py==fast,(tag,i,k)
                rows.append(dict(tag=tag,i=i,k=k,survives=py))
    dump('NATIVE_VALIDATION',dict(checks=rows,paired_checks=len(rows),mismatches=0,source=pin(ROOT/'scripts/oc1251_fast.cpp'),
        compile='clang++ -std=c++17 -O3 -dynamiclib scripts/oc1251_fast.cpp -o generated/oc1251/oc1251_fast.dylib'))
    clock('native_validation_complete',paired_checks=len(rows))

if __name__=='__main__':globals()[sys.argv[1]]()
