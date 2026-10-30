#!/usr/bin/env python3
"""Original-coordinate diagnostic. No producer trace or triangle counter imported."""
import collections, hashlib, itertools, json, pathlib, sys, time
P=pathlib.Path(__file__).resolve().parent
ARCH=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030')
def digest(o): return hashlib.sha256(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def replay(k,seq):
    D=k['deck'][:]; q=[None]*k['d']; hist=[]; last=None; trace=[]; out=[]
    n=len(D); A=len(k['read'])
    for a in seq:
        kind=k['kind']
        shift=0 if kind=='K0' else sum(hist) if kind=='LF4' else sum(x+1 for x in q if x is not None)
        sites=[2*((j+shift)%(n//2)) if kind=='RAIL' else k['read'][(shift-j if kind=='LF4' else shift+j)%A] for j in range(A)]
        p=D.index(last) if last is not None else None
        eff=[k['spare'] if k['guard'] and x==p else x for x in sites]
        c=D[eff[a]]
        trace.append((D[:],tuple(q),p,sites,eff,a,c))
        old=a if kind in ('K0','LF4') else q.pop(0)
        U=k['S'] if old is None else k['actions'][old]
        D=[D[x] for x in U]
        if k['d']: q.append(a)
        if kind=='LF4': hist=(hist+[a])[-3:]
        last=c; out.append(c)
    return out,trace

def triangles(S,H):
    # Edges carry their original coordinates and directed partial bijections.
    bypair=collections.defaultdict(list)
    for idx,h in enumerate(H):
        a,b=h['i'],h['j']; m=dict(h['arrows']); inv={v:k for k,v in m.items()}
        bypair[a,b].append((idx,h['start'],h['end'],h['offset'],m,inv))
    detail=[]; conflicts=0; support=0
    for a,b,c in itertools.combinations(range(len(S)),3):
        for x,y,z in itertools.product(bypair[a,b],bypair[b,c],bypair[a,c]):
            ix,lx,hx,dx,mx,rx=x; iy,ly,hy,dy,my,ry=y; iz,lz,hz,dz,mz,rz=z
            if dx+dy!=dz: continue
            lo=max(lx,ly-dx,lz); hi=min(hx,hy-dx,hz)
            if lo>=hi: continue
            vals=set(S[a][lo:hi]); bad=sum(rz[my[mx[v]]]!=v for v in vals)
            # Each root and direction visits the same conflicts, under bijections.
            bad*=6; conflicts+=bad
            if not bad: support=max(support,len(vals))
            detail.append(dict(ids=[ix,iy,iz],bodies=[a,b,c],offsets=[dx,dy,dz],lo=lo,hi=hi,length=hi-lo,distinct=len(vals),conflicts=bad))
    return dict(support=support,conflicts=conflicts,triangles=len(detail),details=detail)

def masks(pt1,pt2,t1,t2,d,offset,guard):
    # Original pair coordinates; maximal runs include all equal-input coordinates.
    n=min(len(pt1),len(pt2)-offset); start=max(0,-offset); F=set();G=set();unknown=set(); early=0; selected=set(); breaks=0; runs=[]
    i=start
    while i<n:
        if pt1[i]!=pt2[i+offset]: i+=1; continue
        j=i+1
        while j<n and pt1[j]==pt2[j+offset]: j+=1
        for x in range(i,min(j,i+d)):
            F.add(x); unknown.add(x)
            if t1[x][1]==t2[x+offset][1]: early+=1
        sigma=None
        for x in range(i+d,j):
            L,R=t1[x],t2[x+offset]
            assert L[1]==R[1]
            if sigma is None: sigma=tuple(R[0][L[0].index(v)] for v in range(len(L[0])))
            assert all(sigma[v]==R[0][L[0].index(v)] for v in range(len(L[0])))
            # If unguarded, both banks follow the map; queue alignment ensures same sites.
            assert L[3]==R[3]
            bank=any(sigma[L[0][u]]!=R[0][v] for u,v in zip(L[4],R[4]))
            p,q=L[2],R[2]; read=set(L[3]); predicted=guard and not (p==q or (p not in read and q not in read))
            assert bank==predicted
            sel=sigma[L[6]]!=R[6]
            assert sel==(L[4][L[5]]!=R[4][R[5]])
            if bank: G.add(x); breaks+=1
            if sel: selected.add(x)
        runs.append((i,j))
        i=j
    return dict(F=F,G=G,unknown=unknown,selected=selected,early=early,runs=runs)

def load(stage):
    path=ARCH/'generated'/stage
    scores={}
    with (path/'scores.jsonl').open() as f:
        for line in f:
            s=json.loads(line)
            if not s['control']: scores[s['trial'],s['id']]=s
    with (path/'packets.jsonl').open() as f:
        for line in f:
            p=json.loads(line)
            if not p['control']: yield p,scores[p['trial'],p['id']]

def authenticate(p,s):
    assert digest(p['pt'])==p['source_hash'] and digest(p['key'])==p['key_hash']
    T=[]
    for pt,ct in zip(p['pt'],p['S']):
        out,t=replay(p['key'],pt); assert out==ct; T.append(t)
    z=triangles(p['S'],p['H'])
    assert (z['support'],z['conflicts'])==(s['triangle_agreements'],s['triangle_failures']), (p['trial'],p['id'],z['support'],z['conflicts'],s['triangle_agreements'],s['triangle_failures'])
    return T,z
if __name__=='__main__':
    if sys.argv[1]=='sample':
        t=time.monotonic(); counts=collections.Counter();
        for p,s in load('pilot'):
            if p['trial'] not in set(map(int,sys.argv[2:])):continue
            T,z=authenticate(p,s); counts[p['language']]+=1
            if p['key']['kind'] in ('QT','RAIL'):
                for h in p['H']:
                    a,b=h['i'],h['j']; masks(p['pt'][a],p['pt'][b],T[a],T[b],p['key']['d'],h['offset'],p['key']['guard'])
        print(json.dumps(dict(counts=counts,seconds=time.monotonic()-t)))

def fixed_segments(S,H,edge_masks):
    """Clip each original passage to contiguous unmasked segments; retain original coordinates."""
    pieces=[]
    for idx,h in enumerate(H):
        excluded=edge_masks.get(idx,set()); lo=h['start']; end=h['end']; d=h['offset']; a,b=h['i'],h['j']; x=lo
        while x<end:
            if x in excluded: x+=1; continue
            y=x+1
            while y<end and y not in excluded:y+=1
            if y-x>=24:
                pairs=list(zip(S[a][x:y],S[b][x+d:y+d])); f=dict(pairs); rev={v:u for u,v in pairs}
                if len(f)==len(rev) and all(f[u]==v and rev[v]==u for u,v in pairs):
                    equal=sum(u==v for u,v in pairs)
                    if equal*4<=len(pairs) and len(pairs)-len(f)>=3:
                        pieces.append(dict(i=a,j=b,start=x,end=y,offset=d,arrows=sorted(f.items())))
            x=y
    return triangles(S,pieces),pieces
