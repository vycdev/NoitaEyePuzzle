"""Stage controls and answer-free selector orchestration for SUFFIXLOC1357."""
from sl1357_common import *

def stage0():
    clock('stage0_before',True)
    pins={}
    for binary,sha in [('search','a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'),('refill','11babad34fa3b06a5c864fb68d69b97616badeb5a99be44a47f5cbd11bcb697a')]:
        src=ROOT/'generated/cs1356'/binary
        assert pin(src)['sha256']==sha
        shutil.copyfile(src,G/binary); (G/binary).chmod(0o755)
        assert pin(G/binary)['sha256']==sha; pins[binary]=pin(G/binary)
    for lang in ('en','fi'):
        for ext in ('npz','bin'):
            src=ROOT/f'generated/cs1356/lm_{lang}.{ext}'
            shutil.copyfile(src,G/src.name); pins[src.name]=pin(G/src.name)
    spec=read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states'][0]
    p=read(ROOT/spec['packet']); out=read(ROOT/spec['state']); pr=projection(p,out['key'])
    assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
    assert abs(lm_score(out['plaintext'])-out['lm'])<1e-7
    # A plateau is prefix-inconsistent: exact refill correctly says UNSAT.
    # A zero-search 1298 call replays its saved projected score without mutation.
    ni=G/'inputs/dev_replay.native_input'; warm=G/'inputs/dev_replay.warm'; dest=G/'outputs/dev_replay.native_output'
    native_input(p,ni); warm.write_text(' '.join(map(str,out['key']['q']+sum(out['key']['T'],[])))+'\n')
    timed([G/'search',ni,G/'lm_en.bin',dest,'0','135700',warm],'dev_replay_zero_search',15)
    native=parse(dest)
    assert native['key']==out['key'] and native['plaintext']==out['plaintext'] and abs(native['objective']-out['objective'])<1e-7
    old=ROOT/'results/lnsrepair_1350_20261117/en1_r716_s0_lns_v2_FINAL.json'; receipt=read(old)
    assert pin(ROOT/receipt['output']['path'])==receipt['output']
    cert=read(ROOT/receipt['output']['path']); pp='generated/rg1346/inputs/en1_r716.json'; packet=read(ROOT/pp)
    assert legal(cert['key'],29) and certificate(packet,cert['key'],cert['plaintext'])
    assert physical(cert['plaintext'],cert['key'],29)==packet['ciphertext']
    cfg=dict(tag='certificate_replay',packet=pp,state=receipt['output']['path'],B=[],N=[],cap=15,seed=135701)
    dest=G/'outputs/certificate_replay.json';timed([G/'refill',serialize(cfg),dest,'keys'],'certificate_replay',15)
    data=read(dest); got=asout(data['certified_best'])
    assert data['status']=='ALL' and data['prefix_completions']==1
    assert got['key']==cert['key'] and got['plaintext']==cert['plaintext'] and abs(got['lm']-cert['lm'])<1e-7
    k,_=keygen(1357007,7,3); text=[[1,2,0,1,2,2,1],[2,0,1,1,0,2]]
    ct=encrypt(text,k,7,3); assert decrypt(ct,k,7,3)==text
    seals=read(ROOT/'results/confsel_1356_20261117/FRESH_INPUTS.json'); checked=[]
    for row in seals['rows']:
        # Integrity hashes only: never parse any sealed fresh answer.
        for field in ('input','answer'):
            if field in row:
                assert pin(ROOT/row[field]['path'])==row[field]; checked.append(dict(tag=row['tag'],field=field,**row[field]))
    assert len(seals['rows'])==5 and len(checked)==9
    elapsed=clock('stage0_after');assert elapsed<=1500,'STAGE0_TIME_LIMIT'
    dump('STAGE0',dict(status='PASS',pins=pins,dev=dict(tag=spec['tag'],objective=pr['objective'],reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],text_key_score_exact=True),certificate=dict(saved=receipt['output'],native=pin(dest),physical_all_nine=True,readability=readability(packet,cert)),toy=dict(cards=7,letters=3,characters=sum(map(len,text)),known_key_roundtrip=True),fresh_integrity=checked,fresh_answers_parsed=False,corrected_helper='Initial fixed-key refill of the inconsistent plateau correctly returned UNSAT; switched to zero-search 1298 replay, no successful selector or answer grading occurred before correction.',awake_seconds=elapsed))
    checkpoint('Stage 0 pinned tools and synthetic replay PASS')
    print(json.dumps(dict(stage0='PASS',awake_seconds=elapsed)),flush=True)

if __name__=='__main__': globals()[sys.argv[1]]()
