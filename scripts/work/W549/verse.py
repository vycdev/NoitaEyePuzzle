"""K verse-only window bounds for a fixed pair permutation, independent per panel."""
from collections import Counter,defaultdict
import itertools
from native import compile_helper
import re
import subprocess
import time
import unicodedata
import audit
from support import P
import trial

BOOKS=[('english_pg5186',r'RUNE [IVXL]+\.',2,'EPILOGUE'),
       ('finnish_pg7000',r' +\S+ runo',1,'*** END OF THE PROJECT GUTENBERG EBOOK')]


def verse(book):
    # Boundaries per W546/verse.py. Preserve spaces for the second and third views.
    title,pattern,skip,stop=BOOKS[book]
    file=trial.ROOT/f'data/reference_texts/kalevala_{title}.txt'
    lines=unicodedata.normalize('NFC',file.read_text()).splitlines()
    ix=[i for i,t in enumerate(lines) if re.fullmatch(pattern,t)]
    assert len(ix)==50
    ix.append(next(i for i,t in enumerate(lines) if i>ix[-1] and t.startswith(stop)))
    assert ix[-1]+1==(25295,23209)[book]
    for i,j in zip(ix,ix[1:]):
        if skip==2:
            assert lines[i+1].isupper()
        text=' '.join(s for s in lines[i+skip:j] if s!='BOOK II').upper()
        text=text.translate(str.maketrans('ÈÉ‘’“”–—', 'EE\'\'""--'))
        assert {c for c in text if c.isalpha()}<=set(trial.HEAD)
        words=re.sub('[^A-ZÅÄÖ]+',' ',text).strip()
        marks=' '.join(''.join(c if c in P[1] else ' ' for c in text).split())
        yield words.replace(' ',''),words,marks


def blocks(row):
    return [83*x+y for x,y in zip(row[::2],row[1::2])]


def classes(seq):
    ids={}
    return [ids.setdefault(x,len(ids)) for x in seq]


def bound(x,y):
    def loss(a,b):
        groups=defaultdict(Counter)
        for u,v in zip(a,b):
            groups[u][v]+=1
        return len(a)-sum(max(t.values()) for t in groups.values())
    return max(loss(x,y),loss(y,x))


def qualify():
    count=0
    for n in range(1,6):
        patterns={tuple(classes(y)) for y in itertools.product(range(3),repeat=n)}
        for x,y in itertools.product(patterns,repeat=2):
            required=bound(x,y)
            exact=n
            for kept in itertools.product((0,1),repeat=n):
                if classes(itertools.compress(x,kept))==classes(itertools.compress(y,kept)):
                    exact=min(exact,n-sum(kept))
            assert 0<=required<=exact and (required==0)==(exact==0)
            count+=1
    maps,_=audit.transforms()
    plants=0
    for table in maps.values():
        for book in range(2):
            for text in next(verse(book)):
                row=bytes(trial.ABC.index(c) for c in text[:135])
                cipher=b''.join(table[row[j:j+2]] for j in range(0,len(row),2))
                assert bound(blocks(row),blocks(cipher))==0
                assert classes(blocks(row))==classes(blocks(cipher))
                plants+=1
    return count,plants


def matches(tapes,targets,store=None):
    # One bit per source position at distance d since the previous pair
    # of this kind on the same parity. A first occurrence may point outside.
    longest=max(len(x) for x in targets)
    out=[0]*len(targets)
    for tape in tapes:
        width=(len(tape)+7)//8
        events=[bytearray(width) for _ in range(longest)]
        last=[{},{}]
        for j,x in enumerate(tape[:-1]):
            d=(j-last[j%2].get(x,-2*longest))//2
            if d<longest:
                events[d][j//8]|=1<<(j%8)
            last[j%2][x]=j
        prev=[int.from_bytes(t,'little') for t in events]
        forbidden=[0]
        for i in range(1,longest):
            forbidden.append(forbidden[-1]|prev[i])
        for h,target in enumerate(targets):
            # target includes the unpaired site for the length constraint.
            valid=(1<<(len(tape)-len(target)+1))-1
            where={}
            for i,t in enumerate(blocks(target)):
                if t in where:
                    valid&=prev[i-where[t]]>>(2*i)
                else:
                    valid&=~(forbidden[i]>>(2*i))
                where[t]=i
            out[h]+=bin(valid).count('1')
            if store is not None:
                while valid:
                    pos=(valid&-valid).bit_length()-1
                    store[h].append(tuple(tape[pos:pos+len(target)-1:2]))
                    valid&=valid-1
    return out


def replay_min(tapes,target):
    # Independent sliding multiplicity histogram. Registered targets have
    # at most one class of size two and no larger class.
    want=blocks(target)
    m=len(want)
    repeat=[(i,j) for i in range(m) for j in range(i) if want[i]==want[j]]
    assert len(repeat)<=1
    dist=[0]*(m+1)
    best=m+1
    for tape in tapes:
        for parity in (0,1):
            pairs=tape[parity:-1:2]
            if len(pairs)<m:
                continue
            counts=Counter(pairs[:m])
            distinct=len(counts)
            for i in range((len(tape)-len(target)-parity)//2+1):
                if i:
                    x=pairs[i-1]
                    counts[x]-=1
                    distinct-=counts[x]==0
                    y=pairs[i+m-1]
                    distinct+=counts[y]==0
                    counts[y]+=1
                loss=m-distinct
                if repeat:
                    a,b=repeat[0]
                    if pairs[i+a]==pairs[i+b]:
                        loss-=1
                    else:
                        loss=max(1,loss)
                dist[loss]+=1
                if loss<best:
                    assert bound(want,pairs[i:i+m])==loss
                    best=loss
    return dist


def main():
    start=time.perf_counter()
    target = compile_helper('verse')
    tiny,plants=qualify()
    inputs=[r[2+cut:] for cut in (0,24) for r in audit.carriers()]
    result=dict(tiny=tiny,plants=plants,lengths=list(map(len,inputs)),
                distinct=[len(set(blocks(r))) for r in inputs])
    groups={}
    stream=[]
    for i,lang in enumerate(('EN','FI')):
        for mode,verses in zip(('letters','space','marks'),zip(*verse(i))):
            tapes=[]
            for text in verses:
                values=[trial.ABC.index(c) for c in text]
                tape=[83*x+y for x,y in zip(values,values[1:])]+[-1]
                tapes.append(tape)
                stream.append(' '.join(map(str,[len(tape)]+tape)))
            groups[lang+'_'+mode]=tapes
            for r in inputs:
                stream.append(' '.join(map(str,[len(r)]+classes(blocks(r)))))
    lines=iter(subprocess.check_output([str(target)],input='\n'.join(stream)+'\n',text=True).splitlines())
    for name,tapes in groups.items():
        exact=matches(tapes,inputs)
        rows=[]
        for j,row in enumerate(inputs):
            n,*freq=map(int,next(lines).split())
            assert sum(freq)==n==sum(len(t)-len(row)+1 for t in tapes)
            assert freq[0]==exact[j] and freq==replay_min(tapes,row)
            rows.append(dict(windows=n,matches=exact[j],minimum=next(k for k,v in enumerate(freq) if v),
                             histogram={k:v for k,v in enumerate(freq) if v}))
        result[name]=rows
        print(name,sum(r['windows'] for r in rows),exact,[r['minimum'] for r in rows],flush=True)
    assert next(lines,None) is None
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'verse.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
