"""Broader literal fragment census, with an atlas-locked conditional null."""
from random import Random
from collections import Counter,defaultdict
from time import perf_counter
from screen import load,trie,atlas,clean,dump

def conditional(b,mask,rng):
    out={}
    for k,t in b.items():
        free=sorted(set(range(25,len(t)))-mask[k])
        letters=[t[i] for i in free]
        tmp=bytearray(t)
        while True:
            rng.shuffle(letters)
            for i,x in zip(free,letters):tmp[i]=x
            if clean(tmp):break
        out[k]=bytes(tmp)
        assert Counter(out[k])==Counter(t) and out[k][:25]==t[:25]
        assert all(t[i]==tmp[i] for i in mask[k])
    return out

def index(words):
    # A match with <=1 error must share one of these two disjoint seeds.
    seeds=defaultdict(set)
    for w in words:
        seeds[0,w[:2]].add(w)
        seeds[2,w[2:5]].add(w)
    return seeds

def hits(b,seeds):
    out=defaultdict(list)
    for k,t in b.items():
        for i in range(24,len(t)-4):
            for w in seeds.get((0,t[i:i+2]),set()) | seeds.get((2,t[i+2:i+5]),set()):
                if i+len(w)>len(t):continue
                errors=0
                for j,x in enumerate(w):
                    if x!=t[i+j]:
                        errors+=1
                        if errors>1:break
                if errors<=1:out[w].append((k,i,errors))
    return out

def stats(found,mask):
    answer=[]
    for limit in [0,1]:
        one=two=outside=0
        for w,sites in found.items():
            keys={k for k,i,e in sites if e<=limit}
            if keys:one=max(one,len(w))
            if len(keys)>=2:two=max(two,len(w))
            if len([k for k in keys if not mask[k]])>=2:outside=max(outside,len(w))
        answer.extend([one,two,outside])
    return answer

def controls():
    w=bytes(range(5))
    seeds=index([w])
    t=bytes([40,41])*12
    a=t+w+bytes([9])+w
    mask={'A':set(),'B':set()}
    for v,goal in [(w,[5,5]),(bytes([0,8,2,3,4]),[0,5]),(bytes([0,1,2,3,9]),[0,5]),
                   (bytes([0,8,2,3,9]),[0,0]),(b'',[0,0])]:
        assert stats(hits({'A':a,'B':t+v},seeds),mask)[2::3]==goal

def main():
    start=perf_counter()
    controls()
    b=load()
    mask=atlas(b)
    heads=trie(b)
    words={s[i:j] for s in heads for i in range(len(s)) for j in range(i+5,len(s)+1)}
    seeds=index(words)
    found=hits(b,seeds)
    observed=stats(found,mask)
    rng=Random(45703)
    null=[stats(hits(conditional(b,mask,rng),seeds),mask) for _ in range(999)]
    p=[min(1,2*(1+sum(v[i]>=observed[i] for v in null))/1000) for i in (2,5)]
    sites=[dict(word=list(w),sites=[[k,i,e,mask[k].isdisjoint(range(i,i+len(w)))] for k,i,e in found[w]]) for w in sorted(found)]
    summary=dict(lengths=dict(Counter(map(len,words))),tests=sum(len(t)-23-len(w) for w in words for t in b.values()),
                 observed=observed,corrected=p,hits=sites,null=null)
    dump('fragments.json',summary)
    print(len(words),summary['tests'],observed,p,sites,Counter(map(tuple,null)),perf_counter()-start)
if __name__=='__main__':main()
