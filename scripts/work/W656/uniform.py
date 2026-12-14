from pair import matching, OUT, triangles, cpu, load, Counter, json, rng, color, rows, verify, save
from support import supported, complete
from refine import merge


def distinct(bank):
    moves = [(x,y) for row in bank for x,y in enumerate(row) if x!=y]
    return len(moves)==len(set(moves))


def make_base(t,arcs,k,rand):
    tri = triangles(arcs)
    take = json.loads((OUT/f'fold{t}.json').read_text())['take']
    base = [tuple(x for x,y in tri[i]) for i in take]
    rem = sorted(arcs-{a for i in take for a in tri[i]})
    degree = Counter(x for e in rem for x in e)
    degree.update(x for g in base for x in g)
    for i in range(5000):
        extra = matching(rem,degree,k,rand)
        if not extra:
            continue
        closing = [(w,u) for u,v,w in extra]
        if len(set(closing))==len(extra) and not arcs.intersection(closing):
            return base,extra,i
    raise RuntimeError((t,k))


def build(base,extra,arcs,k,total,rand):
    peak = (total+k-1)//k
    if total<=331+len(extra):
        degree = Counter(x for tri in base+extra for x in tri)
        split = total-331
        blocks = base.copy()
        for x,y,z in sorted(extra,key=lambda t:(t[1]==5 and t[0]==66,degree[t[1]],rand.random())):
            if split and degree[y]<k and (66,5) not in ((x,y),(y,z)):
                degree[y]+=1
                split-=1
                blocks.extend([(x,y),(y,z)])
            else:
                blocks.append((x,y,z))
        if split:
            return
        used = arcs|{(z,x) for x,y,z in (t for t in blocks if len(t)==3)}
    else:
        merged = merge(arcs,k,len(arcs)-total,rand)
        if not merged:
            return
        blocks,used = merged
    groups,steps = color(blocks+[()]*(peak*k-total),k,rand,peak)
    if not groups:
        return
    return complete([[t for t in g if t] for g in groups],used,rand,False)


def main():
    ctrl = rows([[(0,1,2)],[(2,1,0)]],83,False)
    assert distinct(ctrl) and not distinct(ctrl+[ctrl[0]])
    for t in (0,1):
        arcs = {(x,y) for b in load() for x,y in zip(b[t:],b[t+1:])}
        for k in (19,27,30):
            start = cpu()
            rand = rng('uniform'+str(t),k)
            base,extra,index = make_base(t,arcs,k,rand)
            print(t,k,index,cpu()-start,flush=True)
            data = {}
            totals = [331]+([k*j for j in range((331+k-1)//k,27)] if t==0 else [])
            for total in totals:
                for i in range(64):
                    if cpu()-start>840:
                        raise TimeoutError
                    bank = build(base,extra,arcs,k,total,rand)
                    if bank:
                        p = rows(bank,83,False)
                        verify(p,arcs,83,k,False)
                        assert distinct(p) and supported(bank,arcs-{(66,5)})
                        assert sum(map(len,bank))==total and max(map(len,bank))==(total+k-1)//k
                        data[total] = dict(triples=bank,attempt=i)
                        break
                else:
                    print('unresolved',t,k,total,flush=True)
            save(f'uniform{t}_{k}',dict(cells=data,index=index,cpu=cpu()-start))
            print(len(data),cpu()-start,flush=True)


if __name__=='__main__':
    main()
