"""Restore deterministic DECK83 bulk inputs/tools without changing receipts.

Does not rerun annealing or overwrite endpoint outputs. Historical endpoints
are intentionally not claimed reproducible under wall-time stopping.
"""
from d83_1366_common import *
def main():
    background();(G/'.gitignore').write_text('*\n');fr=read(R/'FREEZE.json');s0=read(R/'STAGE0.json')
    assert shutil.disk_usage(ROOT).free>=6*1024**3
    for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
        old=next(x for x in s0['pins'] if x['path']=='generated/pf1360/'+name)
        src=ROOT/old['path'];assert pin(src)==old
        if (G/name).exists():assert pin(G/name)['sha256']==old['sha256']
        else:shutil.copyfile(src,G/name)
    original=(ROOT/'scripts/mf1322_beam.cpp').read_text()
    changed=original.replace('array<uint8_t,32>','array<uint8_t,128>').replace('array<int8_t,32>','array<int8_t,128>').replace('n<=32','n<=128')
    assert hashlib.sha256(changed.encode()).hexdigest()==s0['beam_source']['sha256']
    (G/'beam.cpp').write_text(changed)
    subprocess.run(['clang++','-O3','-std=c++17',str(G/'beam.cpp'),'-o',str(G/'beam')],check=True,timeout=120)
    def preserve(path,value):
        if path.exists():assert read(path)==value
        else:write(path,value)
    for la in ('en','fi'):
        src=ROOT/f'generated/rg1346/answers/{la}0_r716.json';expected=next(x for x in s0['pins'] if x['path']==str(src.relative_to(ROOT)));assert pin(src)==expected
        pt=read(src)['plaintext'];key,tries=keygen(1366001+(la=='fi'),83)
        p=dict(n=83,a=27,language=la,readers=readers(83),ciphertext=encrypt(pt,key,83),crib=[row[:int(len(row)*.75)]+[None]*(len(row)-int(len(row)*.75)) for row in pt])
        a=dict(plaintext=pt,key=key,source=pin(src),key_seed=1366001+(la=='fi'),attempts=tries)
        preserve(G/f'inputs/{la}75.json',p);preserve(G/f'answers/{la}.json',a)
    p=read(G/'inputs/en75.json');null=json.loads(json.dumps(p));rng=random.Random(1366099)
    coords=[(b,t) for b,cr in enumerate(p['crib']) for t,x in enumerate(cr) if x is None];vals=[p['ciphertext'][b][t] for b,t in coords];rng.shuffle(vals)
    for (b,t),v in zip(coords,vals):null['ciphertext'][b][t]=v
    preserve(G/'inputs/null75.json',null)
    for la in ('en','fi'):
        old=next(x for x in s0['plants'] if x['language']==la)
        for role in ('input','answer'):assert pin(ROOT/old[role]['path'])==old[role]
    assert pin(G/'inputs/null75.json')==s0['null']['input']
    print('PASS: deterministic83-card tools, development plants and null restored; no search or ledger mutation')
if __name__=='__main__':main()
