"""The single predeclared extension: sixteen literal odd-faro initial decks."""
from collections import Counter
import json
from pathlib import Path
import struct
import sys
import anchor_site_literal_20261027 as F

BASE_OUT=F.OUT
BASE_GEN=F.GEN
F.OUT=F.BASE_OUT/'extension'
F.GEN=F.OUT/'generated'
F.SEED=202610273139
for folder in [F.GEN/'tmp',F.GEN/'pip-cache']:folder.mkdir(parents=True,exist_ok=True)
F.os.environ.update(TEMP=str(F.GEN/'tmp'),TMP=str(F.GEN/'tmp'),PIP_CACHE_DIR=str(F.GEN/'pip-cache'))

def decks():
    import magician_procedures_20261024 as M
    raw=[];identity=bytes(range(83))
    for shuffle in ['in42','out42','in41','out41']:
        for power in range(1,5):raw.append((f'{shuffle}^{power}',list(M.power(bytes(M.shuffle(identity,shuffle)),power))))
    classes={};aliases=[]
    for name,D in raw:
        at=D.index(0)
        C,stride=min((tuple(D[(at+u*i)%83] for i in range(83)),u) for u in range(1,83))
        g=pow(stride,-1,83);t=-g*at%83
        assert all(C[(g*i+t)%83]==D[i] for i in range(83))
        if C not in classes:classes[C]=dict(id=len(classes),cards=list(C),members=[])
        classes[C]['members'].append(dict(name=name,cards=D,g=g,t=t))
        aliases.append(dict(name=name,deck_class=classes[C]['id'],g=g,t=t))
    assert len(raw)==16 and len({tuple(v) for _,v in raw})==16
    return list(classes.values()),aliases

def prepare():
    F.clock('Before the single faro-deck extension declaration');F.wake()
    base_summary=F.read(BASE_OUT/'EYES_SUMMARY.json');assert base_summary['status']=='COMPLETE'
    assert base_summary['totals']['complete']==0
    p=F.read(BASE_OUT/'PROTOCOL.json');bd={tuple(d['cards']):d for d in p['canonical_decks']}
    D,aliases=decks();A=p['alphabets']
    p.update(created_utc=F.utc(),seed=F.SEED,canonical_decks=D,raw_decks=aliases,
        extension='Exactly one extension after base exhaustion: initial ascending deck after 1..4 repetitions of in42/out42/in41/out41, using the exact old physical split conventions. All other rules, spelling orders, constants, spacings, offsets, steps, timings, frames, ranking and success rule unchanged.',
        extension_overlap='Exact normalized encoders removed against base: same canonical deck/cycle step/read spacing/phase/destination slope/intercept; c0-cut scale retained separately. Reset frames ignore that scale. No fitted keys.',
        source='Existing pure magician shuffle/power functions; no historical run invoked.')
    F.put(F.OUT/'PROTOCOL.json',p)
    F.put(F.OUT/'SCOPE.json',dict(created_utc=F.utc(),inputs=[F.pin(BASE_OUT/x) for x in ['PROTOCOL.json','MENU.json','EYES_SUMMARY.json','CONTROL_VERDICT.json']]+F.read(BASE_OUT/'SCOPE.json')['inputs'],
        owned=[str(F.OUT.relative_to(F.ROOT)),'scripts/anchor_site_literal_extension_20261027.py'],
        stage_seconds=3300,extension_count=1,eye='Previously exposed base sweep, not heldout',
        source_inputs='Same two exact main-checkout public corpus paths; no new downloads/install or other external reads.',
        restrictions='All original owner scope, awake cap, worker, input, artifact and no-posting restrictions continue.'))
    counts=Counter();groups=[];handles=[(F.GEN/f'menu_{i}.bin').open('xb') for i in range(4)];idx=0
    try:
        for deck in D:
            base=bd.get(tuple(deck['cards']))
            scans=sorted({r['g']*s%83 for r in deck['members'] for s in F.STEPS})
            for d in range(1,83):
                for s in scans:
                    vv=F.variants(deck,d,s);counts['before_base_frame_pairs']+=sum(r[-1].bit_count() for r in vv)
                    if base:
                        old=F.variants(base,d,s)
                        common={(h,a,b) for h,a,b,g,mask in old if mask&3}
                        cut={(h,a,b,g) for h,a,b,g,mask in old if mask&4}
                        keep=[]
                        for h,a,b,g,mask in vv:
                            if (h,a,b) in common:mask&=4
                            if (h,a,b,g) in cut:mask&=3
                            if mask:keep.append((h,a,b,g,mask))
                        vv=keep
                    if not vv:continue
                    fh=handles[idx%4];fh.write(struct.pack('<4i',deck['id'],d,s,len(vv)))
                    fh.write(bytes(x for row in vv for x in row))
                    counts['canonical_geometry']+=len(vv)
                    counts['geometry_frame_pairs']+=sum(r[-1].bit_count() for r in vv)
                    groups.append(dict(group=idx,deck=deck['id'],d=d,s=s,count=len(vv),shard=idx%4));idx+=1
            F.clock(f'Extension deck class {deck["id"]} checkpoint')
    finally:
        for h in handles:h.close()
    names=sum(map(len,A.values()));nominal=16*82*83*6*33*3*3*names
    before=counts['before_base_frame_pairs']*names;new=counts['geometry_frame_pairs']*names
    F.put(F.GEN/'GROUPS.json',groups)
    F.put(F.OUT/'MENU.json',dict(created_utc=F.utc(),raw_decks=16,deck_classes=len(D),
        nominal_named_settings=nominal,canonical_before_base_subtraction=before,
        internal_aliases_skipped=nominal-before,exact_base_named_settings_skipped=before-new,
        canonical_named_settings=new,canonical_geometry=counts['canonical_geometry'],
        geometry_frame_pairs=counts['geometry_frame_pairs'],numeric_settings=counts['geometry_frame_pairs']*2,
        groups=idx,naming_orders={l:len(v) for l,v in A.items()},files=[F.pin(F.GEN/f'menu_{i}.bin') for i in range(4)]))
    F.put(F.OUT/'FREEZE.json',dict(created_utc=F.utc(),files=[F.pin(F.OUT/x) for x in ['PROTOCOL.json','MENU.json']]+[
        F.pin(F.ROOT/'scripts'/x) for x in ['anchor_site_literal_20261027.py','anchor_site_literal_20261027.cpp','anchor_site_literal_extension_20261027.py']],
        eye_extension_run=False,checkpoint=F.clock('Single extension frozen before its fresh plants and sweep')))

