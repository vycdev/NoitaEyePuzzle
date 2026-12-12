"""Condition on registered passage supports, with/without reset evidence."""
from structure import *
from controls import no_doubles, protected_positions, ATLAS_JSON, ATLAS_TABLE
from itertools import groupby


def flanks(rows,atlas):
    sizes={r["id"]:(r["left"]["reset"]["length"],r["right"]["reset"]["length"])
           for r in json.loads(ATLAS_JSON.read_text())["rows"]}
    table={}
    for line in ATLAS_TABLE.read_text().splitlines():
        fields=[s.strip() for s in line.strip("|").split("|")]
        if len(fields)==9 and fields[0] in sizes and ") / " in fields[1]:
            table[fields[0]]=tuple(map(int,fields[7].split("/")))
    assert sizes==table
    out={}
    for k,((i,s,e),(j,t,f)) in atlas.items():
        l,r=sizes[k]
        assert prev(rows[i][s-l:s])==prev(rows[j][t-l:t])
        assert prev(rows[i][e:e+r])==prev(rows[j][f:f+r])
        if min(s,t)>l:
            assert prev(rows[i][s-l-1:s])!=prev(rows[j][t-l-1:t])
        if min(len(rows[i])-e,len(rows[j])-f)>r:
            assert prev(rows[i][e:e+r+1])!=prev(rows[j][f:f+r+1])
        out[k]=tuple((p,max(0,a-l-1),min(len(rows[p]),b+r+1)) for p,a,b in atlas[k])
    return out


def permute(rows,masks,r):
    result=[]
    for row,mask in zip(rows,masks):
        pos=[k for k in range(len(row)) if k not in mask]
        line=list(row)
        while True:
            vals=[row[k] for k in pos]
            r.shuffle(vals)
            for k,v in zip(pos,vals):
                line[k]=v
            if no_doubles(line):
                break
        result.append(tuple(line))
    return tuple(result)


def local(rows,masks,rep):
    records=[]
    for i,s,j,t,n in rep.check(rows)[0]:
        if i!=j:
            continue
        fixed=[s+k in masks[i] and t+k in masks[i] for k in range(n)]
        run=max((len(list(g)) for v,g in groupby(fixed) if v),default=0)
        free=set(range(len(rows[i])))-masks[i]
        witness=None
        if run<30:
            for x,y in combinations(sorted(free),2):
                a=list(rows[i])
                if a[x]==a[y]:
                    continue
                a[x],a[y]=a[y],a[x]
                if not no_doubles(a):
                    continue
                if all(v-u!=t-s for _,u,_,v,_ in rep.check((a,))[0]):
                    witness=x,y
                    break
        records.append(dict(panel=PANELS[i],lag=t-s,protected=sum(fixed),longest=run,
                            swap=witness,free=len(free)))
    return records


def stats(rows,rep,atlas):
    full,split=rep.check(rows)
    within=[h for h in full if h[0]==h[2] and screens(rows,h)[0]>=3]
    cross=[h for h in split if screens(rows,h)[0]>=3 and not registered(h,atlas)]
    return [len(within),len(cross)]


def main():
    start=time.monotonic()
    atlas,check=load_atlas()
    rows=load_corpus()
    rep=Replay()
    eye=stats(rows,rep,atlas)
    result={}
    tests=[]
    design=[]
    for name,spans in [("core",atlas),("flank",flanks(rows,atlas))]:
        masks=protected_positions(rows,spans)
        euler=EulerReference(rows,masks,support=True)
        verify=ProtectionReplay(rows,check if name=="core" else flanks(rows,check))
        details=dict(witnesses=local(rows,masks,rep),inventory=euler.inventory)
        print(name,details["witnesses"],flush=True)
        result[name]=details
        for law in ["N","Euler"]:
            arm=name+"-"+law
            moved=[]
            mat=[]
            panel=[Counter() for row in rows]
            for k in range(999):
                r=rng(arm,k)
                if law=="N":
                    pkt=permute(rows,masks,r)
                else:
                    pkt=euler.draw(r)
                    verify.verify(pkt)
                movement=[]
                for i,(a,b,m) in enumerate(zip(rows,pkt,masks)):
                    assert Counter(a)==Counter(b) and all(a[x]==b[x] for x in m) and no_doubles(b)
                    movement.append(sum(x!=y for x,y in zip(a,b)))
                    panel[i][movement[-1]]+=1
                moved.append(sum(movement))
                mat.append(stats(pkt,rep,atlas))
            details[law]=dict(movement=Counter(moved),panel=panel)
            design.append(mat)
            print(arm,statistics.median(moved),Counter(map(tuple,mat)),flush=True)
    rep.close()
    tests=tails(eye*4,[sum(groups,[]) for groups in zip(*design)])
    print([(t["p"],t["holm"]) for t in tests])
    result.update(seconds=time.monotonic()-start,tests=tests)
    (OUT/"context.json").write_text(json.dumps(result)+"\n")
    print(result["seconds"])


if __name__=="__main__":
    main()
