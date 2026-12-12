"""Finite uniform and verse calculations, independent convolution and mask-DP checks."""
from collections import Counter
import json
import subprocess
import time
import math
from trial import ABC, OUT, MENU, M, data, verses
from verify import convert, rng


def kernel(weights, cache):
    if weights not in cache:
        h=[1]+[0]*82
        for a in weights:
            h=[sum(h[(i-a*x)%83] for x in range(30)) for i in range(83)]
        cache[weights]=h
    return cache[weights]


def theory(order,mode,cache):
    # Each equality is a zero of a single linear combination of independent ranks.
    first,mid,last=M[3,mode][0]
    pair=M[2,mode][0]
    def delta(a,b):
        return tuple(x-y for x,y in zip(a,b))
    tests=[delta(first,mid),delta(mid,last),delta(*pair)]
    tests+=[tuple(last+[-x for x in M[w,mode][0][0]]) for w in (1,2,3)]
    result=[]
    for weights in tests:
        h=kernel(weights,cache)
        total=0
        for t in range(210):
            offset=sum(a*ABC.index(order[j%3][(t+j//3)%len(order[j%3])]) for j,a in enumerate(weights))
            total+=h[-offset%83]
        result.append(total)
    return result


def census(s,config):
    # Independent closed forms. Detect an internal equality at the earlier
    # position of the pair and retain literal encodings for any tail.
    lengths=set(config)
    result={l:Counter() for l in lengths}
    for i in range(len(s)-min(lengths)+1):
        segment=s[i:i+max(lengths)]
        hits={l:0 for l in lengths if l<=len(segment)}
        for m,(tag,_,_) in enumerate(MENU):
            enc=convert(segment,tag,True)
            first=next((j for j in range(1,len(enc)) if enc[j]==enc[j-1]),len(enc))
            for l in hits:
                k=l-l%3
                if first<k:
                    continue
                if k<l:
                    # Re-evaluate the short final group without changing the key clock.
                    from verify import KEY
                    u=[ABC.index(ch)+ABC.index(KEY[c][(k//3)%len(KEY[c])])
                       for ch,c in zip(segment[k:l],tag)]
                    if len(u)==2 and tag[3]!='I':
                        u[1]=(u[1]+u[0])%83
                    if enc[k-1]==u[0] or len(set(u))<len(u):
                        continue
                hits[l]|=1<<m
        for l,value in hits.items():
            result[l][value]+=1
    return [result[l] for l in config]


def verify_counts(rows,counts,n,config):
    # Independent inclusion-exclusion. Each bit is one start, in histogram
    # order. Drop a subtree as soon as any panel has empty intersection.
    masks=[]
    den=1
    for hist,l in zip(rows,config):
        size=n-l+1
        assert sum(hist.values())==size
        den*=size
        col=[0]*18
        pos=0
        for value,f in hist.items():
            span=((1<<f)-1)<<pos
            pos+=f
            while value:
                bit=value&-value
                col[bit.bit_length()-1]|=span
                value-=bit
        masks.append(col)
    columns=list(zip(*masks))
    table=bytes(bin(j).count('1') for j in range(256))
    pop=getattr(int,'bit_count',lambda x:sum(x.to_bytes((x.bit_length()+7)//8,'little').translate(table)))
    individual=[math.prod(map(pop,col)) for col in columns]
    def visit(col,begin):
        count=math.prod(map(pop,col))
        for j in range(begin,18):
            child=tuple(a&b for a,b in zip(col,columns[j]))
            if all(child):
                count-=visit(child,j+1)
        return count
    union=sum(visit(col,i+1) for i,col in enumerate(columns))
    totals=[union,den]+individual
    assert totals==counts
    return dict(numerator=counts[0],denominator=den,rates=[x/den for x in counts[2:]],
                probability=counts[0]/den)


def main():
    start=time.perf_counter()
    _,_,packet=data()
    lengths=list(map(len,packet))
    text=''.join(' '.join([str('FRI'.index(m))]+list(words))+'\n' for _,words,m in MENU)
    text+=' '.join(map(str,lengths))+'\n'
    books=dict(zip(('EN','FI'),verses()))
    for language,s in books.items():
        for i in range(100):
            a=list(map(ABC.index,s))
            if i:
                rng('verse'+language,i).shuffle(a)
            text+=str(len(a))+' '+' '.join(map(str,a))+'\n'
    lines=iter(subprocess.check_output(['generated/work_W478/doubles'],input=text,text=True).splitlines())
    exact={}
    cache={}
    for tag,words,m in MENU:
        v=list(map(int,next(lines).split()))
        assert theory(words,m,cache)==v
        exact[tag]=v
    output=dict(denominators=[210*30**d for d in (3,3,2,4,5,6)],uniform=exact)
    print(exact,flush=True)
    for language,s in books.items():
        null=[]
        for i in range(100):
            counts=list(map(int,next(lines).split()))
            rows=[]
            for _ in lengths:
                nums=list(map(int,next(lines).split()))
                rows.append(dict(zip(nums[::2],nums[1::2])))
            result=verify_counts(rows,counts,len(s),lengths)
            if not i:
                assert rows==census(s,lengths)
                print(language,result,flush=True)
                output[language]=dict(length=len(s),natural=result,
                    window_counts=[[sum(q for x,q in r.items() if x&(1<<m)) for m in range(18)] for r in rows])
            else:
                null.append(result['probability'])
        output[language]['shuffle']=null
        print(language,sorted(null)[::49],flush=True)
    assert next(lines,None) is None
    output['seconds']=time.perf_counter()-start
    (OUT/'doubles.json').write_text(json.dumps(output,indent=1)+'\n')


if __name__=='__main__':
    main()