def audit():
    import anchor_site_literal_audit_20261027 as A
    A.run()

def plants():
    F.clock('Before fresh extension plants from retained literal settings');F.wake()
    rng=F.random.Random(F.SEED);p=F.read(F.OUT/'PROTOCOL.json')
    bd={tuple(d['cards']):d for d in F.read(BASE_OUT/'PROTOCOL.json')['canonical_decks']}
    corpora={};sources=[]
    for lang in F.BASE:
        path=F.MAIN/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'
        obj=F.read(path);raw=obj['text']
        corpora[lang]=raw if isinstance(raw,str) else ''.join(obj['alphabet'][i] for i in raw)
        sources.append(F.pin(path))
    F.put(F.GEN/'MODELS.json',F.read(BASE_GEN/'MODELS.json'))
    F.put(F.OUT/'SOURCES.json',dict(corpora=sources,train='Unchanged base first200000-character model reused; fresh source windows index>=300000',model=F.pin(F.GEN/'MODELS.json')))
    cases=[];answers=[];discarded=0
    for i in range(8):
        lang='en' if i%2==0 else 'fi'
        while True:
            deck=rng.choice(p['canonical_decks']);mem=rng.choice(deck['members'])
            d=rng.randrange(1,83);o=rng.randrange(83);s=rng.choice(F.STEPS);mode=rng.randrange(3);frame=rng.randrange(3)
            dest=rng.choice(F.destinations(d));an=rng.choice(p['alphabets'][lang])
            g,t=mem['g'],mem['t'];dc=g*d%83;sc=g*s%83;h=s if mode==2 else 0;zs=s if mode else 0
            phase=(g*(h-o)-t)%83;aa=g*dest[0]%83;bb=g*(dest[1]+zs-o)%83
            base=bd.get(tuple(deck['cards']));old=F.variants(base,dc,sc) if base else []
            overlap=any((phase,aa,bb)==(v[0],v[1],v[2]) and
                        ((frame!=2 and v[4]&3) or (frame==2 and g==v[3] and v[4]&4)) for v in old)
            if not overlap:break
            discarded+=1
        start=rng.randrange(300000,len(corpora[lang])-1100);text=corpora[lang][start:start+1027];marker=rng.randrange(83)
        key=dict(deck=mem['cards'],d=d,o=o,step=s,mode=mode,a=dest[0]%83,b=dest[1]%83,frame=frame,chars=an['chars'])
        wire=F.physical_encrypt(key,text,marker)
        cases.append(dict(name=f'plant{i+1}_{lang}',values=wire))
        answers.append(dict(name=cases[-1]['name'],lang=lang,key=key,text=text,corpus_offset=start,literal_deck=mem['name'],alphabet=an))
    F.put(F.GEN/'PLANTS.json',cases);F.put(F.GEN/'PLANT_ANSWERS.json',answers)
    F.put(F.OUT/'PLANT_GENERATION.json',dict(seed=F.SEED,count=8,characters=8216,
        rejected_base_overlap_draws=discarded,selection='Rejection only by exact declared base-overlap predicate, before any text is drawn or encoded. No recovery-result selection.',
        packets=F.pin(F.GEN/'PLANTS.json'),answers=F.pin(F.GEN/'PLANT_ANSWERS.json'),no_blinding_claim=True,
        checkpoint=F.clock('Eight extension plants encoded before their sweep')))
    F.write_native_input(cases,'controls')

if __name__=='__main__':
    action=sys.argv[1]
    if action=='prepare':prepare()
    elif action=='build':F.build()
    elif action=='audit':audit()
    elif action=='plants':plants()
    elif action in ['controls','eyes']:F.run(action)
    elif action.startswith('analyze-'):F.analyze(action[8:])
    elif action=='manifest':F.manifest()
    else:raise ValueError(action)
