"""Any repeated turn value for each keyword letter, every phase."""
from collections import Counter,defaultdict
import itertools
import random
from common import *

native=C.CDLL(str(TMP/'patterns.so'))
native.pattern.argtypes=[I,I,V,V,I,I,I,V,V,V,I,V,I,C.c_double]
native.pattern.restype=I


def canonical(seq):
    order=list(dict.fromkeys(seq))
    return bytes(order.index(x) for x in seq)


def groups():
    g=defaultdict(list)
    for word in WORDS:
        for ph in range(len(word)):
            g[canonical((word*16)[ph:ph+64])].append([word,ph])
    g[bytes(i%8 for i in range(64))].append(['period8',0])
    return g


def evaluate(src,idx,ys,cl,n,A,cpu):
    # Put the most populated classes first (only the check order changes).
    freq=Counter(cl)
    priorities=sorted(freq,key=lambda x:(-freq[x],x))
    classes=bytes(priorities.index(x) for x in cl)
    assert canonical(classes)==canonical(cl)
    codes=[]
    for alt in (0,1):
        stat=(C.c_uint64*10)()
        start=time.process_time()
        rc=native.pattern(n,A,src,idx.buffer_info()[0],len(idx),len(cl),len(freq),classes,
                          *ys,alt,stat,2000000,1500-cpu[alt])
        cpu[alt]+=time.process_time()-start
        if rc!=0:raise TimeoutError(rc)
        codes.append(list(stat))
    assert codes[0]==codes[1]
    s=codes[0]
    return dict(local=s[:2],candidates=s[4],counts=s[5:8],equal=s[9],check=s[8])


def controls():
    rng=random.Random(742);result=Counter()
    for _ in range(300):
        n=rng.randrange(3,8);A=3;L=rng.randrange(4,11)
        cl=canonical([rng.randrange(4) for i in range(L)])
        src=bytes(rng.randrange(A) for _ in range(3*L))
        idx=array.array('i',[0,L,2*L])
        ys=[bytes(rng.randrange(n) for _ in range(L)) for _ in range(2)]
        stats=evaluate(src,idx,ys,cl,n,A,[0.,0.])
        sat=joint=0
        for i,j in itertools.product(idx,repeat=2):
            events=[]
            for pos,y in zip((i,j),ys):
                for t,z in enumerate(y):
                    events.append((cl[t],(z+(src[pos+t-1] if t else 0))%n,src[pos+t]))
            owners={}
            if any(owners.setdefault((c,b),x)!=x for c,b,x in events):continue
            joint+=1
            for tail in itertools.product(range(n),repeat=max(cl)):
                shifts=(0,)+tail
                book={}
                if all(book.setdefault((b+shifts[c])%n,x)==x for c,b,x in events):
                    sat+=1;break
        assert stats['candidates']==joint and stats['counts'][2]>=sat
        result['tiny']+=9;result['tiny_legal']+=sat;result['tiny_unresolved']+=stats['counts'][2]
    for st in settings():
        if st.sel!='key':continue
        src,starts,_=source(st.lang)
        idx=array.array('i',[rng.choice(starts),rng.choice(starts)])
        book=list(st.book);rng.shuffle(book)
        ph=rng.randrange(len(st.word))
        cl=canonical((st.word*16)[ph:ph+64])
        turn=[rng.randrange(82) for _ in range(max(cl)+1)]
        turn[-1]=turn[0]
        ys=[]
        for i in idx:
            y=[];prev=0;prior=st.initial_prev();gs=[]
            for t,x in enumerate(src[i:i+64]):
                a=prev+turn[cl[t]]
                y.append(rng.choice([z for z in range(82) if book[(a+z)%82]==st.alpha[x]]))
                prev=x
                prior=[v for v in st.B if v!=prior][y[-1]]
                gs.append(prior)
            assert packet(st,gs).y==bytes(y)
            ys.append(bytes(y))
        assert evaluate(src,idx,ys,cl,82,len(st.alpha),[0.,0.])['counts'][2]
        result['plants']+=1
    return result


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    ref=json.loads((OUT/'period.json').read_text())['cells']
    wires,_=inputs()
    cases=groups()
    rows=[];cpu=[0.,0.]
    for st in settings():
        if st.sel!='key' or st.word!=WORDS[0]:continue
        src,idx,_=source(st.lang)
        gs=[w[st.start:st.start+64] for w in wires]
        ys=[packet(st,g).y for g in gs]
        assert ys==[packet(st,g,True).y for g in gs]
        for j,(key,aliases) in enumerate(cases.items()):
            v=evaluate(src,idx,ys,key,82,len(st.alpha),cpu)
            if aliases[0][0]=='NOITA':
                h=next(r for r in ref if r['period']==5 and r['frame']==st.start and r['lang']==W.LANGS[st.lang] and r['deck']==st.deck)
                assert all(h[x]==v[x] for x in ('counts','candidates','local','equal'))
            rows.append(dict(lang=W.LANGS[st.lang],deck=st.deck,frame=st.start,group=j,**v))
        print(len(rows),cpu,rows[-1]['counts'],flush=True)
    save('patterns.json',dict(cpu=cpu,controls=ctrl,groups=list(cases.values()),cells=rows))


if __name__=='__main__':main()
