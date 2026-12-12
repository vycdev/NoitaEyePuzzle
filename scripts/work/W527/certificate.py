"""Nonempty-domain necessary conditions independent of inequalities."""
from unrestricted import *
from functools import lru_cache

def choices(word,arity):
    if arity==1:return [(word,)]
    return [(word[:j],'/'+word[j:]) for j in range(1,len(word))]

def consistent(words,shape):
    repeated={x for x,c in Counter(sum(shape,())).items() if c>1}
    dom=[(g,choices(w,len(g))) for w,g in zip(words,shape) if set(g)&repeated]
    dom.sort(key=lambda t:len(t[1]))
    def check(i,known):
        if i==len(dom):return True
        g,opts=dom[i]
        return any(check(i+1,{**known,**dict(zip(g,v))}) for v in opts if all(known.get(x,y)==y for x,y in zip(g,v)))
    return check(0,{})

def counts(rows,menu,classes):
    flat=[]
    index=[]
    for r,row in enumerate(rows,1):
        flat+=row+['']*28
        index.extend((r,i) for i in range(len(row)))
        index.extend([None]*28)
    def bits(seq):return int(''.join('1' if x else '0' for x in seq)[::-1],2)
    real=bits(flat)
    long=bits(len(w)>1 for w in flat)
    @lru_cache(None)
    def edge(a,b,d):
        # 0 intact, 1 proper prefix, 2 proper suffix
        if a==b==0:return bits(x==y for x,y in zip(flat,flat[d:]))
        if a==0:return bits(len(x)<len(y) and y.startswith(x) for x,y in zip(flat,flat[d:]))
        if b==0:return bits(len(x)>len(y) and x.startswith(y) for x,y in zip(flat,flat[d:]))
        assert a==b
        j=1-a
        return bits(x and y and x[j]==y[j] for x,y in zip(flat,flat[d:]))
    scores=[0]*64
    witnesses=[]
    for g in menu:
        starts=real & (real>>(len(g)-1))
        slots=defaultdict(list)
        for i,chunk in enumerate(g):
            if len(chunk)==2:starts&=long>>i
            for j,x in enumerate(chunk):slots[x].append((i,len(chunk)-1+j))
        masks=[starts]
        for x in classes:
            use=starts
            # Pairwise compatibility suffices: intact value fixes all, else one shared endpoint.
            for p,(i,a) in enumerate(slots[x]):
                for j,b in slots[x][p+1:]:use&=edge(a,b,j-i)>>i
            masks.extend([m&use for m in masks])
        for h,v in enumerate(masks):scores[h]+=bin(v).count('1')
        v=masks[-1]
        while v:
            i=(v&-v).bit_length()-1
            v^=1<<i
            witnesses.append([*index[i],''.join(str(len(s)) for s in g),consistent(flat[i:i+len(g)],g)])
    return dict(counts=scores,full=sorted(witnesses))

if __name__=='__main__':
    t=time.monotonic()
    sig=screen.inputs()[1][2]['core_signature']
    menu=list(shapes(sig))
    cls=sorted(k for k,v in Counter(sig).items() if v>1)
    report=dict(classes=[[i for i,x in enumerate(sig) if x==k] for k in cls])
    for i,name in enumerate(('plain','join')):
        report[name]=counts(books(i),menu,cls)
    zeros=[i for i in range(64) if not report['plain']['counts'][i]+report['join']['counts'][i]]
    report['minimal']=[i for i in zeros if not any(j!=i and j&i==j for j in zeros)]
    report['seconds']=time.monotonic()-t
    print(report['classes'],report['minimal'],report['seconds'])
    for k in ('plain','join'):print(k,report[k]['counts'],len(report[k]['full']),sum(x[-1] for x in report[k]['full']))
    (out/'certificate.json').write_text(json.dumps(report,indent=2)+'\n')
