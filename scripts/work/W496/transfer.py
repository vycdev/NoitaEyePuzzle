"""Cross sources with keys. Contrast fixed coordinates with supplied endpoints."""
from replay import evaluate, np, OUT, t, perf_counter, Random, combinations, Counter
from curve import reps
from study import packet
from functools import lru_cache
import sys
w=t.w
LENGTHS,TRIE,DEPTHS,_=w.load_inputs()
RUNES=w.book_runes('XLVIII')[24:]
ORDER=t.load(OUT/'curve_train.json')['order']
EARLY=sorted(reps(),key=lambda i:(i%25,i//25))[:6]
LATE=sorted(reps(),key=lambda i:(-(i%25),i//25))[:6]


def words(i,p):
    rng=Random(w.seed(p,0))
    text=RUNES[i][1]
    result=[]
    for a,width in enumerate(LENGTHS):
        d=max((DEPTHS[b,a] for b in range(a)),default=0)
        head=next((result[b][:d] for b in range(a) if DEPTHS[b,a]==d),'')
        for _ in range(10000):
            k=rng.randrange(len(text)-width+1)
            word=head+text[k+d:k+width]
            if all(w.common_prefix(word,x)==DEPTHS[b,a] for b,x in enumerate(result)):
                result.append(word)
                break
        else:
            raise ValueError('source cap')
    return result


def make(i,source,key,audit):
    texts=words(i,source)
    base,reset,bank,heads,rs=w.key_for(key)
    lookup=dict(zip(w.LETTERS,bank))
    wires=[w.emit_physical(base,reset,[r]+[lookup[c] for c in word[:25]])
           for r,word in zip(rs,texts)]
    assert [row[0] for row in wires]==heads
    p=dict(menu=[base],reset=reset,wires=wires,depths=[(*ij,d) for ij,d in DEPTHS.items()])
    keydata=dict(bank=bank,words=texts,index=0,heads=rs)
    st,src,rows=evaluate(p,keydata,audit)
    return st,src,rows


def kills(src,rows,s):
    # Compare each occurrence with its first, then all firsts with one another.
    first={}
    bad=np.zeros(len(rows),bool)
    for i in s:
        if src[i] in first:
            bad |= rows[:,i]!=rows[:,first[src[i]]]
        else:
            for j in first.values():
                bad |= rows[:,i]==rows[:,j]
            first[src[i]]=i
    return int(bad.sum())


def cross():
    train=t.load(OUT/'train.json')
    records=[]
    for i in range(12):
        old=48200+i
        assert packet(i)[1]['words']==words(i,old)
        for j in range(20):
            new=496100+20*i+j
            for srcid in (old,new):
                for key in (old,new):
                    if srcid==key==old and j:
                        continue
                    st,src,rows=make(i,srcid,key,j==0)
                    k=kills(src,rows,ORDER[:12])
                    if srcid==key==old:
                        r=train['records'][i]
                        assert k==r['kills'] and len(rows)==r['D'] and st==Counter(r['stages'])
                    records.append([i,j,int(srcid!=old),int(key!=old),len(rows),k,
                                    kills(src,rows,ORDER[:49])])
        print(RUNES[i][0],flush=True)
    return dict(columns='rune repeat new_source new_key D k12 k49'.split(),records=records)


def intervals(src):
    letters={}
    for i,c in enumerate(src):
        letters.setdefault(c,{}).setdefault(i%25,i)
    spans=[tuple(by_clock[k] for k in sorted(by_clock))
           for by_clock in letters.values() if len(by_clock)>1]
    return sorted(spans,key=lambda a: (a[0]%25-a[-1]%25,sorted((a[0],a[-1]))))


def adaptive():
    r1,r2=Random(4963),Random(4964)
    null1=np.zeros(999,dtype=int)
    null2=np.zeros(999,dtype=int)
    records=[]
    for i in range(12):
        for j in range(20):
            p=496500+20*i+j
            st,src,rows=make(12+i,p,p,j==0)
            spans=intervals(src)
            @lru_cache(None)
            def mismatch(a,b):
                assert src[a]==src[b]
                return int.from_bytes(np.packbits(rows[:,a]!=rows[:,b]),'big')
            prefix=[]
            bits=0
            for group in spans[:12]:
                bits|=mismatch(group[0],group[-1])
                prefix.append(bits.bit_count())
            prefix+=([bits.bit_count()]*(12-len(prefix)))
            k=min(6,len(spans))
            selected=[x for group in spans[:k] for x in (group[0],group[-1])]
            for idx in range(999):
                u=v=0
                for group in r1.sample(spans,k):
                    u|=mismatch(group[0],group[-1])
                for group in spans[:k]:
                    a,b=sorted(r2.sample(group,2))
                    v|=mismatch(a,b)
                null1[idx]+=u.bit_count()
                null2[idx]+=v.bit_count()
            records.append(dict(p=p,D=len(rows),groups=len(spans),eq=prefix,
                     all_relations=kills(src,rows,selected),fixed=kills(src,rows,ORDER[:12]),
                     larger=kills(src,rows,ORDER[:49]),extreme=kills(src,rows,EARLY+LATE),
                     full=st['legal'],pairs=selected))
        print(RUNES[12+i][0],flush=True)
    return dict(records=records,classes=null1.tolist(),clocks=null2.tolist(),extreme=EARLY+LATE)


if __name__=='__main__':
    start=perf_counter()
    name=sys.argv[1]
    d={'cross':cross,'adaptive':adaptive}[name]()
    t.save(OUT/(name+'.json'),dict(seconds=perf_counter()-start,**d))
