"""Gated names-first ladder and true-names move-search controls, TCFIRST1297."""
from tf1297_names import *

def prepare_dev(tag,lang,fraction,arm):
    p=read(G/'inputs'/f'p29_{lang}.json');ans=read(G/'answers'/f'p29_{lang}.json')
    p['crib']=[[x if t<int(fraction*len(rr)) else None for t,x in enumerate(rr)] for rr in ans['plaintext']]
    if arm=='oracle':q=ans['key']['q']
    else:
        est=estimate(p);write(G/'names'/(tag+'.json'),est);q=est['q']
    write(G/'inputs'/(tag+'.json'),dict(p,fixed_q=q));write(G/'answers'/(tag+'.json'),ans)
    event('LADDER_INPUTS',dict(tag=tag,arm=arm,fraction=fraction,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))

def ladder():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage2_before',solver=True)
    oldspec=read(OLD/'PROTOCOL.json')['stage1']
    captures={json.loads(line)['tag']:json.loads(line) for line in (OLD/'INPUTS.jsonl').read_text().splitlines()}
    restored=[]
    for s in oldspec[2:]:
        make(s['tag'],29,s['language'],s['seed'],s['kind'],book_index=s['book_index'])
        for folder,label in (('inputs','input'),('answers','answer')):
            here=pin(G/folder/(s['tag']+'.json'));prior=captures[s['tag']][label]
            assert (here['sha256'],here['bytes'])==(prior['sha256'],prior['bytes'])
        restored.append(dict(tag=s['tag'],exact1283_null=True,input=pin(G/'inputs'/(s['tag']+'.json'))))
    dump('RESTORE_NULLS',dict(rows=restored,FI_shuffle='Additional matched FI corpus-shuffle uses the original FI null seed/book with L1249 instead of the old free-move law. Old FI free null remains restored, unchanged.'))
    stage1=read(R/'STAGE1.json');estimated=stage1['estimated_ladder_authorized']
    dump('LADDER_FREEZE',dict(frozen_utc=utc(),code=pin(ROOT/'scripts/tf1297_run.py'),driver=pin(ROOT/'scripts/tf1297_ladder.py'),estimator=pin(ROOT/'scripts/tf1297_names.py'),derived_native=pin(G/'search.cpp'),native=pin(G/'search'),settings=read(R/'PROTOCOL.json'),estimated_authorized=estimated,call_seconds=1200,seed=1283,oracle_inputs='Only true reset names; moves and missing plaintext hidden. Same dev ciphertext and original prefixes.'))
    rows=[];lowest={};alive=['en','fi']
    if estimated:
        for frac in (.5,.25,.1,0):
            tags=[]
            for lang in alive:
                tag=f'estimated_{lang}_{int(100*frac)}';prepare_dev(tag,lang,frac,'estimated');tags.append(tag)
            if not tags:break
            rr=batch(tags);rows.extend(dict(r,arm='estimated',fraction=frac) for r in rr)
            for lang,r in zip(alive,rr):
                if r['success']:lowest[lang]=frac
            alive=[lang for lang,r in zip(alive,rr) if r['success']]
            dump('LADDER',dict(rows=rows));clock('stage2_estimated_checkpoint',fraction=frac)
    # Both oracle fractions are required even if 25% fails.
    for frac in (.25,0):
        tags=[]
        for lang in ('en','fi'):
            tag=f'oracle_{lang}_{int(100*frac)}';prepare_dev(tag,lang,frac,'oracle');tags.append(tag)
        rr=batch(tags);rows.extend(dict(r,arm='oracle',fraction=frac) for r in rr)
        dump('LADDER',dict(rows=rows));clock('stage2_oracle_checkpoint',fraction=frac)
    # A null per language at the lowest rung that actually ran (0 for oracle).
    tags=[]
    for i,lang in enumerate(('en','fi')):
        tag='shuffle_'+lang
        # The historical 1283 shuffle construction permutes the corpus before
        # generating the same S3 geometry and encrypting under a legal key.
        if lang=='en':
            p=read(G/'inputs/p29_shuffle.json');write(G/'inputs'/(tag+'.json'),p)
            write(G/'answers'/(tag+'.json'),read(G/'answers/p29_shuffle.json'))
        else:
            s=oldspec[3]
            p=make(tag,29,lang,s['seed'],kind='shuffled',fraction=0,book_index=s['book_index'])
        if estimated:q=estimate(p)['q']
        else:q=read(G/'answers'/(tag+'.json'))['key']['q']
        write(G/'inputs'/(tag+'.json'),dict(p,fixed_q=q));tags.append(tag)
    rr=batch(tags);rows.extend(dict(r,arm='null_estimated' if estimated else 'null_oracle',fraction=0) for r in rr)
    dump('LADDER',dict(rows=rows));clock('stage2_after')
    qualifying=any(r['arm']=='estimated' and r['language']=='en' and r['fraction']==.5 and r['success'] for r in rows)
    common=[f for f in (.25,.1,0) if all(any(r['arm']=='estimated' and r['language']==lang and r['fraction']==f and r['success'] for r in rows) for lang in ('en','fi'))]
    gate=qualifying or bool(common)
    dump('STAGE2',dict(status='PASS_GATE' if gate else 'FAIL_GATE',estimated_authorized=estimated,lowest_estimated=lowest,gate=gate,common_passing=common,oracle_successes=sum(r['success'] for r in rows if r['arm']=='oracle'),oracle_calls=4,null_legal_decodes=sum(r['certificate'] for r in rows if r['arm'].startswith('null')),rows=rows,fresh_eligible=gate,oracle_no_recovery_credit=True))
    print(json.dumps(dict(gate=gate,rows=rows)),flush=True)

if __name__=='__main__':ladder()
