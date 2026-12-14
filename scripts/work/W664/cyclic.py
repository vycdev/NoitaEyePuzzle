"""Check whether distinct paths represent distinct repetition evidence."""
import json
from time import monotonic
from collections import Counter,defaultdict
from weave import OUT, TEXT, panels, windows, draw, scramble, rng, pattern, separate
from calibrate import scan
from routes import bitpath


def free_cells(p):
    rows=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))['rows']
    assert len(rows)==18
    fixed={n:set(range(24)) for n in p}
    for r in rows:
        a,b=[(n,i,j) for n,(i,j) in zip(r['bodies'],r['coordinates'])]
        assert pattern(p[a[0]][a[1]:a[2]])==pattern(p[b[0]][b[1]:b[2]])
        for n,i,j in [a,b]:
            fixed[n].update(range(i,j))
    free={n:sorted(set(range(len(v)))-fixed[n]) for n,v in p.items()}
    assert sum(map(len,free.values()))==448
    return free


def matched(p,free,rand):
    packet={}
    tries=0
    for n,v in p.items():
        indexes=free[n]
        values=[v[j] for j in indexes]
        while True:
            tries+=1
            q=list(v)
            rand.shuffle(values)
            for i,x in zip(indexes,values):
                q[i]=x
            if all(a!=b for a,b in zip(q,q[1:])):
                packet[n]=tuple(q)
                break
    return packet,tries


def literal(tracks,rows,save=False):
    found=[]
    exact=[]
    for (n,s,w),line in zip(rows,scan(tracks,rows,True)):
        h=Counter()
        for c,t,p in line:
            path=bitpath(p,31)
            queues=list(map(iter,tracks))
            letters=''.join(next(queues[l]) for l in path)
            spells=defaultdict(list)
            for x,r in zip(letters,w):
                spells[x].append(r)
            periods={x:len(set(z)) for x,z in spells.items()}
            if not all(z==[z[i%periods[x]] for i in range(len(z))] and
                       len(set(z[:periods[x]]))==periods[x] for x,z in spells.items()):
                continue
            assert c==max(periods.values())
            h[c,t]+=1
            if all(z==[z[i%c] for i in range(len(z))] and len(set(z[:c]))==len(z[:c])
                   for x,z in spells.items()):
                h[0,t]+=1
            if save:
                fi,en=separate(w,path)
                assert len(fi)==13 and len(en)==18
                assert len(set(zip(letters,w)))==len(set(w))
                cross=[(i,j,tracks[0][i]) for i,a in enumerate(fi) for j,b in enumerate(en) if a==b]
                assert all(x==tracks[1][j] for i,j,x in cross) and len({j for i,j,x in cross})==t
                exact.append(dict(panel=n,start=s,path=''.join(map(str,path)),periods=periods,cross=cross))
        found.append(sorted((c,t,v) for (c,t),v in h.items()))
    return found,exact


def stat(tracks,rows,check=False,save=False):
    counts=scan(tracks,rows,2)
    if check:
        ref,examples=literal(tracks,rows,save)
        assert counts==ref
    matches=[(n,s,t,v) for (n,s,_),line in zip(rows,counts) for c,t,v in line if c]
    common=sum(v for line in counts for c,t,v in line if not c)
    stats=[sum(v for n,s,t,v in matches),len(set((n,s) for n,s,t,v in matches)),
           len(set(n for n,s,t,v in matches)),max((t for n,s,t,v in matches),default=0),common]
    return (stats,examples) if save else stats


def main():
    start=monotonic()
    p=panels()
    free=free_cells(p)
    rows=list(windows(p))
    obs,examples=stat(TEXT,rows,True,True)
    mask=''.join(col[0] if len(set(col))==1 else '?' for col in zip(*(x['path'] for x in examples)))
    print(obs,mask,examples[0],flush=True)
    out=dict(actual=obs,mask=mask,examples=examples)
    tails=[]
    for arm in ('N3','text3','M4'):
        scores=[]
        tries=0
        for i in range(1,1000):
            r=rng(arm,i)
            if arm!='text3':
                v,k=draw(p,r) if arm=='N3' else matched(p,free,r)
                tries+=k
                sites=list(windows(v))
                tracks=TEXT
            else:
                sites=rows
                tracks=tuple(map(''.join,scramble(r)))
            scores.append(stat(tracks,sites,i==1))
        tails.extend((1+sum(x>=a for x in col))/1000 for col,a in zip(zip(*scores),obs))
        out[arm]=dict(scores=scores,draws=tries,median=[sorted(col)[499] for col in zip(*scores)])
        print(arm,out[arm]['median'],tails[-5:],monotonic()-start,flush=True)
    adj=[0]*15
    for j,i in enumerate(sorted(range(15),key=tails.__getitem__)):
        adj[i]=min(1,max(max(adj),tails[i]*(15-j)))
    out.update(raw=tails,holm=adj,seconds=monotonic()-start)
    print(adj,out['seconds'])
    (OUT/'cyclic.json').write_text(json.dumps(out,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
