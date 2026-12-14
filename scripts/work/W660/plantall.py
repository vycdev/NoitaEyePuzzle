"""Full-menu plant census. Synthetic packet generation never loads glyph values."""
from source import *
from itertools import permutations
from replay import check,merge

LENGTHS=[97,101,116,100,135,122,117,118,112]

def trie_for(seq):
    root={}
    for i,t in seq.items():
        d=root
        for c in code(t):d=d.setdefault(c,{})
        d.setdefault(-1,[]).append(i)
    return root

def scanall(x,root,seq,outgoing):
    # Compute the first-index code incrementally. Every mismatch removes
    # every longer window with that prefix.
    loc=defaultdict(list)
    for p,w in enumerate(x):
        n=len(w)
        for s in range(n-31):
            d=root;first={}
            for h in range(s,n):
                d=d.get(first.setdefault(w[h],h-s))
                if d is None:break
                if -1 in d:
                    for i in d[-1]:loc[i].append((p,s,w[s:h+1]))
    for i,U in loc.items():
        for j in outgoing[i]&loc.keys():
            goal=code(seq[i]+seq[j])
            for p,s,u in U:
                for q,t,v in loc[j]:
                    if p!=q and code(u+v)==goal:
                        assert check(seq[i]+seq[j],u+v)==len(goal)
                        yield i,j,p,s,q,t

def make(t,u,p,q,k):
    r=rng('roster',k)
    def offset(n,z):
        return [0,r.randrange(1,n),n][z%3]
    s=offset(LENGTHS[p]-len(t),k)
    v=offset(LENGTHS[q]-len(u),(k-1)//3)
    keys=sorted(set(t+u))
    shared=r.choice(sorted(set(t)&set(u)))
    while True:
        ranks=r.sample(range(83),len(keys)+1)
        if ranks[-1]==66 or 66 in ranks[:-1]:continue
        d=dict(zip(keys,ranks))
        a=bytes(map(d.get,t));b=bytes(map(d.get,u))
        d[shared]=ranks[-1]
        bad=bytes(map(d.get,u))
        x=[]
        for h,n in enumerate(LENGTHS):
            while True:
                w=bytearray()
                last=66
                for _ in range(n):
                    z=r.randrange(82)
                    last=z+(z>=last)
                    w.append(last)
                if h==p:w[s:s+len(a)]=a
                if h==q:
                    w[v:v+len(b)]=bad
                    if not legal(w):continue
                    w[v:v+len(b)]=b
                if legal(w):break
            x.append(bytes(w))
        y=x[:]
        y[q]=x[q][:v]+bad+x[q][v+len(b):]
        if all(len(set(b''.join(z)))==83 for z in [x,y]):return x,y,s,v,shared

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    seq={i:''.join(t) for i,t in encode(lines).items()}
    assert min(map(len,seq.values()))==32
    root=trie_for(seq)
    outgoing=defaultdict(set)
    length=defaultdict(list)
    tags={}
    for arm,ps in arms.items():
        for i,j in ps:
            tags[i,j]=arm
            outgoing[i].add(j)
            length[len(seq[i]),len(seq[j])].append((i,j))
    summary={}
    trial=0
    digest=hashlib.sha256()
    for arm,ps in arms.items():
        h=Counter();examples={};sizes=Counter();ambiguous=set()
        for i,j in ps:
            a,b=seq[i],seq[j]
            if any(m==n for z in [a,b] for m,n in zip(z,z[1:])):continue
            h['sources']+=1
            for p,q in permutations(range(9),2):
                trial+=1
                x,y,s,v,token=make(a,b,p,q,trial)
                digest.update(b''.join(x+y))
                orig=i,j,p,s,q,v
                h['cases']+=1
                for tag,packet in [('positive',x),('broken',y)]:
                    assert all(map(legal,packet))
                    found=set(scanall(packet,root,seq,outgoing))
                    assert (orig in found)==(tag=='positive')
                    u=packet[p][s:s+len(a)]
                    w=packet[q][v:v+len(b)]
                    assert check(a,u)==len(u) and check(b,w)==len(w)
                    assert merge(a,u,b,w)==(tag=='positive')
                    # Independent fixed-span oracle tests all equal-length
                    # passages, including the other arm.
                    same={(l,r,p,s,q,v) for l,r in length[len(a),len(b)]
                          if check(seq[l]+seq[r],u+w)==len(a+b)}
                    actual={z for z in found if z[2:]==orig[2:] and (z[0],z[1]) in length[len(a),len(b)]}
                    assert same==actual
                    h[tag+'Packets']+=bool(found)
                    h[tag+'Hits']+=len(found)
                    sizes[tag+str(len(found))]+=1
                    extra=found-{orig}
                    if extra and tag=='positive':ambiguous.add((i,j))
                    for hit in sorted(extra):
                        l,r=hit[:2]
                        kind='otherSpan' if hit not in same else ('sameLetters' if (seq[l],seq[r])==(a,b) else 'otherText')
                        name=tag+kind
                        h[name]+=1
                        h[tag+'OtherArm']+=tags[l,r]!=arm
                        examples.setdefault(name,[trial,orig,token,hit])
            if h['sources']%100==0:print(arm,trial,round(time.perf_counter()-t0,2),flush=True)
        summary[arm]=dict(counts=h,examples=examples,hist=sizes,ambiguousSources=len(ambiguous))
        print(arm,h,len(ambiguous),flush=True)
    summary.update(seconds=time.perf_counter()-t0,packets_sha256=digest.hexdigest())
    save('plantall',summary)
if __name__=='__main__':run()
