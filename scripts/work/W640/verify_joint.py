"""Find the exact directed cost again, branching lazily on reverse-traced slots."""
from itertools import product
from time import process_time as cpu
from collections import Counter
import trial,transport
from screen640 import data
from solve import timed
from inputs import out,save

def tables(p,m):
    tab=transport.tables(p['crib'],m)
    short=[r[:30] for r in p['crib']]
    wire=[r[:30] for r in p['glyphs']]
    banks=list(transport.fits(short,wire,m,tab))
    hold=[(t,tab[i][j]) for i,r in enumerate(p['crib']) for j,t in enumerate(r) if j>=30]
    return banks,hold,m.index(82)

def minimum(p,left,right):
    best=55
    nodes=0
    active=set(sum(p['crib'],[]))
    la,lh,lb=left
    ra,rh,rb=right
    cells=[(t,x,bytes(y.index(v) for v in range(83))) for (t,x),(_,y) in zip(lh,rh)]
    def available(s,ban,x):
        return x!=ban and all((x+i)%83 not in s for i in (-1,0,1)) and transport.capacity(set(s)|{x},ban)>=27
    for (a0,d),(b0,e) in product(la,ra):
        fromglyph={g:y for y,g in e.items()}
        paired={x:fromglyph[g] for x,g in d.items()}
        # Process fixed A/B origin pairs first, then choose unnamed reader sites.
        ordered=sorted(cells,key=lambda c:0 if c[0]==26 else
                       3 if c[0] not in a0 else 1 if c[1][a0[c[0]]] in d else 2)
        def dfs(i,cost,a,b,link,unused):
            nonlocal best,nodes
            nodes+=1
            if cost>=best: return
            if i==len(ordered):
                best=cost
                return
            t,f,inv=ordered[i]
            if t not in a:
                for x in range(1,83):
                    if available(a.values(),lb,x):
                        dfs(i,cost,a|{t:x},b,link,unused)
                return
            slot=f[a[t]]
            for y in ([link[slot]] if slot in link else sorted(unused)):
                s=inv[y]
                if (s==0)!=(t==26): continue
                required=b.get(t)
                after=cost+(required is not None and required!=s)
                if after>=best: continue
                if slot in link:
                    nxt,rest=link,unused
                else:
                    nxt,rest=link|{slot:y},unused-{y}
                if s in b.values():
                    dfs(i+1,cost+(s!=required),a,b,nxt,rest)
                elif len(b)<len(active) and available(b.values(),rb,s):
                    for u in sorted(active-b.keys(),key=lambda z:z!=t):
                        dfs(i+1,cost+(u!=t),a,b|{u:s},nxt,rest)
        dfs(0,0,a0,b0,paired,set(range(83))-e.keys())
    return (None if best==55 else best),nodes

def main():
    start=cpu()
    ref=trial.read(out/'joint.json')['rows']
    assert len(ref)==6
    rows={}
    for i,(p,r) in enumerate(data(),1):
        if len(r['offers'])<2: continue
        opts=[timed(tables,p,m)[0] for m in r['offers']]
        runs=[]
        for a,b,w,_ in ref[str(i)]['runs']:
            try:
                (v,n),t=timed(minimum,p,opts[a-1],opts[b-1])
                assert w=='UNKNOWN' or v==w,(i,a,b,v,w)
                runs.append([a,b,v,n,t])
            except TimeoutError:
                runs.append([a,b,'UNKNOWN',None,12])
        rows[str(i)]=runs
        print(i,Counter(x[2] for x in runs),max(x[4] for x in runs),cpu()-start,flush=True)
        save('verify_joint.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__': main()
