"""Resolve the stricter shift case without re-emitting every full pair."""
from common654 import data, cpu, solve, save, digest, replace, restore
from filter654 import records, emit, agree
from prep654 import variants
from double654 import signatures, certify, prepare
from forward654 import advance
import transport

def precompute(m,s,board,rev):
    out={}
    for mask in range(32):
        row=[26 if mask>>j&1 else 0 for j in range(6)]
        b=board
        tables=[]
        for j,t in enumerate(row):
            if rev:
                table=[board[transport.trace(m,row,j,s[v])] if v in s else None for v in range(27)]
            else:
                table=[b[s[v]] if v in s else None for v in range(27)]
                b=advance(b,m,t==26)
            tables.append(table)
        out[mask]=tables
    return out

def clockmask(w):
    return sum(1<<j for j,t in enumerate(w[:5]) if t==26)

def prepared(p,r,rev,x,prep=(5,33,1),panel=0):
    m,n=r['offers'][x-1],r['offers'][2-x]
    q=solve.change(p,prep)
    def bases(m):
        for s,bs in records(p,m,rev):
            raw=[v for i,(b,row) in enumerate(zip(bs,q['crib'])) if i!=panel for v in emit(b,s,m,row[30:],rev)]
            yield precompute(m,s,bs[panel],rev),raw
    left=list(bases(m))
    right=list(bases(n))
    pairs=[(A,u,B,v) for A,u in left for B,v in right if agree(u,v,rev)]
    out=set()
    for z,k,orig in variants(p['crib'][panel][30:]):
        mask=clockmask(orig)
        candidates=[]
        for A,u,B,v in pairs:
            h=[a[t] for a,t in zip(A[mask],orig)]
            candidates.append((h,u,B,v))
        for j in range(6):
            short=orig[:j]+orig[j+1:]
            for g in range(6):
                if g==j: continue
                for flag in [0,26]:
                    row=short[:g]+[flag]+short[g:]
                    if all(orig[idx]==t for idx,t in enumerate(row) if idx!=g): continue
                    mask=clockmask(row)
                    for h,u,B,v in candidates:
                        tabs=B[mask]
                        w=[None if a==g else tabs[a][t] for a,t in enumerate(row)]
                        if any(a!=b and a!=None and b!=None and min(a,b)<83 for a,b in zip(h,w)): continue
                        if not agree(h+u,w+v,rev): continue
                        for t in ([26] if flag else range(26)):
                            row[g]=t
                            if sum(v!=w for v,w in zip(row,orig))<2: continue
                            if row[:j]+row[j+1:]==short: continue
                            w[g]=tabs[g][t]
                            if agree(h+u,w+v,rev): out.add((30+z,k,30+j,g+30,t))
    return sorted(out)

def resolve(p,r,x,options,rev):
    m,n=r['offers'][x-1],r['offers'][2-x]
    A=records(p,m,rev)
    B=records(p,n,rev)
    counts=[]
    memo={}
    for z,k,j,g,t in options:
        q=prepare(p,z,k)
        w=q['crib'][0]
        short=w[:j]+w[j+1:]
        alt=replace(q,0,restore(short,g,t))
        if (z,k) not in memo: memo[z,k]=signatures(q,m,A,rev)
        joint=memo[z,k]&signatures(alt,n,B,rev)
        counts.append(len(joint))
        for sig in sorted(joint):
            hit=certify(q,r,sig,j,x,True)
            if hit: return counts,hit|dict(preparation=[z,k])
    return counts,None

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    for x in (1,2):
        a,u=solve.timed(prepared,p,r,False,x,limit=30)
        b,v=solve.timed(prepared,p,r,True,x,limit=30)
        assert a==b
        print(x,len(a),u,v,a[:5],flush=True)
        c,t=solve.timed(resolve,p,r,x,a,False,limit=30)
        d,s=solve.timed(resolve,p,r,x,b,True,limit=30)
        assert c==d and max(u+t,v+s)<30
        print('resolved',len(c[0]),sum(c[0]),bool(c[1]),flush=True)
        obj[x]=dict(options=len(a),digest=digest(a),time=[u+t,v+s],counts=c[0],witness=c[1])
        save('cached.json',dict(cpu=cpu()-start,rows=obj))
        if c[1]: break
if __name__=='__main__': run()
