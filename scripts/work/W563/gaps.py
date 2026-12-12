"""Exact sensitivity to spelling and line joins, with reverse-path replay."""
from common import *
from collections import Counter
from itertools import product
from time import perf_counter
import struct

GAPS=c.CDLL(str(BULK/'gaps.dylib'))
RECORD=struct.Struct('=17i')


def encoded(lang):
    text=BOOKS[lang].read_text(encoding='utf-8-sig')
    if lang=='EN':
        chunks=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*\n[^\n]*\n',text.split('\nEPILOGUE\n')[0])[1:]
    else:
        chunks=re.split(r'(?m)^ +[A-ZÄÖ][a-zäö]+ runo[ \t]*\n',text.split('*** END OF')[0])[1:]
    assert len(chunks)==50
    result=[]
    for raw,run in zip(chunks,verse(lang)):
        raw=unicodedata.normalize('NFC',raw).upper()
        words=list(re.finditer('[A-ZÄÖÅÉÈ]+',raw))
        assert ' '.join(m.group() for m in words)==run
        codes=bytearray()
        for i,m in enumerate(words):
            if i:
                gap=raw[words[i-1].end():m.start()]
                assert gap
                codes.append(2 if '\n' in gap else 4 if re.search(r'\s',gap) else 1)
            codes.extend(bytes(len(m.group())))
        assert bytes(bool(v) for v in codes)==bytes(x==' ' for x in run)
        result.append(bytes(codes))
    return result


def search(x,y,allowed=3,cap=255):
    assert all(not a or not b for a,b in zip(x,x[1:]))
    ptr=c.c_void_p()
    def solve(backward):
        n=GAPS.search(x,len(x),y,len(y),allowed,cap,backward,c.byref(ptr))
        return sorted(RECORD.iter_unpack(c.string_at(ptr,n*RECORD.size)))
    paths=solve(False)
    assert paths==solve(True)
    return paths


def tiny():
    rng=Random(seed('tiny',0))
    total=0
    for _ in range(500):
        x=bytes(rng.choice([0,1,2,4]) if i%2 else 0 for i in range(13))
        y=bytes(rng.randrange(4) for _ in range(rng.randint(1,10)))
        allowed=rng.randrange(8)
        cap=rng.randrange(7)
        expected=[]
        for a in range(len(x)):
            for b in range(a+len(y),min(len(x),a+len(y)+cap)+1):
                candidates=[i for i in range(a+1,b-1) if x[i]&allowed]
                for bits in product(range(2),repeat=len(candidates)):
                    deleted={i for i,v in zip(candidates,bits) if v}
                    m=bytes(bool(x[i]) for i in range(a,b) if i not in deleted)
                    if len(m)!=len(y): continue
                    total+=1
                    ok,alt=explicit(y,m)
                    if ok:
                        expected.append((a,b,sum({x[i] for i in deleted}),len(deleted),int(alt),
                                         sum(1<<(i-a) for i in deleted),*([0]*11)))
        assert sorted(expected)==search(x,y,allowed,cap)
    return total


def summarize(rows):
    return dict(paths=len(rows),starts=len({(r,a) for r,a,*_ in rows}),
                alternate=sum(t[5] for t in rows),
                deleted=dict(sorted(Counter(t[4] for t in rows).items())),
                sha256=sha256(repr(rows).encode()).hexdigest())


def main():
    t=perf_counter()
    data=dict(tiny=tiny())
    _,packet,_=eyes()
    baseline=json.loads((OUT/'exact.json').read_text())['editions']
    for lang in BOOKS:
        runos=encoded(lang)
        data[lang]=dict(gaps=dict(Counter(b''.join(runos))))
        for panel,y in zip(PANELS,packet):
            rows=[(r,*p) for r,x in enumerate(runos,1) for p in search(x,y)]
            item={}
            for name,allow in [('base',0),('P',1),('L',2),('PL',3)]:
                item[name]=summarize([row for row in rows if row[3]&~allow==0])
            assert [item['base'][k] for k in ('paths','alternate')]==baseline[lang][panel]['counts']
            data[lang][panel]=item
            print(lang,panel,[v['paths'] for v in item.values()],item['PL']['alternate'],flush=True)
    data['seconds']=perf_counter()-t
    dump('gaps.json',data)


if __name__=='__main__': main()
