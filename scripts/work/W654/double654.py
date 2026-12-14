"""Location-specific rival under two preparatory edits to pair 7."""
from common654 import data, cpu, solve, save, restore, replace
from filter654 import records, emit, agree
from prep654 import shifts, variants
from continuations import canonical, packet
from audit654 import literal
from screen654 import panel
import forward654, reverse654
from itertools import permutations
import rivals

def prepare(p,z,t):
    q=solve.change(p,(5,33,1))
    return solve.change(q,(0,z,t))

def extensions(s,m,active,rev):
    if not rev:
        for sites in rivals.extensions(m,s,s.keys(),active):
            yield dict(enumerate(sites))
        return
    used=set(s.values())
    free=[x for x in range(83) if m[x]!=82 and not any((x+i)%83 in used for i in (-1,0,1))]
    left=sorted(active-s.keys())
    for xs in permutations(free,len(left)):
        if not any((x+1)%83 in xs for x in xs): yield s|dict(zip(left,xs))

def signatures(q,m,states,rev):
    answer=set()
    active=set(sum(q['crib'],[]))
    for s,bs in states:
        for extended in extensions(s,m,active,rev):
            sig=canonical([x for r,b in zip(q['crib'],bs) for x in emit(b,extended,m,r[30:],rev)])
            answer.add(sig)
    return answer

def refit(p,r,sig,j):
    q=packet(p,sig)
    text,obs=panel(q,0,30)
    original=q['crib'][0]
    short=tuple(original[:j]+original[j+1:])
    clean=[]
    fits={}
    for x,m in enumerate(r['offers'],1):
        a=forward654.solve_panel(text,q['glyphs'],0,obs,m,27,30)
        b=reverse654.solve_panel(text,q['glyphs'],0,obs,m,27,30)
        assert a.keys()==b.keys()
        for (z,g,t),key in sorted(a.items()):
            if obs[z]!=short: continue
            word=restore(short,g,t)
            alt=replace(q,0,word)
            literal(alt,m,key)
            solve.replay(alt,m,b[z,g,t])
            if word==original: clean.append(x)
            fits[x,g,t]=key
    return sorted(set(clean)),fits

def certify(p,r,sig,j,x,strict):
    clean,fit=refit(p,r,sig,j)
    if clean!=[x] or {v for v,g,t in fit if g==j}!={x}: return
    original=p['crib'][0]
    short=original[:j]+original[j+1:]
    for (v,g,t),key in fit.items():
        w=restore(short,g,t)
        h=sum(a!=b for a,b in zip(w,original))
        if v!=x and h>=1+int(strict):
            return dict(sig=list(sig),source=x,other=v,trueGap=j,gap=g,token=t,before=original[30:],after=w[30:],
                        hamming=h,clean=clean,support=sorted(fit),keyA=fit[x,j,original[j]],keyB=key)

def initial(p,r,rev):
    a,b=r['offers']
    states=[records(p,m,rev) for m in r['offers']]
    out=[]
    for z in [34,32]:
        q=prepare(p,z,3)
        w=solve.change(q,(0,33,16))
        sa=signatures(q,a,states[0],rev)
        sb=signatures(w,b,states[1],rev)
        out.append((z,len(sa),len(sb),sorted(sa&sb)))
    return out

def strict_candidates(p,r,rev,x):
    m,n=r['offers'][x-1],r['offers'][2-x]
    q=solve.change(p,(5,33,1))
    def bases(m):
        for s,bs in records(p,m,rev):
            raw=[v for b,row in zip(bs[1:],q['crib'][1:]) for v in emit(b,s,m,row[30:],rev)]
            yield s,bs[0],raw
    masks=set()
    for s,b,u in bases(m):
        for t,c,v in bases(n):
            if not agree(u,v,rev): continue
            for z,k,orig in variants(p['crib'][0][30:]):
                h=emit(b,s,m,orig,rev)
                for j,g,y,w in shifts(orig):
                    if sum(l!=a for l,a in zip(orig,w))<2: continue
                    a=emit(c,t,n,w,rev)
                    if agree(h+u,a+v,rev):
                        masks.add((z+30,k,j+30,g+30,y))
    return sorted(masks)

def run():
    start=cpu()
    p,r=data()[6]
    a,t=solve.timed(initial,p,r,False,limit=30)
    b,u=solve.timed(initial,p,r,True,limit=30)
    assert a==b
    obj=dict(times=[t,u],initial=[[z,n,l,len(vals)] for z,n,l,vals in a])
    print(obj,flush=True)
    for z,n,l,vals in a:
        for sig in vals:
            w=certify(prepare(p,z,3),r,sig,z,1,False)
            if w:
                obj['witness']=w|dict(preparation=[z,3])
                break
        if 'witness' in obj: break
    if 'witness' in obj:
        print('witness',obj['witness']['support'],flush=True)
        obj['directStrict']='UNKNOWN (forward direction 1 cap, see cached654.py)'
    save('double.json',obj|dict(cpu=cpu()-start))
if __name__=='__main__': run()
