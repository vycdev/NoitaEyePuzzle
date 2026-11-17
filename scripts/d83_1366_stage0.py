"""Build and verify the 83-card synthetic practice rung."""
from d83_1366_common import *
def main():
    (G/'.gitignore').write_text('*\n')
    background();clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),initial_free_bytes=shutil.disk_usage(ROOT).free,hard_awake_seconds=14400,workers=2,threads_each=1,synthetic_only=True,reader_convention='r_j=3*j, j=0..26 (0..78), supplied; reset deck per message; emit, advance, then sparse pull permutation',owned=['generated/d83_1366','results/deck83_1366_20261117','scripts/d83_1366_*','notes/DECK83_20261117.md','shared ledger/map'],inputs=['1298/1283 solver and preparation dependencies','1324 beam dependencies','1360 FREEZE, saved development receipt/endpoint, pinned binary/tables','1346 opened en0/fi0 development plaintext only','pending ledger rows'],prohibited='Eye inputs; private fixture; 1356 fresh plants;1358/1362 fresh cases;1363/1365 data;other clones;long-job clones'))
    freeze=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json');pins=[]
    for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
        src=ROOT/'generated/pf1360'/name;expected=next(x for x in freeze['pins'] if x['path']==str(src.relative_to(ROOT)))
        assert pin(src)==expected;shutil.copyfile(src,G/name);pins.append(expected)
    os.chmod(G/'search',0o755)
    src=ROOT/'scripts/tt1298_search.cpp';assert pin(src)==next(x for x in freeze['pins'] if x['path']==str(src.relative_to(ROOT)))
    pins.append(pin(src))
    original=(ROOT/'scripts/mf1322_beam.cpp').read_text()
    changed=original.replace('array<uint8_t,32>','array<uint8_t,128>').replace('array<int8_t,32>','array<int8_t,128>').replace('n<=32','n<=128')
    assert changed!=original;(G/'beam.cpp').write_text(changed)
    call(['clang++','-O3','-std=c++17',G/'beam.cpp','-o',G/'beam'],'compile_beam',120)
    plants=[]
    for la in ('en','fi'):
        src=ROOT/f'generated/rg1346/answers/{la}0_r716.json';a=read(src);pins.append(pin(src))
        # Copy only already-open development text; never reuse its key.
        pt=a['plaintext'];assert list(map(len,pt))==L
        key,tries=keygen(1366001+(la=='fi'),83)
        p=dict(n=83,a=27,language=la,readers=readers(83),ciphertext=encrypt(pt,key,83),crib=[row[:int(len(row)*.75)]+[None]*(len(row)-int(len(row)*.75)) for row in pt])
        ans=dict(plaintext=pt,key=key,source=pin(src),key_seed=1366001+(la=='fi'),attempts=tries)
        write(G/f'inputs/{la}75.json',p);write(G/f'answers/{la}.json',ans)
        assert decrypt(p['ciphertext'],key,83)==pt and certificate(p,key,pt)
        out=native(p,key,'roundtrip_'+la);assert out['plaintext']==pt and certificate(p,out['key'],out['plaintext'])
        ceiling=beam(p,key,'ceiling_'+la);mt=grade(p,ans,ceiling)
        assert ceiling['complete'] and mt['correct']==1027 and mt['certificate'],('BEAM_CEILING_MISMATCH',la,mt)
        plants.append(dict(language=la,known=sum(x is not None for r in p['crib'] for x in r),roundtrip=1027,beam=dict(depth=ceiling['depth'],seconds=ceiling['wall_seconds'],**mt),input=pin(G/f'inputs/{la}75.json'),answer=pin(G/f'answers/{la}.json')))
    p=read(G/'inputs/en75.json');null=json.loads(json.dumps(p));rng=random.Random(1366099)
    coords=[(b,t) for b,cr in enumerate(p['crib']) for t,x in enumerate(cr) if x is None];vals=[p['ciphertext'][b][t] for b,t in coords];rng.shuffle(vals)
    for (b,t),v in zip(coords,vals):null['ciphertext'][b][t]=v
    write(G/'inputs/null75.json',null)
    # Reproduce a saved 1360 development endpoint without rerunning its search.
    ip=ROOT/'generated/rg1346/inputs/en0_r716.json';op=ROOT/'generated/rg1346/outputs/en0_r716_s0.json'
    old=read(op);p29=read(ip);out=native(p29,old['key'],'saved29_replay')
    for f in ('objective','lm','reader_hits','crib_hits','plaintext'):assert out[f]==old[f],(f,out[f],old[f])
    saved=dict(input=pin(ip),endpoint=pin(op),exact_fields=['objective','lm','reader_hits','crib_hits','plaintext'],objective=out['objective'],lm=out['lm'],suffix_mean=suffix_score(p29,out['plaintext']))
    rates=[]
    for n in (29,83):
        p=read(G/'inputs/en75.json');pt=read(G/'answers/en.json')['plaintext'];key,_=keygen(1366100,n)
        p.update(n=n,readers=readers(n),ciphertext=encrypt(pt,key,n))
        out=native(p,key,'rate'+str(n),20,1366101)
        rates.append(dict(cards=n,proposals=out['proposals'],seconds=out['native_seconds'],proposals_per_second=out['proposals']/out['native_seconds'],sweeps_per_second=out['proposals']/27/out['native_seconds'],sweep_definition='27 single-proposal full-packet evaluations; includes periodic naming assignment'))
    ratio=rates[1]['sweeps_per_second']/rates[0]['sweeps_per_second']
    result=dict(status='PASS',pins=pins,native_runtime_card_count=True,native_original_hash=pin(ROOT/'generated/pf1360/search'),native83_hash=pin(G/'search'),native_source=pin(ROOT/'scripts/tt1298_search.cpp'),beam_change='Only storage capacities32->128 and size assertion; decode-only, no move catalogue',beam_source=pin(G/'beam.cpp'),plants=plants,saved29=saved,rates=rates,sweep_rate_ratio83_to29=ratio,null=dict(input=pin(G/'inputs/null75.json'),kind='independently shuffled pooled unknown ciphertext suffix; known prefixes preserved',seed=1366099),awake_seconds=clock('stage0_complete'))
    dump('STAGE0',result)
    assert result['awake_seconds']<3000,'STAGE0_50_MIN_LIMIT'
    (ROOT/'notes/DECK83_20261117.md').write_text('# DECK83 — step1366, November 17, 2026\n\nStage 0 passes: unchanged runtime-sized 1298 binary; independent 83-card round trips and true-move/name-unknown beam ceilings recover 1027/1027 in English and Finnish. Saved 29-card endpoint scores reproduce exactly. Pilot pending. Synthetic data only.\n')
    checkpoint('stage0')
if __name__=='__main__':main()
