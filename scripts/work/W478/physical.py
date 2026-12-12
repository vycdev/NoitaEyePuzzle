"""Reconstruct physical rows directly. Test all legal one-pupil payload edits."""
from collections import Counter
import json
import time
from trial import ABC, OUT, MENU, M, corpus, data, transform
from verify import convert


def write(rows,raw):
    rebuilt=[]
    cursor=0
    for top,bottom in zip(rows[::2],rows[1::2]):
        u,d=[],[]
        while len(u)<len(top):
            high,rem=divmod(raw[cursor],25)
            mid,low=divmod(rem,5)
            u.extend([high,mid])
            d.append(low)
            cursor+=1
            if len(u)<len(top):
                high,rem=divmod(raw[cursor],25)
                mid,low=divmod(rem,5)
                d.extend([mid,high])
                u.append(low)
                cursor+=1
        assert len(u)==len(top) and len(d)==len(bottom)
        rebuilt.extend([u,d])
    assert cursor==len(raw)
    return rebuilt


def variants(values,chart,freq):
    for j in range(2,len(values)):
        old=values[j]
        legal=[x for x in chart if x!=old and x!=values[j-1]
               and (j+1==len(values) or x!=values[j+1]) and freq[old]>1]
        one=[]
        for significance in (25,5,1):
            for digit in range(5):
                new=old+(digit-old//significance%5)*significance
                if new in legal:
                    one.append((new,significance))
        if not one and legal:
            one=[(legal[0],0)]
        yield j,one


def admit(r,chart):
    return r[1]==66 and all(x in chart and x!=y for x,y in zip(r[2:],r[1:]))


def main():
    start=time.perf_counter()
    raw,chart,pkt=data()
    msgs=corpus.load()
    read=json.loads((OUT/'read.json').read_text())
    freq=Counter(x for row in raw for x in row[1:])
    counts=Counter()
    frozen=[]
    for i,name in enumerate(corpus.NAMES):
        r=raw[i]
        assert admit(r,chart) and write(msgs[name]['rows'],r)==msgs[name]['rows']
        for x in chart:
            if x!=66:
                assert not admit([r[0],x]+r[2:],chart)
                counts['rejected_indicator']+=1
        for tag,_,_ in MENU:
            claim=read[tag][i]
            back=r[:2]+[chart[x] for x in convert(claim,tag,True)]
            assert back==r and write(msgs[name]['rows'],back)==msgs[name]['rows']
            counts['panels']+=1
        for j,edits in variants(r,chart,freq):
            if not edits:
                frozen.append([name,j-2])
            for new,sig in edits:
                modified=r[:j]+[new]+r[j+1:]
                assert admit(modified,chart)
                physical=write(msgs[name]['rows'],modified)
                diffs=[(u,v) for u,(left,right) in enumerate(zip(msgs[name]['rows'],physical))
                       for v,(a,b) in enumerate(zip(left,right)) if a!=b]
                if sig:
                    assert len(diffs)==1
                    assert list(diffs[0])==msgs[name]['trigrams'][j]['coordinates'][[25,5,1].index(sig)]
                assert [z['value'] for z in corpus.triangles(physical)]==modified
                counts[str(sig)]+=1
                old=chart.index(r[j])
                idx=j-2
                off=idx//3*3
                n=min(3,len(pkt[i])-off)
                delta=chart.index(new)-old
                packet=pkt[i][:]
                packet[idx]+=delta
                for tag,order,mode in MENU:
                    ref=read[tag][i]
                    test=transform(packet,order,mode)
                    pred=ref[:off]+''.join(ABC[(ABC.index(ref[off+h])+delta*row[idx%3])%83]
                                           for h,row in enumerate(M[n,mode][1]))+ref[off+n:]
                    assert pred!=ref and pred==''.join(ABC[x] for x in test)
                    # Equality of the entire raw packet gives the same verified physical delta.
                    assert r[:2]+[chart[x] for x in convert(pred,tag,True)]==modified
                    counts['edits_replayed']+=1
    result=dict(counts=dict(counts),unchangeable=frozen,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'physical.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
