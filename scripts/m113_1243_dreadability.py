"""Authenticated unchanged A27v3, explicitly report-only at reduced capacity."""
from m113_1243_dcommon import *
import numpy as np
import urllib.request
from functools import lru_cache
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    setup();old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    assert old['rule_sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    for r in old['training']:
        p=G/'books'/('TRAIN'+str(r['book'])+'.txt')
        if not p.exists():
            src=ROOT/'generated/m111_1233/books'/p.name
            if src.exists():shutil.copyfile(src,p)
            else:
                raw=urllib.request.urlopen(r['source'],timeout=25).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
                p.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
        assert pin(p)['sha256']==r['pin']['sha256']
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    txt=(G/'books/TRAIN11.txt').read_text();off=list(itertools.accumulate([0]+L))[:-1];pt=[[ABC.index(c)for c in txt[1000+o:1000+o+n]]for o,n in zip(off,L)]
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 and abs(a[k]-old['control'][k])<1e-7 for k in a)
    dump('A27_PIN1243',dict(utc=utc(),rule=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/'books'/('TRAIN'+str(r['book'])+'.txt'))for r in old['training']],control=a,independent=b,report_only=True))
def score(p):
    model();return features([p])
@lru_cache(None)
def source_pool(lang,index,role):
    from m113_1243_stage0 import paragraphs
    books=[b for b in read(R/'SOURCES1243.json')['books']if b['language']==lang and b['role']==role]
    b=books[index];raw=(ROOT/b['body']['path']).read_text()
    if b['book']=='PG:75732':
        mark=re.search(r'^[ \t]*LECTURES ON ROMAN HISTORY\.[ \t]*$',raw,re.M);assert mark,'ROMAN_HISTORY_BODY_MARKER';raw=raw[mark.end():]
    return b,paragraphs(raw)
def natural(lang,index,role,n,seed):
    b,p=source_pool(lang,index,role);p=[s for s in p if len(s)>=max(n+1,1100)]
    if role=='development':
        common=set('the and of to in that was were with which from had have for on this not by is as'.split())if lang=='EN'else set('ja etta han oli se ei kun mutta on niin oli olla ovat tai sitten kuin hanen'.split())
        p=[s for s in p if (lambda ws:sum(w in common for w in ws)/len(ws)>=(.10 if lang=='EN'else .05)and len(set(ws)&common)>=6)(s.split())]
        assert p,'NO_DEVELOPMENT_PROSE_PARAGRAPHS'

    rng=random.Random(str(seed)+':source');j=rng.randrange(len(p));off=rng.randrange(len(p[j])-n+1);s=p[j][off:off+n]
    return [ABC.index(c)for c in s],dict(book=b['book'],paragraph=j,offset=off,length=n,unchanged_after_normalization=True,paragraph_length=len(p[j]))
@lru_cache(None)
def dictionary():
    words=set(model()['counts'])
    for b in read(R/'SOURCES1243.json')['books']:
        if b['role']=='development':words.update(textnorm((ROOT/b['body']['path']).read_text()).split())
    return words
def lexical(p):
    """Fixed report-only word coverage, useful when full-size A27 misframes."""
    words=dictionary()
    ws=''.join(ABC[v]for v in p).split()[1:-1]
    n=sum(len(w)for w in ws);hit=sum(len(w)for w in ws if len(w)>=2 and w in words)
    return dict(known_character_fraction=hit/max(1,n),known_word_count=sum(len(w)>=2 and w in words for w in ws),word_count=len(ws),screen_readable=hit/max(1,n)>=.60 and sum(len(w)>=2 and w in words for w in ws)>=12,rule='Frozen .60 known-character coverage and at least12 known words, using only A27 public training plus development sources; report-only, manual full-text review remains authoritative. No held-back language table.')
def baseline():
    setup();clock('stage0b_start');prepare();rows=[]
    for j in range(20):
        lang=('EN','FI')[j%2];p,prov=natural(lang,(j//2)%2,'development',1027,1243009030000+j);rows.append(dict(case=j,language=lang,source=prov,A27=score(p)))
    dump('A27_FRAMING1243_BASELINE',dict(utc=utc(),natural_1027_n=20,accepted=sum(r['A27']['accepted_v3']for r in rows),rows=rows,generated_panel='Deferred until admission;20 fresh development passages per admitted design, same actual payload length and exact encode/decode; also measure20 legal random payloads per length. A27 is unchanged, no threshold fitting.',stage0b_seconds=clock('stage0b_baseline_complete')))
if __name__=='__main__':baseline()
