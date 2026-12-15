"""One alignment loss or one position loss, then take closure again."""
from widths import *

def geometry(edges):
    # First method follows graph components, second recomputes sets on diagonals.
    spans=implied(edges)
    rows=defaultdict(list)
    for i,j in close(components(edges)):
        rows[i//160,j//160,j-i].append(i)
    runs=[]
    for (_,_,d),xs in rows.items():
        for _,grp in it.groupby(enumerate(xs),lambda kv:kv[1]-kv[0]):
            a=[v for _,v in grp]
            runs.append((a[0],a[0]+d,len(a)))
    assert sorted(runs)==spans
    # Length-one runs impose no test.
    return tuple((i//160,i%160,j//160,j%160,n) for i,j,n in runs if n>1)

def catalogue():
    groups=defaultdict(list)
    for i,e in enumerate(EDGES):
        groups[geometry(EDGES[:i]+EDGES[i+1:])].append(('pair',i))
    for v in sorted(LABELS):
        groups[geometry([e for e in EDGES if v not in e])].append(('position',v))
    assert max(map(len,groups))<=32
    return groups

def main(route):
    tic=time.process_time()
    groups=catalogue()
    orig=geometry(EDGES)
    print(route,len(groups),len(LABELS),len(groups[orig]),flush=True)
    lib(route)
    out=[]
    menu=packets()
    for subset,cap in [(menu[-1:],200),(menu[:-1],180)]:
        start=time.process_time()
        for tag,rows,decks in subset:
            if tag.startswith('heads'):
                # Initial bar is the only use of B. Avoid charging aliases.
                eyes=menu[-1]
                for st,fr,inv in CELLS:
                    x=masks(st,inv,max(map(len,rows))-fr)[0]
                    def forbidden(deck):
                        return any(x.index(row[fr])==bar(deck[st],fr) for row in rows)
                    assert rows==eyes[1] and forbidden(decks)==forbidden(eyes[2])
                out.append(dict(tag=tag,alias='eyes'))
                continue
            t0=time.process_time()
            checks=[]
            totals=Counter()
            for group,ids in groups.items():
                pass_bits=unknown=0
                if group!=orig:
                    for j,cell in enumerate(CELLS):
                        remain=cap-(time.process_time()-start)
                        if remain<.02:
                            unknown|=1<<j
                            continue
                        frame=cell[1]
                        spans=[(p,a-frame,q,b-frame,n) for p,a,q,b,n in group]
                        score=run_one(route,rows,decks,cell,min(1,remain),ranges=spans)
                        if score['status']<0:unknown|=1<<j
                        elif score['status']:pass_bits|=1<<j
                checks.append([pass_bits,unknown])
                for kind,k in ids:
                    totals[kind]+=1
                    if pass_bits:totals[kind+'_pass']+=1
                    if unknown:totals[kind+'_unknown']+=1
            cpu=time.process_time()-t0
            print(route,tag,totals,cpu,flush=True)
            out.append(dict(tag=tag,results=checks,totals=totals,cpu=cpu))
    dump('breaks_'+route+'.json',dict(cells=CELLS,index=list(groups.values()),packets=out,
                                     original_group=list(groups).index(orig),cpu=time.process_time()-tic))

if __name__=='__main__':main(sys.argv[1])
