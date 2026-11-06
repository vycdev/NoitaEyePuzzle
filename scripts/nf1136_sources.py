"""Pinned public-prose plant builder and strict matched puzzle nulls."""
from nf1136_circuit import *
import urllib.request,unicodedata,shutil,ctypes
import numpy as np
ABC=ALPH
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/rj1130_sources.py',{'base_source','strict_null'},globals())

def prepare_language():
    for name in ['selector27.bin','lm27.npy','books/TRAIN11.txt','books/TRAIN84.txt']:
        shutil.copyfile(ROOT/'generated/rj1130'/name,G/name)
    assert sha(G/'selector27.bin')==TABLE_SHA
    assert sha(G/'lm27.npy')==read(ROOT/'results/free_select_1076_20261105/SCORER1076.json')['table']['sha256']
    write(R/'LANGUAGE1136.json',dict(files=[pin(G/name)for name in ['selector27.bin','lm27.npy','books/TRAIN11.txt','books/TRAIN84.txt']],SELECTOR1076=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),A27_v3=V3_SHA,selection='Complete sets only; highest summed frozen1076fivegram log likelihood, then lexicographically smallest flattened plaintext, mechanical setting and naming. Unseen-glyph permutations have identical text. No capped-set ranking.'))

def fresh_sources(count=2,phase='pilot'):
    res=read(R/'RESERVATIONS1136.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);chosen=[];rejected=[]
    pool=res['reserved_ids'][:80]if phase=='pilot'else res['reserved_ids'][80:]
    for bid in pool:
        clock('source_before',book=bid,phase=phase);assert bid not in inv['ids']
        try:
            b=fetch(bid)
            assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Prior source hash collision'
            chosen.append(b)
        except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
        write(R/f'{phase.upper()}_SOURCES1136.json',dict(books=chosen,used_ids=[b['book']for b in chosen],rejected=rejected,before_plants=True))
        if len(chosen)==count:break
    assert len(chosen)==count,'PUBLIC_SOURCE_PREFLIGHT_EXHAUSTED'
    res['used_ids']=sorted(set(res['used_ids'])|{b['book']for b in chosen});write(R/'RESERVATIONS1136.json',res);return chosen

def plant(case,seed,books):
    b=books[case%len(books)];corpus=(ROOT/b['normalized']['path']).read_text().strip()
    (pt,windows),copies=base_source(seed,corpus);k=case%4
    w=next(r['strong']['first49_plaintext']for r in read(ROOT/'results/rejoin93_1130_20261106/REJOIN1130.json')['rows']if r['model']=='STABLE_EXTRACT'and r['mechanical']==k)
    for j in [0,1]:pt[j][:49]=w[j]
    pt[2][:24]=pt[0][:24];pt[2][24]=next(a for a in range(27)if a not in [pt[0][24],pt[1][24]])
    for j in range(3,9):pt[j][:2]=pt[0][:2];pt[j][2]=next(a for a in range(27)if a!=pt[0][2])
    assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
    naming=list(range(83));random.Random(seed).shuffle(naming)
    ct=literal_encode('STABLE_EXTRACT',k,naming,pt)
    assert literal_decode('STABLE_EXTRACT',k,naming,ct)==pt
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    return dict(model='STABLE_EXTRACT',seed=seed,key=dict(mechanical=k,naming=naming),plaintext=pt,ciphertext=ct,book=b['book'],windows=windows,copies=copies,qualification='Natural-prose windows with inherited1054copy geometry, synthetic first49rejoin witness and disclosed opening repairs. Not unedited prose; no recovery credit from generation.')

_MODEL=None
def model():
    global _MODEL
    if _MODEL is None:
        texts=[(G/f'books/TRAIN{b}.txt').read_text()for b in [11,84]];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b)for s in texts for a,b in zip(s.split(),s.split()[1:]))
        _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(G/'lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
    return _MODEL
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())

def select(obj):
    if obj['status']!='COMPLETE':return dict(status='UNRESOLVED',selected=None)
    if not obj['keys']:return dict(status='EMPTY',selected=None)
    table=np.memmap(G/'selector27.bin',mode='r',dtype='<f8');offset=[0]+[sum(27**j for j in range(1,n))for n in range(1,6)]
    scored=[]
    for i,w in enumerate(obj['keys']):
        terms=[]
        for row in w['text']:
            for t in range(len(row)):
                n=min(t+1,5);ix=0
                for a in row[t-n+1:t+1]:ix=27*ix+a
                terms.append(float(table[offset[n]+ix]))
        scored.append((-math.fsum(terms),tuple(sum(w['text'],[])),w['mechanical'],tuple(w['naming']),i))
    top=min(scored);w=obj['keys'][top[-1]];v=features(w['text']);iv=independent_features(w['text']);assert all(abs(v[k]-iv[k])<1e-7 for k in v)
    return dict(status='SELECTED',index=top[-1],log_likelihood=-top[0],A27_v3=v,selected=w)
