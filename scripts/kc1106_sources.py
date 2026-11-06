"""Pinned public prose and literal 1084-law nulls; all writes task-local."""
from kc1106_model import *
import ctypes
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/pd1086_source.py',{'base_source','source_join','measures','facts','build_detectors'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
def structural(ct):
    f=collections.Counter(sum(ct,[]));n=sum(map(len,ct))
    return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),labels=len(f),pearson=sum((f[i]-n/83)**2/(n/83) for i in range(83)))
def legacy():
    ns=dict(globals());tree=ast.parse((ROOT/'scripts/pd1086_models.py').read_text())
    nodes=[z for z in tree.body if isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MENU' for t in z.targets)]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'legacy1086menu','exec'),ns)
    defs(ROOT/'scripts/pd1086_models.py',{'recipe','classes'},ns);return ns
def replay1086():
    clock('stage1_fixed_parity_replay_before');build_detectors();corpora={};books=read(ROOT/'results/paritydeck_1086_20261105/development_SOURCE1086.json')['books']
    for b in books:
        p=ROOT/b['normalized']['path']
        if p.exists():
            assert sha(p)==b['normalized']['sha256'];corpora[b['book']]=p.read_text();continue
        target=G/f"books/replay_PG{b['book']}.raw.txt"
        if not target.exists():
            with urllib.request.urlopen(b['url'],timeout=30) as response:target.write_bytes(response.read())
        assert sha(target)==b['raw']['sha256'],('Pinned public source changed',b['book'])
        raw=target.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
        body=unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip()
        dest=G/f"books/replay_A27_{b['book']}.txt";dest.write_text(norm);assert sha(dest)==b['normalized']['sha256'];corpora[b['book']]=norm
    ns=legacy();rows=[]
    for r in read(ROOT/'results/paritydeck_1086_20261105/PROPOSALS1086.json')['rows']:
        m=ns['recipe'](r['recipe']);passes=0;cases=[]
        for i,c in enumerate(r['cases']):
            seed=c['seed'];h=ns['classes'](m,seed);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
            try:pt,prov,copies=source_join(m,seed,corpora[c['book']],h)
            except RuntimeError as e:
                assert c.get('error')==str(e);cases.append(dict(seed=seed,source_failure_replayed=True,error=str(e)));continue
            ct=encode(m,pt,sig,h);ms,hits=measures(ct,copies);checks=facts(ms)
            assert checks==c['checks'] and ms==c['metrics']
            dest=G/f"controls/legacy_{m['name']}{i}.json"
            write(dest,dict(recipe=m,seed=seed,book=c['book'],classmap=h,naming=sig,plaintext=pt,provenance=prov,copies=copies,ciphertext=ct,hits=hits))
            assert sha(dest)==c['artifact']['sha256']
            if m['name'] in NAMES:assert literal_encode(recipe(m['name']),pt,sig,[a%2 for a in range(27)])==ct
            passes+=all(checks.values());cases.append(dict(seed=seed,exact_hash_match=True,artifact=pin(dest)))
        assert passes==r['passes'];rows.append(dict(recipe=r['recipe'],passes=passes,committed_passes=r['passes'],cases=cases))
    write(R/'FIXED_PARITY1086_REPLAY1106.json',dict(status='PASS',rows=rows,books=[b['book'] for b in books],scope='Every development source, key, ciphertext, admission metric and artifact hash reproduced, including dropped recipes and frozen source failures. Historical sources exposed, no gate/freshness credit. No rerun or regrading of historical capped solvers.'))
    return rows
def fresh_sources(slot=0,count=2):
    path=R/f'SOURCES1106_slot{slot}.json'
    if path.exists() and len(read(path)['books'])>=count:return read(path)['books']
    res=read(R/'RESERVATIONS1106.json');foreign=read(G/'foreign_union1106.json');old=set(foreign['hashes']);selected=[];rejected=[]
    for bid in res['reserved_ids'][slot*40:(slot+1)*40]:
        try:
            b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Prior source collision';selected.append(b)
        except Exception as e:rejected.append(dict(book=bid,error=str(e)))
        write(path,dict(before_plants=True,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected,slot=slot))
        if len(selected)==count:break
    assert len(selected)==count,'Frozen40publicbook candidates exhausted'
    res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in selected});write(R/'RESERVATIONS1106.json',res)
    return selected
