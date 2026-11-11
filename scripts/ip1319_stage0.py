"""Restore and replay the authorized 43-card synthetic development harness."""
from ip1319_prior import *
import numpy as np
def run():
    (G/'.gitignore').write_text('*\n')
    clock('stage0_before',solver=True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),initial_free_bytes=127200000*1024,initial_free_GiB=127200000/1024**2,workers=1,task_limit_seconds=LIMIT,launch_floor_GiB=6,awake='UTC elapsed charged conservatively on nonsleeping Mac',owned=['scripts/ip1319_*','generated/ip1319/','results/idprior_1319_20261111/','notes/IDPRIOR_20261111.md','notes/EYE_FACTS.md fact61 and one solver line','notes/pending/step1319_IDEAS_ROWS.md'],inputs=['scripts/tt1315_*, tq1283_*, nh1266_soft.py, rx1254_soft.py','generated/tt1315 pinned43 EN/FI inputs, answers, LM and selected saved soft/warm','eg1279 generator pure definitions, geometry and four committed-source bodies','data/derived/messages.json only if Stage1 power passes','committed EYE_FACTS and cited contracts; LONGJOB.md'],forbidden='private fixture, broad scratch/raw/truth searches, Eye key fitting, other processes/clones writes, shared ledgers/maps'))
    run_child(['clang++','-O3','-std=c++17','scripts/ip1319_search.cpp','-o',str(G/'search')],120,'compile')
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/'generated/tt1315'/f'lm_{lang}.{ext}';dst=G/src.name;shutil.copyfile(src,dst)
        for role in ('inputs','answers'):
            src=ROOT/'generated/tt1315'/role/f'p43_{lang}_75.json';shutil.copyfile(src,G/role/src.name)
    old=ROOT/'generated/tt1315/outputs/en_seed1_seg1'
    target=G/'outputs/reproduced_start.warm'
    meta=round_cap(str(old)+'.soft.txt',target,27)
    key=warmkey(target,43);answer=read(G/'answers/p43_en_75.json')
    assert key==warmkey(str(old)+'.warm',43)
    counts=keycounts(key,answer);assert counts==dict(identities=9,exact_rows=13,names=32)
    trips=[];true_round=[]
    for lang in ('en','fi'):
        p=read(G/f'inputs/p43_{lang}_75.json');ans=read(G/f'answers/p43_{lang}_75.json');key=ans['key'];n=p['n'];a=p['a']
        assert physical(ans['plaintext'],key,n)==p['ciphertext'] and decrypt(p['ciphertext'],key,n)==ans['plaintext']
        ni=G/f'outputs/true_{lang}.input';no=G/f'outputs/true_{lang}.output';warm=G/f'outputs/true_{lang}.warm'
        native_input(p,ni);warm.write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
        with (G/f'outputs/true_{lang}.log').open('w') as log:run_child([str(G/'search'),str(ni),str(G/f'lm_{lang}.bin'),str(no),'0','1319',str(warm)],10,'known_key_'+lang,stdout=log)
        out=parse(no);assert out['plaintext']==ans['plaintext'] and certificate(p,out['key'],out['plaintext'])
        trips.append(dict(language=lang,characters=1027,native=True,independent_pull_push=True))
        Q=np.full((n,n),1e-12);T=np.full((a,n,n),1e-12)
        for r,g in enumerate(key['q']):Q[g,r]=1.
        for j,row in enumerate(key['T']):
            for r,v in enumerate(row):T[j,r,v]=1.
        soft=G/f'outputs/true_{lang}.soft';soft.write_text(' '.join(map(str,[n,a,*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
        rounded=G/f'outputs/true_{lang}.rounded';cap=identities(key);m=round_cap(soft,rounded,cap)
        assert warmkey(rounded,n)==key
        true_round.append(dict(language=lang,true_identities=cap,exact_key=True,prior=m))
    # A nontrivial cap test on the saved English soft input, independent of answers.
    constrained=G/'outputs/capped_saved.warm';cm=round_cap(str(old)+'.soft.txt',constrained,3)
    assert identities(warmkey(constrained,43))<=3
    dump('STAGE0',dict(status='PASS',saved_start_reproduction=counts,saved_prior=meta,cap_test=cm,true_soft_tests=true_round,roundtrips=trips,source=pin(ROOT/'scripts/ip1319_search.cpp'),binary=pin(G/'search'),inputs=[pin(p) for p in sorted((G/'inputs').glob('*.json'))],answers=[pin(p) for p in sorted((G/'answers').glob('*.json'))],LM=[pin(G/f'lm_{l}.{e}') for l in ('en','fi') for e in ('bin','npz')]))
    checkpoint('stage0_pass')
if __name__=='__main__':run()
