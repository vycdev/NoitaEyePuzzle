"""Cross-panel sentence with independent or shared equality restrictions."""
import time,json
from guide import OUT,rng,load
from relax import variants,possible,backward,brute

def walk(w,v):
    # Precompute word-at-offset internal validity and external pair obligations.
    n=len(v)
    seen={}
    earlier=[]
    for i,c in enumerate(v):
        earlier.append(seen.get(c,[]))
        seen[c]=earlier[-1]+[i]
    offsets=[]
    minlen=sum(map(len,w))
    done=0
    for word in w:
        choices={}
        for start in range(done,n-minlen+done+1):
            pairs=[]
            for j,c in enumerate(word,start):
                if c=='?': continue
                for i in earlier[j]:
                    if i<start:
                        pairs.append((i,c))
                    elif word[i-start] not in ('?',c):
                        break
                else: continue
                break
            else:
                choices[start]=pairs
        offsets.append(choices)
        done+=len(word)
    hits=[]
    cells=['?']*n
    levels=[0]*len(w)
    def visit(i,pos,origin,mask):
        deps=offsets[i].get(pos)
        if deps is None: return
        if any(j>=origin and cells[j] not in ('?',c) for j,c in deps): return
        levels[i]+=1
        end=pos+len(w[i])
        if i+1==len(w):
            hits.append((origin,end,mask))
            return
        cells[pos:end]=w[i]
        visit(i+1,end,origin,mask)
        if end<n:
            cells[end]='?'
            visit(i+1,end+1,origin,mask|(1<<i))
    for j in range(n-minlen+1):
        visit(0,j,j,0)
    return hits,levels

def checks(d):
    for i in range(120):
        r=rng('edge-small',i)
        w=[''.join(r.choices('ABCD?',k=r.randrange(1,5))) for _ in range(r.randrange(2,7))]
        size=sum(map(len,w))+r.randrange(7)
        seam=r.randrange(1,size)
        v=[x+7*(j>=seam) for j,x in enumerate(r.choices(range(7),k=size))]
        assert len(walk(w,v)[0])==backward(w,v)==brute(w,v)
    for i in range(24):
        r=rng('edge-full',i)
        w=list(variants())[i%4]
        mask=r.getrandbits(len(w)-1)
        t=w[0]+''.join(('?' if mask>>j&1 else '')+a for j,a in enumerate(w[1:]))
        m=5+i*4
        head=d['E1'][0]
        codes=[x for x in range(83) if x!=head]
        r.shuffle(codes)
        # Reuse the initial T rank across the seam on a different letter.
        j=next(j for j in range(m,len(t)) if t[j] not in '?T' and t[j-1]!='T' and t[j+1:j+2]!='T')
        v=[]
        for c in t:
            x=codes[2*(ord(c)-63)]
            v.append(x if v[-1:]!=[x] else codes[2*(ord(c)-63)+1])
        v[0]=v[j]=codes[-1]
        for err in (False,True):
            u=v.copy()
            if err: u[2]=u[0]
            assert all(x!=y for x,y in zip([head]+u,u)) and u[m]!=head
            local=[x+83*(j>=m) for j,x in enumerate(u)]
            for q,ok in [(u,False),(local,not err)]:
                hits,_=walk(w,q)
                assert ((0,len(t),mask) in hits)==ok
                assert len(hits)==backward(w,q)
                assert backward([t],q)==int(ok)

def main():
    start=time.monotonic()
    d=load()
    checks(d)
    results=[]
    for local in (True,False):
        wire=[x+83*i*local for i,b in enumerate(d.values()) for x in b[1:]]
        for w in variants():
            a,l=walk(w,wire)
            b=backward(w,wire)
            assert len(a)==b
            result=dict(local=local,word=w[14],last=w[-1],feasible=possible(w,len(wire)),
                 hits=a,levels=l)
            results.append(result)
            print(local,w[14],w[-1],result['feasible'],len(a),l,flush=True)
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'edges.json').write_text(json.dumps(dict(results=results,seconds=elapsed))+'\n')
if __name__=='__main__': main()
