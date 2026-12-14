"""One preparation: join projected supports and independently compare matching origins."""
from collections import Counter,defaultdict
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from screen640 import data,compare
from solve import change,menu,timed
from continuations import project,canonical,packet,cut,refit
from verify_wire import reverse_rows,identity

def change_at(p,z,u): return change(p,(z//6,30+z%6,u))

def fwd(p,m,z):
    rows,t=timed(project,p,m)
    names=sorted(set(sum(p['crib'],[]))-{26})
    vals=[]
    for raw,reads,sites in rows:
        opts={k:{u:reads[k][s] for u,s in zip(names,sites)} for k in z}
        vals.append((raw,opts))
    return vals

def rev(p,m,z):
    (rows,tab),t=timed(reverse_rows,p,m)
    vals=[]
    for _,_,deck,s in rows:
        opts={k:{u:deck[tab[k//6][30+k%6][site]] for u,site in s.items() if u!=26} for k in z}
        raw=bytes(deck[tab[i][j][s[r[j]]]] for i,r in enumerate(p['crib']) for j in range(30,36))
        vals.append((raw,opts))
    return vals

def matching(p,src,dst,z,w,method):
    # z = common change. w = final disputed cell.
    orig=[t for r in p['crib'] for t in r[30:]]
    active=set(orig)|set(t for r in p['crib'] for t in r[:30])
    active.discard(26)
    allowed=set(sum(p['crib'],[]))
    if sum(p['crib'],[]).count(orig[z])==1: allowed.discard(orig[z])
    holes={z,w}
    def group(rows):
        index=defaultdict(list)
        for raw,opts in rows:
            vals=bytes(x for j,x in enumerate(raw) if j not in holes)
            key=canonical(vals) if method==0 else identity(vals)[0]
            index[key].append((raw,opts))
        return index
    a,b=group(src),group(dst)
    def replace(raw,j,v): return raw[:j]+bytes([v])+raw[j+1:]
    out=set()
    for key in a.keys()&b.keys():
        for u in active-{orig[z]}:
            if method==0:
                targets=defaultdict(dict)
                for x,s in a[key]:
                    vals=replace(x,z,s[z][u])
                    k,needed=cut(vals,w)
                    targets[k][needed]=canonical(vals)
                for y,t in b[key]:
                    vals=replace(y,z,t[z][u])
                    names={}
                    k=bytes(names.setdefault(l,83+len(names)) if l>=83 else l for l in vals[:w]+vals[w+1:])
                    if k not in targets: continue
                    for v in (allowed-{26,orig[w]}):
                        h=t[w][v]
                        code=h if h<83 else names.get(h,255)
                        if code in targets[k]: out.add((u,v,targets[k][code]))
            else:
                targets={}
                for x,s in a[key]:
                    vals=replace(x,z,s[z][u])
                    targets[identity(vals)[0]]=canonical(vals)
                for y,t in b[key]:
                    vals=replace(y,z,t[z][u])
                    for v in allowed-{26,orig[w]}:
                        k=identity(replace(vals,w,t[w][v]))[0]
                        if k in targets: out.add((u,v,targets[k]))
    return out

def one(p,r,pair,holes,method):
    load=(fwd,rev)[method]
    a,b=[load(p,r['offers'][j-1],holes) for j in pair]
    out=set()
    for j,k in (pair,pair[::-1]):
        left,right=(a,b) if j==pair[0] else (b,a)
        for z,w in [holes,holes[::-1]]:
            for u,v,sig in matching(p,left,right,z,w,method):
                out.add((j,k,z,u,w,v,sig))
    return out

def main():
    start=cpu()
    groups=trial.read(out/'prepare.json')['rows']
    checks=[]
    success=[]
    for i,ls in groups.items():
        p,r=data()[int(i)-1]
        for j,k,ms in ls:
            for z in ms:
                if len(z)!=2: continue
                a,t=timed(one,p,r,[j,k],z,0)
                b,u=timed(one,p,r,[j,k],z,1)
                assert a==b
                print(i,len(a),t,u,flush=True)
                checks.append([i,z,len(a),t,u])
                for s,d,q,x,w,v,sig in sorted(a):
                    grid=change_at(p,q,x)
                    f=refit(grid,r,sig,(w//6,30+w%6,v))
                    if list(f[0])==[s] and list(f[1])==[d]:
                        success.append([i,q,x,w,v,list(sig),f])
                        break
    # F's three-change witness gives three possible two-preparation starts.
    p,r=data()[4]
    f=trial.read(out/'joint.json')['rows']['5']['examples'][0]
    tested=[]
    for e in f['edits']:
        q=p
        for other in f['edits']:
            if other!=e: q=change(q,other)
        assert e[2] in sum(q['crib'],[])
        fits=refit(q,r,bytes(f['sig']),e)
        tested.append([e,fits])
        print(e,list(fits[0]),list(fits[1]),cpu()-start,flush=True)
    save('near.json',dict(cpu=cpu()-start,checks=checks,one=success,two=tested))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
