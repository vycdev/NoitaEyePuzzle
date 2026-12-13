"""Palette obstructions under arbitrary schedule variation, no path search."""
from domain import cases, block
from audit import *
from array import array


def main():
    start = time.perf_counter()
    palettes = dict(EN=set(range(26)),FI=set(range(29)),ENspace=set(range(26))|{29},
                    FIspace=set(range(30)),L={i for i,c in enumerate(A) if c.isalpha() or c==" "},
                    full=set(range(83)))
    assert len(palettes["L"])==45
    groups = {"guide":[], "guideBoth":[], "orders":[], "transposed":[],
              "global":[], "local":[]}
    maps = {}
    back = {}
    for n,o,m,key in cases():
        if n!=83:continue
        i = len(maps)
        groups["local"].append(i)
        if m in [0,15]:
            groups["global"].append(i)
            groups["transposed" if m else "orders"].append(i)
            if o=="ABCD":
                groups["guideBoth"].append(i)
                if m==0:groups["guide"].append(i)
        f = array("H")
        for a,b in itertools.product(range(83),repeat=2):
            x,y = block(a,b,key,n)
            f.append(x*83+y)
        assert len(set(f))==6889
        maps[i] = f
        # Independently tabulate inverses for the complete abstract domain.
        # No ciphertext passed to either loop.
        g = array("H")
        for a,b in itertools.product(range(83),repeat=2):
            u,v = a,b
            for j in (3,2,1,0):
                r,c = KEYS[ord(o[j])-65]
                if (m>>j)&1:r,c=c,r
                u,v = (v-u*u-2*r*u-r*r-c)%83,u
            g.append(u*83+v)
        assert all(g[t]==j for j,t in enumerate(f))
        back[i] = g
    results = {}
    for pal,allowed in palettes.items():
        rankcost = [int(a not in allowed)+int(b not in allowed)
                    for a,b in itertools.product(range(83),repeat=2)]
        inside = [i for i,c in enumerate(rankcost) if c==0]
        partial = [i for i,c in enumerate(rankcost) if c==1]
        tables = {}
        for label,idx in groups.items():
            direct = bytearray([2])*6889
            for i in idx:
                f = maps[i]
                for j in partial:
                    if direct[f[j]]:direct[f[j]]=1
                for j in inside:direct[f[j]]=0
            oracle = bytearray(min(rankcost[back[i][t]] for i in idx) for t in range(6889))
            assert direct==oracle and direct[maps[idx[0]][0]]==0
            if max(direct)>0:
                t = direct.index(max(direct))
                assert all(back[i][t] not in inside for i in idx)
            tables[label] = direct
        # Assess only aggregate counts, keeping no candidate-map assignments.
        result = {}
        for label,cost in tables.items():
            row = []
            for s in [0,1]:
                missed = damaged = margins = 0
                by_panel = []
                for x in inputs():
                    d = [cost[83*a+b] for a,b in zip(x[s::2],x[s+1::2])]
                    missed+=sum(t>0 for t in d)
                    damaged+=sum(d)
                    singles = (s and x[0] not in allowed)+((len(x)-s)%2 and (x[-1]-65)%83 not in allowed)
                    margins+=singles
                    by_panel.append(sum(d)+singles)
                row.append([missed,margins,damaged+margins,by_panel])
            result[label] = [cost.count(0),row]
        results[pal]=result
        print(pal,{k:(v[0],[r[:3] for r in v[1]]) for k,v in result.items()})
    results["seconds"]=time.perf_counter()-start
    print(results["seconds"])
    (OUT/"switch.json").write_text(json.dumps(results,indent=1)+"\n")


if __name__=="__main__":
    main()
