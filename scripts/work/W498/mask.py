"""One panel dictionary, two counter origins."""
from collections import Counter
import json
import time
from screen import OUT, ORDERS, FACT, IDEA, DIR, IDS, read, rng, shuffle, signature, events, evaluate, compatible, perfect, holm

TAGS=['new_first','new_second','stream','kept_first','kept_second']


def masked(p,verify=False):
    words={}
    for k,x in p.items():
        e=events(0,x,signature(x)[1])
        seq=evaluate([(i,d) for i,d in e if i>=24])
        keep=tuple(''.join(d for j,(i,d) in enumerate(e) if i>=24 and sum(s==d for _,s in e[:j])==h) for h in range(2))
        words[k]=seq+keep
        if verify:
            tab=sorted(set(x),key=x.index)
            pos={d:[i for i,v in enumerate(x) if v==tab[a]] for a,d in IDS.items()}
            later={d:[i for i in times if i>=24] for d,times in pos.items()}
            def times(z,h):
                return ''.join(d for t,d in sorted((lst[h],d) for d,lst in z.items() if len(lst)>h and lst[h]>=24))
            assert words[k]==(times(later,0),times(later,1),
                ''.join(d for t,d in sorted((t,d) for d,ll in later.items() for t in ll)),times(pos,0),times(pos,1))
    result={}
    for tag,col in zip(TAGS,zip(*words.values())):
        cnt=Counter(map(perfect,col))
        result[tag]=[cnt[FACT],cnt[IDEA],max(cnt[o] for o in ORDERS)]
    return result,words


def main():
    start=time.monotonic()
    p=read()
    obs,words=masked(p,True)
    detail={}
    for tag,col in zip(TAGS,zip(*words.values())):
        detail[tag]=[sum(len(set(s))==4 for s in col),max(sum(compatible(s,o) for s in col) for o in ORDERS)]
    counts=Counter()
    for i in range(999):
        z,_=masked(shuffle(p,rng('N',i)))
        for k,r in z.items():
            for o,v,w in zip((FACT,IDEA,'best'),r,obs[k]):
                counts[k+'/'+o]+=v>=w
    tails={k:(1+n)/1000 for k,n in counts.items()}
    print(obs,detail,min(holm(tails).values()))
    (OUT/'mask.json').write_text(json.dumps(dict(words=words,obs=obs,complete_maxcompatible=detail,p=tails,holm=holm(tails)),indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
