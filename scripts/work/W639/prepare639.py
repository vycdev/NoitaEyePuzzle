"""Generate compact integer word streams and controlled challenges."""
import hashlib, itertools, json, random, re, sys, unicodedata
from pathlib import Path
from time import perf_counter
sys.path.insert(0,'scripts/work/W532')
import prepare as prior

D=Path('generated/work_W639')
O=Path('results/work/W639')
V='AEIOUYÄÖÅ'
arms='IFif'
def parse(row):
    raw=Path(row['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==row['sha256']
    txt=unicodedata.normalize('NFC',raw.decode('utf-8-sig')).replace('\r','')
    eng=row['language']=='English'
    stop='THE END' if eng else '*** END OF'
    pat=r'^RUNE [IVXL]+\. *$' if eng else r'^ +\w+ runo *$'
    chunks=re.split(pat,txt,flags=re.M)[1:]
    chunks[-1]=chunks[-1].split(stop)[0]
    if eng:
        chunks[23]=chunks[23].split('BOOK II')[0]
        chunks=[c.strip().split('\n',1)[1] for c in chunks]
    words=[re.findall(r'[^\W\d_]+',c.upper()) for c in chunks]
    other=[]
    for line in txt.splitlines():
        s=line.strip()
        if not s: continue
        if (len(s.split())==2 and (s.startswith('RUNE ') and s.endswith('.') and
            set(s.split()[1])<=set('IVXL.') if eng else s.endswith(' runo'))):
            other.append([])
            title=eng
        elif other:
            if s.startswith(stop): break
            if title: title=False
            elif s!='BOOK II':
                other[-1].extend(''.join(c if c.isalpha() else ' ' for c in s.upper()).split())
    assert words==other and len(words)==50
    return words

def tokens(words,a):
    def pairs():
        for w in words:
            e=w[0 if a.upper()=='I' else -1]
            for c in w: yield (e in V if a.islower() else e,c)
    return [(x,i%2) for x,g in itertools.groupby(pairs()) for i,_ in enumerate(g)]

def challenge(lang,a,k,runs,head):
    g=random.Random(int.from_bytes(hashlib.sha256(f'W639|{lang}{a}|{k}'.encode()).digest(),'big'))
    n=prior.lens[k%9]
    for _ in range(50000):
        r=g.randrange(50)
        t,b=runs[r]
        j=[0,len(t)-n,g.randrange(len(t)-n+1)][min(k%6,2)]
        if k%6==2 and not (j in b and j+n in b): continue
        if k%6==3 and not t[j][1]: continue
        if k%6>=4 and (j in b or j+n in b): continue
        crop=t[j:j+n]
        keys=list(dict.fromkeys(crop))
        if len(keys)>83: continue
        mapping=dict(zip(keys,g.sample(range(83),len(keys))))
        y=list(map(mapping.get,crop))
        if not prior.legal(y,head): continue
        for p in g.sample(range(1,n),n-1):
            # Keep an earlier witness to ensure the first contradiction is at p.
            if k%2:
                if y[p] in y[:p]: continue
                choices=sorted(set(y[:p]))
            else:
                if y[p] not in y[:p]: continue
                choices=sorted(set(range(83))-set(y))
            g.shuffle(choices)
            for x in choices:
                z=y.copy()
                z[p]=x
                if prior.legal(z,head):
                    return [r,j,n,p,x,*y]
    raise ValueError((lang,a,k))

def main():
    start=perf_counter()
    chart,ys=prior.eyes()
    info={'names':prior.names,'lengths':prior.lens,'head':chart.index(66)}
    with (D/'inputs').open('w') as f:
        for y in ys: print(len(y),*y,file=f)
        for lang,plain in prior.books():
            row=next(r for r in json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())
                     if r['language'][:2].upper()==lang)
            book=parse(row)
            assert plain==[''.join(w) for w in book]
            abc=sorted(set(''.join(plain)))
            info[lang]=dict(letters=sum(map(len,plain)),words=sum(map(len,book)),alphabet=''.join(abc),sha=row['sha256'])
            print(lang,len(abc),*[int(c in V) for c in abc],file=f)
            for words in book:
                print(len(words),*(''.join(chr(65+abc.index(c)) for c in w) for w in words),file=f)
            for a in arms:
                runs=[(tokens(w,a),set(itertools.accumulate(map(len,w),initial=0))) for w in book]
                for k in range(24): print(*challenge(lang,a,k,runs,chart.index(66)),file=f)
    blob=(D/'inputs').read_bytes()
    info.update(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),seconds=perf_counter()-start)
    print(info)
    (O/'inputs.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__': main()
