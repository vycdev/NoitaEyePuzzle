"""Independent raw verse, draw, phrase counts and least-squares replay."""
import hashlib
import json
import random
import re
import unicodedata
from time import perf_counter
from pathlib import Path
import numpy as np

OUT = Path('results/work/W507')
SEED = 20261203507


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def independent(lang):
    file = 'english_pg5186' if lang=='EN' else 'finnish_pg7000'
    s = Path('data/reference_texts/kalevala_'+file+'.txt').read_text(encoding='utf-8-sig')
    s = unicodedata.normalize('NFC',s)
    if lang=='EN':
        parts = re.split(r'^RUNE [IVXL]+\.\n[^\n]*\n',s[:s.index('\nEPILOGUE')],flags=re.M)
        alpha = '[^A-Z]'
    else:
        parts = re.split(r'^ +[^\W\d_]+ runo *\n',s[:s.index('*** END')],flags=re.M)
        alpha = '[^A-ZÄÅÖ]'
    assert len(parts)==51
    return {i:re.sub(alpha,'',parts[i].upper().replace('BOOK II','')) for i in range(17,51)}


def count(w):
    seen = set()
    a = 0
    for end in range(1,len(w)+1):
        if w[a:end] not in seen:
            seen.add(w[a:end])
            a = end
    partial = int(a<len(w))
    size = len(seen)+partial
    return [5*size+sum(max(0,size-2**j)
                       for j in range(size.bit_length())),size,partial]


def audit(lang,rng):
    data = read(lang)
    book = independent(lang)
    assert list(map(len,book.values()))==data['rune_lengths']
    reg = json.loads(Path('results/work/W424/registration.json').read_text())
    lengths = reg['body_lengths']
    depths = np.zeros((9,9),int)
    for (i,t),(j,u) in reg['aligned']:
        assert t==u
        group = set(np.flatnonzero(depths[i]>t))|{i,j}|set(np.flatnonzero(depths[j]>t))
        for a in group:
            for b in group:
                if a!=b:
                    depths[a,b]=max(depths[a,b],t+1)
    assert all(depths[i,j]==d for i,j,d in reg['pair_depths'])
    def project(prior,w):
        i = len(prior)
        if i==0:
            return w
        donor = np.argmax(depths[i,:i])
        d = depths[i,donor]
        v = prior[donor][:d]+w
        if all(v[depths[i,j]]!=u[depths[i,j]] for j,u in enumerate(prior)):
            return v
    result = []
    for params,expected in zip(data['offsets_tries_hash'],data['counts']):
        offsets,trials,digest = params
        rows = []
        used = set()
        for i,(n,(r,start,tries)) in enumerate(zip(lengths,offsets)):
            cum = np.cumsum([len(x)-n+1 for x in book.values()])
            d = max(depths[i,:i],default=0)
            for attempt in range(1,tries+1):
                k = rng.randrange(int(cum[-1]))
                j = np.searchsorted(cum,k,side='right')
                loc = k-int(cum[j-1]) if j else k
                span = {(j+17,l) for l in range(loc,loc+n)}
                v = project(rows,book[j+17][loc+d:loc+n])
                if v and not used.intersection(span):
                    assert (r,start,tries)==(j+17,loc,attempt)
                    used.update(span)
                    rows.append(v)
                    break
            assert len(rows)==i+1
        for trial in range(1,trials+1):
            null = []
            for i,w in enumerate(rows):
                rest = list(w[max(depths[i,:i],default=0):])
                rng.shuffle(rest)
                v = project(null,''.join(rest))
                if not v:
                    break
                null.append(v)
            assert (len(null)==9)==(trial==trials)
        assert hashlib.sha256('|'.join(rows+null).encode()).hexdigest()==digest
        c = [[[count(w[:n]) for n in (16,24,32,48,64,80,96)] for w in arm] for arm in [rows,null]]
        assert c==expected
        result.append(c)
    return np.array(result)[:,:,:,:,0]


def verify(data,idx,tag):
    n = np.array([16.,24,32,48,64,80,96])
    report = read('summary')[tag]
    base = read(tag)
    h = np.linspace(0,5,101)
    b = np.linspace(.01,1,100)
    scale = np.exp(-np.outer(b,np.log(n)))
    unit = scale/np.linalg.norm(scale[:,:5],axis=1)[:,None]
    pairs = np.column_stack((data[::2,:,:5].sum(axis=1),data[1::2,:,5:].sum(axis=1)))
    counts = np.vstack(([1]*24,[np.bincount(j,minlength=24) for j in idx]))
    y = (counts@pairs)/(24*9*n)
    errors,tests,exps = [],[],[]
    for rate in h:
        target = y-rate
        mag = np.clip(target[:,:5]@unit[:,:5].T,0,None)
        rss = sum((mag*unit[:,i]-target[:,i,None])**2 for i in range(5))
        pick = (rss<=rss.min(axis=1)[:,None]+1.e-12).argmax(axis=1)
        errors.append(rss[np.arange(len(y)),pick])
        tests.append(np.linalg.norm(mag[np.arange(len(y)),pick,None]*unit[pick,5:]-target[:,5:],axis=1)/np.sqrt(2))
        exps.append(b[pick])
    train,test,beta = map(lambda z:np.array(z).T,[errors,tests,exps])
    for key,v in zip(('train','test','b'),(train,test,beta)):
        np.testing.assert_allclose(base[key],v[0],rtol=0,atol=1.e-12)
    for name,obj in [('train',train),('held',test),('zero',np.zeros_like(train))]:
        j = (obj<=obj.min(axis=1)[:,None]+1.e-12).argmax(axis=1)
        vals = beta[np.arange(len(y)),j]
        assert [int(sum(t[1:]==k)) for t,k in [(j,0),(j,100),(vals,.01),(vals,1.)]]==report[name+'_fit']['bounds'][:4]
        assert abs(h[j[0]]-report[name+'_fit']['h'])<1e-12
    ok = test<=test.min(axis=1)[:,None]+.05
    widths = [np.ptp(np.flatnonzero(row)) for row in ok]
    assert sum(w>=20 for w in widths[1:])==report['success']
    assert ok[1:,0].sum()==report['zero']
    assert ok[0].sum()==report['accepted']
    print(tag,'pass',min(widths[1:])/20)


if __name__=='__main__':
    start = perf_counter()
    rng = random.Random(SEED)
    gen = np.random.Generator(np.random.PCG64(SEED))
    for lang in ('EN','FI'):
        c = audit(lang,rng)
        idx = gen.choice(24,(1999,24))
        for arm,name in enumerate(('verse','shuffle')):
            verify(c[:,arm],idx,lang+'_'+name)
    print(perf_counter()-start)
